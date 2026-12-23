#!/usr/bin/env python3
"""Build detail / search / stats / label data for the civilwar_v3 site.

Usage: python3 -I prep_detail.py <master_csv_dir> <site_dir>
Writes <site>/x/{unit,event,person}/<shard>.json, x/campaigns.json, x/search.json,
x/stats.json, x/labels.json. Formats are documented in DETAIL_DATA.md.
Shard of an id = '%02x' % (int(id[1:3], 16) % 64)  (ids are a letter + hex).
"""
import csv, json, os, re, sys, math, bisect, collections, datetime
csv.field_size_limit(10**9)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_norm import _AT_ABBR, norm_place, norm_fate, cname, same_state_variants, front_matter, fix_brackets, attach_key, StationMatcher
M, SITE = sys.argv[1], sys.argv[2]
X = os.path.join(SITE, 'x')
for d in ('unit', 'event', 'person'): os.makedirs(os.path.join(X, d), exist_ok=True)
def R(n): return list(csv.DictReader(open(os.path.join(M, n + '.csv'), encoding='utf-8')))
def num(x):
    try: return int(float(x))
    except Exception: return None
def sh(i): return '%02x' % (int(i[1:3], 16) % 64)
def ids(s): return [x for x in (s or '').split(';') if x]
T0 = datetime.date(1860, 11, 1)
def day(s):
    m = re.match(r'(\d{4})-(\d{2})(?:-(\d{2}))?', s or '')
    if not m: return None
    try: return (datetime.date(int(m[1]), int(m[2]), int(m[3]) if m[3] else 15) - T0).days
    except Exception: return None
def pages(s, n=12):
    out = collections.OrderedDict()
    for x in (s or '').split(';'):
        m = re.match(r'(DYER\d):p(\d+)', x.strip())
        if m: out.setdefault(m[1], []).append(int(m[2]))
    return ';'.join(f"{k[-1]}:{','.join(map(str, sorted(set(v))[:n]))}" for k, v in out.items())
def dump(obj, *p):
    path = os.path.join(X, *p)
    json.dump(obj, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
def mi_(a, b):  # a, b = [lon, lat]
    la1, la2 = math.radians(a[1]), math.radians(b[1]); dl = math.radians(b[0] - a[0])
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(dl / 2) ** 2
    return 7918 * math.asin(min(1, math.sqrt(h)))
def drop_jumps(pts, t, ll, limit=150, days=3):
    """Drop track points more than `limit` miles from both neighbours that are each within `days` days."""
    out = list(pts); i = 1
    while i < len(out) - 1:
        a, b, c = out[i - 1], out[i], out[i + 1]
        if t(b) - t(a) <= days and t(c) - t(b) <= days and mi_(ll(a), ll(b)) > limit and mi_(ll(b), ll(c)) > limit: out.pop(i); continue
        i += 1
    return out
def trim(l):
    while l and l[-1] in (None, '', []): l.pop()
    return l
# r-dedupe: Part I / Part III repeat the same designation change, consolidation, role or command in different spellings.
_NK_ABBR = {'arty': 'artillery', 'art': 'artillery', 'artil': 'artillery', 'cav': 'cavalry', 'inf': 'infantry', 'infy': 'infantry', 'infty': 'infantry',
            'regt': 'regiment', 'reg': 'regiment', 'regts': 'regiments', 'vols': 'volunteers', 'vol': 'volunteers', 'hvy': 'heavy', 'lt': 'light',
            'bn': 'battalion', 'batt': 'battalion', 'battn': 'battalion', 'btry': 'battery', 'bty': 'battery', 'batty': 'battery', 'co': 'company',
            'cos': 'companies', 'mtd': 'mounted', 'usct': 'uscoloredtroops', 'indpt': 'independent', 'ind': 'independent', 'vet': 'veteran',
            'engrs': 'engineers', 'mil': 'militia', 'div': 'division', 'brig': 'brigade', 'dept': 'department', 'dist': 'district', 'prov': 'provisional'}
def nk(s):
    """Comparison key: case, punctuation and spacing dropped, abbreviations expanded, spaced initials (U. S. C. T.) joined."""
    t = [x for x in re.findall(r'[a-z0-9]+', (s or '').lower()) if x not in ('of', 'the', 'and')]
    out, run = [], ''
    for x in t:
        if len(x) == 1 and x.isalpha(): run += x; continue
        if run: out.append(_NK_ABBR.get(run, run)); run = ''
        out.append(_NK_ABBR.get(x, x))
    if run: out.append(_NK_ABBR.get(run, run))
    return ''.join(out).replace('uscoloredtroops', 'usct')
def abbr_score(s):
    """Lower is better: prefer expanded spellings (fewer abbreviation dots), then mixed case over ALL CAPS, then longer."""
    return (len(re.findall(r'[A-Za-z]\.', s or '')), 1 if (s or '').isupper() else 0, -len(s or ''))
def dedupe_changes(js, name_keys):
    """JSON list of {date, <name>} dicts -> deduped JSON string on (date, nk(name)); undated twins of a dated row are dropped."""
    try: lst = json.loads(js) if js else []
    except Exception: return js
    if not isinstance(lst, list) or not lst: return js
    def nm(d): return next((d.get(k) for k in name_keys if isinstance(d, dict) and d.get(k)), None) if isinstance(d, dict) else None
    best = collections.OrderedDict()
    for d in lst:
        n = nm(d)
        if n is None: best[('raw', json.dumps(d, sort_keys=True))] = d; continue
        k = (d.get('date'), nk(n))
        if k not in best or abbr_score(n) < abbr_score(nm(best[k])): best[k] = d
    dated = {k[1] for k in best if k[0] and k[0] != 'raw'}
    out = [d for k, d in best.items() if k[0] == 'raw' or k[0] or k[1] not in dated]
    DEDUP['changes'] += len(lst) - len(out)
    return json.dumps(out, ensure_ascii=False)
DEDUP = collections.Counter()

L = R('locations'); U = R('units'); E = R('events'); CP = R('campaigns'); CE = R('campaign_events'); CU = R('campaign_units')
EP = R('event_participants'); S = R('unit_service'); A = R('unit_attachments'); MV = R('movements'); LR = R('loss_records')
NE = R('naval_events'); OF = R('opposing_forces'); C = R('commands'); CC = R('command_commanders'); P = R('persons')

xy = {l['location_id']: [round(float(l['lon']), 3), round(float(l['lat']), 3)] for l in L if l['lat'] and l['lon']}
lname = {l['location_id']: l['name'] for l in L}
uname = {u['unit_id']: u['designation'] for u in U}
skip_u = {u['unit_id'] for u in U if u['designation'].lower().startswith('unidentified')}
ev = {e['event_id']: e for e in E}
edate = {e['event_id']: e['date_start'] or '' for e in E}
def exy(e):
    for l in ids(e['locations']):
        if l in xy: return xy[l]
    return None

# ---------------- events ----------------
eunits = collections.defaultdict(list); uevents = collections.defaultdict(list)
for p in EP:
    if p['event_id'] in ev and p['unit_id'] in uname and p['unit_id'] not in skip_u:
        eunits[p['event_id']].append(p['unit_id']); uevents[p['unit_id']].append([p['event_id'], p['detachment'][:60], p['corroboration']])
eopp = collections.defaultdict(list)
for o in OF:
    for e in ids(o['event_ids']): eopp[e].append([o['opp_force_id'], o['name'], o['kind'], pages(o['sources'], 4)])
enav = collections.defaultdict(list)
for n in NE:
    if n['event_id']: enav[n['event_id']].append([n['naval_event_id'], n['name'], n['action_type'], pages(n['sources'], 4)])
elr = collections.defaultdict(list)
for l in LR:
    if l['event_id']: elr[l['event_id']].append(trim([l['record_kind'], num(l['killed']), num(l['wounded']), num(l['captured_missing']), num(l['aggregate']), pages(l['sources'], 4), l['flag']]))
ecamp = collections.defaultdict(set)
for r in CE: ecamp[r['event_id']].add(r['campaign_id'])
for e in E:
    if e['campaign_id']: ecamp[e['event_id']].add(e['campaign_id'])
CLS = {'combat': 0, 'operation': 1, 'movement': 2, 'campaign': 3, 'administrative': 4}

# nearby: +-7 days, <=150 km, top 10 by distance+time
def km(a, b):
    la1, la2 = math.radians(a[1]), math.radians(b[1]); dl = math.radians(b[0] - a[0])
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(dl / 2) ** 2
    return 12742 * math.asin(min(1, math.sqrt(h)))
pts = sorted((day(e['date_start']), e['event_id'], exy(e)) for e in E if day(e['date_start']) is not None and exy(e) and e['event_class'] != 'campaign')
pdays = [p[0] for p in pts]; near = {}
for d0, eid, c in pts:
    lo, hi = bisect.bisect_left(pdays, d0 - 7), bisect.bisect_right(pdays, d0 + 7); cand = []
    for d1, e2, c2 in pts[lo:hi]:
        if e2 == eid: continue
        k = km(c, c2)
        if k <= 150: cand.append((k / 150 + abs(d1 - d0) / 7, e2, round(k), d1 - d0))
    cand.sort(); near[eid] = [[e2, k, dd] for _, e2, k, dd in cand[:10]]

eshards = collections.defaultdict(dict)
for e in E:
    i = e['event_id']
    eshards[sh(i)][i] = {k: v for k, v in dict(
        n=cname(e['name']), t=e['event_type'], c=CLS.get(e['event_class'], 0), d0=e['date_start'], d1=e['date_end'], dr=e['date_raw'], st=e['state'],
        pl=[[l, lname.get(l, ''), xy.get(l)] for l in ids(e['locations'])][:8], xy=exy(e), cp=sorted(ecamp.get(i, ())), cpn=e['campaign'],
        uu=sorted(set(eunits.get(i, [])), key=lambda u: uname[u]), uk=trim([num(e['union_killed']), num(e['union_wounded']), num(e['union_captured_missing']), num(e['union_aggregate'])]),
        ok=trim([num(e['opp_killed']), num(e['opp_wounded']), num(e['opp_captured_missing']), num(e['opp_aggregate'])]), us=e['union_strength'], os=e['opp_strength'],
        ops=e['opp_side'], of=eopp.get(i), lr=elr.get(i), nv=enav.get(i), r=e['result'][:300], src=pages(e['sources'], 30), nb=near.get(i)).items() if v not in (None, '', [])}
for k, v in eshards.items(): dump(v, 'event', k + '.json')

# ---------------- campaigns ----------------
def hull(p):
    p = sorted(set(map(tuple, p)))
    if len(p) < 3: return [list(x) for x in p]
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for x in p:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], x) <= 0: lo.pop()
        lo.append(x)
    for x in reversed(p):
        while len(up) >= 2 and cr(up[-2], up[-1], x) <= 0: up.pop()
        up.append(x)
    return [list(x) for x in lo[:-1] + up[:-1]]
