#!/usr/bin/env python3
"""Build the civilwar_v3 site data from the master dataset.

Usage: python3 -I prep_site.py <master_csv_dir> <site_dir>
Writes <site>/core.json, <site>/tracks.json, <site>/orgs.json and <site>/d/u_XX.json, d/e_XX.json shards.
"""
import csv, json, os, re, sys, math, collections, datetime
csv.field_size_limit(10**9)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_norm import norm_place, norm_fate, cname, same_state_variants, front_matter, fix_brackets, attach_key, StationMatcher
M, SITE = sys.argv[1], sys.argv[2]
os.makedirs(os.path.join(SITE, 'd'), exist_ok=True)
def R(n): return list(csv.DictReader(open(os.path.join(M, n + '.csv'))))
def num(x):
    try: return int(float(x))
    except Exception: return None
T0 = datetime.date(1860, 11, 1)
def day(s):
    if not s: return None
    m = re.match(r'(\d{4})-(\d{2})(?:-(\d{2}))?', s)
    if not m: return None
    try: return (datetime.date(int(m[1]), int(m[2]), int(m[3]) if m[3] else 15) - T0).days
    except Exception: return None
def pages(s, n=12):
    out = collections.OrderedDict()
    for x in (s or '').split(';'):
        m = re.match(r'(DYER\d):p(\d+)', x)
        if m: out.setdefault(m[1], []).append(int(m[2]))
    return ';'.join(f"{k[-1]}:{','.join(map(str, sorted(set(v))[:n]))}" for k, v in out.items())

L = R('locations'); U = R('units'); E = R('events'); CP = R('campaigns') if os.path.exists(os.path.join(M,'campaigns.csv')) else []; EP = R('event_participants'); S = R('unit_service'); A = R('unit_attachments')
MV = R('movements'); LR = R('loss_records'); V = R('vessels'); NE = R('naval_events'); C = R('commands'); CC = R('command_commanders'); CT = R('command_troops'); P = R('persons')

# locations: keep geocoded + any referenced by events
lref = set()
for e in E: lref.update(x for x in e['locations'].split(';') if x)
li = {}; locs = []
for l in sorted(L, key=lambda l: -int(l['mentions'] or 0)):
    if l['lat'] or l['location_id'] in lref:
        li[l['location_id']] = len(locs)
        locs.append([l['name'], l['state'], round(float(l['lat']), 4) if l['lat'] else None, round(float(l['lon']), 4) if l['lon'] else None, l['location_id']])

def total_deaths(js):
    try: d = json.loads(js) if js else None
    except Exception: return None
    if not isinstance(d, dict): return None
    for k in ['total', 'total_deaths', 'aggregate', 'grand_total']:
        if isinstance(d.get(k), (int, float)): return int(d[k])
    v = [d.get(k) for k in d if isinstance(d.get(k), (int, float))]
    return int(sum(v)) if v else None

ui = {}; units = []
for u in sorted(U, key=lambda u: (u['state'], u['arm'], num(u['number']) or 999, u['designation'])):
    ui[u['unit_id']] = len(units)
    units.append([u['designation'], u['state'], u['arm'], u['echelon'], u['organized_date'] or '', u['mustered_out'] or '', total_deaths(u['losses']), u['unit_id']])

ei = {}; events = []
for e in sorted(E, key=lambda e: (e['date_start'] or '9', e['name'])):
    ei[e['event_id']] = len(events)
    est = e['state'] or next((locs[li[x]][1] for x in e['locations'].split(';') if x in li and locs[li[x]][1]), '')
    events.append([e['event_id'], cname(e['name']), e['event_type'], e['date_start'], e['date_end'], est,
                   [li[x] for x in e['locations'].split(';') if x in li][:6],
                   num(e['union_killed']), num(e['union_wounded']), num(e['union_captured_missing']), num(e['union_aggregate']),
                   num(e['opp_aggregate']), int(e['n_records'] or 0), e['campaign'] or '',
                   {'combat':0,'operation':1,'movement':2,'campaign':3,'administrative':4}.get(e.get('event_class',''), 0), e.get('campaign_id','')])
ci = {c['campaign_id']: i for i, c in enumerate(CP)}
cmem = [[] for _ in CP]
for k, ev in enumerate(events):
    c = ci.get(ev[15]); ev[15] = c if c is not None else -1
    if c is not None and ev[14] != 3: cmem[c].append(k)
camps = [[c['campaign_id'], c['name'], c['theater'], c['kind'], c['start'], c['end'], c['states'], c['parent_id'], int(c['n_events'] or 0), int(c['n_combat'] or 0), int(c['n_units'] or 0), cmem[i]] for i, c in enumerate(CP)]
parts = [[] for _ in events]; ucount = collections.Counter()
for p in EP:
    if p['event_id'] in ei and p['unit_id'] in ui and not units[ui[p['unit_id']]][0].lower().startswith('unidentified'):
        parts[ei[p['event_id']]].append(ui[p['unit_id']]); ucount[p['unit_id']] += 1
