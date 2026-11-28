#!/usr/bin/env python3
"""Build the family-tree page from tree.json, and check the data before it is published.

usage: python3 build_tree.py tree.json out.html [--template path/to/template.html] [--plan]

Errors (the page is not written): missing parents, broken source keys, bad status values,
people who appear twice in the ancestry. Warnings (the page is written): uncited text,
unused sources, things that look like private data, names too long for a box, deceased
people with no status.

Grades: nobody is shown above the weakest link between them and the starting person. A
person whose own grade is higher is shown at the lower grade, with a line in their text that
names the link holding them back. tree.json keeps their own grade, so they rise with that
link once it is confirmed.

--plan also prints the next round's targets: the weak links that hold back the most people,
then the frontier (ancestors whose parents are still unknown), marked "climb" or "confirm".
"""
import argparse, json, re, sys
from pathlib import Path
from urllib.parse import quote, urlsplit, urlunsplit

HERE = Path(__file__).resolve().parent
STATUSES = {'ok', 'strong', 'lead'}
RANK = {'lead': 1, 'strong': 2, 'ok': 3}
GRADE = {'ok': 'Confirmed', 'strong': 'Strong', 'lead': 'Lead'}
LINK = re.compile(r'\]\(([^)\s]+)\)')
ALSO = re.compile(r'<<([A-Za-z0-9_,]+)>>')
PRIVATE = [
    (re.compile(r'[\w.+-]+@[\w-]+\.[\w.]+'), 'an email address'),
    (re.compile(r'(?<!\d)(?:\+|00)?\d[\d \-]{8,}\d(?!\d)'), 'a phone or ID number'),
    (re.compile(r'(?i)\b(passport|teudat|id card|identity card|social security|ssn)\b[^.\n]{0,25}\d{6,}'), 'a document number'),
    (re.compile(r'(?i)\b(lives at|current address|phone)\b'), 'contact details'),
]


def norm_url(u):
    """Percent-encode non-ASCII characters so the page's text markup cannot break inside a URL."""
    if all(ord(c) < 128 for c in u):
        return u
    p = urlsplit(u)
    return urlunsplit((p.scheme, p.netloc.encode('idna').decode() if p.netloc else '',
                       quote(p.path, safe="/%:@!$&'*+,;=-._~"), quote(p.query, safe="=&%+:/,;@!$'*-._~"), quote(p.fragment, safe="=&%+:/,;@!$'*-._~")))


def texts(t):
    """Every marked-up text field in the tree, with a label saying where it is."""
    for k in ('intro', 'footer'):
        if t.get(k): yield k, t[k]
    for i, f in enumerate(t.get('facts', [])): yield 'facts[%d]' % i, f.get('text', '')
    for pid, p in t['people'].items():
        yield pid, p.get('text', '')
        if p.get('siblings_note'): yield pid + '.siblings_note', p['siblings_note']
        for i, s in enumerate(p.get('siblings', [])): yield '%s.siblings[%d]' % (pid, i), s.get('text', '')
    for i, q in enumerate(t.get('questions', [])): yield 'questions[%d]' % i, q.get('q', '') + ' ' + q.get('detail', '')
    for i, q in enumerate(t.get('searched', [])): yield 'searched[%d]' % i, q.get('what', '') + ' ' + q.get('result', '')
    for i, v in enumerate(t.get('versions', [])): yield 'versions[%d]' % i, v.get('notes', '')


def fix_links(s):
    return LINK.sub(lambda m: '](' + (norm_url(m.group(1)) if m.group(1).startswith('http') else m.group(1)) + ')', s)


def own_grade(p, pid, root):
    """The grade of a person's own evidence; None for the starting person and living people."""
    if pid == root or p.get('living'):
        return None
    return p['status'] if p.get('status') in RANK else 'lead'


