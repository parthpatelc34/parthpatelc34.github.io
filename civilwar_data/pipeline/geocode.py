#!/usr/bin/env python3
"""Geocode master locations with Nominatim (1 req / 1.1 s, cached, resumable).

Usage: python3 -I geocode.py <resolved_dir> <cache.json> [max_queries] [extra_cache.json ...]
Writes <resolved_dir>/geocodes.csv (location_id, lat, lon, method, query, osm_display, confidence).
Order: most-referenced places first. Only place name + state are sent; nothing else.

Queries tried per place: "<name>, <State>, USA", then the name with parentheses removed / C.H.
normalised to Court House, then a STEM variant (leading "near/mouth of..." and a trailing feature
word such as Landing/Station/Gap/Hill/Springs/Cross Roads removed).

Acceptance rules (round 3; a stem hit used to land on a different place, e.g. Harrison's Landing VA
-> a street in Little Rock AR, 'Pound Gap' -> 'Pound Branch'):
  * the result's address state must be the stated state (VA<->WV etc. equivalents allowed), and its
    coordinates must lie inside a rough bounding box of that state (+0.25 deg);
  * results of a junk category (roads, buildings, shops, offices...) are rejected unless the OSM
    name equals the queried name;
  * the OSM name must contain the core (the stem, possessive and punctuation ignored);
  * a STEM-variant result is accepted only if the OSM name also contains the stripped feature word,
    or the OSM type is compatible with that feature word (Gap -> saddle/mountain pass, Hill -> peak,
    Springs -> spring, Ferry/Ford/Bridge -> bridge/ford, Church -> place_of_worship, Station ->
    railway, Plantation/Mills -> historic, Landing/Cross Roads -> settlement/locality). A plain
    town named like the stem is NOT accepted for Landing/Gap/Hill/Station/... (Ross Landing != Ross).
    Stem hits are marked confidence=low.
Anything that fails is written as not_found.
"""
import csv, json, os, re, sys, time, urllib.parse, urllib.request, collections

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
# Rough state bounding boxes: (lat_min, lat_max, lon_min, lon_max)
BBOX = {
 'AL': (30.1, 35.1, -88.5, -84.9), 'AZ': (31.3, 37.0, -114.9, -109.0), 'AR': (33.0, 36.5, -94.7, -89.6),
 'CA': (32.5, 42.0, -124.5, -114.1), 'CO': (37.0, 41.0, -109.1, -102.0), 'CT': (40.9, 42.1, -73.8, -71.8),
 'DE': (38.4, 39.9, -75.8, -75.0), 'DC': (38.79, 39.0, -77.12, -76.9), 'FL': (24.4, 31.0, -87.7, -80.0),
 'GA': (30.3, 35.0, -85.7, -80.8), 'ID': (42.0, 49.0, -117.3, -111.0), 'IL': (36.9, 42.5, -91.6, -87.0),
 'IN': (37.7, 41.8, -88.1, -84.8), 'IA': (40.3, 43.6, -96.7, -90.1), 'KS': (36.9, 40.0, -102.1, -94.6),
 'KY': (36.4, 39.2, -89.6, -81.9), 'LA': (28.9, 33.1, -94.1, -88.8), 'ME': (43.0, 47.5, -71.1, -66.9),
 'MD': (37.9, 39.8, -79.5, -75.0), 'MA': (41.2, 42.9, -73.5, -69.9), 'MI': (41.7, 48.3, -90.5, -82.1),
 'MN': (43.5, 49.4, -97.3, -89.5), 'MS': (30.1, 35.0, -91.7, -88.1), 'MO': (36.0, 40.6, -95.8, -89.1),
 'MT': (44.3, 49.0, -116.1, -104.0), 'NE': (40.0, 43.0, -104.1, -95.3), 'NV': (35.0, 42.0, -120.0, -114.0),
 'NH': (42.7, 45.3, -72.6, -70.6), 'NJ': (38.9, 41.4, -75.6, -73.9), 'NM': (31.3, 37.0, -109.1, -103.0),
 'NY': (40.5, 45.0, -79.8, -71.8), 'NC': (33.8, 36.6, -84.3, -75.4), 'ND': (45.9, 49.0, -104.1, -96.5),
 'SD': (42.5, 45.95, -104.1, -96.4), 'OH': (38.4, 42.0, -84.8, -80.5), 'OK': (33.6, 37.0, -103.0, -94.4),
 'OR': (42.0, 46.3, -124.6, -116.5), 'PA': (39.7, 42.3, -80.5, -74.7), 'RI': (41.1, 42.0, -71.9, -71.1),
 'SC': (32.0, 35.2, -83.4, -78.5), 'TN': (35.0, 36.7, -90.3, -81.6), 'TX': (25.8, 36.5, -106.6, -93.5),
 'UT': (37.0, 42.0, -114.1, -109.0), 'VT': (42.7, 45.0, -73.4, -71.5), 'VA': (36.5, 39.5, -83.7, -75.2),
 'WA': (45.5, 49.0, -124.8, -116.9), 'WV': (37.2, 40.6, -82.6, -77.7), 'WI': (42.5, 47.1, -92.9, -86.8),
 'WY': (41.0, 45.0, -111.1, -104.0),
}
# Era equivalents for the box test as well (Dakota, VA/WV, NM/AZ, WA/ID)
ALT_BOX = {'ND': ['ND', 'SD'], 'VA': ['VA', 'WV'], 'WV': ['WV', 'VA'], 'NM': ['NM', 'AZ'], 'WA': ['WA', 'ID']}
PAD = 0.25

