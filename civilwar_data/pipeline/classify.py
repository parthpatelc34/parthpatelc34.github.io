#!/usr/bin/env python3
"""Stage 2b: classify events and build campaigns. Run after resolve.py, before geocode/build_master.

Usage: python3 -I classify.py <work_dir> <curation_dir>
<curation_dir>/event_classes.csv  event_id,event_class,event_type,clean_name,campaign_hint,confidence   (agent-curated)
<curation_dir>/campaigns.json     {"campaigns":[{campaign_id,name,theater,start,end,states,parent_id,kind,event_ids,aliases}],"rejected":[...]}
Events missing from event_classes.csv (new sources, or ids changed by a merge) get a keyword-rule class and
are listed in resolved/unclassified_events.csv for agent review (see PIPELINE.md step 5b).

Rewrites resolved/events.csv (adds event_class, campaign_id, parent fields), drops not_event rows to
resolved/dropped_events.csv (and their links), and writes resolved/campaigns.csv, campaign_events.csv,
campaign_units.csv.
"""
import csv, json, os, re, sys, collections, datetime
csv.field_size_limit(10**9)
WORK, CUR = sys.argv[1], sys.argv[2]
RES = os.path.join(WORK, 'resolved')
def R(n): return list(csv.DictReader(open(os.path.join(RES, n + '.csv'))))
def W(n, rows, cols=None):
    cols = cols or (list(rows[0].keys()) if rows else ['empty'])
    with open(os.path.join(RES, n + '.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    print(n, len(rows))

E = R('events'); P = R('event_participants'); S = R('unit_service')
if E and 'event_class' in E[0]: sys.exit('classify.py: resolved/ is already classified (and maybe cleaned) - run resolve.py first so drops and merges are applied once')
cls = {r['event_id']: r for r in csv.DictReader(open(os.path.join(CUR, 'event_classes.csv')))}

# ---- curated duplicate merges (curation/event_merges.csv: event_id,into_event_id,reason) ----
mp = {}
mf = os.path.join(CUR, 'event_merges.csv')
if os.path.exists(mf):
    for r in csv.DictReader(open(mf)):
        if r['event_id'] and r['into_event_id'] and r['event_id'] != r['into_event_id']: mp[r['event_id']] = r['into_event_id']
def root(x):
    seen = set()
    while x in mp and x not in seen: seen.add(x); x = mp[x]
    return x
byid = {e['event_id']: e for e in E}
merged = 0
for a in list(mp):
    b = root(a)
    if a == b or a not in byid or b not in byid: continue
    A, B = byid[a], byid[b]
    B['name_variants'] = ';'.join(dict.fromkeys(filter(None, B['name_variants'].split(';') + [A['name']] + A['name_variants'].split(';'))))
    B['sources'] = ';'.join(sorted(set(filter(None, (B['sources'] + ';' + A['sources']).split(';')))))
    B['locations'] = ';'.join(dict.fromkeys(filter(None, (B['locations'] + ';' + A['locations']).split(';'))))
    B['parts'] = ';'.join(sorted(set(filter(None, (B['parts'] + ';' + A['parts']).split(';')))))
    B['chunks'] = ';'.join(sorted(set(filter(None, (B['chunks'] + ';' + A['chunks']).split(';')))))
    B['n_records'] = str(int(B['n_records'] or 0) + int(A['n_records'] or 0))
    for f_ in ['union_killed','union_wounded','union_captured_missing','union_aggregate','opp_killed','opp_wounded','opp_captured_missing','opp_aggregate','union_strength','opp_strength','campaign','result','state']:
        if not B.get(f_) and A.get(f_): B[f_] = A[f_]
    for f_ in ['union_units_raw','opp_units_raw','union_commanders','opp_commanders','summary','losses_raw']:
        B[f_] = ';'.join(dict.fromkeys(filter(None, (B[f_] + ';' + A[f_]).split(';'))))
    if A['date_end'] > B['date_end'] and A['date_start'] >= B['date_start']: pass  # keep canonical dates
    A['_merged_into'] = b; merged += 1
E = [e for e in E if not e.get('_merged_into')]
for r in S:
    if r['event_id'] in mp: r['event_id'] = root(r['event_id'])
pk = {}
for p_ in P:
    p_['event_id'] = root(p_['event_id']) if p_['event_id'] in mp else p_['event_id']
    k = (p_['event_id'], p_['unit_id'])
    if k in pk:
        q = pk[k]; q['basis'] = ';'.join(sorted(set((q['basis'] + ';' + p_['basis']).split(';')))); q['sources'] = ';'.join(sorted(set(filter(None, (q['sources'] + ';' + p_['sources']).split(';')))))
    else: pk[k] = p_
P = list(pk.values())
for n_ in ['loss_records', 'naval_events']:
    rows_ = R(n_)
    for r in rows_:
        if r.get('event_id') in mp: r['event_id'] = root(r['event_id'])
    W(n_, rows_) if rows_ else None
cw = R('crosswalk')
for r in cw:
    if r['canonical_id'] in mp: r['canonical_id'] = root(r['canonical_id'])
W('crosswalk', cw)
print('curated event merges applied', merged)
CJ = json.load(open(os.path.join(CUR, 'campaigns.json')))
camps = CJ['campaigns']

COMBAT = {'battle','engagement','action','skirmish','affair','assault','siege','bombardment','capture','combat','attack','defense'}
OPER = {'expedition','scout','reconnaissance','raid','operations','demonstration'}
MOVE = {'march','moved','movement','pursuit','occupation','evacuation','garrison'}
MV_RE = re.compile(r'^(moved?|movement|march(ed)?|retreat|withdr|transferr|embark|duty|garrison|return|passage|crossing|occupation|evacuation|thence|guard|picket)\b', re.I)
def rule(e):
    t, n = (e['event_type'] or '').lower(), e['name']
    if MV_RE.match(n) or t in MOVE: return 'movement'
    if t == 'campaign' or re.search(r'\bcampaign\b', n, re.I): return 'campaign'
    if t in OPER: return 'operation'
    if t in COMBAT or 'DYER2' in e['parts']: return 'combat'
    return 'combat' if len(e['name']) > 3 else 'not_event'

unclassified = []
alias = {}
for c in camps:
    for a in c.get('aliases', []) + [c['name']]: alias[a.strip().lower()] = c['campaign_id']
rec2camp = {root(eid): c['campaign_id'] for c in camps for eid in c.get('event_ids', [])}
rejected = {r['event_id']: r.get('suggested_class') or 'operation' for r in CJ.get('rejected', [])}
cbyid = {c['campaign_id']: c for c in camps}

keep, dropped = [], []
for e in E:
    c = cls.get(e['event_id'])
    if c:
        e['event_class'] = c['event_class']; e['class_confidence'] = c['confidence']; e['class_basis'] = 'agent'
        if c['event_type']: e['event_type'] = c['event_type']
        if c['clean_name'] and c['clean_name'] != e['name']:
            e['name_variants'] = ';'.join(filter(None, [e['name_variants'], e['name']])); e['name'] = c['clean_name']
        e['campaign_hint'] = c['campaign_hint']
    else:
        e['event_class'] = rule(e); e['class_confidence'] = 'low'; e['class_basis'] = 'rule'; e['campaign_hint'] = ''
        unclassified.append(e)
    if e['event_id'] in rejected and e['event_class'] == 'campaign': e['event_class'] = rejected[e['event_id']]
    if e['event_id'] in rec2camp: e['event_class'] = 'campaign'
    (dropped if e['event_class'] == 'not_event' else keep).append(e)
dropped_ids = {e['event_id'] for e in dropped}
for r in S:
    if r['event_id'] in dropped_ids: r['event_id'] = ''
P = [p for p in P if p['event_id'] not in dropped_ids]

# ---- campaign membership ----
def d(s):
    try: return datetime.date.fromisoformat((s or '')[:10]) if len(s or '') >= 10 else datetime.date.fromisoformat((s or '')[:7] + '-15')
    except Exception: return None
units_of = collections.defaultdict(set)
for p in P: units_of[p['event_id']].add(p['unit_id'])
camp_units = collections.defaultdict(set)
for eid, cid in rec2camp.items(): camp_units[cid] |= units_of.get(eid, set())
# service rows whose text names the campaign also give units
for r in S:
    t = (r['text'] or '').lower()
    if 'campaign' in t or 'march to the sea' in t or 'siege of petersburg' in t:
        for a, cid in alias.items():
            if len(a) > 8 and a in t: camp_units[cid].add(r['unit_id'])
BORDER = [{'VA', 'WV'}, {'MD', 'VA', 'PA'}]
def hint_state_ok(est, cst):
    if not est or not cst: return True
    return any(s_ in cst or any(s_ in g and (g & cst) for g in BORDER) for s_ in est.split(';'))
hint_state_rejected = []
ce = []
cmap = {c['campaign_id']: c for c in camps}
size = {c['campaign_id']: ((d(c['end']) or d(c['start'])) - d(c['start'])).days if d(c['start']) else 9999 for c in camps}
for e in keep:
    if e['event_class'] == 'campaign':
        cid = rec2camp.get(e['event_id'])
        if cid: e['campaign_id'] = cid; ce.append(dict(campaign_id=cid, event_id=e['event_id'], role='campaign_record', basis='curated'))
        continue
    cid, basis = None, ''
    h = (e.get('campaign_hint') or '').strip().lower()
    if h and h in alias:
        cid, basis = alias[h], 'hint'
        c = cmap[cid]; ds = d(e['date_start']); s0 = d(c['start']); s1 = d(c['end']) or s0
        if ds and s0 and not (s0 - datetime.timedelta(days=31) <= ds <= s1 + datetime.timedelta(days=31)): cid, basis = None, ''   # hint contradicts the dates
        elif not hint_state_ok(e['state'], set(c.get('states') or [])):   # hint contradicts the state (VA/WV, MD/VA/PA borders allowed)
            hint_state_rejected.append((e['event_id'], e['state'], cid)); cid, basis = None, ''
    if not cid:
        ds = d(e['date_start']); us = units_of.get(e['event_id'], set())
        best = None
        if ds and us:
            for c in camps:
                s0, s1 = d(c['start']), d(c['end']) or d(c['start'])
                if not s0 or not (s0 - datetime.timedelta(days=2) <= ds <= s1 + datetime.timedelta(days=2)): continue
                if c.get('states') and e['state'] and e['state'] not in c['states']: continue
                ov = len(us & camp_units[c['campaign_id']])
                if ov >= 2 or (ov >= 1 and len(us) == 1):
                    frac = ov / len(us)
                    if frac >= 0.5:
                        k = (frac, -size[c['campaign_id']])
                        if not best or k > best[0]: best = (k, c['campaign_id'])
        if best: cid, basis = best[1], 'units+dates'
    if cid:
        e['campaign_id'] = cid; ce.append(dict(campaign_id=cid, event_id=e['event_id'], role=e['event_class'], basis=basis))
    else: e['campaign_id'] = ''

# curated campaign links (curation/event_fixes.csv field campaign_id, also applied by clean.py) are applied here too, so the
# campaign's n_units / campaign_units count the participants of every member event, including campaigns added after the agents ran
ef = os.path.join(CUR, 'event_fixes.csv')
if os.path.exists(ef):
    keep_ids = {e['event_id']: e for e in keep}; camp_ids = {c['campaign_id'] for c in camps}
    for r in csv.DictReader(open(ef)):
        if (r.get('field') or '').strip() != 'campaign_id': continue
        eid, v = root((r.get('event_id') or '').strip()), (r.get('value') or '').strip()
        if eid not in keep_ids or (v and v not in camp_ids): continue
        e = keep_ids[eid]; e['campaign_id'] = v
        ce = [x for x in ce if x['event_id'] != eid or (x['role'] == 'campaign_record' and x['campaign_id'] == v)]
        if v and not any(x['event_id'] == eid for x in ce):
            ce.append(dict(campaign_id=v, event_id=eid, role=e['event_class'], basis='curated'))
cu = collections.defaultdict(set)
for r in ce:
    for u in units_of.get(r['event_id'], set()): cu[r['campaign_id']].add(u)
crow = []
for c in camps:
    mem = [r for r in ce if r['campaign_id'] == c['campaign_id'] and r['role'] != 'campaign_record']
    crow.append(dict(campaign_id=c['campaign_id'], name=c['name'], theater=c.get('theater', ''), kind=c.get('kind', ''), start=c['start'], end=c['end'],
                     states=';'.join(c.get('states') or []), parent_id=c.get('parent_id') or '', aliases=';'.join(c.get('aliases') or []),
                     n_events=len(mem), n_combat=sum(1 for r in mem if r['role'] == 'combat'), n_units=len(cu[c['campaign_id']] | camp_units[c['campaign_id']]),
                     record_event_ids=';'.join(c.get('event_ids') or [])))
EC = list(dict.fromkeys(list(E[0].keys()) + ['event_class','class_confidence','class_basis','campaign_hint','campaign_id']))
W('events', keep, EC)
W('dropped_events', dropped, EC)
W('event_participants', P); W('unit_service', S)
W('campaigns', crow); W('campaign_events', ce, ['campaign_id','event_id','role','basis'])
W('campaign_units', [dict(campaign_id=k, unit_id=u) for k, v in cu.items() for u in sorted(v | camp_units[k])] or [dict(campaign_id='', unit_id='')])
W('unclassified_events', unclassified, ['event_id','name','event_type','date_start','state','parts','event_class'])
print(collections.Counter(e['event_class'] for e in keep))
print('campaign hints rejected by the state gate', len(hint_state_rejected), hint_state_rejected[:20])