vessels = [[v['name'], v['side'], v['vessel_type'], v['service'], v['vessel_id']] for v in V]
vi = {v[4]: i for i, v in enumerate(vessels)}
naval = [[n['name'], n['date_start'], n['date_end'], n['action_type'], [vi[x] for x in n['vessel_ids'].split(';') if x in vi], ei.get(n['event_id']), n['summary'][:300], pages(n['sources'])] for n in NE]
core = dict(camps=camps, locs=locs, units=units, events=events, parts=parts, vessels=vessels, naval=naval,
            stats=dict(generated_at=datetime.datetime.now().isoformat(timespec='seconds'), events=len(events), units=len(units), service=len(S), attachments=len(A), participants=len(EP), commands=len(C), persons=len(P), movements=len(MV)))

# tracks: one station list per unit from its service record (+ movements), day offsets
# r-site2: same-name places are matched to the unit's theater (StationMatcher, site_norm.py): a station whose name also exists
# in a state where the unit's neighbouring stations (+-120 days) lie moves there; a lone far-west station is dropped.
_rows = [(r['unit_id'], day(r['date_start']), x) for r in S for x in r['location_ids'].split(';') if x]
_rows += [(u, day(m['date_depart'] or m['date_arrive']), x) for m in MV for u in (m['unit_ids'] or '').split(';') for x in (m['from_location_id'], m['to_location_id']) if x]
SM = StationMatcher(L, _rows)
uhome = {u['unit_id']: u['state'] for u in U}
def station(u, d, x, text=''):
    k = SM.pick(u, d, x, text, uhome.get(u, ''))
    if k is None: return None
    if k not in li:
        nm, st_, la, lo = SM.extra[k]; li[k] = len(locs); locs.append([nm, st_, la, lo, k])
    return k
edstart = {e['event_id']: day(e['date_start']) for e in E}
tr = collections.defaultdict(list)
for r in S:
    if r['unit_id'] not in ui or units[ui[r['unit_id']]][0].lower().startswith('unidentified'): continue
    ids = [x for x in r['location_ids'].split(';') if x in li and locs[li[x]][2] is not None]
    ids = [k for k in (station(r['unit_id'], day(r['date_start']), x, r['text']) for x in ids) if k]
    if not ids: continue
    if r['event_id'] in ei and events[ei[r['event_id']]][14] == 3: continue  # campaign place lists are not stations
    t0 = day(r['date_start']); t1 = day(r['date_end']) or t0
    if t0 is None: continue
    st = r['service_type'] or ''
    if len(ids) > 1 and st in ('march', 'movement', 'moved', 'expedition', 'pursuit', 'raid', 'campaign', 'scout', 'reconnaissance'):
        n = len(ids); span = max(0, t1 - t0)
        for k, x in enumerate(ids): tr[r['unit_id']].append([t0 + round(span * k / max(1, n - 1)), t0 + round(span * k / max(1, n - 1)), li[x], 1 if (r['date_precision'] or 'day') != 'day' else 0, t0 + round(span * k / max(1, n - 1))])
    else:
        tr[r['unit_id']].append([t0, max(t0, t1), li[ids[0]], 1 if (r['date_precision'] or 'day') != 'day' else 0, edstart.get(r['event_id']) if edstart.get(r['event_id']) is not None else t0])
for m in MV:
    for u in (m['unit_ids'] or '').split(';'):
        if u not in ui: continue
        a, b = m['from_location_id'], m['to_location_id']
        t0, t1 = day(m['date_depart']), day(m['date_arrive'])
        a = station(u, t0, a, m['text']) if a in li and locs[li[a]][2] is not None else None
        b = station(u, t1 or t0, b, m['text']) if b in li and locs[li[b]][2] is not None else None
        if a and t0 is not None: tr[u].append([t0, t0, li[a], 0, t0])
        if b and (t1 or t0) is not None: tr[u].append([t1 or t0, t1 or t0, li[b], 0 if t1 else 1, t1 or t0])
tracks = {}
def _mi(i, j):
    a, b = locs[i], locs[j]
    la1, la2 = math.radians(a[2]), math.radians(b[2]); dl = math.radians(b[3] - a[3])
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(dl / 2) ** 2
    return 7918 * math.asin(min(1, math.sqrt(h)))