cev = collections.defaultdict(set); cun = collections.defaultdict(set)
for e, cs in ecamp.items():
    for c in cs: cev[c].add(e)
for r in CU:
    if r['unit_id'] not in skip_u: cun[r['campaign_id']].add(r['unit_id'])
ucamp = collections.defaultdict(list)
for c, us_ in cun.items():
    for u in us_: ucamp[u].append(c)
campaigns = {}
for c in CP:
    i = c['campaign_id']; es_ = sorted((e for e in cev[i] if e in ev), key=lambda e: (edate[e], ev[e]['name']))
    tot = [0, 0, 0, 0]
    for e in es_:
        for k, f in enumerate(('union_killed', 'union_wounded', 'union_captured_missing', 'union_aggregate')): tot[k] += num(ev[e][f]) or 0
    campaigns[i] = dict(n=c['name'], th=c['theater'], k=c['kind'], d0=c['start'], d1=c['end'], st=c['states'], par=c['parent_id'], al=c['aliases'],
                        ev=es_, un=sorted(cun[i]), hull=hull([exy(ev[e]) for e in es_ if ev[e]['event_class'] != 'campaign' and exy(ev[e])]), uk=tot,
                        rec=ids(c['record_event_ids']))
dump(campaigns, 'campaigns.json')

# ---------------- units ----------------
ush = collections.defaultdict(dict)
for u in U:
    try: lo_ = json.loads(u['losses']) if u['losses'] else None
    except Exception: lo_ = None
    if isinstance(lo_, dict): lo_.pop('raw', None)
    ush[sh(u['unit_id'])][u['unit_id']] = {k: v for k, v in dict(
        n=u['designation'], s=u['state'], a=u['arm'], ec=u['echelon'], td=u['type_detail'], tm=u['term'], op=norm_place(u['organized_place'], u['state']), od=u['organized_date'],
        mi=u['mustered_in'], mo=u['mustered_out'], mop=norm_place(u['mustered_out_place']), f=norm_fate(u['fate'])[:600], dc=dedupe_changes(u['designation_changes'], ('new_designation_raw', 'designation', 'name'))[:600] if u['designation_changes'] not in ('[]', '') else '', cw=dedupe_changes(u['consolidated_with'], ('unit_raw', 'with', 'with_raw', 'name', 'unit'))[:300] if u['consolidated_with'] not in ('[]', '') else '', lt=lo_, src=pages(u['sources'], 6),
        sv=[], at=[], ls=[], ev=[], cp=sorted(ucamp.get(u['unit_id'], [])), tk=[]).items() if v not in (None, '')}
