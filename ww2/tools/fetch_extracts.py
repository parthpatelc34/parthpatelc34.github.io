#!/usr/bin/env python3
"""Fetch Wikipedia lead paragraphs for every article linked from events, camps and battles into RAW/extracts.json."""
import json, sys, time, urllib.request, urllib.parse, pathlib
from urllib.parse import unquote
RAW = pathlib.Path(sys.argv[1]); D = pathlib.Path(__file__).resolve().parent.parent / 'data'
out = RAW / 'extracts.json'; got = json.load(open(out)) if out.exists() else {}
urls = []
ev = json.load(open(D / 'events.json')); i = ev['cols'].index('wiki'); urls += [r[i] for r in ev['rows'] if r[i]]
urls += [c['wiki'] for c in json.load(open(D / 'camps.json')) if c.get('wiki') and c['k'] in 'ECG']
titles = sorted({unquote(u.split('/wiki/')[-1]).replace('_', ' ') for u in urls} - set(got))
print(len(titles), 'to fetch', flush=True)
for k in range(0, len(titles), 20):
    ch = titles[k:k + 20]
    q = urllib.parse.urlencode({'action': 'query', 'prop': 'extracts', 'exintro': 1, 'explaintext': 1, 'exlimit': 20, 'titles': '|'.join(ch), 'format': 'json', 'formatversion': 2, 'redirects': 1})
    for a in range(6):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request('https://en.wikipedia.org/w/api.php?' + q, headers={'User-Agent': 'ww2-explorer/0.1 (personal history site)'}), timeout=60)); break
        except Exception as e: print('retry', e, flush=True); time.sleep(15 * (a + 1))
    else: continue
    red = {r['to']: r['from'] for r in d['query'].get('redirects', [])}
    norm = {r['to']: r['from'] for r in d['query'].get('normalized', [])}
    for p in d['query']['pages']:
        t = p.get('title'); x = p.get('extract')
        if not x: continue
        got[t] = x; f = red.get(t)
        if f: got[f] = x; got[norm.get(f, f)] = x
    if k % 200 == 0: json.dump(got, open(out, 'w')); print(k, len(got), flush=True)
    time.sleep(1.2)
json.dump(got, open(out, 'w')); print('done', len(got))
