"""Build the /slavetrade data files from the Trans-Atlantic Slave Trade Database SPSS export.

Usage: python build.py /path/to/tastdb-exp-2020.sav
Needs pyreadstat and pandas. Writes ../data/*.json.
"""
import json, math, os, sys
import pyreadstat

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
os.makedirs(OUT, exist_ok=True)

# Approximate centre of each region of the database, [lat, lon], for the map.
REGION_AT = {
 10100: [37.5, -4.5], 10200: [39.5, -8.5], 10300: [53.0, -2.0], 10400: [52.5, -1.5], 10500: [56.0, -4.0],
 10600: [53.0, -8.0], 10700: [46.5, 0.5], 10800: [52.2, 5.3], 10900: [55.7, 10.0], 11000: [53.5, 9.5],
 11100: [50.8, 4.4], 11200: [60.0, 8.0], 11300: [58.5, 15.0], 11400: [43.5, 11.0], 11500: [59.5, 30.0], 11600: [38.0, 10.0],
 20100: [41.6, -71.4], 20200: [44.5, -69.5], 20300: [43.1, -70.8], 20400: [42.3, -71.0], 20500: [41.4, -72.6],
 20600: [40.7, -74.0], 20700: [39.2, -75.5], 20800: [40.3, -74.3], 20900: [39.95, -75.2], 21000: [38.9, -76.5],
 21100: [37.3, -76.4], 21200: [35.2, -76.9], 21300: [32.8, -79.9], 21400: [31.6, -81.2], 21500: [29.0, -81.5],
 21504: [24.6, -81.8], 21600: [30.0, -90.0], 21700: [45.0, -64.0], 21900: [33.0, -86.0],
 31100: [18.6, -69.9], 31200: [18.3, -66.4], 31300: [22.3, -80.0], 31400: [20.0, -75.5], 32100: [12.2, -69.0],
 32200: [5.5, -55.5], 32300: [6.8, -58.2], 33200: [18.43, -64.62], 33300: [18.22, -63.05], 33400: [17.07, -61.8],
 33500: [17.3, -62.7], 33600: [17.15, -62.58], 33700: [16.73, -62.19], 33800: [15.4, -61.35], 34100: [13.9, -60.97],
 34200: [13.15, -59.55], 34300: [13.25, -61.2], 34400: [12.1, -61.7], 34500: [10.5, -61.3], 34600: [11.25, -60.7],
 35100: [18.1, -77.3], 35200: [24.5, -77.5], 35300: [6.8, -58.2], 35400: [17.3, -88.5], 35500: [19.3, -81.3],
 36100: [14.65, -61.0], 36200: [16.2, -61.5], 36300: [4.9, -52.3], 36400: [19.0, -72.5], 36500: [18.0, -63.05],
 37000: [18.0, -64.8], 38100: [17.9, -62.85], 39000: [15.0, -68.0],
 41200: [10.4, -75.5], 42000: [-34.8, -57.5], 43000: [-12.0, -77.0],
 50100: [-1.5, -48.5], 50200: [-12.97, -38.5], 50300: [-8.05, -34.9], 50400: [-22.9, -43.2], 50500: [-5.0, -40.0],
 60100: [14.0, -16.5], 60200: [8.5, -13.2], 60300: [5.5, -8.5], 60400: [5.2, -1.5], 60500: [6.3, 2.3],
 60600: [4.3, 7.5], 60700: [-7.5, 13.0], 60800: [-17.0, 39.0],
 80200: [10.0, -70.0], 80400: [10.0, -72.0], 80500: [17.0, -70.0],
}
BROAD_AT = {10000: [47, 2], 20000: [36, -78], 30000: [17, -70], 40000: [5, -70], 50000: [-12, -42], 60000: [3, 3]}

df, m = pyreadstat.read_sav(SRC)
VL = lambda c: {int(k): str(v).strip() for k, v in m.value_labels[m.variable_to_label[c]].items()}

def num(x):
    if x is None or (isinstance(x, float) and math.isnan(x)): return None
    return int(round(x)) if float(x).is_integer() else round(float(x), 3)

def txt(x):
    if x is None or (isinstance(x, float) and math.isnan(x)): return ''
    return ' '.join(str(x).split())