def ud(i): return ush[sh(i)].get(i) if i else None
# r-site2: same-name places matched to the unit's theater (same StationMatcher as prep_site.py)
SM = StationMatcher(L, [(r['unit_id'], day(r['date_start']), x) for r in S for x in ids(r['location_ids'])] +
                    [(u, day(m['date_depart'] or m['date_arrive']), x) for m in MV for u in ids(m['unit_ids']) for x in (m['from_location_id'], m['to_location_id']) if x])
for k_, (nm_, st_, la_, lo_) in SM.extra.items(): xy[k_] = [round(lo_, 3), round(la_, 3)]; lname[k_] = nm_
uhome = {u['unit_id']: u['state'] for u in U}
def stn(u, d, l, text=''):
    k = SM.pick(u, d, l, text, uhome.get(u, '')) if l in xy else None
    return xy[k] if k else None
seen = set(); twin = {}; svk = {}; trk = collections.defaultdict(list)
for r in sorted(S, key=lambda r: (r['unit_id'], r['date_start'] or '9', 0 if r['chunk'].startswith('DYER3') else 1, num(r['seq']) or 0)):
    d = ud(r['unit_id'])
    if d is None: continue
    e_ = r['event_id'] if r['event_id'] in ev else None; txt = r['text']
    if e_ and (re.match(r'^[A-Z][A-Z .]+--', txt) or not r['chunk'].startswith('DYER3')): txt = ev[e_]['name']
    k = (r['unit_id'], r['date_start'], e_ or re.sub(r'\W+', '', txt.lower())[:40])
    k2 = (r['unit_id'], r['date_start'], r['service_type'], r['detachment'])
    p3 = r['chunk'].startswith('DYER3')
    if k in seen or (not p3 and k2 in twin):  # Part I summary twin of a Part III row: fold citations
        tw = twin.get(k2) or svk.get(k)
        if tw is not None:
            pg = pages(r['sources'], 2)
            if pg and pg not in tw[5]: tw[5] = ';'.join(x for x in (tw[5], pg) if x)
        continue
    seen.add(k)
    txt = re.sub(r'^Or(?:s|g)\.\s', 'Organized ', txt)
    if not txt.strip() and not e_: continue  # nothing to show
    c = next((xy[l] for l in ids(r['location_ids']) if l in xy), None)
    row = [r['date_start'], r['date_end'], '' if e_ and txt == ev[e_]['name'] else txt[:240], e_, c, pages(r['sources'], 2), ('DISCHARGED' if txt.lstrip().lower().startswith('discharged') else r['service_type']), r['detachment'][:60]]
    d['sv'].append(row); svk[k] = row
    if p3 and r['service_type']: twin.setdefault(k2, row)
    if r['unit_id'] not in skip_u and r['date_start'] and not (e_ and ev[e_]['event_class'] == 'campaign'):  # a campaign's place list is not a station
        cs = [c_ for c_ in (stn(r['unit_id'], day(r['date_start']), l, r['text']) for l in ids(r['location_ids'])) if c_]
        if len(cs) > 1 and r['service_type'] in ('march', 'movement', 'moved', 'expedition', 'pursuit', 'raid', 'campaign', 'scout', 'reconnaissance') and day(r['date_end']):
            t0, t1 = day(r['date_start']), day(r['date_end'])
            for j, cc in enumerate(cs):
                dt = T0 + datetime.timedelta(days=t0 + round((t1 - t0) * j / (len(cs) - 1)))
                trk[r['unit_id']].append([dt.isoformat(), cc[0], cc[1], e_])
        elif cs:
            trk[r['unit_id']].append([r['date_start'], cs[0][0], cs[0][1], e_])
            if r['date_end'] and r['date_end'] > r['date_start']: trk[r['unit_id']].append([r['date_end'], cs[0][0], cs[0][1], None, 'end'])
for m in MV:
    if m['purpose'] == 'transfer_table': continue
    for u in ids(m['unit_ids']):
        if u not in uname or u in skip_u: continue
        a, b = m['from_location_id'], m['to_location_id']
        ca, cb = stn(u, day(m['date_depart']), a, m['text']), stn(u, day(m['date_arrive'] or m['date_depart']), b, m['text'])
        if ca and m['date_depart']: trk[u].append([m['date_depart'], ca[0], ca[1], None])
        if cb and (m['date_arrive'] or m['date_depart']): trk[u].append([m['date_arrive'] or m['date_depart'], cb[0], cb[1], None])
def order(t):
    """By date, then event start (r-site2); points on the same date follow the nearest-neighbour chain from the previous point."""
    t.sort(key=lambda x: (x[0], edate.get(x[3] or '', '') or x[0], x[3] is None)); res = []; i = 0
    while i < len(t):
        j = i
        while j < len(t) and t[j][0] == t[i][0]: j += 1
        g = t[i:j]
        while len(g) > 1 and res:
            k = min(range(len(g)), key=lambda q: (edate.get(g[q][3] or '', '') or g[q][0], mi_(res[-1][1:3], g[q][1:3])))
            res.append(g.pop(k))
        res += g; i = j
    return res
for u, t in trk.items():
    t = order(t); out = []
    for x in t:
        if len(x) > 4:   # the end of a stay (r-site2): only extends the stay still current, never sends the track back to it
            if not out or out[-1][1:3] != x[1:3]: continue
            x = x[:4]
        if out and out[-1][1:3] == x[1:3]:
            if out[-1][3] is None and x[3]: out[-1][3] = x[3]
            if x[0][:7] != out[-1][0][:7] and len(out) >= 2 and out[-2][1:3] == x[1:3]: out[-1] = x  # extend stay
            elif x[0][:7] != out[-1][0][:7]: out.append(x)
            continue
        out.append(x)
    ud(u)['tk'] = drop_jumps(out, lambda x: day(x[0]) or 0, lambda x: x[1:3])
for v_ in ush.values():
    for d in v_.values(): d['sv'] = [trim(x) for x in d['sv']]
