"""Display normalizers shared by prep_site.py and prep_detail.py (organized place, fate, names, aliases)."""
import re
ST = {'me': 'ME', 'n.h': 'NH', 'vt': 'VT', 'mass': 'MA', 'r.i': 'RI', 'conn': 'CT', 'n.y': 'NY', 'n.j': 'NJ', 'pa': 'PA', 'penna': 'PA', 'del': 'DE', 'md': 'MD',
      'd.c': 'DC', 'va': 'VA', 'w.va': 'WV', 'n.c': 'NC', 's.c': 'SC', 'ga': 'GA', 'fla': 'FL', 'ala': 'AL', 'miss': 'MS', 'la': 'LA', 'tex': 'TX', 'ark': 'AR',
      'tenn': 'TN', 'ky': 'KY', 'ohio': 'OH', 'ind': 'IN', 'ill': 'IL', 'mich': 'MI', 'wis': 'WI', 'minn': 'MN', 'ia': 'IA', 'iowa': 'IA', 'mo': 'MO', 'kan': 'KS',
      'kans': 'KS', 'neb': 'NE', 'colo': 'CO', 'cal': 'CA', 'calif': 'CA', 'ore': 'OR', 'nev': 'NV', 'n.m': 'NM', 'n. mex': 'NM', 'n.mex': 'NM', 'dak': 'DT', 'ind.t': 'IT', 'i.t': 'IT'}
CITY = {'phila': 'Philadelphia', 'n.y. city': 'New York City', 'pittsburg': 'Pittsburgh'}
STATES = {'ME','NH','VT','MA','RI','CT','NY','NJ','PA','DE','MD','DC','VA','WV','NC','SC','GA','FL','AL','MS','LA','TX','AR','TN','KY','OH','IN','IL','MI','WI','MN','IA','MO','KS','NE','CO','CA','OR','NV','NM','DT','WA'}

def st_code(tok):
    return ST.get(re.sub(r'\s+', '', tok.lower().rstrip('.')).replace('.', '.', 1)) or ST.get(tok.lower().rstrip('.').replace(' ', ''))

def norm_place(op, state=''):
    """'Portland, Me' / 'Augusta, Me.' / 'Phila.' -> 'Portland, ME' / 'Augusta, ME' / 'Philadelphia, PA'."""
    op = re.sub(r'\s+', ' ', op or '').strip().rstrip('.,; ')
    if not op: return ''
    m = re.match(r'^(.*?),\s*([A-Za-z. ]{2,8})$', op)
    if m and st_code(m[2]): city, sc = m[1].strip(), st_code(m[2])
    else: city, sc = op, ''
    city = CITY.get(city.lower().rstrip('.'), city)
    if city.lower().startswith('convalescent'):
        return op
    # 'Organized at large' = recruited statewide, not a place. The extractor sometimes kept only 'large, Ky' or
    # 'large in Tenn'; show every variant one way: 'At large, KY' (r-site2).
    if re.search(r'(^|\b)at large\b', op, re.I) or re.match(r'^large\b', op, re.I):
        if ';' in op or ' and ' in op or '(' in op and 'Cos.' in op: return op   # mixed lists keep the text
        sc2 = None
        for t in re.findall(r'[A-Z][a-z]*\.(?: ?[A-Z][a-z]*\.?)?|[A-Z][a-z]+', op):
            if t.lower().strip('.') in ('at', 'org', 'large'): continue
            sc2 = st_code(t.strip(' .,()')) or st_code(t)
            if sc2: break
        sc2 = sc2 or next((c for n, c in (('west virginia', 'WV'), ('west va', 'WV'), ('kentucky', 'KY'), ('tennessee', 'TN'), ('new mexico', 'NM'), ('new york', 'NY'),
                                          ('california', 'CA'), ('arkansas', 'AR'), ('ohio', 'OH'), ('iowa', 'IA'), ('missouri', 'MO'), ('minn', 'MN'), ('delaware', 'DE')) if n in op.lower()), None)
        sc2 = sc2 or (state if state in STATES else '')
        return 'At large, ' + sc2 if sc2 else 'At large'
    if not sc and state in STATES and not re.search(r',', city): sc = state
    return f'{city}, {sc}' if sc else city