def drop_jumps(pts, limit=150, days=3):
    """Guard: drop a station more than `limit` miles from both neighbours that are each within `days` days."""
    out = list(pts); i = 1
    while i < len(out) - 1:
        a, b, c = out[i - 1], out[i], out[i + 1]
        if b[0] - a[1] <= days and c[0] - b[1] <= days and _mi(a[2], b[2]) > limit and _mi(b[2], c[2]) > limit: out.pop(i); continue
        i += 1
    return out
def order(s):
    """By date, then event start (r-site2), then end; stations on the same day follow the nearest-neighbour chain from the previous one."""
    s.sort(key=lambda x: (x[0], x[4], x[1])); res = []; i = 0
    while i < len(s):
        j = i
        while j < len(s) and s[j][0] == s[i][0]: j += 1
        grp = s[i:j]
        while len(grp) > 1 and res:
            k = min(range(len(grp)), key=lambda q: (grp[q][4], _mi(res[-1][2], grp[q][2])))
            res.append(grp.pop(k))
        res += grp; i = j
    return [x[:4] for x in res]
for u, s in tr.items():
    s = order(s)
    out = []
    for x in s:
        if out and out[-1][2] == x[2] and x[0] <= out[-1][1] + 45: out[-1][1] = max(out[-1][1], x[1]); continue
        if out and x[0] < out[-1][1]: out[-1][1] = x[0]
        out.append(x)
    out = drop_jumps(out)
    tracks[ui[u]] = [v for x in out for v in x]
json.dump(tracks, open(os.path.join(SITE, 'tracks.json'), 'w'), separators=(',', ':'))
core['locs'] = locs  # after tracks: the station matcher may add theater candidates
json.dump(core, open(os.path.join(SITE, 'core.json'), 'w'), ensure_ascii=False, separators=(',', ':'))

# shards
def shard(id_): return id_[1:3]
us = collections.defaultdict(dict)
for u in U:
    us[shard(u['unit_id'])][u['unit_id']] = dict(v=u['variants'][:400], nk=u['nicknames'], op=norm_place(u['organized_place'], u['state']), od=u['organized_date'], mi=u['mustered_in'],
        mo=u['mustered_out'], mop=norm_place(u['mustered_out_place']), tm=u['term'], f=norm_fate(u['fate'])[:600], dc=u['designation_changes'][:600], cw=u['consolidated_with'][:300],
        lo=u['losses'][:600], src=pages(u['sources']), sv=[], at=[], ls=[])
seen_sv = set()
for r in sorted(S, key=lambda r: (r['unit_id'], r['date_start'] or '9', 0 if r['chunk'].startswith('DYER3') else 1, num(r['seq']) or 0)):
    d = us[shard(r['unit_id'])].get(r['unit_id'])
    if d is None or len(d['sv']) >= 1500: continue
    txt = r['text']; e_ = ei.get(r['event_id'])
    if e_ is not None and (re.match(r'^[A-Z][A-Z .]+--', txt) or not r['chunk'].startswith('DYER3')): txt = events[e_][1]
    k = (r['unit_id'], r['date_start'], e_ if e_ is not None else re.sub(r'\W+', '', txt.lower())[:40])
    if k in seen_sv: continue
    seen_sv.add(k)
    d['sv'].append([r['date_start'], r['date_end'], txt[:240], e_, [li[x] for x in r['location_ids'].split(';') if x in li][:3], pages(r['sources'], 2), r['detachment'][:60]])
seen_at = {}
for a in sorted(A, key=lambda a: (a['unit_id'], a['date_from'] or a['date_to'], 0 if a['part'] == 'DYER1' else 1)):
    d = us[shard(a['unit_id'])].get(a['unit_id'])
    if d is not None and len(d['at']) < 400:
        # r-site2: '[District of West Tenn]essee' -> 'District of West Tennessee'; Part I / Part III twins (same month, same command once
        # abbreviations are expanded) are listed once (the Part I row, keeping its part code; prep_detail.py also keeps both citations).
        k = (a['unit_id'], (a['date_from'] or a['date_to'])[:7], attach_key(a['command_path_raw']), a['detachment'])
        k2 = (a['unit_id'], 'to', a['date_to'][:7], attach_key(a['command_path_raw']), a['detachment'])
        if k not in seen_at and k2 in seen_at: k = k2   # a twin with no start date but the same end
        if k in seen_at:
            row = seen_at[k]
            if not row[0] and a['date_from']: row[0] = a['date_from']
            continue
        row = [a['date_from'], a['date_to'], fix_brackets(a['command_path_raw'])[:200], a['part'][-1], a['detachment'][:60]]
        seen_at[k] = row; d['at'].append(row)
        if a['date_to']: seen_at.setdefault((a['unit_id'], 'to', a['date_to'][:7], attach_key(a['command_path_raw']), a['detachment']), row)