# r-site3: condense "Attachments as printed". One attachment is often printed three times (DYER1 regimental index with
# abbreviations, DYER1 organization tables with a [parent < parent] gloss, DYER3 regiment history in full words). Rows of a unit
# and detachment are clustered when they cover the same period (same start and end month, or one side missing and the other
# equal) and their command paths agree (attach_key equal, or no conflicting corps/division/brigade numbers). One entry per
# cluster: DYER3 wording preferred, widest dates, sources unioned, parts unioned.
def _nums(s, w):
    k = attach_key(s); return set(re.findall(r'(\d+|[ivx]+)' + w, k))
_ROM = {'i': '1', 'ii': '2', 'iii': '3', 'iv': '4', 'v': '5', 'vi': '6', 'vii': '7', 'viii': '8', 'ix': '9', 'x': '10', 'xi': '11', 'xii': '12', 'xiii': '13', 'xiv': '14', 'xv': '15', 'xvi': '16', 'xvii': '17', 'xviii': '18', 'xix': '19', 'xx': '20', 'xxi': '21', 'xxii': '22', 'xxiii': '23', 'xxiv': '24', 'xxv': '25'}
def _sig(s):
    k = re.sub(r'\[[^\]]*\]', '', fix_brackets(s)); k = attach_key(k)
    out = {}
    for w in ('corps', 'division', 'brigade'):
        v = {_ROM.get(re.sub(r'(st|nd|rd|th|d)$', '', x), re.sub(r'(st|nd|rd|th|d)$', '', x)) for x in re.findall(r'(\d+(?:st|nd|rd|th|d)?|[ivx]+)(?:army|cavalry|cav|infantry|infy|colored|provisional|prov|reserve|res)?' + w, k)}
        if v: out[w] = v
    return out
_ARMY = [('potomac', r'potomac'), ('cumberland', r"cumb'?d|cumberland"), ('tennessee', r'army (of )?(the )?tenn|, tenn\.?$'), ('ohio', r'army (of )?(the )?ohio|, ohio\.?$'),
         ('james', r'army (of )?(the )?james'), ('gulf', r'gulf'), ('shenandoah', r'shenandoah'), ('virginia', r'army (of )?va\b|army of virginia'), ('frontier', r'frontier'),
         ('mississippi', r'army (of )?(the )?miss'), ('swmo', r's\.? ?w\.? mo|southwest missouri')]
def _armies(s):
    t = re.sub(r'\[[^\]]*\]', '', s).lower().strip(' .')
    return {n for n, rx in _ARMY if re.search(rx, t)}
def _kind(s):
    t = re.sub(r'\[[^\]]*\]', '', s).lower().lstrip()
    return 'arty' if re.match(r'(arty|artillery)\b', t) and not re.match(r'(arty|artillery)\.? (brig|reserve|res)', t) else 'cav' if re.match(r'(cav|cavalry)\b\.?,', t) else ''
def _compat(x, y):
    if attach_key(x) == attach_key(y): return True
    ax, ay = _armies(x), _armies(y)
    if ax and ay and not (ax & ay): return False
    if _kind(x) != _kind(y) and (_sig(x).get('brigade') or _sig(y).get('brigade') or not (_kind(x) and _kind(y))): return False
    sx, sy = _sig(x), _sig(y)
    return not any(w in sx and w in sy and not (sx[w] & sy[w]) for w in ('corps', 'division', 'brigade'))
def _names(s):
    return {m.lower() for m in re.findall(r"\b([A-Z][A-Za-z]{2,})(?:'[sS]|[sS]')", re.sub(r'\[[^\]]*\]', '', s))} - {'army', 'corps', 'division', 'brigade'}
def _strong(x, y):
    """Positive evidence that two printings name the same command: same key, a shared commander's name, or at least two
    numbered levels (corps/division/brigade) that all agree."""
    if attach_key(re.sub(r'\[[^\]]*\]', '', x)) == attach_key(re.sub(r'\[[^\]]*\]', '', y)): return True
    if not _compat(x, y): return False
    if _names(x) & _names(y): return True
    sx, sy = _sig(x), _sig(y); common = [w for w in sx if w in sy]
    return len(common) >= 2 and all(sx[w] & sy[w] for w in common)
def _detkey(s):
    """Canonical detachment: battalion number, else company letters, else the text squeezed ('Co. "A"' = 'Co. A')."""
    t = s.lower().replace('"', '')
    m = re.search(r'\b(\d)(?:st|nd|rd|d|th)?\s*(?:battalion|battn|batt|bn|b\'n)\b', t)
    if m: return 'bn' + m.group(1)
    t2 = re.sub(r"\b(co'?s?\.?|cos\.?|companies|company|and)\b", ' ', t)
    if re.fullmatch(r'[\s,.]*([a-m](?![a-z])[\s,.]*)+', t2): return 'co' + ''.join(sorted(set(re.findall(r'\b[a-m]\b', t2))))
    return re.sub(r"co'?s\b|cos\b|companies|company", 'co', re.sub(r'[^a-z0-9\']+', '', t)).replace("'", '')
def _mon(s): return int(s[:4]) * 12 + int(s[5:7]) if len(s) >= 7 and s[:4].isdigit() and s[5:7].isdigit() else None
_ATLOG = open(os.environ['ATLOG'], 'w') if os.environ.get('ATLOG') else None
_GEN = set('brigade division corps army department district defences military command post artillery arty cavalry cav reserve res unattached unatt forces united states u s and of the at in to'.split())
_XW = {'cumbd': 'cumberland', 'pot': 'potomac', 'w': 'west', 'e': 'east', 'n': 'north', 's': 'south', 'r': 'rail', 'rr': 'railroad', 'railroad': 'railroad', 'vol': 'volunteer', 'prov': 'provisional', 'sep': 'separate', 'indpt': 'independent', 'det': 'detachment'}
def _words(x):
    t = re.sub(r'\[[^\]]*\]', '', fix_brackets(x))
    for a_, b_ in _AT_ABBR: t = re.sub(a_, b_, t)
    w = [_XW.get(z, z) for z in re.findall(r"[a-z]+", t.lower().replace("'", ''))]
    return {z for z in w if z not in _GEN and len(z) > 1 and not re.fullmatch(r'[ivx]+|st|nd|rd|th|d', z)}
def _same_words(x, y):
    wx, wy = _words(x), _words(y)
    return not wx or not wy or bool(wx & wy)
_clusters = collections.defaultdict(list)
for a in A:
    if ud(a['unit_id']) is None: continue
    _clusters[a['unit_id']].append(a)