FEATURE_RE = r'(Station|Landing|Ferry|Ford|Gap|Cross Roads|Crossroads|Bridge|Church|Mills?|Springs?|Heights|Hill|Plantation|Camp)'
SETTLE = {('place', t) for t in ('hamlet', 'village', 'town', 'city', 'locality', 'isolated_dwelling', 'neighbourhood', 'suburb')}
# Compatible OSM (category,type) or category-only for each stripped feature word
COMPAT = {
 'station':    {('railway', None), ('historic', None), ('place', 'locality')},
 'landing':    {('place', 'locality'), ('historic', None), ('man_made', 'pier'), ('leisure', 'slipway')},
 'ferry':      {('place', 'locality'), ('historic', None), ('amenity', 'ferry_terminal'), ('route', 'ferry')},
 'ford':       {('place', 'locality'), ('historic', None), ('highway', 'ford'), ('ford', None)},
 'gap':        {('natural', 'saddle'), ('mountain_pass', None), ('natural', 'gorge'), ('natural', 'valley'), ('place', 'locality'), ('historic', None)},
 'cross roads': {('place', 'locality'), ('historic', None)},
 'crossroads': {('place', 'locality'), ('historic', None)},
 'bridge':     {('bridge', None), ('man_made', 'bridge'), ('historic', None), ('place', 'locality')},
 'church':     {('amenity', 'place_of_worship'), ('historic', None), ('landuse', 'religious')},
 'mill':       {('historic', None), ('man_made', 'watermill'), ('man_made', 'windmill'), ('place', 'locality')},
 'mills':      {('historic', None), ('man_made', 'watermill'), ('place', 'locality')},
 'spring':     {('natural', 'spring'), ('place', 'locality'), ('historic', None)},
 'springs':    {('natural', 'spring'), ('place', 'locality'), ('historic', None)},
 'heights':    {('natural', 'peak'), ('natural', 'ridge'), ('natural', 'hill'), ('historic', None)},
 'hill':       {('natural', 'peak'), ('natural', 'ridge'), ('natural', 'hill'), ('historic', None)},
 'plantation': {('historic', None), ('place', 'locality'), ('place', 'isolated_dwelling')},
 'camp':       {('historic', None), ('military', None), ('landuse', 'military'), ('place', 'locality')},
}
JUNK = {'highway', 'building', 'shop', 'office', 'craft', 'amenity', 'tourism', 'leisure', 'landuse', 'aeroway',
        'information', 'emergency', 'healthcare', 'club', 'power', 'public_transport', 'man_made'}
PREF = ('place', 'boundary', 'natural', 'waterway', 'historic', 'military')


def norm(s):
    s = (s or '').lower().replace("'s", 's').replace("’s", 's')
    s = re.sub(r"[^a-z0-9 ]+", ' ', s)
    s = re.sub(r'\bcourt ?house\b', 'courthouse', s)
    s = re.sub(r'\bmount\b', 'mt', s)
    s = re.sub(r'\bsaint\b', 'st', s)
    return re.sub(r'\s+', ' ', s).strip()


def variants(name):
    """[(query_name, kind, stripped_feature)] kind in full|base|stem."""
    v = [(name, 'full', '')]
    b = re.sub(r"\s*\(.*?\)", '', name).strip()
    b = re.sub(r'\b(C\.?\s?H\.?|Court House)$', 'Court House', b)
    if b != name: v.append((b, 'base', ''))
    s = re.sub(r'^(near|opposite|mouth of|head of|forks of|vicinity of)\s+', '', b, flags=re.I)
    m = re.search(r'\b' + FEATURE_RE + r'$', s)
    feat = m.group(1).lower() if m else ''
    s2 = re.sub(r'\b' + FEATURE_RE + r'$', '', s).strip(' ,')
    if s2 and len(s2) > 2 and s2 not in [x[0] for x in v]:
        v.append((s2, 'stem' if feat else 'base', feat))
    elif s != b and s not in [x[0] for x in v] and len(s) > 2:
        v.append((s, 'base', ''))
    return v


