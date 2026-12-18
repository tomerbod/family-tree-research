#!/usr/bin/env python3
"""Make share.json for the shared-ancestor matching service, and optionally send it.

usage: python3 make_share.py tree.json [share.json] [--died ID,ID] [--send EMAIL] [--lang he|en] [--url URL]

share.json holds only people who are great-grandparents of the starting person or earlier
(generation 4 and up) and are not living. For each: the names as stored (name, full, alt),
birth and death years, places, generation, and the links to their records. Nothing else:
no text or notes, no living people, no contact details. People with no clear death year
are held back regardless of age or missing dates; the script lists
them with their IDs, and --died ID,ID includes the ones the user says have died.

The script prints who is in the file, so you can show the user before anything is sent.
--send EMAIL posts the file to the service; use it only after the user has seen the list and
said yes. The service emails EMAIL a confirmation link, and nothing is matched until they click it.
--lang he makes the service's emails and pages Hebrew (the default is English).
Python standard library only.
"""
import argparse, datetime, json, re, sys, urllib.error, urllib.request
from collections import deque
from pathlib import Path

SERVICE = 'https://ancestors.stararrow.ai'
MIN_GENERATION = 4  # 1 = the starting person, 2 = parents, 3 = grandparents, 4 = great-grandparents
LINK = re.compile(r'\]\(([^)\s]+)\)')
ALSO = re.compile(r'<<([A-Za-z0-9_,]+)>>')
YEAR = re.compile(r'(?<!\d)(1\d{3}|20\d{2})(?!\d)')
DASH = re.compile(r'[–—-]')
EMAIL = re.compile(r'^[^\s@<>()\[\]\\,;:"]+@[^\s@]+\.[A-Za-z]{2,}$')


def generations(tree):
    """Generation of every ancestor of the root: root 1, parents 2, and so on (as build_tree.py counts)."""
    # The closest relationship controls eligibility, not traversal order.
    people, gen, queue = tree.get('people', {}), {}, deque([(tree.get('root'), 1)])
    while queue:
        pid, g = queue.popleft()
        if pid not in people or pid in gen:
            continue
        gen[pid] = g
        for rel in ('father', 'mother'):
            if people[pid].get(rel):
                queue.append((people[pid][rel], g + 1))
    return gen


def first_year(s):
    m = YEAR.search(s or '')
    return int(m.group(1)) if m else None


def years_of(p):
    """(born, died) from the box's years line ("c.1850–1912", "–1941/44"), or from the "when" line."""
    s = p.get('years') or ''
    if DASH.search(s):
        left, right = DASH.split(s, 1)
        born = first_year(left)
        died = first_year(right) if re.fullmatch(r'\s*\d{4}\s*', right) else None
    else:
        born, died = first_year(s), None
    when = p.get('when') or ''
    if born is None:
        m = re.search(r'\bborn\b[^;]*?(\d{4})', when, re.I)
        born = int(m.group(1)) if m else None
    if died is None:
        m = re.search(r'\b(died|killed|murdered|perished)\s+(?:in\s+)?(\d{4})\b(?![?/])', when, re.I)
        died = int(m.group(2)) if m else None
    return born, died


def source_urls(p, sources):
    """The record links cited in a person's text, in order, without repeats."""
    text, urls = p.get('text') or '', []
    keys = LINK.findall(text) + [k for ks in ALSO.findall(text) for k in ks.split(',')]
    for k in keys:
        u = k if k.startswith('http') else (sources.get(k) or {}).get('url', '')
        if u.startswith('http') and u not in urls:
            urls.append(u)
    return urls


def make_share(tree, confirmed_dead=()):
    gen, sources, this_year = generations(tree), tree.get('sources', {}), datetime.date.today().year
    shared, held, closer, living = [], [], 0, 0
    for pid, g in sorted(gen.items(), key=lambda x: (x[1], x[0])):
        p = tree['people'][pid]
        if p.get('living'):
            living += 1
            continue
        if g < MIN_GENERATION:
            closer += 1
            continue
        born, died = years_of(p)
        if died and (died > this_year or (born and died < born)):
            died = None
        if died is None and pid not in confirmed_dead:
            held.append('%s  %s (born %s, no clear death year)' % (pid, p.get('name', pid), born or '?'))
            continue
        person = {'generation': g}
        for f in ('name', 'full', 'alt'):
            if isinstance(p.get(f), str) and p[f].strip():
                person[f] = p[f].strip()
        person['born'], person['died'] = born, died
        person['places'] = [s.strip() for s in re.split(r'→|->', p.get('place') or '') if s.strip()]
        person['sources'] = source_urls(p, sources)
        shared.append(person)
    return shared, held, closer, living