AT_BEFORE = AT_AFTER = 0
_bk = lambda r: attach_key(re.sub(r'\[[^\]]*\]', '', r))
def _fits(a, g, f, t, m0, m1, dk):
    if m0 is None or g['m0'] is None: return False
    near = lambda x, y: not x or not y or (_mon(x) is not None and _mon(y) is not None and abs(_mon(x) - _mon(y)) <= 1)
    exact = bool((f and f == g['f'] and (t == g['t'] or not t or not g['t'])) or ((not f or not g['f']) and t and t == g['t']) or
                 (f and g['f'] and t and g['t'] and near(f, g['f']) and near(t, g['t'])))   # org tables are often a month off
    raw = a['command_path_raw']
    gen = lambda k: not k or k in ('bn', 'sqdn', 'det', 'squadron', 'detachment') or re.fullmatch(r'\d+co', k)
    if dk != g['dk'] and (gen(dk) or gen(g['dk'])) and exact and all(_strong(raw, b['command_path_raw']) for b in g['rows']):
        return 'weak'   # a size word ('Sqdn', '8 Cos', 'Det', none) is not a different group: join only one candidate
    if dk != g['dk']:   # a whole-regiment printing joins one detachment's twin only on the same period and same command
        return 'weak' if (not dk or not g['dk']) and exact and all(_strong(raw, b['command_path_raw']) for b in g['rows']) else False
    ov = min(m1, g['m1']) - max(m0, g['m0'])   # >0 months of overlap, 0 = a shared boundary month
    full = bool(f and t and g['f'] and g['t'])   # a printing with one date only must also name the same command
    if exact and all(_strong(raw, b['command_path_raw']) or (full and _compat(raw, b['command_path_raw']) and _same_words(raw, b['command_path_raw'])) for b in g['rows']): return True
    if ov > 0: return all(_strong(raw, b['command_path_raw']) for b in g['rows'])
    return ov == 0 and all(_bk(raw) == _bk(b['command_path_raw']) for b in g['rows'])   # contiguous: only the very same command
for u, rows in _clusters.items():
    d = ud(u); groups = []
    rows.sort(key=lambda a: (a['date_from'] or a['date_to'], a['date_to'] or '9', 0 if a['detachment'] else 1, '0' if 'DYER3' in a['part'] else '1'))
    for a in rows:
        AT_BEFORE += 1
        f, t = a['date_from'][:7], a['date_to'][:7]
        m0, m1 = _mon(f) or _mon(t), _mon(t) or _mon(f); dk = _detkey(a['detachment'])
        res = [(g, _fits(a, g, f, t, m0, m1, dk)) for g in groups]
        hit = [g for g, r in res if r is True]
        weak = [g for g, r in res if r == 'weak']
        g = hit[-1] if hit else weak[0] if len(weak) == 1 else None
        if g is not None:
            g['rows'].append(a); g['f'] = g['f'] or f; g['t'] = g['t'] or t; g['dk'] = g['dk'] if g['dk'] and not re.fullmatch(r'bn|sqdn|det|\d+co', g['dk']) else (dk or g['dk'])
            g['m0'], g['m1'] = min(g['m0'], m0), max(g['m1'], m1)
        else: groups.append({'f': f, 't': t, 'm0': m0, 'm1': m1, 'dk': dk, 'rows': [a]})
    for g in groups:
        AT_AFTER += 1
        if _ATLOG and len({_bk(a['command_path_raw']) for a in g['rows']}) > 1:
            _ATLOG.write(u + '\t' + ' || '.join(f"{a['date_from']}-{a['date_to']} [{a['part']}|{a['detachment'][:25]}] {a['command_path_raw']}" for a in g['rows']) + '\n')
        def rank(a):
            raw = a['command_path_raw']
            return (0 if a['part'] == 'DYER3' else 1 if '[' not in raw and not re.search(r'\b(Brig|Div|Dept|Dist)\.,', raw) else 2, -len(raw))
        best = min(g['rows'], key=rank)
        df = min((a['date_from'] for a in g['rows'] if a['date_from']), default='')
        dt = max((a['date_to'] for a in g['rows'] if a['date_to']), default='')
        pg = []
        for a in g['rows']:
            for x in (pages(a['sources'], 2) or '').split(';'):
                if x and x not in pg: pg.append(x)
        parts = sorted({p[-1:] for a in g['rows'] for p in a['part'].split(';') if p})
        fl = [fix_brackets(best[f_]).strip() for f_ in ('brigade', 'division', 'corps', 'army', 'department', 'district_or_post', 'other_command')]
        fl[4] = re.sub(r'^(Dept\.?|Department)\s+(of\s+)?', '', fl[4])   # the page prints 'Dept. of ' itself
        seen_f = set()
        for i_, x_ in enumerate(fl):   # the same name printed in two fields is shown once
            k_ = attach_key(x_)
            fl[i_] = x_ = re.sub(r'^and\s+', '', x_); k_ = attach_key(x_)
            if k_ and (k_ in seen_f or any(k_ in z for z in seen_f if len(k_) > 5) or (i_ == 4 and attach_key('Department ' + x_) in seen_f)): fl[i_] = ''
            seen_f.add(k_); seen_f.add(attach_key('Department ' + x_) if i_ == 4 else k_)
        row = [df, dt] + fl + [best['part'][-1:] if len(parts) < 2 else ';'.join(parts), ';'.join(pg[:4]), max((a['detachment'] for a in g['rows']), key=len)[:60]]
        d['at'].append(row)
    d['at'].sort(key=lambda r: (r[0] or r[1] or '9', r[1] or '9'))
print('attachments condensed:', AT_BEFORE, '->', AT_AFTER)
for v_ in ush.values():
    for d in v_.values():
        if d.get('at'): d['at'] = [trim(x) for x in d['at']]
for l in LR:
    d = ud(l['unit_id'])
    if d is not None: d['ls'].append(trim([l['record_kind'], num(l['killed']), num(l['wounded']), num(l['captured_missing']), num(l['aggregate']), num(l['officers_killed']), num(l['enlisted_killed']), num(l['disease']), l['event_id'] or None, pages(l['sources'], 3), l['flag']]))
for u, lst in uevents.items():
    d = ud(u); best = {}
    for e, det, co in lst:
        if e not in best or (best[e][1] and not det): best[e] = [e, det, co]
    d['ev'] = [trim(x) for x in sorted(best.values(), key=lambda x: edate[x[0]])]