def in_box(stt, lat, lon):
    for st in ALT_BOX.get(stt, [stt]):
        bb = BBOX.get(st)
        if bb is None: return True  # unknown: do not judge
        if bb[0] - PAD <= lat <= bb[1] + PAD and bb[2] - PAD <= lon <= bb[3] + PAD: return True
    return False


def type_ok(c, feat):
    cat, typ = c.get('category'), c.get('type')
    for (k, t) in COMPAT.get(feat, ()):
        if cat == k and (t is None or typ == t): return True
    return False


def accept(c, qname, kind, feat, stt, ok_states):
    """Return True if Nominatim candidate c is acceptable for query name qname."""
    if (c.get('address') or {}).get('state') not in ok_states: return False
    try:
        if not in_box(stt, float(c['lat']), float(c['lon'])): return False
    except (KeyError, ValueError):
        return False
    cn = norm(c.get('name') or (c.get('display_name') or '').split(',')[0])
    qn = norm(qname)
    core = re.sub(r'^(near|opposite|mouth of|head of|forks of|vicinity of) ', '', norm(qname.split(',')[0]))
    if c.get('category') in JUNK and cn not in (qn, core): return False
    if core and core not in cn: return False
    if kind == 'stem':
        if norm(feat) in cn: return True          # e.g. 'Pound Gap' found by query 'Pound'
        return type_ok(c, feat)
    return True


def pick(res, qname, kind, feat, stt, ok_states):
    cands = [c for c in (res or []) if accept(c, qname, kind, feat, stt, ok_states)]
    if not cands: return None
    return sorted(cands, key=lambda c: (c.get('category') in PREF and -1 or 0, -float(c.get('importance') or 0)))[0]


def main():
    RES, CACHE = sys.argv[1], sys.argv[2]
    MAXQ = int(sys.argv[3]) if len(sys.argv) > 3 else 10**9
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

    def q(query):
        if query in cache: return cache[query], False
        url = 'https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode(
            {'q': query, 'format': 'jsonv2', 'addressdetails': 1, 'limit': 5, 'countrycodes': 'us'})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=30) as r:
                    res = json.load(r)
                cache[query] = res; return res, True
            except Exception:
                time.sleep(5 * (attempt + 1))
        return None, True

    FIELDS = ['location_id', 'lat', 'lon', 'method', 'query', 'osm_display', 'confidence']
    out = {}
    outp = os.path.join(RES, 'geocodes.csv')
    if os.path.exists(outp):
        for r in csv.DictReader(open(outp)): out[r['location_id']] = r

    def save():
        json.dump(cache, open(CACHE, 'w'))
        with open(outp, 'w', newline='') as f:
            wr = csv.DictWriter(f, fieldnames=FIELDS); wr.writeheader(); wr.writerows(out.values())

    nq = 0; last = 0
    todo = [x for x, _ in w.most_common() if x in L and x not in out]
    print('to geocode', len(todo), flush=True)
    for i, lid in enumerate(todo):
        l = L[lid]; stt = l['state']; sname = SN.get(stt)
        if not sname or stt == 'US':
            out[lid] = dict(location_id=lid, lat='', lon='', method='no_state', query='', osm_display='', confidence=''); continue
        ok_states = ALT.get(stt, {sname})
        best = None; used = ''; ukind = ''
        for nm, kind, feat in variants(l['name']):
            query = f"{nm}, {sname}, USA"
            if query not in cache:
                if nq >= MAXQ: break
                dt = time.time() - last
                if dt < 1.1: time.sleep(1.1 - dt)
                last = time.time(); nq += 1
            res, _ = q(query)
            c = pick(res, nm, kind, feat, stt, ok_states)
            if c:
                best = c; used = query; ukind = kind; break
        if best:
            conf = {'full': 'high', 'base': 'medium', 'stem': 'low'}[ukind]
            out[lid] = dict(location_id=lid, lat=best['lat'], lon=best['lon'], method='nominatim', query=used,
                            osm_display=best.get('display_name', '')[:160], confidence=conf)
        elif nq < MAXQ:
            out[lid] = dict(location_id=lid, lat='', lon='', method='not_found', query='', osm_display='', confidence='')
        if i % 50 == 0 or i == len(todo) - 1:
            save()
            print(i, nq, sum(1 for r in out.values() if r['lat']), flush=True)
    save()
    print('done', nq, sum(1 for r in out.values() if r['lat']), len(out))


if __name__ == '__main__':
    main()
