#!/usr/bin/env python3
"""Build ww2/data/battles.json from the bdata*.py chunks, with validation."""
import json, os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bcommon import D
import bdata1_china_europe40, bdata2_med_atlantic_air, bdata3_east, bdata4_west_pacific  # noqa

TH = set('WEMAGPCBH'); WIN = set('AXI')
KINDS = {'battle', 'operation', 'siege', 'naval', 'air', 'amphibious', 'bombing', 'uprising'}
CODES = set('POL FRA GBR SUN USA CHN AUS NZL CAN IND ZAF NLD BEL NOR GRC YUG PHL CSK BRA MNG LUX MEX '
            'FIN DEU ITA JPN ROU HUN BGR HRV SVK THA MNK ALB IRQ VFR ESP AZH'.split())
NUMF = ('strA', 'strX', 'tanksA', 'tanksX', 'aircraftA', 'aircraftX', 'ships', 'civ')

def norm(v):
    """Collapse [a,a] to a; check numeric shape."""
    if isinstance(v, list):
        assert len(v) == 2 and all(isinstance(x, (int, float)) for x in v) and v[0] <= v[1], v
        return v[0] if v[0] == v[1] else v
    assert isinstance(v, (int, float)), v
    return v

def date(s):
    return datetime.date.fromisoformat(s)

errs = []
ids = set()
for r in D:
    i = r['id']
    try:
        assert i not in ids, 'duplicate id'
        ids.add(i)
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
    except AssertionError as ex:
        errs.append(f'{i}: {ex}')

if errs:
    print('\n'.join(errs)); sys.exit(1)
n = len(D)
assert 200 <= n <= 260, f'count {n} outside 200-260'
D.sort(key=lambda r: (r['s'], r['id']))
out = os.path.join(os.path.dirname(__file__), '..', 'data', 'battles.json')
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, 'w', encoding='utf-8') as fh:
    json.dump(D, fh, ensure_ascii=False, separators=(',', ':'))
from collections import Counter
print(n, 'battles ->', os.path.normpath(out))
print('by theater', dict(Counter(r['th'] for r in D)))
print('with figs', sum(1 for r in D if r['figs']), 'turning points', sum(1 for r in D if r.get('turn')))