# companies (pipeline/companies.py -> unit_companies.csv): co = [[company, [[kind, d0, d1, place, event_id, text, src], ...]], ...]
_cof = os.path.join(M, 'unit_companies.csv')
if os.path.exists(_cof):
    _co = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in csv.DictReader(open(_cof, encoding='utf-8')):
        if ud(r['unit_id']) is None: continue
        e_ = r['event_id'] if r['event_id'] in ev else None
        t = '' if e_ and r['text'] == ev[e_]['name'] else r['text'][:200]
        _co[r['unit_id']][r['company']].append(trim([r['kind'], r['date_start'], r['date_end'], r['place'], e_, t, pages(r['sources'], 2)]))
    for u, cs in _co.items():  # unit_companies.csv is already in company order
        ud(u)['co'] = [[c, sorted(es, key=lambda x: (x[1] or '9'))[:150]] for c, es in cs.items()]
for k, v in ush.items():
    for d in v.values():
        for f in ('sv', 'at', 'ls', 'ev', 'cp', 'tk', 'co'):
            if not d.get(f): d.pop(f, None)
    dump(v, 'unit', k + '.json')

# ---------------- persons ----------------
cmdn = {c['command_id']: (c['name'], c['command_type']) for c in C}
psh = collections.defaultdict(dict)
P = [p for p in P if not front_matter(p['sources'])]   # r-site2: the compiler (title page) is not a person record of the war
for p in P:
    try: ro = [[r.get('role', ''), r.get('command_or_unit_raw', ''), r.get('date_from'), r.get('date_to')] for r in json.loads(p['roles'] or '[]')][:40]
    except Exception: ro = []
    _ro, _rk = [], {}
    for r in ro:   # r-dedupe: same role, same command (spelling aside), same dates -> one row, expanded spelling kept
        k = (r[0], nk(r[1]), r[2], r[3])
        if k in _rk:
            DEDUP['roles'] += 1
            if abbr_score(r[1]) < abbr_score(_ro[_rk[k]][1]): _ro[_rk[k]] = r
            continue
        _rk[k] = len(_ro); _ro.append(r)
    ro = _ro
    psh[sh(p['person_id'])][p['person_id']] = {k: v for k, v in dict(n=p['name'], sd=p['side'], b=p['branch'], rk=p['ranks'][:200], f=p['fate'][:300], va=p['variants'][:300],
        src=pages(p['sources'], 6), cmd=[], ro=[trim(r) for r in ro]).items() if v not in (None, '')}
for r in sorted(CC, key=lambda r: (r['date_from'] or '9')):
    d = psh[sh(r['person_id'])].get(r['person_id']) if r['person_id'] else None
    if d is None: continue
    n, t = cmdn.get(r['command_id'], (r['command_raw'], ''))
    d['cmd'].append(trim([r['command_id'], n, t, r['rank'], r['date_from'], r['date_to'], pages(r['sources'], 3), 1 if r['inferred'] == 'True' else 0]))
# r-dedupe: Part I and Part III list the same tenure twice (one inferred); undated rows repeating a dated tenure of the same command are dropped
for v in psh.values():
    for d in v.values():
        c = d.get('cmd')
        if not c: continue
        pad = lambda r: (r + [''] * 8)[:8]
        dated = {(r[0] or nk(r[1])) for r in map(pad, c) if r[4] or r[5]}
        out, at = [], {}
        for r in map(pad, c):
            key = r[0] or nk(r[1])
            if not (r[4] or r[5]) and key in dated: DEDUP['cmd'] += 1; continue
            k = (key, r[4], r[5])
            if k in at:
                DEDUP['cmd'] += 1; o = out[at[k]]
                if o[7] and not r[7]: o[7] = 0
                if not o[3] and r[3]: o[3] = r[3]
                if r[6] and r[6] not in o[6]: o[6] = ';'.join(x for x in (o[6], r[6]) if x)
                continue
            at[k] = len(out); out.append(r)
        d['cmd'] = [trim(r) for r in out]
print('dedupe removed', dict(DEDUP), file=sys.stderr)
pcmds = collections.defaultdict(list)
for k, v in psh.items():
    for pid, d in v.items():
        for f in ('cmd', 'ro'):
            if not d.get(f): d.pop(f, None)
    dump(v, 'person', k + '.json')

# ---------------- search ----------------
ABBR = {'ny': 'new york', 'n y': 'new york', 'pa': 'pennsylvania', 'penn': 'pennsylvania', 'va': 'virginia', 'w va': 'west virginia', 'md': 'maryland', 'tenn': 'tennessee',
    'ky': 'kentucky', 'mo': 'missouri', 'ark': 'arkansas', 'la': 'louisiana', 'miss': 'mississippi', 'ala': 'alabama', 'ga': 'georgia', 'fla': 'florida', 'sc': 'south carolina',
    's c': 'south carolina', 'nc': 'north carolina', 'n c': 'north carolina', 'tex': 'texas', 'ind': 'indiana', 'ill': 'illinois', 'mich': 'michigan', 'wis': 'wisconsin',
    'minn': 'minnesota', 'kan': 'kansas', 'kans': 'kansas', 'neb': 'nebraska', 'mass': 'massachusetts', 'conn': 'connecticut', 'ri': 'rhode island', 'r i': 'rhode island',
    'nh': 'new hampshire', 'n h': 'new hampshire', 'vt': 'vermont', 'me': 'maine', 'nj': 'new jersey', 'n j': 'new jersey', 'del': 'delaware', 'dc': 'district of columbia',
    'd c': 'district of columbia', 'cal': 'california', 'calif': 'california', 'ore': 'oregon', 'colo': 'colorado', 'ind t': 'indian territory', 'n m': 'new mexico', 'ariz': 'arizona',
    'inf': 'infantry', 'infy': 'infantry', 'infty': 'infantry', 'cav': 'cavalry', 'arty': 'artillery', 'art': 'artillery', 'lt': 'light', 'h a': 'heavy artillery',
    'l a': 'light artillery', 'hvy': 'heavy', 'regt': 'regiment', 'reg': 'regiment', 'bn': 'battalion', 'batt': 'battalion', 'btry': 'battery', 'bty': 'battery', 'co': 'company',
    'vols': 'volunteers', 'vol': 'volunteers', 'mtd': 'mounted', 'usct': 'us colored troops', 'u s c t': 'us colored troops', 'us': 'united states', 'u s': 'united states',
    'indpt': 'independent', 'ind': 'indiana', 'vet': 'veteran', 'vrc': 'veteran reserve corps', 'v r c': 'veteran reserve corps', 'ss': 'sharpshooters', 'engrs': 'engineers',
    'mil': 'militia', 'emm': 'enrolled missouri militia', 'e m m': 'enrolled missouri militia', 'ft': 'fort', 'mt': 'mount', 'st': 'saint', 'pt': 'point', 'c h': 'court house',
    'ch': 'court house', 'sta': 'station', 'exp': 'expedition', 'recon': 'reconnaissance', 'gen': 'general', 'col': 'colonel', 'maj': 'major', 'capt': 'captain', 'brig': 'brigadier',
    'colored': 'colored', 'afr': 'african', 'a d': 'african descent'}