ABBR = [(r'\bInfy\.?', 'Infantry'), (r'\bInf\.', 'Infantry'), (r'\bCav\.?(?=\W|$)', 'Cavalry'), (r'\bArty\.?', 'Artillery'), (r'\bH\. ?A\.', 'Heavy Artillery'),
        (r'\bL\. ?A\.', 'Light Artillery'), (r'\bConsol\.', 'Consolidated'), (r"\bTransf'd\b", 'Transferred'), (r"\bAss'd\b", 'Assigned'), (r'\bRegt\.', 'Regiment'),
        (r'\bWis\.', 'Wisconsin'), (r'\bIll\.', 'Illinois'), (r'\bInd\.', 'Indiana'), (r'\bMich\.', 'Michigan'), (r'\bMass\.', 'Massachusetts'), (r'\bPa\.', 'Pennsylvania'),
        (r'\bN\. ?Y\.', 'New York'), (r'\bN\. ?J\.', 'New Jersey'), (r'\bN\. ?H\.', 'New Hampshire'), (r'\bConn\.', 'Connecticut'), (r'\bTenn\.', 'Tennessee'), (r'\bKy\.', 'Kentucky'),
        (r'\bMinn\.', 'Minnesota'), (r'\bMo\.', 'Missouri'), (r'\bVa\.', 'Virginia'), (r'\bVt\.', 'Vermont'), (r'\bMe\.', 'Maine'), (r'\bIa\.', 'Iowa'), (r'\bKan\.', 'Kansas'),
        (r'\bU\. ?S\. ?C\. ?T\.', 'U.S. Colored Troops'), (r'\bV\. ?R\. ?C\.', 'Veteran Reserve Corps')]
def norm_fate(f):
    f = re.sub(r'\s+', ' ', f or '').strip()
    if not f: return ''
    f = re.sub(r'\s*--\s*', ' \u2014 ', f)
    f = re.sub(r'\b([A-Z][a-z]{2,4})\.,\s*(\d)', r'\1. \2', f)  # 'Nov., 22' -> 'Nov. 22'
    for a, b in ABBR: f = re.sub(a, b, f)
    return f.rstrip(' .;,')

_STN = r'(La|Va|Miss|Tenn|Ga|Mo|Ky|Ark|Ala|Md|Tex|Fla|Pa|N\. ?C|S\. ?C|W\. ?Va)'
def cname(n):
    n = re.sub(r'\s+', ' ', n or '').strip()
    return re.sub(r'\s' + _STN + r'\.?,\s*(\1\.)$', r', \2', n)

_VST = {'Va': 'VA', 'Miss': 'MS', 'La': 'LA', 'Tenn': 'TN', 'Ga': 'GA', 'Mo': 'MO', 'Ky': 'KY', 'Ark': 'AR', 'Ala': 'AL', 'Md': 'MD', 'Fla': 'FL', 'Tex': 'TX', 'Pa': 'PA',
        'Penna': 'PA', 'N. C': 'NC', 'S. C': 'SC', 'W. Va': 'WV', 'N.C': 'NC', 'S.C': 'SC', 'Ind': 'IN', 'Ky': 'KY', 'Kan': 'KS', 'Kans': 'KS', 'Ohio': 'OH', 'Ill': 'IL'}
def same_state_variants(variants, state):
    """Drop aliases whose trailing state token names another state than the event's."""
    out = []
    for v in variants:
        m = re.search(r',\s*(W\. ?Va|N\. ?C|S\. ?C|Penna|[A-Z][a-z]{1,3})\.?\s*$', v.strip())
        if m and state and _VST.get(m[1]) and _VST[m[1]] != state: continue
        out.append(re.sub(r'\s+', ' ', v).strip())
    return out


# ---- r-site2 helpers ----
def front_matter(sources):
    """True when every cited page is a title / front-matter page (DYERn:p1): e.g. the compiler, Frederick H. Dyer."""
    pg = [x.strip() for x in (sources or '').split(';') if x.strip()]
    return bool(pg) and all(re.fullmatch(r'DYER\d:p[12]', x) for x in pg)

