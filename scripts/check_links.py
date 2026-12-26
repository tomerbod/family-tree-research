#!/usr/bin/env python3
"""Check every link in tree.json (sources and inline URLs) and report the ones that are broken.

usage: python3 check_links.py tree.json [--workers 8]

BROKEN  : 404/410, unknown host, or connection refused. Fix or remove these.
BLOCKED : 401/403/429/5xx. Many genealogy sites refuse scripts (logins, bot checks), so these
          usually work in a normal browser; open a few by hand to be sure.
"""
import argparse, json, re, socket, sys, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'


def urls(t):
    found = {}
    for k, s in t.get('sources', {}).items():
        if s.get('url'): found.setdefault(s['url'], []).append('source ' + k)
    def scan(where, s):
        for u in re.findall(r'\]\((https?://[^)\s]+)\)', s or ''):
            found.setdefault(u, []).append(where)
    for pid, p in t.get('people', {}).items():
        scan(pid, p.get('text'))
        for name, claim in p.get('claims', {}).items(): scan(pid + ' claim ' + name, claim.get('text'))
        for s in p.get('siblings', []): scan(pid + ' sibling', s.get('text'))
    for f in t.get('facts', []): scan('facts', f.get('text'))
    scan('intro', t.get('intro'))
    return found


def check(u):
    req = urllib.request.Request(u, headers={'User-Agent': UA, 'Accept': 'text/html,*/*', 'Accept-Language': 'en,he;q=0.8'})
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            r.read(65536)
            return 'OK', r.status
    except urllib.error.HTTPError as e:
        return ('BROKEN' if e.code in (404, 410) else 'BLOCKED'), e.code
    except (urllib.error.URLError, socket.timeout, ConnectionError) as e:
        reason = getattr(e, 'reason', e)
        if isinstance(reason, socket.gaierror) or 'refused' in str(reason).lower():
            return 'BROKEN', str(reason)[:60]
        return 'BLOCKED', str(reason)[:60]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('tree'); ap.add_argument('--workers', type=int, default=8)
    a = ap.parse_args()
    found = urls(json.load(open(a.tree, encoding='utf-8')))
    with ThreadPoolExecutor(a.workers) as ex:
        results = dict(zip(found, ex.map(check, found)))
    counts = {}
    for u, (state, code) in sorted(results.items(), key=lambda x: x[1][0]):
        counts[state] = counts.get(state, 0) + 1
        if state != 'OK':
            print('%-7s %-5s %s  (%s)' % (state, code, u, ', '.join(found[u][:3])))
    print('checked %d links: %s' % (len(found), ', '.join('%d %s' % (n, s) for s, n in sorted(counts.items()))))
    sys.exit(1 if counts.get('BROKEN') else 0)


if __name__ == '__main__':
    main()