ORD = {'1st': 'first', '2nd': 'second', '2d': 'second', '3rd': 'third', '3d': 'third', '4th': 'fourth', '5th': 'fifth', '6th': 'sixth', '7th': 'seventh', '8th': 'eighth', '9th': 'ninth', '10th': 'tenth'}
AMB = {'me', 'co', 'st', 'mo', 'la', 'del', 'ind', 'art', 'us', 'col', 'ill', 'miss', 'mass', 'gen', 'mil', 'cal', 'pt', 'lt', 'reg', 'vet', 'exp'}
def norm(s):
    s = s.lower().replace('&', ' and ')
    s = re.sub(r"(?<=\b[a-z])\.(?=\s*[a-z]\.)", ' ', s)  # N.Y. -> n y
    s = re.sub(r"['’]", '', s); s = re.sub(r'[^a-z0-9]+', ' ', s).strip()
    return s
def toks(s):
    n = norm(s); out = []; w = n.split()
    i = 0
    while i < len(w):
        two = ' '.join(w[i:i + 2]); three = ' '.join(w[i:i + 3])
        if len(w[i]) == 1 and three in ABBR and i + 2 < len(w): out += ABBR[three].split(); i += 3; continue
        if len(w[i]) == 1 and two in ABBR and i + 1 < len(w): out += ABBR[two].split(); i += 2; continue
        t = w[i]
        if t in ABBR: out += ([t] if t in AMB else []) + ABBR[t].split()
        else: out.append(t)
        if t in ORD: out.append(ORD[t])
        i += 1
    return out
STOP = {'of', 'the', 'and', 'at', 'in', 'near', 'on', 'to', 'from', 'a'}
MON = {'january','february','march','april','may','june','july','august','september','october','november','december','jan','feb','mar','apr','jun','jul','aug','sep','sept','oct','nov','dec','till','thence','duty','detachment','detachments','companies','company','participated','text'}
def extra(name, variants, cap=12):
    variants = [v for v in variants if len(v) <= 60]
    base = set(toks(name)); seen_ = set(); out = []
    for v in variants:
        for t in toks(v):
            if t not in base and t not in seen_ and t not in STOP and t not in MON and len(t) > 1 and not t.isdigit() and not re.match(r'^\d+(st|nd|rd|th|d)$', t): seen_.add(t); out.append(t)
    for t in toks(name):  # include expansions of the display name's own abbreviations
        if t not in set(norm(name).split()) and t not in seen_: seen_.add(t); out.append(t)
    return ' '.join(out[:cap])
def yr(s): m = re.match(r'(\d{4})', s or ''); return int(m[1]) if m else 0
rows = []
for u in U:
    if u['unit_id'] in skip_u: continue
    rows.append(['u', u['unit_id'], u['designation'], extra(u['designation'], ids(u['variants']) + ids(u['nicknames'])), yr(u['organized_date']), len(uevents.get(u['unit_id'], []))])
for e in E:
    w = int(e['n_records'] or 0) + len(eunits.get(e['event_id'], [])) + (num(e['union_aggregate']) or 0) // 10
    rows.append(['e', e['event_id'], cname(e['name']), extra(e['name'], ids(e['name_variants'])), yr(e['date_start']), w])
for c in CP: rows.append(['c', c['campaign_id'], c['name'], extra(c['name'], ids(c['aliases'])), yr(c['start']), 1000 + int(c['n_units'] or 0)])
for p in P: rows.append(['p', p['person_id'], p['name'], extra(p['name'], ids(p['variants'])), 0, len(psh[sh(p['person_id'])][p['person_id']].get('cmd', []))])
for l in L:
    if l['location_id'] in xy: rows.append(['l', l['location_id'], l['name'] + (', ' + l['state'] if l['state'] else ''), extra(l['name'], ids(l['variants']), 6), 0, int(l['mentions'] or 0)])
rows.sort(key=lambda r: (r[0], -r[5]))
dump(dict(v=1, cols=['type', 'id', 'name', 'tokens', 'year', 'weight'], abbr={k: v for k, v in ABBR.items() if k != v}, ord=ORD, rows=rows), 'search.json')

# ---------------- stats ----------------
def ym(s): return s[:7] if re.match(r'\d{4}-\d{2}', s or '') else None
st = {}
def state_key(n):
    n = re.sub(r'\s+', ' ', n.replace('U. S.', 'U.S.')).strip(); lo = n.lower()
    if lo in ('total', 'recapitulation'): return None
    if 'colored' in lo: return 'U.S. Colored Troops'
    if 'veteran reserve' in lo: return 'Veteran Reserve Corps'
    if 'veteran vol' in lo: return 'U.S. Veteran Volunteers'
    if lo.startswith('general'): return 'Generals and Staff'
    if 'sharpshooter' in lo: return 'U.S. Sharpshooters and Engineers'
    if lo.startswith('u.s. vol'): return 'U.S. Volunteers'
    if lo.startswith('miscellaneous'): return 'Miscellaneous (bands, etc.)'
    if lo == 'washington': return 'WA'
    return n
def lrow_score(l):  # prefer the fullest row, then the p.7-9 summary table over the p.10+ state pages
    return (sum(1 for f in ('killed', 'disease', 'died_as_prisoners', 'accident', 'other_deaths', 'aggregate') if num(l[f]) is not None),
            1 if re.search(r'DYER1:p[789]\b', l['sources']) else 0)
_bs = {}
for l in LR:
    if l['record_kind'] != 'state_summary' or not l['state']: continue
    k = state_key(l['state'])
    if k and (k not in _bs or lrow_score(l) > lrow_score(_bs[k])): _bs[k] = l
st['losses_by_state'] = {k: dict(k=num(l['killed']), dis=num(l['disease']), pr=num(l['died_as_prisoners']), acc=num(l['accident']), oth=num(l['other_deaths']), agg=num(l['aggregate']),
    src=pages(l['sources']), f=dict(t='units', state=l['state'])) for k, l in sorted(_bs.items())}
# leaf engagements only: drop campaign/summary rows and any event whose part_of children carry losses
_SUM_T = {'campaign', 'operations', 'operations-summary'}
_hasloss = {e['event_id'] for e in E if (num(e['union_aggregate']) or num(e['union_killed']))}
_parents = set()
_po = os.path.join(M, '..', 'structure', 'event_part_of.csv')
if os.path.exists(_po):
    for r in csv.DictReader(open(_po, encoding='utf-8')):
        if r['child_id'] in _hasloss and r['child_id'] != r['parent_id']: _parents.add(r['parent_id'])
