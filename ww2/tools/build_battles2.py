#!/usr/bin/env python3
"""Build ww2/data/battles2.json from b2_europe*.py and b2_asia*.py chunks.
Same schema/validation as build_battles.py; rejects ids already in battles.json (shared wiki links only warn).
Invalid records are listed and skipped; pass --strict to fail instead."""
import json, os, sys, glob, importlib, datetime
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from bcommon import D

mods = sorted(glob.glob(os.path.join(HERE, 'b2_europe*.py'))) + sorted(glob.glob(os.path.join(HERE, 'b2_asia*.py')))
for m in mods:
    mod = importlib.import_module(os.path.basename(m)[:-3])
    D.extend(getattr(mod, 'BATTLES', []))  # b2_asia* modules collect into their own list

TH = set('WEMAGPCBH'); WIN = set('AXI')
KINDS = {'battle', 'operation', 'siege', 'naval', 'air', 'amphibious', 'bombing', 'uprising'}
CODES = set('POL FRA GBR SUN USA CHN AUS NZL CAN IND ZAF NLD BEL NOR GRC YUG PHL CSK BRA MNG LUX MEX '
            'FIN DEU ITA JPN ROU HUN BGR HRV SVK THA MNK ALB IRQ VFR ESP AZH'.split())
NUMF = ('strA', 'strX', 'tanksA', 'tanksX', 'aircraftA', 'aircraftX', 'ships', 'civ')
ROOT = os.path.join(HERE, '..', 'data')
B1 = json.load(open(os.path.join(ROOT, 'battles.json'), encoding='utf-8'))
OLD_ID = {r['id'] for r in B1}
OLD_WIKI = {r['wiki'].lower() for r in B1}

def norm(v):
    if isinstance(v, list):
        assert len(v) == 2 and all(isinstance(x, (int, float)) for x in v) and v[0] <= v[1], v
        return v[0] if v[0] == v[1] else v
    assert isinstance(v, (int, float)), v
    return v

def date(s):
    return datetime.date.fromisoformat(s)

errs, warns, ids, wikis, out = [], [], set(), set(), []
for r in D:
    i = r['id']
    try:
        assert i not in OLD_ID, 'already in battles.json'
        assert i not in ids, 'duplicate id'
        w = r['wiki'].lower()
        if w in OLD_WIKI or w in wikis:  # sub-battles may share a parent article: warn only
            warns.append(f'{i}: wiki link shared with another record')
        ids.add(i); wikis.add(w)
        for f in ('n', 'wiki', 's', 'e', 'la', 'lo', 'th', 'camp', 'w', 'kind', 'allies', 'axis', 'res', 'sig', 'src'):
            assert r.get(f) not in (None, '', []), 'missing ' + f
        assert date(r['s']) <= date(r['e']), 'dates out of order'
        assert date('1937-07-01') <= date(r['s']) and date(r['e']) <= date('1945-09-30'), 'date range'
        assert -90 <= r['la'] <= 90 and -180 <= r['lo'] <= 180, 'latlon'
        assert r['th'] in TH and r['w'] in WIN and r['kind'] in KINDS, 'code'
        for c in r['allies'] + r['axis']:
            assert c in CODES, 'country ' + c
        for f in NUMF:
            if f in r: r[f] = norm(r[f])
        for side in ('losA', 'losX'):
            if side in r:
                assert set(r[side]) <= set('kwmct'), side
                r[side] = {k: norm(v) for k, v in r[side].items()}
        for f in r['figs']:
            assert f.get('src') and ('A' in f or 'X' in f or 'note' in f), 'fig'
            for k in ('A', 'X'):
                if k in f: f[k] = norm(f[k])
        out.append(r)
    except AssertionError as ex:
        errs.append(f'{i}: {ex}')

if warns:
    print('warnings:\n  ' + '\n  '.join(warns))
if errs:
    print('INVALID (skipped):\n  ' + '\n  '.join(errs))
    if '--strict' in sys.argv: sys.exit(1)
out.sort(key=lambda r: (r['s'], r['id']))
dst = os.path.join(ROOT, 'battles2.json')
with open(dst, 'w', encoding='utf-8') as fh:
    json.dump(out, fh, ensure_ascii=False, separators=(',', ':'))
print(len(out), 'battles ->', os.path.normpath(dst), 'from', [os.path.basename(m) for m in mods])
print('by theater', dict(Counter(r['th'] for r in out)))
print('by kind', dict(Counter(r['kind'] for r in out)))