def show(shared, held, closer, living, out):
    print('%s: %d people to send (great-grandparents and earlier, not living)' % (out, len(shared)))
    for p in shared:
        names = ' / '.join(dict.fromkeys(x for x in (p.get('name'), p.get('alt')) if x)) or p.get('full', '')
        yrs = '%s–%s' % (p['born'] or '?', p['died'] or '?') if (p['born'] or p['died']) else ''
        place = ' → '.join(p['places'])
        print('  gen %-2d  %-38s %-11s %-24s %d link%s' % (p['generation'], names[:38], yrs, place[:24],
                                                     len(p['sources']), '' if len(p['sources']) == 1 else 's'))
    print('Not sent: %d living, %d closer than great-grandparents.' % (living, closer))
    if held:
        print('Held back, may be living (ask the user who has died, then add --died ID,ID):')
    for h in held:
        print('  ' + h)
    print('Sent for each person: names, birth and death years, places, generation, record links. No notes, no contact details.')


def send(share, email, url, lang='en'):
    body = json.dumps({'email': email, 'consent': True, 'tree': share, 'source': 'skill', 'lang': lang}).encode('utf-8')
    req = urllib.request.Request(url, data=body, method='POST', headers={
        'Content-Type': 'application/json', 'Accept-Language': lang, 'User-Agent': 'family-tree-research/make_share.py'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            reply = json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        try:
            reply = json.loads(e.read().decode('utf-8'))
        except Exception:
            reply = {'ok': False, 'error': 'HTTP %d' % e.code}
    except (urllib.error.URLError, OSError) as e:
        sys.exit('Could not reach the service (%s). Give the user share.json and the upload page: %s/' % (e, SERVICE))
    if not reply.get('ok'):
        sys.exit('Not sent: ' + str(reply.get('error', reply)))
    print(reply.get('message', 'Sent.'))


def main():
    ap = argparse.ArgumentParser(description='Make share.json for shared-ancestor matching.')
    ap.add_argument('tree')
    ap.add_argument('out', nargs='?', help='default: share.json next to tree.json')
    ap.add_argument('--died', metavar='ID,ID', action='append', default=[],
                    help='include these held-back people; only those the user says have died')
    ap.add_argument('--send', metavar='EMAIL', help="send it; only after the user has seen the list and said yes")
    ap.add_argument('--lang', choices=('en', 'he'), default='en', help="language of the service's emails and pages (default: en)")
    ap.add_argument('--url', default=SERVICE + '/api/submit', help=argparse.SUPPRESS)
    a = ap.parse_args()
    tree = json.loads(Path(a.tree).read_text(encoding='utf-8'))
    out = Path(a.out) if a.out else Path(a.tree).with_name('share.json')
    confirmed_dead = {i.strip() for d in a.died for i in d.split(',') if i.strip()}
    unknown = sorted(confirmed_dead - set(tree.get('people', {})))
    if unknown:
        sys.exit('Not made: no person with ID %s in %s.' % (', '.join(unknown), a.tree))
    shared, held, closer, living = make_share(tree, confirmed_dead)
    if not shared:
        for reason in held:
            print('Held back:', reason)
        sys.exit('Nothing to share: the tree has no great-grandparents or earlier who have died.')
    share = {'format': 'shared-ancestors/1', 'people': shared}
    out.write_text(json.dumps(share, ensure_ascii=False, indent=1), encoding='utf-8')
    show(shared, held, closer, living, out)
    if a.send:
        if not EMAIL.match(a.send.strip()):
            sys.exit('Not sent: "%s" does not look like an email address.' % a.send)
        send(share, a.send.strip(), a.url, a.lang)


if __name__ == '__main__':
    main()