for l in LR:
    d = us[shard(l['unit_id'])].get(l['unit_id']) if l['unit_id'] else None
    if d is not None: d['ls'].append([l['record_kind'], l['killed'], l['wounded'], l['captured_missing'], l['aggregate'], l['officers_killed'], l['enlisted_killed'], l['disease'], l['raw'][:200]])
for k, v in us.items(): json.dump(v, open(os.path.join(SITE, 'd', f'u_{k}.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
es = collections.defaultdict(dict)
PROV = re.compile(r'\(place index\)|outside this chunk|battle index entry|\bthis chunk\b|\bchunk\b|chronology outside', re.I)
def clean_summary(sm):
    out, seen = [], set()
    parts = [x for x in (sm or '').split(';') if x.strip() and not PROV.search(x)]   # r-site2: pipeline provenance notes are not summary text
    prose = [x for x in parts if not re.match(r'^\s*Index entry:', x) and not re.search(r'\s--\s', x)]
    if prose: parts = prose   # raw index lines ('Fort Donelson, Tenn. -- Skir Sept. 18, 1863') only when nothing better exists
    else: parts = parts[:1]   # and then one: the others are the index's cross-reference spellings ('Donaldson Fort, Tenn. -- ...')
    for x in parts:
        x = re.sub(r'^\s*Index entry:\s*', '', x).strip()
        x = re.sub(r'\s*\(?from Dyer.s battle-loss table\.?\)?\s*$', '', x, flags=re.I).strip(' .')
        if re.match(r'Union loss(es)? in\b', x, re.I): continue
        k = re.sub(r'\W+', '', x.lower())
        if x and k not in seen and not any(k in s_ for s_ in seen): seen.add(k); out.append(x)
    return '; '.join(out)
for e in E:
    cl = lambda v: ';'.join(x for x in (v or '').split(';') if x and not re.match(r'^DYER\d_\d+-', x.strip()))
    es[shard(e['event_id'])][e['event_id']] = dict(uu=e['union_units_raw'][:2500], ou=e['opp_units_raw'][:800], uc=cl(e['union_commanders'])[:400], oc=cl(e['opp_commanders'])[:400],
        sm=clean_summary(e['summary'])[:1500], r=e['result'][:300], nv=';'.join(dict.fromkeys(same_state_variants([x for x in e['name_variants'].split(';') if x], e['state'])))[:500], lr=e['losses_raw'][:500], src=pages(e['sources'], 20), ct=e['category'], pr=e['parts'])
for k, v in es.items(): json.dump(v, open(os.path.join(SITE, 'd', f'e_{k}.json'), 'w'), ensure_ascii=False, separators=(',', ':'))

# orgs: commands with commanders and troops count
pn = {p['person_id']: p['name'] for p in P}
cmd = {c['command_id']: dict(n=c['name'], t=c['command_type'], p=c['parent_raw'], cr=c['created'], dc=c['discontinued'], b=c['boundaries'][:300], src=pages(c['sources'], 4), cc=[], tr=0) for c in C}
# Same command set as Browse (prep_browse.py: structure/army_org_node.csv, kind=command), so the Commands tab and Browse counts agree.
_nf = os.path.join(os.path.dirname(os.path.abspath(M)), 'structure', 'army_org_node.csv')
if os.path.exists(_nf):
    _nodes = [n for n in csv.DictReader(open(_nf, encoding='utf-8')) if n['kind'] == 'command']
    _ids = {n['node_id'] for n in _nodes}
    for _i in [i for i in cmd if i not in _ids]: del cmd[_i]   # not a Browse command
    for n in _nodes:   # curated structure nodes with no master commands.csv row
        if n['node_id'] not in cmd:
            cmd[n['node_id']] = dict(n=n['canonical_name'], t=n['echelon'], p='', cr=n['valid_from'], dc=n['valid_to'], b='', src=pages(n['sources'], 4), cc=[], tr=0)
for r in CC:
    c = cmd.get(r['command_id'])
    if c and len(c['cc']) < 40: c['cc'].append([pn.get(r['person_id'], r['name_raw']), r['rank'], r['date_from'], r['date_to']])
for r in CT:
    c = cmd.get(r['command_id'])
    if c: c['tr'] += 1
persons = [[p['name'], p['ranks'][:120], p['fate'][:200], pages(p['sources'], 4)] for p in P if not front_matter(p['sources'])]   # r-site2: not the compiler
json.dump(dict(cmd=cmd, persons=persons), open(os.path.join(SITE, 'orgs.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
for f in ['core.json', 'tracks.json', 'orgs.json']: print(f, os.path.getsize(os.path.join(SITE, f)) // 1024, 'KB')
print('units with tracks', len(tracks), 'events', len(events), 'locs', len(locs))
print('station matcher', dict(SM.changes))
