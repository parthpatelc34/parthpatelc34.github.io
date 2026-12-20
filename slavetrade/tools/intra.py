"""Build data/intra.json from the SlaveVoyages Intra-American database (I-Am1.0.csv).
Usage: python3 tools/intra.py /path/to/I-Am1.0.csv /path/to/I-Am1.0.sav
(the .sav is read only for place names; needs pyreadstat)
Place codes share the trans-Atlantic scheme; names come from data/lookup.json,
coordinates from REGION_AT in tools/build.py (region level)."""
import ast, csv, json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'build.py')).read()
REGION_AT = ast.literal_eval(src[src.index('REGION_AT = {') + 12: src.index('}', src.index('REGION_AT = {')) + 1])
EXTRA_AT = {21800: [37.6, -85.0], 22000: [35.8, -86.5], 22100: [29.3, -94.8], 44000: [-33.0, -71.6]}
REGION_AT.update(EXTRA_AT)
import pyreadstat
_, M = pyreadstat.read_sav(sys.argv[2], metadataonly=True)
LAB = {int(k): ' '.join(v.split()) for var in ('mjbyptimp', 'mjslptimp', 'majbyimp', 'mjselimp') for k, v in M.variable_value_labels[var].items()}
L = json.load(open(os.path.join(HERE, '..', 'data', 'lookup.json')))

def n(x):
    x = (x or '').strip()
    if not x: return None
    try: f = float(x)
    except ValueError: return None
    return int(f) if f.is_integer() else round(f, 2)
def t(x): return ' '.join((x or '').split())

COLS = ['id', 'yr', 'ship', 'cap', 'flag', 'buy', 'land', 'emb', 'dis', 'embR', 'disR', 'f2']
rows = []
with open(sys.argv[1], encoding='latin-1', newline='') as f:
    for r in csv.DictReader(f):
        rows.append([n(r['voyageid']), n(r['yearam']), t(r['shipname']), t(r['captaina']), n(r['natinimp']),
                     n(r['mjbyptimp']), n(r['mjslptimp']), n(r['slaximp']), n(r['slamimp']),
                     n(r['tslavesd']), n(r['slaarriv']), n(r['fate2'])])
rows.sort(key=lambda r: (r[1] or 0, r[0] or 0))
cols = {c: [r[i] for r in rows] for i, c in enumerate(COLS)}
regs = {}
for code in set(cols['buy']) | set(cols['land']):
    if code is None: continue
    rg = code // 100 * 100
    lr = L['regions'].get(str(rg))
    regs[rg] = [LAB.get(rg) or (lr[0] if lr else f'Region {rg}'), rg // 10000 * 10000, REGION_AT.get(rg)]
places = {c: (LAB.get(c) or L['places'].get(str(c), [None])[0] or f'Place {c}') for c in set(cols['buy']) | set(cols['land']) if c}
json.dump({'cols': cols, 'regions': regs, 'places': places}, open(os.path.join(HERE, '..', 'data', 'intra.json'), 'w'),
          separators=(',', ':'), ensure_ascii=False)
print(len(rows), 'voyages; regions without coords:', sorted(r for r, v in regs.items() if not v[2]))
