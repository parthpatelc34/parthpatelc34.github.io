"""Validate society_*.py + society_commons.json and write data/homefront.json, data/intel.json, data/documents.json."""
import json, os, re, sys
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import society_homefront as H, society_intel as I, society_docs as Dd
DATA = os.path.join(HERE, '..', 'data'); DATE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
C = json.load(open(os.path.join(HERE, 'society_commons.json')))
errs = []
def chk(cond, msg):
    if not cond: errs.append(msg)
def dump(name, obj):
    with open(os.path.join(DATA, name), 'w') as f: json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))
    print(name, os.path.getsize(os.path.join(DATA, name)), 'bytes')
CODES = set(json.load(open(os.path.join(DATA, 'countries.json'))).keys()) if isinstance(json.load(open(os.path.join(DATA, 'countries.json'))), dict) else None

# posters: balanced pick, drop cropped duplicates
QUOTA = {'USA': 20, 'GBR': 20, 'SUN': 14, 'DEU': 12, 'JPN': 8, 'CAN': 4, 'CHN': 4}
posters = []
for c, q in QUOTA.items():
    seen = set(); ps = [p for p in C['posters'] if p['c'] == c and p['thumb']]
    ps.sort(key=lambda p: (p['y'] is None, '(cropped)' in p['f']))
    step = max(1, len(ps) // q)
    for p in ps[::step]:
        key = re.sub(r'\W+', '', re.sub(r'\(cropped\)|NARA.*', '', p['f'].lower()))[:30]
        if key in seen: continue
        seen.add(key); posters.append({k: p[k] for k in ('f', 'thumb', 'url', 'y', 'desc', 'by', 'lic', 'c')} | {'v': 1})
        if sum(1 for x in posters if x['c'] == c) >= q: break

hf = dict(
  rations=[dict(c=c, y=y, meat=m, fat=f, sugar=s, bread=b, kcal=k, note=n, v=0) for c, y, m, f, s, b, k, n in H.RATIONS],
  siege=[dict(n=n, bread=b) for n, b in H.SIEGE],
  mob=[dict(c=c, n=n, pop=p, v=0) for c, n, p in H.MOB],
  women=[dict(c=c, a=a, b=b, note=n, v=0) for c, a, b, n in H.WOMEN],
  intern=[dict(id=i, n=n, k=k, c=c, la=la, lo=lo, pop=p, d=d, e=e, txt=t, w='https://en.wikipedia.org/wiki/' + w, v=0) for i, n, k, c, la, lo, p, d, e, t, w in H.INTERN],
  internTotals=[dict(n=n, v=v, c=c) for n, v, c in H.INTERN_TOTALS],
  evac=[dict(id=i, n=n, c=c, d=d, e=e, people=p, txt=t, w='https://en.wikipedia.org/wiki/' + w, v=0) for i, n, c, d, e, p, t, w in H.EVAC],
  posters=posters,
  src=dict(rations=H.SRC_RATION, mob=H.SRC_MOB, women=H.SRC_WOM, intern=H.SRC_INT, evac=H.SRC_EVAC, posters='Wikimedia Commons (fetched via the Commons API)'))
for r in hf['rations']: chk(r['c'] in ('GBR', 'DEU', 'SUN', 'JPN', 'USA'), f'ration c {r}')
for x in hf['intern'] + hf['evac']:
    chk(DATE.match(x['d']) and DATE.match(x['e']) and x['e'] >= x['d'], f"dates {x['id']}")
for x in hf['intern']: chk(-45 < x['la'] < 72 and -180 < x['lo'] < 180, f"coords {x['id']}")

items = []
for x in I.I:
    for k in ('id', 'n', 'k', 'd', 'c', 'txt', 'w'): chk(x.get(k), f"intel {x.get('id')} missing {k}")
    chk(x['k'] in ('codebreaking', 'spy ring', 'deception', 'agency'), f"intel kind {x['id']}")
    chk(DATE.match(x['d']) and (not x.get('e') or (DATE.match(x['e']) and x['e'] >= x['d'])), f"intel dates {x['id']}")
    items.append({**x, 'src': I.SRC, 'v': 0})
chk(len({x['id'] for x in items}) == len(items), 'intel dup ids')

docs = []
for x in Dd.DOCS:
    for k in ('id', 'n', 'k', 'd', 'place', 'by', 'txt', 'q', 'w'): chk(x.get(k), f"doc {x.get('id')} missing {k}")
    chk(len(x['q'].split()) <= 60, f"doc excerpt too long {x['id']}")
    docs.append({**x, 'src': Dd.SRC, 'v': 0})
photos = []
for p in C['photos']:
    f = p['f'].lower()
    if f.endswith(('.ogv', '.svg', '.webm')) or 'map' in f or 'emblem' in f or not p['thumb']: continue
    photos.append({k: p[k] for k in ('f', 'thumb', 'url', 'd', 'desc', 'by', 'lic', 'th', 'y', 'art', 'w')} | {'v': 1})
if errs: print('\n'.join(errs)); sys.exit(1)
dump('homefront.json', hf); dump('intel.json', {'items': items}); dump('documents.json', {'docs': docs, 'photos': photos})
print('posters', Counter(p['c'] for p in posters), 'photos', len(photos), Counter(p['th'] for p in photos), 'intel', Counter(x['k'] for x in items), 'docs', len(docs))
