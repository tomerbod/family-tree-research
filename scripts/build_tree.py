#!/usr/bin/env python3
"""Build the family-tree page from tree.json, and check the data before it is published.

usage: python3 build_tree.py tree.json out.html [--template path/to/template.html] [--plan] [--link-copies]

Errors (the page is not written): missing parents, broken source keys, bad status values,
someone who is their own ancestor. Warnings (the page is written): uncited text,
unused sources, things that look like private data, names too long for a box, deceased
people with no status.

Grades: nobody is shown above the weakest link between them and the starting person. A
person whose own grade is higher is shown at the lower grade, with a line in their text that
names the link holding them back. tree.json keeps their own grade, so they rise with that
link once it is confirmed.

--link-copies also links each source's saved copy (`file`), for a page that travels with its
evidence/ folder, such as a zip for the family. Without it, citations open the online record,
and the page doesn't name the saved files.

--plan also prints the next round's targets: the weak links that hold back the most people,
then the frontier (ancestors whose parents are still unknown), marked "climb" or "confirm".
"""
import argparse, json, re, sys
from collections import deque
from pathlib import Path
from urllib.parse import quote, urlsplit, urlunsplit
from claims import PARENTS, RANK, edge_grade, validate_claims, confirmed_identity

HERE = Path(__file__).resolve().parent
STATUSES = {'ok', 'strong', 'lead'}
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
        for key, claim in p.get('claims', {}).items():
            yield f'{pid}.claims.{key}', ' '.join((claim['type'], claim['text'], claim.get('locator', '')))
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


MAX_BOXES = 3000


def ancestry(P, root, errors):
    """Every ancestor of root at their nearest generation, and the size of the chart.

    A person reached through two lines of the family (relatives who married each other, often
    called pedigree collapse) keeps one ID and is drawn once on each line. Someone who is their
    own ancestor is an error. Returns (gens, lines, deepest, boxes): {pid: nearest generation},
    {pid: number of lines reaching them}, the deepest generation on any line, and the number of
    boxes the chart draws; None when the ancestry has a loop.
    """
    def parents(pid):
        return [P[pid][r] for r in ('father', 'mother') if P[pid].get(r) in P]
    gens, queue = {root: 1}, deque([root])
    while queue:
        pid = queue.popleft()
        for r in ('father', 'mother'):
            q = P[pid].get(r)
            if not q: continue
            if q not in P: errors.append('%s.%s = "%s", who is not in people' % (pid, r, q)); continue
            if q not in gens:
                gens[q] = gens[pid] + 1
                queue.append(q)
    # a loop: depth first, with the current line of descent kept in `line`
    state, post, line, stack = {root: 1}, [], [root], [(root, iter(parents(root)))]
    while stack:
        pid, it = stack[-1]
        q = next(it, None)
        if q is None:
            state[pid] = 2; post.append(pid); stack.pop(); line.pop()
        elif state.get(q) == 1:
            loop = line[line.index(q):] + [q]
            errors.append('%s is their own ancestor: %s' % (q, ' -> '.join(loop)))
            return None
        elif q not in state:
            state[q] = 1; line.append(q); stack.append((q, iter(parents(q))))
    boxes, depth = {}, {}
    for pid in post:  # parents come before their children
        ps = parents(pid)
        boxes[pid] = 1 + sum(boxes[q] for q in ps)
        depth[pid] = 1 + max([depth[q] for q in ps] or [0])
    lines = {pid: 0 for pid in post}
    lines[root] = 1
    for pid in reversed(post):  # children come before their parents
        for q in parents(pid):
            lines[q] += lines[pid]
    return gens, lines, depth[root], boxes[root]


def grade_caps(P, root):
    """For each ancestor of root: the highest grade their place in the tree allows, and why.

    A grade says this is the right person in the right place in the tree, and that place is
    reached through everyone between them and the starting person. So nobody can be above the
    weakest person on that path, and a link marked "uncertain" holds everyone above it at
    Strong. An explicit parent claim sets its own edge cap instead. The starting person and
    living people are not graded and don't lower the cap.
    Someone reached through two lines takes the better line: a weak link on one line doesn't
    lower a person whom another line reaches through proven links.
    Returns {pid: (cap, holder, reason)}; holder is None when nothing below holds them back.
    """
    caps, stack = {}, [(root, 'ok', None, '')]
    while stack:
        pid, cap, by, why = stack.pop()
        if pid not in P or (pid in caps and RANK[caps[pid][0]] >= RANK[cap]):
            continue
        caps[pid] = (cap, by, why)
        p, up = P[pid], (cap, by, why)
        st = own_grade(p, pid, root)
        if st and RANK[st] < RANK[up[0]]:
            up = (st, pid, 'graded ' + GRADE[st])
        for r in PARENTS:
            if p.get(r):
                edge = edge_grade(p, r)
                if RANK[edge] < RANK[up[0]]:
                    why = ('whose link to their parents is not proven' if not p.get('claims')
                           else f'whose {r} link is graded {GRADE[edge]}')
                    stack.append((p[r], edge, pid, why))
                else:
                    stack.append((p[r],) + up)
    return caps