places = VL('MJBYPTIMP'); regions = VL('MAJBYIMP'); broad = VL('MAJBYIMP1')
fates = VL('FATE'); fate2 = VL('FATE2'); flags = VL('NATINIMP'); rigs = VL('RIG')
resist = VL('RESISTANCE'); fate4 = VL('FATE4')

def region_of_place(code):
    return code // 100 * 100

def broad_of(code):
    return code // 10000 * 10000

# Columns kept for every voyage; order matters for app.js.
COLS = ['id', 'ship', 'cap', 'yr', 'flag', 'dep', 'buy', 'land', 'emb', 'dis', 'embR', 'disR', 'died', 'diedR',
        'fate', 'f2', 'f4', 'res', 'rig', 'ton', 'crew', 'crewD', 'days', 'child', 'male', 'own', 'nsrc', 'guns', 'src', 'tmort']
rows = []
used_places = set()
owners = ['OWNER' + c for c in 'ABCDEFGHIJKLMNOP']
sources = ['SOURCE' + c for c in 'ABCDEFGHIJKLMNOPQR']
for r in df.itertuples(index=False):
    g = r._asdict()
    pl = [num(g['PTDEPIMP']), num(g['MJBYPTIMP']), num(g['MJSLPTIMP'])]
    for p in pl:
        if p: used_places.add(p)
    caps = [txt(g[c]) for c in ('CAPTAINA', 'CAPTAINB', 'CAPTAINC') if txt(g[c])]
    own = [txt(g[c]) for c in owners if txt(g[c])]
    src = [txt(g[c]) for c in sources if txt(g[c])]
    rows.append([
        num(g['VOYAGEID']), txt(g['SHIPNAME']), ' / '.join(caps), num(g['YEARAM']), num(g['NATINIMP']),
        pl[0], pl[1], pl[2], num(g['SLAXIMP']), num(g['SLAMIMP']), num(g['TSLAVESD']), num(g['SLAARRIV']),
        num(g['VYMRTIMP']), num(g['SLADVOY']), num(g['FATE']), num(g['FATE2']), num(g['FATE4']), num(g['RESISTANCE']),
        num(g['RIG']), num(g['TONMOD']), num(g['CREW1']), num(g['CREWDIED']), num(g['VOY2IMP']),
        num(g['CHILRAT7']), num(g['MALRAT7']), ' / '.join(own[:3]) + (f' +{len(own) - 3}' if len(own) > 3 else ''),
        len(src), num(g['GUNS']), src[0] if src else '', num(g['TSLMTIMP']),
    ])
rows.sort(key=lambda x: (x[3] or 0, x[0]))

# Columnar layout keeps the file small.
cols = {c: [r[i] for r in rows] for i, c in enumerate(COLS)}
# Owners and first sources are long text needed only on a few pages; the site loads them after first paint.
text = {k: cols.pop(k) for k in ('own', 'src')}
with open(os.path.join(OUT, 'voyages.json'), 'w') as f:
    json.dump(cols, f, separators=(',', ':'), ensure_ascii=False)
with open(os.path.join(OUT, 'voyages_text.json'), 'w') as f:
    json.dump(text, f, separators=(',', ':'), ensure_ascii=False)

used_regions = {region_of_place(p) for p in used_places}
lookup = {
    'places': {p: [places.get(p, f'Place {p}'), region_of_place(p)] for p in sorted(used_places)},
    'regions': {r: [regions.get(r, f'Region {r}'), broad_of(r), REGION_AT.get(r)] for r in sorted(used_regions)},
    'broad': {b: [n, BROAD_AT.get(b)] for b, n in broad.items()},
    'flags': flags, 'fates': fates, 'fate2': fate2, 'fate4': fate4, 'rigs': rigs, 'resist': resist,
}
with open(os.path.join(OUT, 'lookup.json'), 'w') as f:
    json.dump(lookup, f, separators=(',', ':'), ensure_ascii=False)

missing = [r for r in used_regions if r not in REGION_AT]
print(len(rows), 'voyages;', len(used_places), 'places;', 'regions without coordinates:', [(r, regions.get(r)) for r in missing])
