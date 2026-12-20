#!/usr/bin/env python3
"""Validate tools/economy_data.py and write data/economy.json."""
import json, pathlib, sys
R = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / 'tools'))
import economy_data as E
codes = {c['c'] for c in json.loads((R / 'data/countries.json').read_text())}
def chk(rs, keys):
    for r in rs:
        for k in keys: assert r.get(k) is not None, (k, r)
        if codes and r.get('c'): assert r['c'] in codes, r
chk(E.PROD, ['c', 'y', 'cat', 'v', 'src']); chk(E.GDP, ['c', 'y', 'v', 'src']); chk(E.RES, ['c', 'y', 'k', 'v', 'unit', 'src']); chk(E.RESTOT, ['c', 'k', 'v', 'src'])
tot = 17.5e6
out = {'prod': E.PROD, 'gdp': E.GDP, 'gdpx': E.GDPX, 'res': E.RES, 'restot': E.RESTOT, 'labour': E.LABOUR,
       'lendlease': {'routes': [{**r, 'share': round(r['tons'] / tot, 3)} for r in E.ROUTES], 'recip': E.RECIP,
                     'items': [{'n': n, 'v': v, 'unit': u, 'src': E.WP_LL, 'ver': 1} for n, v, u in E.ITEMS],
                     'years': [{'y': y, 'tons': t} for y, t in E.LL_YEARS], 'total_bn': 50.1, 'reverse_bn': 7.8}}
p = R / 'data/economy.json'; p.write_text(json.dumps(out, separators=(',', ':'), ensure_ascii=False))
print(p, p.stat().st_size, {k: len(v) for k, v in out.items() if isinstance(v, list)})