def plan(P, root, gens, caps, own, held):
    """The next round's targets: the weak links that hold back the most people, then the frontier."""
    weak = []
    for pid, ids in held.items():
        what = GRADE.get(own[pid], 'ungraded')
        weak_roles = [r for r in PARENTS if P[pid].get(r) and edge_grade(P[pid], r) != 'ok']
        if weak_roles:
            what += (', check ' + ' and '.join(weak_roles) if P[pid].get('claims')
                     else ', link to parents not proven')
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
    ap.add_argument('--link-copies', action='store_true', help='also link saved copies (file), for a page shipped with evidence/')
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
        if 'origin' in s and (not isinstance(s['origin'], str) or not s['origin'].strip()):
            errors.append('source %s: origin must be nonempty text' % k)
        f = s.get('file')
        if f and (Path(f).is_absolute() or '..' in Path(f).parts or '\\' in f):
            errors.append('source %s: file %s must be a path inside the research folder, such as evidence/name.jpg' % (k, f))
        elif f and not (Path(a.tree).parent / f).is_file(): errors.append('source %s: file %s not found' % (k, f))
        if s.get('url'): s['url'] = norm_url(s['url'])

    used = set()
    if not errors:
        for pid, p in P.items():
            used.update(validate_claims(pid, p, SRC, errors))
    # Claim validation must finish before text scanning and grade propagation.
    if errors: sys.exit('\n'.join('ERROR ' + e for e in errors))

    # ancestry: every parent exists, nobody is their own ancestor, everybody connects to the root
    tree = ancestry(P, t['root'], errors)
    seen, lines, deepest, boxes = tree or ({t['root']: 1}, {}, 1, 1)
    if boxes > MAX_BOXES:
        errors.append('the chart would need %d boxes, because family lines meet again many times; '
                      'start the tree from a later generation' % boxes)
    notes = ['%s is reached through %d lines of the family, so the chart shows them %d times' % (pid, n, n)
             for pid, n in sorted(lines.items()) if n > 1]
    for pid in P if tree else []:
        if pid not in seen: warns.append('%s is not an ancestor of the root, so it is not drawn' % pid)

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
        if not p.get('living') and not LINK.search(txt) and '{family}' not in txt and not p.get('claims'):
            warns.append('%s has no citation and no {family} tag' % pid)
        if p.get('living'):
            extra = [f for f in ('place', 'when', 'siblings', 'status') if p.get(f)]
            if extra: warns.append('%s is living but has %s; living people show only a name and, at most, a birth year' % (pid, ', '.join(extra)))
            if LINK.search(txt): warns.append('%s is living but has cited text; keep living people\'s text to a line' % pid)
        if p.get('status') == 'ok' and not LINK.search(txt) and not confirmed_identity(p, SRC):
            errors.append('%s is "ok" (Confirmed) but cites no record' % pid)
        p['text'] = fix_links(txt)
        for claim in p.get('claims', {}).values(): claim['text'] = fix_links(claim['text'])
        for s in p.get('siblings', []): s['text'] = fix_links(s.get('text', ''))

    # grades: nobody is shown above the weakest link between them and the starting person
    caps = grade_caps(P, t['root']) if tree else {}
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
            p['own_status'] = st
            p['status'] = cap
            p['text'] = (p.get('text', '') + '\n' if p.get('text') else '') + (
                'Shown as %s because the link to the family runs through %s, %s. Their own records alone would make them %s.'
                % (GRADE[cap], P[by].get('name', by), why, GRADE[st]))

    for e in errors: print('ERROR', e)
    for w in warns: print('warn ', w)
    for n in notes: print('note ', n)
    for by, ids in held.items():
        cap, _, why = caps[ids[0]]
        print('held  %s (%s) holds back %d %s, shown at %s: %s' % (by, why, len(ids), 'person' if len(ids) == 1 else 'people',
                                                               GRADE[cap], ', '.join(ids)))
    if a.plan and not tree:
        print('\nPLAN: skipped; first fix the loop in the ancestry')
    if a.plan and caps:
        plan(P, t['root'], seen, caps, own, held)
    if errors: sys.exit(1)

    html = Path(a.template).read_text(encoding='utf-8')
    if a.link_copies:
        t['link_copies'] = True
    else:
        for s in SRC.values(): s.pop('file', None)
    data = json.dumps(t, ensure_ascii=False, indent=1).replace('</', '<\\/')
    html = html.replace('/*TREE_DATA*/', 'var TREE = ' + data + ';', 1)
    html = html.replace('{{TITLE}}', t['title'].replace('&', '&amp;').replace('<', '&lt;'), 1)
    Path(a.out).write_text(html, encoding='utf-8')
    st = {k: sum(1 for p in P.values() if p.get('status') == k) for k in ('ok', 'strong', 'lead')}
    links = sum(len(LINK.findall(s)) for _, s in texts(t))
    print('wrote %s: %d people%s, %d generations, %d confirmed / %d strong / %d lead, %d citations, %d sources'
          % (a.out, len(seen), ' (%d boxes)' % boxes if boxes > len(seen) else '', deepest,
             st['ok'], st['strong'], st['lead'], links, len(SRC)))


if __name__ == '__main__':
    main()
