#!/usr/bin/env python3
"""Geocode master locations with Nominatim (1 req / 1.1 s, cached, resumable).

Usage: python3 -I geocode.py <resolved_dir> <cache.json> [max_queries]
Writes <resolved_dir>/geocodes.csv (location_id, lat, lon, method, query, osm_display, confidence).
Order: most-referenced places first. Only place name + state are sent; nothing else.
Queries tried per place: "<name>, <State>, USA" then a simplified variant (Fort/Camp/C.H. stripped
or creek/river kept as natural feature). Results whose address state disagrees with the stated
state are rejected (method=rejected_state).
"""
import csv, json, os, re, sys, time, urllib.parse, urllib.request, collections

RES, CACHE = sys.argv[1], sys.argv[2]
MAXQ = int(sys.argv[3]) if len(sys.argv) > 3 else 10**9
UA = 'historical-geocoder/1.0'
SN = {'AL':'Alabama','AZ':'Arizona','AR':'Arkansas','CA':'California','CO':'Colorado','CT':'Connecticut','DE':'Delaware','DC':'District of Columbia',
 'FL':'Florida','GA':'Georgia','ID':'Idaho','IL':'Illinois','IN':'Indiana','IA':'Iowa','KS':'Kansas','KY':'Kentucky','LA':'Louisiana','ME':'Maine',
 'MD':'Maryland','MA':'Massachusetts','MI':'Michigan','MN':'Minnesota','MS':'Mississippi','MO':'Missouri','MT':'Montana','NE':'Nebraska','NV':'Nevada',
 'NH':'New Hampshire','NJ':'New Jersey','NM':'New Mexico','NY':'New York','NC':'North Carolina','ND':'North Dakota','OH':'Ohio','OK':'Oklahoma',
 'OR':'Oregon','PA':'Pennsylvania','RI':'Rhode Island','SC':'South Carolina','TN':'Tennessee','TX':'Texas','UT':'Utah','VT':'Vermont','VA':'Virginia',
 'WA':'Washington','WV':'West Virginia','WI':'Wisconsin','WY':'Wyoming','SD':'South Dakota'}
# Civil-war-era equivalences: Dakota Territory -> ND/SD; Virginia mentions may now be WV; Indian Territory -> OK
ALT = {'ND': {'North Dakota','South Dakota'}, 'VA': {'Virginia','West Virginia'}, 'WV': {'West Virginia','Virginia'},
       'OK': {'Oklahoma'}, 'NM': {'New Mexico','Arizona'}, 'WA': {'Washington','Idaho'}}

cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
for extra in sys.argv[4:]:
    if os.path.exists(extra): cache.update({k: v for k, v in json.load(open(extra)).items() if k not in cache})

L = {l['location_id']: l for l in csv.DictReader(open(os.path.join(RES, 'locations.csv')))}
w = collections.Counter()
for e in csv.DictReader(open(os.path.join(RES, 'events.csv'))):
    for x in filter(None, e['locations'].split(';')): w[x] += 3 + int(e['n_records'] or 0)
for r in csv.DictReader(open(os.path.join(RES, 'unit_service.csv'))):
    for x in filter(None, r['location_ids'].split(';')): w[x] += 1
for m in csv.DictReader(open(os.path.join(RES, 'movements.csv'))):
    for x in [m['from_location_id'], m['to_location_id']] + m['via_location_ids'].split(';'):
        if x: w[x] += 1

def variants(name):
    v = [name]
    b = re.sub(r"\s*\(.*?\)", '', name).strip()
    b = re.sub(r'\b(C\.?\s?H\.?|Court House)$', 'Court House', b)
    if b != name: v.append(b)
    s = re.sub(r'^(near|opposite|mouth of|head of|forks of|vicinity of)\s+', '', b, flags=re.I)
    s = re.sub(r'\b(Station|Landing|Ferry|Ford|Gap|Cross Roads|Crossroads|Bridge|Church|Mills?|Springs?|Heights|Hill|Plantation|Camp)\b$', '', s).strip(' ,')
    if s and s not in v and len(s) > 2: v.append(s)
    return v

def q(query):
    if query in cache: return cache[query], False
    url = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode(
        {'q': query, 'format': 'jsonv2', 'addressdetails': 1, 'limit': 5, 'countrycodes': 'us'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=30) as r:
                res = json.load(r)
            cache[query] = res; return res, True
        except Exception as ex:
            time.sleep(5 * (attempt + 1))
    return None, True

out = {}
outp = os.path.join(RES, 'geocodes.csv')
if os.path.exists(outp):
    for r in csv.DictReader(open(outp)): out[r['location_id']] = r
nq = 0; last = 0
todo = [x for x, _ in w.most_common() if x in L and x not in out]
print('to geocode', len(todo), flush=True)
for i, lid in enumerate(todo):
    l = L[lid]; stt = l['state']; sname = SN.get(stt)
    if not sname or stt == 'US':
        out[lid] = dict(location_id=lid, lat='', lon='', method='no_state', query='', osm_display='', confidence=''); continue
    ok_states = ALT.get(stt, {sname})
    best = None; used = ''
    for nm in variants(l['name']):
        query = f"{nm}, {sname}, USA"
        if query not in cache:
            if nq >= MAXQ: break
            dt = time.time() - last
            if dt < 1.1: time.sleep(1.1 - dt)
            last = time.time(); nq += 1
        res, _ = q(query)
        if not res: continue
        cands = [c for c in res if (c.get('address') or {}).get('state') in ok_states]
        if cands:
            c = sorted(cands, key=lambda c: (c.get('category') in ('place', 'boundary', 'natural', 'waterway', 'historic', 'military') and -1 or 0, -float(c.get('importance') or 0)))[0]
            best = c; used = query; break
    if best:
        conf = 'high' if used == f"{l['name']}, {sname}, USA" else 'medium'
        out[lid] = dict(location_id=lid, lat=best['lat'], lon=best['lon'], method='nominatim', query=used,
                        osm_display=best.get('display_name', '')[:160], confidence=conf)
    elif nq < MAXQ:
        out[lid] = dict(location_id=lid, lat='', lon='', method='not_found', query='', osm_display='', confidence='')
    if i % 50 == 0 or i == len(todo) - 1:
        json.dump(cache, open(CACHE, 'w'))
        with open(outp, 'w', newline='') as f:
            wr = csv.DictWriter(f, fieldnames=['location_id','lat','lon','method','query','osm_display','confidence']); wr.writeheader()
            wr.writerows(out.values())
        print(i, nq, sum(1 for r in out.values() if r['lat']), flush=True)
json.dump(cache, open(CACHE, 'w'))
with open(outp, 'w', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=['location_id','lat','lon','method','query','osm_display','confidence']); wr.writeheader()
    wr.writerows(out.values())
print('done', nq, sum(1 for r in out.values() if r['lat']), len(out))