def is_leaf(e): return e['event_class'] != 'campaign' and e['event_type'] not in _SUM_T and e['event_id'] not in _parents
bym = collections.defaultdict(lambda: [0, 0, 0, 0, []]); byy = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
bytype = collections.defaultdict(lambda: [0, 0, 0, 0, 0, []]); epm = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
for e in E:
    lo_ = [num(e[f]) or 0 for f in ('union_killed', 'union_wounded', 'union_captured_missing', 'union_aggregate')]
    m = ym(e['date_start']); t = bytype[e['event_type'] or 'unspecified']; t[0] += 1
    for k in range(4): t[k + 1] += lo_[k]
    if lo_[3] or lo_[0]: t[5].append(e['event_id'])
    if m:
        epm[m][CLS.get(e['event_class'], 0)] += 1
        if (lo_[3] or lo_[0]) and is_leaf(e):
            b = bym[m]; y = byy[m[:4]]
            for k in range(4): b[k] += lo_[k]; y[k] += lo_[k]
            b[4].append(e['event_id']); y[4] += 1
months = sorted(bym); cum = [0, 0, 0, 0]; ct = []
for m in months:
    for k in range(4): cum[k] += bym[m][k]
    ct.append([m] + cum[:])
for m in months: bym[m][4].sort(key=lambda e: -(num(ev[e]['union_aggregate']) or 0))
st['losses_by_month'] = dict(cols=['killed', 'wounded', 'captured_missing', 'aggregate', 'event_ids'], basis='union losses of leaf engagements (Part II); campaign/summary rows and parents of counted events excluded', rows={m: bym[m] for m in months})
st['losses_by_year'] = dict(cols=['killed', 'wounded', 'captured_missing', 'aggregate', 'n_events'], rows=dict(sorted(byy.items())), f='filter events by year')
st['losses_by_event_type'] = dict(cols=['n_events', 'killed', 'wounded', 'captured_missing', 'aggregate', 'event_ids_with_losses'], rows=dict(sorted(bytype.items(), key=lambda x: -x[1][0])),
    f=dict(t='events', event_type='<key>'))
st['casualties_cumulative'] = dict(cols=['month', 'killed', 'wounded', 'captured_missing', 'aggregate'], rows=ct)
st['events_per_month_by_class'] = dict(cols=['combat', 'operation', 'movement', 'campaign', 'administrative'], rows=dict(sorted(epm.items())), f=dict(t='events', month='<key>', cls='<col>'))
tot = {}
for l in LR:
    if l['unit_id'] and l['record_kind'] in ('unit_total_losses', 'regiments_50_killed') and num(l['killed']) is not None:
        cur = tot.get(l['unit_id'])
        if cur is None or (l['record_kind'] == 'unit_total_losses' and cur[4] != 'unit_total_losses'):
            tot[l['unit_id']] = [l['unit_id'], num(l['killed']), num(l['disease']), num(l['aggregate']), l['record_kind'], pages(l['sources'], 3)]
# r-site2: one row per regiment (unit id, and display name as a guard against unmerged twins), keeping the best-sourced row
_bn = {}
for r in sorted(tot.values(), key=lambda r: (r[4] != 'unit_total_losses', -(r[1] or 0))):
    _bn.setdefault(uname.get(r[0], r[0]), r)
tot = {r[0]: r for r in _bn.values()}
st['top_regiments_killed'] = dict(cols=['unit_id', 'killed_and_died_of_wounds', 'disease', 'total', 'record_kind', 'src'],
    rows=[[r[0], uname.get(r[0], '')] + r[1:] for r in sorted(tot.values(), key=lambda r: -r[1])[:100]], note='rows: unit_id, name, then cols[1:]')
usb = collections.defaultdict(lambda: collections.defaultdict(list))
for u in U:
    if u['unit_id'] not in skip_u: usb[u['state'] or '-'][u['arm'] or 'other'].append(u['unit_id'])
st['units_by_state_arm'] = dict(rows={s: {a: len(v) for a, v in d.items()} for s, d in sorted(usb.items())}, f=dict(t='units', state='<state>', arm='<arm>'))
st['src'] = 'DYER1:p7-8 (state tables); event losses from Part II; regimental losses from Parts I/III'
dump(st, 'stats.json')

# ---------------- labels ----------------
cand = []
for e in E:
    if e['event_class'] != 'combat' or not exy(e): continue
    agg = num(e['union_aggregate']) or 0; nu = len(set(eunits.get(e['event_id'], [])))
    s = agg + 40 * nu + {'battle': 3000, 'siege': 2000, 'assault': 1000, 'engagement': 600}.get(e['event_type'], 0)
    cand.append((s, e))
cand.sort(key=lambda x: -x[0]); labels = []
def short(n):
    n = re.sub(r',\s*(?:[A-Z][a-z]*\.?\s*){1,3}$', '', n); n = re.sub(r'^(Battle|Siege|Engagement|Action|Assault) (of|on|at) ', '', n)
    return n.split(' (')[0].strip()
used = set()
for s, e in cand:
    if len(labels) >= 150: break
    sn = short(cname(e['name'])); key = (sn.lower(), yr(e['date_start']))
    if key in used: continue
    used.add(key); r = len(labels)
    labels.append([e['event_id'], sn, e['name'], exy(e)[0], exy(e)[1], e['date_start'], e['date_end'] or e['date_start'], 1 if r < 25 else 2 if r < 70 else 3,
                   num(e['union_aggregate']), len(set(eunits.get(e['event_id'], []))), pages(e['sources'], 3)])
dump(dict(cols=['event_id', 'label', 'name', 'lon', 'lat', 'd0', 'd1', 'tier', 'union_aggregate', 'n_units', 'src'], rows=labels), 'labels.json')

tot_b = 0
for root, _, fs in os.walk(X):
    for f in fs: tot_b += os.path.getsize(os.path.join(root, f))
for f in ('search.json', 'stats.json', 'labels.json', 'campaigns.json'): print(f, os.path.getsize(os.path.join(X, f)) // 1024, 'KB')
for d in ('unit', 'event', 'person'):
    fs = os.listdir(os.path.join(X, d)); print(d, len(fs), 'shards', sum(os.path.getsize(os.path.join(X, d, f)) for f in fs) // 1024, 'KB')
print('total x/', tot_b // 1024, 'KB')