_AT_ABBR = [(r'\bDist\.?(?=\W|$)', 'District'), (r'\bDept\.?(?=\W|$)', 'Department'), (r'\bDef\.?(?=\W|$)', 'Defences'), (r'\bDefenses\b', 'Defences'),
            (r'\bWest\.(?=\W|$)', 'West'), (r'\bInfy\.?', 'Infantry'), (r'\bBrig\.?(?=\W|$)', 'Brigade'), (r'\bDiv\.?(?=\W|$)', 'Division'),
            (r'\bTenn\b\.?', 'Tennessee'), (r'\bMiss\b\.?', 'Mississippi'), (r'\bKy\b\.?', 'Kentucky'), (r'\bVa\b\.?', 'Virginia'), (r'\bLa\b\.?', 'Louisiana'),
            (r'\bArk\b\.?', 'Arkansas'), (r'\bMo\b\.?', 'Missouri'), (r'\bAla\b\.?', 'Alabama'), (r'\bGa\b\.?', 'Georgia'), (r'\bTex\b\.?', 'Texas'),
            (r'\bS\. ?C\b\.?', 'South Carolina'), (r'\bN\. ?C\b\.?', 'North Carolina'), (r'\bFla\b\.?', 'Florida'), (r'\bMd\b\.?', 'Maryland')]
def fix_brackets(s):
    """OCR/editorial insertions: '[District of West Tenn]essee' -> 'District of West Tennessee'; '[sic]' kept out."""
    s = re.sub(r'\[([^\[\]]{1,80})\](?=[a-z])', r'\1', s or '')
    s = re.sub(r'(?<=[A-Za-z])\[([a-z]{1,4})\]', r'\1', s)
    return s
def attach_key(s):
    """Comparison key for an attachment's command path: abbreviations expanded, punctuation and 'and' dropped."""
    s = fix_brackets(s)
    for a, b in _AT_ABBR: s = re.sub(a, b, s)
    s = re.sub(r'\b(Tennessee|Mississippi|Kentucky|Virginia|Louisiana|Arkansas|Missouri|Alabama|Georgia|Texas|Florida|Maryland|South Carolina|North Carolina)\b(?=\s*,\s*(District|Department))', '', s)
    s = re.sub(r'\b(and|of|the)\b', ' ', s.lower())
    return re.sub(r'[^a-z0-9]+', '', s)

FRONTIER = {'KS', 'IA', 'MN', 'MO', 'WI', 'NE', 'CO', 'CA', 'OR', 'NM', 'DT', 'NV', 'WA', 'US', 'TX', 'AR', 'IT', ''}   # units that did serve in the far west
FAR_WEST = {'CA', 'OR', 'WA', 'NV', 'ID', 'MT', 'WY', 'UT', 'AZ', 'NM', 'CO', 'NE', 'ND', 'SD', 'DT'}
# extra same-name candidates the gazetteer lacks: location_id -> [(state, name, lat, lon)]
EXTRA_CANDIDATES = {
    'Lfdb6b5b824': [('WV', 'Camp Anderson', 38.06, -81.07)],   # Camp Anderson, Fayette Co., W. Va. (retreat from Sewell Mountain, Oct 1861)
}
def _mi(a, b):
    import math
    la1, la2 = math.radians(a[0]), math.radians(b[0]); dl = math.radians(b[1] - a[1])
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(dl / 2) ** 2
    return 7918 * math.asin(min(1, math.sqrt(h)))
# curated unit-specific picks where the neighbours are too far apart for the jump test: (location_id, unit_id) -> location_id
UNIT_PINS = {
    ('Lb2d03e0b34', 'U474a365c5c'): 'Laeb6798c34',   # 3rd U.S. Cavalry 'Moved from Fort Union to Jefferson Barracks' (Sep 1862) = Fort Union, N. Mex.
}
# r11: curated pins from <work>/curation/station_pins.csv (location_id,unit_id,pick_location_id,reason). A pin equal to the
# location keeps a station as recorded (the jump test's same-name swap was wrong for that unit, checked against the service text).
# Correct swaps are made permanent in service_fixes location_ids instead. Optional file; reloading is idempotent.
def _load_station_pins():
    import csv as _csv, os as _os
    p = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'curation', 'station_pins.csv')
    if _os.path.exists(p):
        for r in _csv.DictReader(open(p)):
            if r.get('location_id') and r.get('unit_id') and r.get('pick_location_id'): UNIT_PINS[(r['location_id'], r['unit_id'])] = r['pick_location_id']