def grade_caps(P, root):
    """For each ancestor of root: the highest grade their place in the tree allows, and why.

    A grade says this is the right person in the right place in the tree, and that place is
    reached through everyone between them and the starting person. So nobody can be above the
    weakest person on that path, and a link marked "uncertain" holds everyone above it at
    Strong. The starting person and living people are not graded and don't lower the cap.
    Returns {pid: (cap, holder, reason)}; holder is None when nothing below holds them back.
    """
    caps, stack = {}, [(root, 'ok', None, '')]
    while stack:
        pid, cap, by, why = stack.pop()
        if pid in caps or pid not in P:
            continue
        caps[pid] = (cap, by, why)
        p, up = P[pid], (cap, by, why)
        st = own_grade(p, pid, root)
        if st and RANK[st] < RANK[up[0]]:
            up = (st, pid, 'graded ' + GRADE[st])
        if p.get('link') == 'uncertain' and RANK[up[0]] > RANK['strong']:
            up = ('strong', pid, 'whose link to their parents is not proven')
        for r in ('father', 'mother'):
            if p.get(r):
                stack.append((p[r],) + up)
    return caps


def plan(P, root, gens, caps, own, held):
    """The next round's targets: the weak links that hold back the most people, then the frontier."""
    weak = []
    for pid, ids in held.items():
        unc = P[pid].get('link') == 'uncertain'
        what = GRADE[own[pid]] + (', link to parents not proven' if unc else '')
        weak.append((-len(ids), gens[pid], pid, what))
    print('\nPLAN: weak links, holding back the most people first')
    for neg, g, pid, what in sorted(weak)[:12]:
        print('  gen %-2d %-16s %-38s holds back %d' % (g, pid, what, -neg))
    if len(weak) > 12:
        print('  ... and %d more' % (len(weak) - 12))
    if not weak:
        print('  none: nobody is held back by a weaker link')
    print('PLAN: frontier (parents still unknown)')
    front = []
    for pid, g in gens.items():
        p = P[pid]
        missing = [r for r in ('father', 'mother') if not p.get(r)]
        if not missing:
            continue
        st = own[pid]
        cap, by, _ = caps[pid]
        eff = min(st or 'ok', cap, key=RANK.get)
        if RANK[eff] >= RANK['strong']:
            action = 'climb'
        elif st == 'lead':
            action = 'confirm this person first'
        else:
            action = 'confirm %s first' % by
        label = 'start' if pid == root else 'living' if p.get('living') else GRADE[eff]
        front.append((action != 'climb', g, pid, label, ' and '.join(missing), action))
    for _, g, pid, label, missing, action in sorted(front)[:20]:
        print('  gen %-2d %-16s %-10s needs %-18s -> %s' % (g, pid, label, missing, action))
    if len(front) > 20:
        print('  ... and %d more' % (len(front) - 20))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('tree'); ap.add_argument('out')
    ap.add_argument('--template', default=str(HERE.parent / 'assets' / 'template.html'))
    ap.add_argument('--plan', action='store_true', help="also print the next round's targets")
    a = ap.parse_args()
    t = json.loads(Path(a.tree).read_text(encoding='utf-8'))
    errors, warns = [], []
    P, SRC = t.get('people', {}), t.get('sources', {})
    for k in ('title', 'root', 'people'):
        if not t.get(k): errors.append('missing top-level "%s"' % k)
    if t.get('root') and t['root'] not in P: errors.append('root "%s" is not in people' % t['root'])
    if errors: sys.exit('\n'.join('ERROR ' + e for e in errors))

    for k, s in SRC.items():
        if not re.fullmatch(r'[A-Za-z0-9_]+', k): errors.append('source key "%s": use letters, digits and _ only' % k)
        if not (s.get('url', '').startswith('http') or s.get('file')): errors.append('source %s has no http(s) url or local file' % k)
        if not s.get('title'): errors.append('source %s has no title' % k)
        if s.get('file') and not (Path(a.tree).parent / s['file']).is_file(): errors.append('source %s: file %s not found' % (k, s['file']))
        if s.get('url'): s['url'] = norm_url(s['url'])

    # ancestry: every parent exists, nobody appears twice, everybody connects to the root
    seen, stack, twice = {}, [(t['root'], 1)], set()
    while stack:
        pid, g = stack.pop()
        if pid in seen: twice.add(pid); continue
        seen[pid] = g
        for r in ('father', 'mother'):
            q = P[pid].get(r)
            if not q: continue
            if q not in P: errors.append('%s.%s = "%s", who is not in people' % (pid, r, q)); continue
            stack.append((q, g + 1))
    for pid in sorted(twice):
        errors.append('%s appears more than once in the ancestry (pedigree collapse). Keep one placement and explain the other in text.' % pid)
    for pid in P:
        if pid not in seen: warns.append('%s is not an ancestor of the root, so it is not drawn' % pid)

    used = set()
    for where, s in texts(t):
        for k in LINK.findall(s):
            if k.startswith('http'): continue
            if k not in SRC: errors.append('%s cites unknown source key "%s"' % (where, k))
            used.add(k)
        for ks in ALSO.findall(s):
            for k in ks.split(','):
                if k not in SRC: errors.append('%s has unknown key "%s" in <<...>>' % (where, k))
                used.add(k)
        if s.count('[') != s.count(']'): warns.append('%s: unbalanced [ ] brackets' % where)
        for rx, what in PRIVATE:
            m = rx.search(re.sub(r'\]\([^)]*\)', ']', s))
            if m: warns.append('%s may contain %s: "%s"' % (where, what, m.group(0)[:40]))
    for k in SRC:
        if k not in used: warns.append('source %s is never cited' % k)

    for pid, p in P.items():
        if not p.get('name'): errors.append('%s has no name' % pid)
        if p.get('status') and p['status'] not in STATUSES: errors.append('%s.status "%s" must be ok, strong or lead' % (pid, p['status']))
        if len(p.get('name', '')) > 22: warns.append('%s: box name "%s" is long; put the full form in "full"' % (pid, p['name']))
        txt = p.get('text', '')
        if not p.get('living') and not LINK.search(txt) and '{family}' not in txt:
            warns.append('%s has no citation and no {family} tag' % pid)
        if p.get('living'):
            extra = [f for f in ('place', 'when', 'siblings', 'status') if p.get(f)]
            if extra: warns.append('%s is living but has %s; living people show only a name and, at most, a birth year' % (pid, ', '.join(extra)))
            if LINK.search(txt): warns.append('%s is living but has cited text; keep living people\'s text to a line' % pid)
        if p.get('status') == 'ok' and not LINK.search(txt):
            errors.append('%s is "ok" (Confirmed) but cites no record' % pid)
        p['text'] = fix_links(txt)
        for s in p.get('siblings', []): s['text'] = fix_links(s.get('text', ''))

    # grades: nobody is shown above the weakest link between them and the starting person
    caps = grade_caps(P, t['root']) if not twice else {}
    own = {pid: own_grade(P[pid], pid, t['root']) for pid in caps}
    held = {}
    for pid in sorted(caps, key=lambda q: (seen.get(q, 0), q)):
        p, (cap, by, why) = P[pid], caps[pid]
        st = own[pid]
        if st and not p.get('status'):
            warns.append('%s has no status, so is treated as a Lead' % pid)
            p['status'] = 'lead'
        if st and RANK[st] > RANK[cap]:
            held.setdefault(by, []).append(pid)
            p['status'] = cap
            p['text'] = (p.get('text', '') + '\n' if p.get('text') else '') + (
                'Shown as %s because the link to the family runs through %s, %s. Their own records alone would make them %s.'
                % (GRADE[cap], P[by].get('name', by), why, GRADE[st]))

    for e in errors: print('ERROR', e)
    for w in warns: print('warn ', w)
    for by, ids in held.items():
        cap, _, why = caps[ids[0]]
        print('held  %s (%s) holds back %d %s, shown at %s: %s' % (by, why, len(ids), 'person' if len(ids) == 1 else 'people',
                                                               GRADE[cap], ', '.join(ids)))
    if a.plan and twice:
        print('\nPLAN: skipped; first fix the people who appear twice in the ancestry')
    if a.plan and caps:
        plan(P, t['root'], seen, caps, own, held)
    if errors: sys.exit(1)

    html = Path(a.template).read_text(encoding='utf-8')
    data = json.dumps(t, ensure_ascii=False, indent=1).replace('</', '<\\/')
    html = html.replace('/*TREE_DATA*/', 'var TREE = ' + data + ';', 1)
    html = html.replace('{{TITLE}}', t['title'].replace('&', '&amp;').replace('<', '&lt;'), 1)
    Path(a.out).write_text(html, encoding='utf-8')
    st = {k: sum(1 for p in P.values() if p.get('status') == k) for k in ('ok', 'strong', 'lead')}
    links = sum(len(LINK.findall(s)) for _, s in texts(t))
    print('wrote %s: %d people, %d generations, %d confirmed / %d strong / %d lead, %d citations, %d sources'
          % (a.out, len(seen), max(seen.values()), st['ok'], st['strong'], st['lead'], links, len(SRC)))


if __name__ == '__main__':
    main()