_load_station_pins()
class StationMatcher:
    """Pick, for one unit and date, which of several same-name gazetteer places a station means (r-site2).

    A station is re-matched only when it is a jump: more than JUMP miles from the unit's nearest-in-time other stations before
    and after it (within +-WINDOW days). Then the same-name candidate (locations sharing its normalized name, plus
    EXTRA_CANDIDATES) nearest those neighbours is used if it lies within NEAR miles of them. A far-west jump (CA, N.M., D.T. ...)
    with no such candidate is dropped from the track. Everything else is left as recorded.
    """
    JUMP, NEAR, WINDOW = 300, 200, 75
    def __init__(self, L, rows):
        import collections as _c, bisect as _b
        self._b = _b
        self.L = {l['location_id']: l for l in L}
        self.by_norm = _c.defaultdict(list)
        for l in L:
            if l['lat'] and l['lon'] and l['norm']: self.by_norm[l['norm']].append(l['location_id'])
        self.extra = {}
        for lid, alts in EXTRA_CANDIDATES.items():
            for st, nm, la, lo in alts: self.extra[f'{lid}@{st}'] = (nm, st, la, lo)
        ctx = _c.defaultdict(list)
        for u, d, lid in rows:
            l = self.L.get(lid)
            if l and l['lat'] and d is not None: ctx[u].append((d, lid))
        self.ctx = {u: sorted(set(v)) for u, v in ctx.items()}
        self.days = {u: [x[0] for x in v] for u, v in self.ctx.items()}
        self.changes = _c.Counter(); self.log = []; self._memo = {}
    def ll(self, key):
        if key in self.extra: return self.extra[key][2], self.extra[key][3]
        l = self.L[key]; return float(l['lat']), float(l['lon'])
    def state(self, key):
        return self.extra[key][1] if key in self.extra else (self.L[key]['state'] if key in self.L else '')
    def _amb(self, lid):
        l = self.L[lid]
        return [c for c in self.by_norm.get(l['norm'], []) if c != lid] + [k for k in self.extra if k.split('@')[0] == lid]
    def neighbours(self, u, d, lid):
        v = self.ctx.get(u, []); ds = self.days.get(u, []); i = self._b.bisect_left(ds, d); prev = nxt = None
        j = i - 1
        while j >= 0 and d - v[j][0] <= self.WINDOW:
            if v[j][1] != lid and not self._amb(v[j][1]) and self.L[v[j][1]]['state'] != self.L[lid]['state']: pass
            if v[j][1] != lid and v[j][0] < d: prev = v[j][1]; break
            j -= 1
        j = i
        while j < len(v) and v[j][0] - d <= self.WINDOW:
            if v[j][1] != lid and v[j][0] > d: nxt = v[j][1]; break
            j += 1
        return [x for x in (prev, nxt) if x]
    def text_states(self, text):
        out = set()
        for t in re.findall(r'(?<=,)\s*([A-Z][a-z]*\.?(?:\s?[A-Z][a-z]*\.)?|D\.\s?C\.?)', text or ''):
            c = st_code(t.strip(' .,')) or st_code(t.strip()) or ('DC' if t.replace(' ', '').startswith('D.C') else None)
            if c: out.add(c)
        return out
    def pick(self, u, d, lid, text='', home=''):
        l = self.L.get(lid)
        if not l or not l['lat'] or d is None: return lid
        if (lid, u) in UNIT_PINS: self.changes['pinned'] += 1; return UNIT_PINS[(lid, u)]
        ts = self.text_states(text)
        # kept as recorded: the record names this state; the unit's home state (organization, muster-out); major places
        if l['state'] in ts or (home and l['state'] == home) or int(l.get('mentions') or 0) >= 150: return lid
        mk = (u, d, lid, text)
        if mk in self._memo: return self._memo[mk]
        res = lid
        nb = self.neighbours(u, d, lid)
        if nb:
            p0 = self.ll(lid)
            if all(_mi(p0, self.ll(n)) > self.JUMP for n in nb):
                cands = [c for c in self._amb(lid) if not ts or self.state(c) in ts]
                best = min(cands, key=lambda c: max(_mi(self.ll(c), self.ll(n)) for n in nb), default=None)
                if best is not None and max(_mi(self.ll(best), self.ll(n)) for n in nb) <= self.NEAR:
                    res = best; self.changes['swapped'] += 1; self.log.append((u, d, lid, best))
                elif l['state'] in FAR_WEST and not ts and home not in FRONTIER and not any(self.state(n) in FAR_WEST for n in nb):
                    res = None; self.changes['dropped_far_west'] += 1; self.log.append((u, d, lid, None))
        self._memo[mk] = res
        return res
