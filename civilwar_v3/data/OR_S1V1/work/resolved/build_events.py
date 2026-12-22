import json, glob, re, collections, datetime, sys
W = '/Users/parthp/Downloads/OR_S1V1/work'
P = json.load(open(f'{W}/resolved/persons.json'))
U = json.load(open(f'{W}/resolved/units.json'))
L = json.load(open(f'{W}/resolved/locations.json'))
N = json.load(open(f'{W}/resolved/naval.json'))
PX, UX, LX, VX = P['crosswalk'], U['crosswalk'], L['crosswalk'], N['crosswalk']
PSIDE = {p['person_id']: p['side'] for p in P['persons']}
LOCS = {l['loc_id']: l for l in L['locations']}
chunks = {}
for f in sorted(glob.glob(f'{W}/merged/c*.json')):
    d = json.load(open(f)); chunks[d.get('chunk') or f.split('/')[-1][:3]] = d
allev = {}
for c, d in chunks.items():
    for e in d['events']:
        e['_chunk'] = c; allev[e['local_id']] = e

def px(x): return PX.get(x) if x else None
def ux(x): return UX.get(x) if x else None
def lx(x): return LX.get(x) if x else None

# ---------- manual merge clusters (judgment from reviewing all 306 chunk events) ----------
CLUSTERS = [
 ['c02-E10','c03-E1'], ['c01-E1','c02-E11','c03-E16'],
 ['c01-E2','c03-E3','c04-E9','c05-E20','c06-E13'],
 ['c01-E3','c03-E4','c04-E11','c06-E3'], ['c01-E4','c03-E5','c04-E10','c06-E4'],
 ['c03-E7','c01-E5'], ['c05-E19','c03-E15'],
 ['c03-E14','c04-E1','c01-E24','c06-E18','c05-E2'],
 ['c03-E10','c01-E8','c06-E9'], ['c01-E9','c03-E11','c04-E8','c05-E21'],
 ['c01-E6','c03-E8'], ['c07-E6','c08-E2'], ['c07-E9','c08-E1'],
 ['c10-E8','c08-E8'], ['c10-E14','c08-E24'], ['c01-E10','c03-E12'],
 ['c09-E2','c08-E16','c10-E2'], ['c08-E14','c09-E1','c10-E1'],
 ['c12-E2','c13-E1','c09-E22'], ['c12-E5','c14-E10'], ['c13-E5','c12-E8'],
 ['c13-E4','c12-E20'], ['c12-E6','c14-E11'], ['c12-E11','c13-E6'],
 ['c12-E17','c13-E7'], ['c12-E18','c13-E8'], ['c13-E16','c14-E5'],
 ['c13-E9','c14-E16','c09-E7'], ['c13-E10','c14-E12','c12-E28','c09-E23'],
 ['c12-E26','c13-E2'], ['c12-E27','c13-E3'],
 ['c13-E12','c12-E29','c15-E1','c14-E15'],
 ['c05-E5','c06-E17'], ['c05-E6','c06-E16'], ['c04-E12','c06-E5'],
 ['c01-E11','c06-E12','c01-E12','c04-E15'],
 ['c06-E6','c05-E11','c05-E9','c01-E14'],
 ['c01-E13','c05-E10','c06-E10'], ['c01-E15','c06-E8'],
 ['c01-E16','c02-E4','c06-E7'], ['c01-E17','c02-E1','c06-E1','c09-E5','c10-E10'],
 ['c01-E18','c06-E2','c02-E2','c02-E3'], ['c10-E3','c08-E21'],
 ['c08-E17','c10-E7'], ['c09-E10','c09-E19'], ['c07-E8','c08-E3'],
]
# preferred display names for merged clusters
NAMES = {
 'c03-E14': 'Construction of South Carolina/Confederate batteries around Charleston Harbor',
 'c05-E19': 'Investment (quasi-siege) of Fort Sumter',
 'c01-E11': 'Confederate assumption of military command at Charleston (Beauregard)',
 'c06-E6': 'Isolation of Fort Sumter: supplies and mails cut off',
 'c01-E18': 'Surrender and evacuation of Fort Sumter',
 'c13-E10': 'Surrender of Sibley\'s command at Saluria / Indianola',
 'c13-E12': 'Surrender of Reeve\'s command at San Lucas Spring',
 'c12-E2': 'Seizure of San Antonio and surrender of the Department of Texas (Twiggs)',
 'c09-E2': 'Fort Pickens relief expedition (Brown-Meigs-Porter)',
 'c08-E14': 'Reinforcement of Fort Pickens (Vogdes\' company and marines landed)',
 'c10-E8': 'Seizure of Pensacola Navy Yard, Barrancas Barracks, Forts Barrancas and McRee',
 'c13-E4': 'Surrender and abandonment of Fort Chadbourne',
 'c01-E6': 'Seizure of Fort Johnson, S.C.',
 'c07-E9': 'Seizure / formal occupation of Fort Gaines and works on Dauphin Island',
 'c13-E16': 'Concentration and embarkation of U.S. troops from Texas coast',
 'c10-E3': 'Seizure of the sloop Isabella',
 'c08-E17': 'Destruction of the prize bark Alvarado off Fernandina',
 'c09-E10': 'Union suppression of secessionist activity at Key West (habeas corpus suspended)',
 'c07-E8': 'Seizure of fort on Ship Island',
 'c01-E15': 'Second expedition for the relief of Fort Sumter (Fox)',
 'c03-E10': 'First expedition for the relief of Fort Sumter (Star of the West)',
 'c12-E6': 'Seizure of U.S. Pay Department funds at San Antonio',
 'c13-E9': 'Seizure of the steamer Star of the West at Saluria/Indianola',
}
# ---------- operations (synthetic parents) & chapters ----------
CHAP = {'SC':'I','DC':'I','MD':'I','GA':'II','AL':'III','MS':'III','FL':'IV','NC':'V','LA':'VI',
        'TX':'VII','NM':'VII','AR':'VIII','IT':'VIII','OK':'VIII','MO':'VIII','KS':'VIII'}
CHAP_TITLE = {
 'I':'Operations in Charleston Harbor, S.C. (Dec 20, 1860 - Apr 14, 1861)',
 'II':'The secession of Georgia (Jan 3-26, 1861)',
 'III':'The secession of Alabama and Mississippi (Jan 4-20, 1861)',
 'IV':'Operations in Florida (Jan 6 - Aug 31, 1861)',
 'V':'The secession of North Carolina (Jan 9 - May 20, 1861)',
 'VI':'The secession of Louisiana (Jan 10 - Feb 19, 1861)',
 'VII':'Operations in Texas and New Mexico (Feb 1 - Jun 11, 1861)',
 'VIII':'Operations in Arkansas, the Indian Territory, and Missouri (Feb 7 - May 9, 1861)'}
CHUNK_CHAP = {'c01':'I','c02':'I','c03':'I','c04':'I','c05':'I','c06':'I','c07':'II','c08':'IV',
              'c09':'IV','c10':'IV','c11':'V','c12':'VII','c13':'VII','c14':'VII','c15':'VIII'}
OPS = [  # key, name, chapter, state, type
 ('OP-CHS-PRE','Charleston Harbor: pre-secession tensions and arsenal/fort disputes','I','SC'),
 ('OP-CHS-SEIZE','Charleston Harbor: South Carolina seizure of Federal works (Dec 1860 - Jan 1861)','I','SC'),
 ('OP-CHS-SIEGE','Charleston Harbor: investment, relief attempts, bombardment and surrender of Fort Sumter','I','SC'),
 ('OP-GA','Georgia: seizure of Federal forts and arsenals','II','GA'),
 ('OP-ALMS','Alabama and Mississippi: seizure of Federal forts and arsenals','III','AL'),
 ('OP-PNS','Pensacola: seizure of navy yard, defense and reinforcement of Fort Pickens','IV','FL'),
 ('OP-FL','Florida: seizures and Union occupation of the Keys and Atlantic coast','IV','FL'),
 ('OP-NC','North Carolina: seizure of Federal forts and arsenal','V','NC'),
 ('OP-LA','Louisiana: seizure of Federal forts, arsenal, mint and offices','VI','LA'),
 ('OP-TX','Texas: surrender of the Department of Texas, evacuation and capture of U.S. troops','VII','TX'),
 ('OP-NM','New Mexico: frontier operations and withdrawal','VII','NM'),
 ('OP-ARK','Arkansas, Indian Territory and Missouri: seizures and Union withdrawal','VIII','AR'),
]
def op_for(state, chap, ds, etype, rep=None):
    if chap == 'I':
        if ds and ds < '1860-12-20': return 'OP-CHS-PRE'
        if ds and ds <= '1861-01-02' and rep not in ('c03-E14','c03-E10','c05-E19','c04-E2') and etype in ('seizure','occupation','other','evacuation'): return 'OP-CHS-SEIZE'
        return 'OP-CHS-SIEGE'
    return {'II':'OP-GA','III':'OP-ALMS','V':'OP-NC','VI':'OP-LA','VIII':'OP-ARK'}.get(chap) or \
        ({'TX':'OP-TX','NM':'OP-NM'}.get(state, 'OP-TX') if chap=='VII' else None) or \
        ('OP-FL' if chap=='IV' else None)

PENSACOLA_LOCS = None
# explicit parent links between real events (child_rep -> parent_rep), reps are first id in cluster or singleton
PARENT = {
 'c01-E9':'c03-E10', 'c01-E15':'c05-E1', 'c01-E18':'c01-E17', 'c01-E22':'c01-E18', 'c01-E19':'c01-E17',
 'c01-E23':'c01-E17', 'c01-E20':'c01-E15', 'c01-E21':'c01-E15', 'c05-E14':'c06-E6', 'c04-E3':'c01-E10',
 'c08-E7':'c10-E8', 'c12-E1':'c12-E2', 'c12-E7':'c12-E2', 'c13-E11':'c13-E10', 'c13-E17':'c13-E10',
 'c13-E9':'c13-E16', 'c13-E10':'c13-E16', 'c12-E26':'c12-E2', 'c15-E5':'c15-E16', 'c15-E7':'c15-E16',
 'c15-E15':'c15-E16', 'c08-E14':'c08-E13', 'c09-E4':'c09-E2', 'c09-E21':'c09-E2', 'c08-E17':'c08-E26',
 'c06-E14':None,
}
DATE_OVR = {
 'c13-E10': ('1861-04-17','1861-04-25','c09-E23 dated May 3 is the date of the Union report of the event, not the action; Sibley surrendered Apr 25 after Van Dorn arrived Apr 17-23.'),
}
PNS_HINT = ['pickens','pensacola','barrancas','mcree','santa rosa','powhatan','bragg']

# ---------- build ----------
rep_of = {}
for cl in CLUSTERS:
    for x in cl:
        assert x in allev, x
        rep_of[x] = cl[0]
for k in allev:
    rep_of.setdefault(k, k)
groups = collections.OrderedDict()
def dkey(k):
    e = allev[k]; return (e['date_start'] or '9999', e['date_end'] or '', k)
for k in sorted(allev, key=dkey):
    groups.setdefault(rep_of[k], []).append(k)

conf_rank = {'high':3,'medium':2,'low':1,None:0}
conflicts = []
def srcs(e): return e.get('src') or []
def src_label(k):
    s = srcs(allev[k]);
    return f"{k} (pdf {s[0]['pdf_page']}, {s[0].get('doc_local_id')})" if s else k

def full_date(x): return bool(x) and len(x) == 10
def pick(field, members, getter, eid, numeric=False, prefer=None):
    vals = [(getter(allev[m]), m) for m in members]
    vals = [(v, m) for v, m in vals if v not in (None, '', [])]
    if not vals: return None
    if prefer: chosen, cm = prefer(vals)
    else:
        cnt = collections.Counter(json.dumps(v, sort_keys=True) for v, _ in vals)
        best = max(vals, key=lambda vm: (cnt[json.dumps(vm[0], sort_keys=True)], conf_rank.get(allev[vm[1]].get('confidence')), len(srcs(allev[vm[1]]))))
        chosen, cm = best
    for v, m in vals:
        if json.dumps(v, sort_keys=True) != json.dumps(chosen, sort_keys=True):
            conflicts.append(dict(entity_type='event', entity_id=eid, field=field, value_a=chosen, source_a=src_label(cm),
                                  value_b=v, source_b=src_label(m), resolution=chosen, rationale=None))
    return chosen

def nside(v, ds, st):
    if not v: return v
    if '->' in v: v = v.split('->')[-1]
    if '/' in v:
        parts = v.split('/')
        if ds and ds >= '1861-03-01' and 'CSA' in parts: return 'CSA'
        st_parts = [x for x in parts if x.startswith('STATE')]
        return st_parts[0] if st_parts else parts[0]
    return v
def side_of(e, comm_ids):
    s = collections.Counter(nside(PSIDE.get(p), e.get('date_start'), e.get('state')) for p in comm_ids if PSIDE.get(p) and PSIDE.get(p) not in ('USA','CIVILIAN','UNKNOWN'))
    if s: return s.most_common(1)[0][0]
    st = e.get('state'); ds = e.get('date_start') or ''
    nm = (e.get('name_normalized') or '')
    if 'Choctaw' in nm: return 'OTHER:Choctaw Nation'
    if 'Gale' in nm: return None
    if any(w in nm for w in ('Indian','Apache','Comanche')): return 'OTHER:Indian nations'
    if any(w in nm for w in ('miners','Mesilla','Loring')): return 'OTHER:secessionist civilians (NM)'
    if st in ('DC','VA','MD','KS','NM','IT','OK'): return 'CSA' if ds >= '1861-03-01' else 'UNKNOWN'
    if ds >= '1861-03-01' and st in ('SC','GA','AL','MS','FL','LA'): return 'CSA'
    return f'STATE-{st}' if st else 'UNKNOWN'

events, eid_of_rep, crosswalk = [], {}, {}
# synthetic ops first ids
op_ids = {}
n = 0
def newid():
    global n; n += 1; return f'EVT-{n:04d}'
for key, name, chap, st in OPS:
    op_ids[key] = newid()
for rep in groups:
    eid_of_rep[rep] = newid()
    for m in groups[rep]: crosswalk[m] = eid_of_rep[rep]

def dur(a, b):
    try:
        return (datetime.date.fromisoformat(b) - datetime.date.fromisoformat(a)).days + 1
    except Exception: return None

phases, participants = [], []
for rep, mem in groups.items():
    eid = eid_of_rep[rep]; E = [allev[m] for m in mem]
    first = allev[rep]
    def earliest(vals):
        full = [vm for vm in vals if full_date(vm[0])] or vals
        return min(full, key=lambda vm: vm[0])
    def latest(vals):
        full = [vm for vm in vals if full_date(vm[0])] or vals
        return max(full, key=lambda vm: vm[0])
    ds = pick('date_start', mem, lambda e: e['date_start'], eid, prefer=earliest)
    de = pick('date_end', mem, lambda e: e['date_end'], eid, prefer=latest) or ds
    for c in conflicts[-10:]:
        if c['entity_id']==eid and c['field'] in ('date_start','date_end') and c['rationale'] is None:
            c['rationale'] = 'Merged multi-source event: span set to earliest start / latest end among fully dated reports; differing value reflects narrower report scope or reporting date.'
    if rep in DATE_OVR:
        a, b, why = DATE_OVR[rep]
        conflicts.append(dict(entity_type='event', entity_id=eid, field='date_span', value_a=f'{a}..{b}', source_a='curated', value_b=f'{ds}..{de}', source_b='union of member spans', resolution=f'{a}..{b}', rationale=why))
        ds, de = a, b
    if ds and de and full_date(ds) and full_date(de) and de < ds: de = ds
    prec = 'day' if full_date(ds) else (pick('date_precision', mem, lambda e: e['date_precision'], eid) or 'approx')
    names = []
    for e in E:
        for nm in [e['name_normalized']] + (e.get('name_variants') or []):
            if nm and nm not in names: names.append(nm)
    name = NAMES.get(rep) or max(E, key=lambda e: (conf_rank.get(e.get('confidence')), len(srcs(e))))['name_normalized']
    etype = pick('event_type', mem, lambda e: e['event_type'], eid)
    cat = pick('category', mem, lambda e: e.get('category'), eid)
    state = pick('state', mem, lambda e: e.get('state'), eid)
    locs = []
    for e in E:
        for l in e.get('location_local_ids') or []:
            c = lx(l)
            if c and c not in locs: locs.append(c)
    # primary location: most frequently cited across members
    lc = collections.Counter(lx(e['location_local_ids'][0]) for e in E if e.get('location_local_ids'))
    prim = lc.most_common(1)[0][0] if lc else (locs[0] if locs else None)
    if state is None and prim and LOCS.get(prim, {}).get('state_1861'):
        state = LOCS[prim]['state_1861']
        state = {'North Carolina':'NC','South Carolina':'SC','Florida':'FL','Texas':'TX','Virginia':'VA','Louisiana':'LA','Alabama':'AL','Georgia':'GA','Mississippi':'MS'}.get(state, state)
    usa_c, opp_c = [], []
    for e in E:
        for p in e.get('usa_commanders') or []:
            c = px(p); c and c not in usa_c and usa_c.append(c)
        for p in e.get('opp_commanders') or []:
            c = px(p); c and c not in opp_c and opp_c.append(c)
    chap = CHAP.get(state) or CHUNK_CHAP[first['_chunk']]
    if state in ('VA',None) : chap = CHUNK_CHAP[first['_chunk']]
    opp_side = side_of(first, opp_c)
    opp_side = nside(opp_side, ds, state)
    cas = {}
    for f in ['usa_killed','usa_wounded','usa_missing_captured','opp_killed','opp_wounded','opp_missing_captured']:
        cas[f] = pick(f, mem, lambda e, f=f: (e.get('casualties') or {}).get(f), eid)
        for c in conflicts:
            if c['entity_id']==eid and c['field']==f and c['rationale'] is None:
                c['rationale'] = 'Casualty figures differ between accounts (often Union vs Confederate reporting); chosen value is the most frequently reported / highest-confidence figure.'
    us = pick('usa_strength', mem, lambda e: e.get('usa_strength'), eid)
    os_ = pick('opp_strength', mem, lambda e: e.get('opp_strength'), eid)
    for c in conflicts:
        if c['entity_id']==eid and c['rationale'] is None:
            c['rationale'] = 'Values differ between source reports; chosen value is the most frequently reported / highest-confidence (verified) report.'
    def mtext(field):
        out = []
        for e in E:
            v = e.get(field) if field != 'cas_notes' else (e.get('casualties') or {}).get('notes')
            if v and v not in out: out.append(v)
        return ' || '.join(out) or None
    srcl, seen = [], set()
    for e in E:
        for s in srcs(e):
            k = (s.get('pdf_page'), s.get('doc_local_id'))
            if k not in seen: seen.add(k); srcl.append(s)
    docs = {s.get('doc_local_id') for s in srcl}
    confs = [conf_rank.get(e.get('confidence')) for e in E]
    conf = 'high' if (max(confs) == 3 and len(mem) > 1) or min(confs) == 3 else ('medium' if max(confs) >= 2 else 'low')
    ev = dict(event_id=eid, name_normalized=name, name_variants=[x for x in names if x != name], event_type=etype, category=cat,
              chapter=chap, chapter_title=CHAP_TITLE.get(chap), campaign=CHAP_TITLE.get(chap), parent_event_id=None,
              date_start=ds, date_end=de, duration_days=dur(ds, de) if ds and de else None, date_precision=prec,
              time_notes=mtext('time_notes'), primary_loc_id=prim, location_ids=locs, state=state,
              usa_commander_ids=usa_c, opp_commander_ids=opp_c, opp_side=opp_side,
              usa_strength=us, usa_strength_basis=mtext('usa_strength_basis'), opp_strength=os_, opp_strength_basis=mtext('opp_strength_basis'),
              **cas, casualty_notes=mtext('cas_notes'), result=mtext('result'),
              outcome_side=pick('outcome_side', mem, lambda e: e.get('outcome_side'), eid),
              terms_of_surrender=mtext('terms_of_surrender'), summary=mtext('summary'),
              source_count=len(docs), source_chunks=sorted({e['_chunk'] for e in E}), merged_local_ids=mem,
              src=srcl, confidence=conf)
    if any(e.get('verification') for e in E): ev['verification'] = sorted({str(e.get('verification')) for e in E if e.get('verification')})
    # parent
    if rep in PARENT and PARENT[rep]: ev['parent_event_id'] = eid_of_rep[rep_of[PARENT[rep]]]
    else:
        op = op_for(state, chap, ds, etype, rep)
        if chap == 'IV':
            txt = (name + ' ' + ' '.join(LOCS.get(l, {}).get('name_normalized', '') for l in locs)).lower()
            op = 'OP-PNS' if any(h in txt for h in PNS_HINT) else 'OP-FL'
        if chap == 'I' and rep not in ('c05-E19',) and ds and ds >= '1860-12-27' and ds <= '1861-04-10' and op == 'OP-CHS-SIEGE':
            pass
        ev['parent_event_id'] = op_ids.get(op)
    events.append(ev)
    # phases (dedupe on date+description prefix)
    seenp = set(); ph = []
    for e in E:
        for p in e.get('phases') or []:
            k = (p.get('date'), (p.get('description') or '')[:40].lower())
            if k in seenp: continue
            seenp.add(k); ph.append(p)
    ph.sort(key=lambda p: ((p.get('date') or '9999'), str(p.get('time') or '')))
    for i, p in enumerate(ph, 1):
        phases.append(dict(event_id=eid, phase_no=i, date=p.get('date'), time=p.get('time'), description=p.get('description'), src=p.get('src') or []))
    # participants
    seenpt = set()
    def addp(side, unit=None, person=None, role=None, src=None, strength=None):
        k = (side, unit, person, role)
        if k in seenpt: return
        seenpt.add(k); participants.append(dict(event_id=eid, side=side, unit_id=unit, person_id=person, role=role, strength=strength, src=src or []))
    for e in E:
        for u in e.get('usa_units') or []:
            c = ux(u); c and addp('USA', unit=c, role='unit_engaged', src=srcs(e)[:2])
        for u in e.get('opp_units') or []:
            c = ux(u); c and addp(opp_side, unit=c, role='unit_engaged', src=srcs(e)[:2])
        for p in e.get('usa_commanders') or []:
            c = px(p); c and addp('USA', person=c, role='commander', src=srcs(e)[:2])
        for p in e.get('opp_commanders') or []:
            c = px(p); c and addp(nside(PSIDE.get(c), ds, state) if PSIDE.get(c) not in (None,'UNKNOWN','CIVILIAN') else opp_side, person=c, role='commander', src=srcs(e)[:2])
    if len(E) == 1 and us is not None:
        pass

# synthetic op rows
opev = []
for key, name, chap, st in OPS:
    oid = op_ids[key]
    kids = [e for e in events if e['parent_event_id'] == oid]
    # include grandchildren dates
    def desc(eid):
        out = []
        for e in events:
            if e['parent_event_id'] == eid: out.append(e); out += desc(e['event_id'])
        return out
    D = desc(oid)
    dss = [e['date_start'] for e in D if e['date_start'] and full_date(e['date_start'])]
    des = [e['date_end'] for e in D if e['date_end'] and full_date(e['date_end'])]
    locs = []
    for e in D:
        for l in e['location_ids']:
            if l not in locs: locs.append(l)
    opev.append(dict(event_id=oid, name_normalized=name, name_variants=[], event_type='operation', category='operation',
        chapter=chap, chapter_title=CHAP_TITLE[chap], campaign=CHAP_TITLE[chap], parent_event_id=None,
        date_start=min(dss) if dss else None, date_end=max(des) if des else None,
        duration_days=dur(min(dss), max(des)) if dss and des else None, date_precision='day',
        time_notes=None, primary_loc_id=(collections.Counter(e['primary_loc_id'] for e in D if e['primary_loc_id']).most_common(1) or [[None]])[0][0],
        location_ids=locs, state=st, usa_commander_ids=[], opp_commander_ids=[], opp_side=None,
        usa_strength=None, usa_strength_basis=None, opp_strength=None, opp_strength_basis=None,
        usa_killed=None, usa_wounded=None, usa_missing_captured=None, opp_killed=None, opp_wounded=None, opp_missing_captured=None,
        casualty_notes=None, result=None, outcome_side=None, terms_of_surrender=None,
        summary=f'Synthetic grouping (operation level) of {len(D)} events; dates derived from children.',
        source_count=0, source_chunks=[], merged_local_ids=[], src=[], confidence='medium', n_child_events=len(kids)))
events = opev + events

# ---------- documents ----------
def norm(s): return re.sub(r'[^a-z]', '', (s or '').lower())
docs, doc_x, dkeymap = [], {}, {}
dn = 0
for c, d in chunks.items():
    for doc in d['documents']:
        k = (doc.get('pdf_page_start'), norm(doc.get('author_raw'))[:12], doc.get('date_written'), norm(doc.get('title_or_heading'))[:20])
        if k in dkeymap and k[0] is not None:
            did = dkeymap[k]; doc_x[doc['doc_local_id']] = did
            D = docs[int(did[4:]) - 1]; D['merged_local_ids'].append(doc['doc_local_id'])
            for r in doc.get('related_event_local_ids') or []:
                e = crosswalk.get(r); e and e not in D['related_event_ids'] and D['related_event_ids'].append(e)
            continue
        dn += 1; did = f'DOC-{dn:04d}'; dkeymap[k] = did; doc_x[doc['doc_local_id']] = did
        D = {kk: v for kk, v in doc.items() if kk not in ('related_event_local_ids',)}
        D = dict(doc_id=did, **D)
        D['author_person_id'] = px(doc.get('author_local_id'))
        D['recipient_person_id'] = px(doc.get('recipient_local_id'))
        D['chunk'] = c; D['chapter'] = CHUNK_CHAP[c]
        D['related_event_ids'] = []
        for r in doc.get('related_event_local_ids') or []:
            e = crosswalk.get(r); e and e not in D['related_event_ids'] and D['related_event_ids'].append(e)
        D['merged_local_ids'] = [doc['doc_local_id']]
        docs.append(D)
for D in docs:
    if D.get('enclosure_of'): D['enclosure_of_doc_id'] = doc_x.get(D['enclosure_of'])
# docs referenced by event src -> add backlinks
for ev in events:
    for s in ev['src']:
        if not isinstance(s, dict): continue
        did = doc_x.get(s.get('doc_local_id'))
        if did:
            s['doc_id'] = did
            D = docs[int(did[4:]) - 1]
            if ev['event_id'] not in D['related_event_ids']: D['related_event_ids'].append(ev['event_id'])
for ph in phases + participants:
    for s in ph['src']:
        if isinstance(s, dict) and s.get('doc_local_id') in doc_x: s['doc_id'] = doc_x[s['doc_local_id']]

def fix_src(row):
    if isinstance(row.get('src'), dict): row['src'] = [row['src']]
    if isinstance(row.get('src'), str): row['src'] = [{'raw': row['src']}]
    for s in row.get('src') or []:
        if isinstance(s, dict) and s.get('doc_local_id') in doc_x: s['doc_id'] = doc_x[s['doc_local_id']]
    return row

# ---------- materiel, casualties, orders, negotiations ----------
materiel, named, orders, negs = [], [], [], []
for c, d in chunks.items():
    for m in d.get('materiel') or []:
        r = dict(m); r['event_id'] = crosswalk.get(m.get('event_local_id')); r['loc_id'] = lx(m.get('location_local_id')); r['chunk'] = c
        materiel.append(fix_src(r))
    for m in d.get('named_casualties') or []:
        r = dict(m); r['person_id'] = px(m.get('person_local_id')); r['event_id'] = crosswalk.get(m.get('event_local_id')); r['chunk'] = c
        named.append(fix_src(r))
    for o in d.get('orders') or []:
        r = dict(o); r['doc_id'] = doc_x.get(o.get('doc_local_id')); r['issued_by_person_id'] = px(o.get('issued_by_local_id'))
        r['issued_to_person_id'] = px(o.get('issued_to_local_id')) or None
        if not r['issued_to_person_id'] and ux(o.get('issued_to_local_id')): r['issued_to_unit_id'] = ux(o.get('issued_to_local_id'))
        r['chunk'] = c; orders.append(fix_src(r))
    for g in d.get('negotiations') or []:
        r = dict(g); r['party_person_ids'] = [x for x in (px(p) for p in g.get('parties_local_ids') or []) if x]; r['chunk'] = c
        negs.append(fix_src(r))
# dedupe materiel: same event, item_type, quantity, model, side_losing
def dedupe(rows, keyf, label):
    out, idx = [], {}
    for r in rows:
        k = keyf(r)
        if k in idx:
            o = out[idx[k]]; o.setdefault('merged_from', []).append(r.get('chunk'))
            for s in r.get('src') or []:
                if s not in o['src']: o['src'].append(s)
            continue
        idx[k] = len(out); out.append(r)
    return out
materiel = dedupe(materiel, lambda r: (r['event_id'] or id(r), r.get('item_type'), r.get('quantity'), norm(r.get('model_caliber'))[:15], r.get('side_losing')), 'm')
for i, r in enumerate(materiel, 1): r['materiel_id'] = f'MAT-{i:04d}'
named = dedupe(named, lambda r: (r['person_id'] or norm(r.get('name_raw')), r['event_id'], r.get('type')), 'n')
for i, r in enumerate(named, 1): r['casualty_id'] = f'CAS-{i:04d}'
orders = dedupe(orders, lambda r: (r['doc_id'] or id(r), r.get('issued_by_person_id'), r.get('date_issued')), 'o')
for i, r in enumerate(orders, 1): r['order_id'] = f'ORD-{i:04d}'
# negotiations: canonical by overlapping parties + date
def toks(s): return set(re.findall(r'[a-z]{4,}', (s or '').lower()))
canon = []
for r in sorted(negs, key=lambda r: (r.get('date_start') or '9999')):
    hit = None
    for cn in canon:
        same_date = r.get('date_start') and cn['date_start'] == r.get('date_start')
        pov = len(set(r['party_person_ids']) & set(cn['party_person_ids']))
        tov = len(toks(r.get('title')) & toks(cn['title'])) / max(1, min(len(toks(r.get('title'))), len(toks(cn['title']))))
        if (same_date and (pov >= 1 or tov >= 0.5)) or (pov >= 2 and tov >= 0.4):
            hit = cn; break
    if hit:
        hit['merged_local_ids'].append(r['local_id']); hit['party_person_ids'] = sorted(set(hit['party_person_ids']) | set(r['party_person_ids']))
        for s in r.get('src') or []:
            if s not in hit['src']: hit['src'].append(s)
        if r.get('date_end') and (not hit.get('date_end') or r['date_end'] > hit['date_end']): hit['date_end'] = r['date_end']
        if r.get('outcome') and r['outcome'] not in (hit.get('outcome') or ''): hit['outcome'] = (hit.get('outcome') or '') + ' || ' + r['outcome']
        continue
    r = dict(r); r['merged_local_ids'] = [r['local_id']]; canon.append(r)
for i, r in enumerate(canon, 1): r['negotiation_id'] = f'NEG-{i:04d}'
# link negotiations to events by date overlap + location/person
for r in canon:
    best = None
    for ev in events:
        if ev['event_type'] not in ('demand_for_surrender','surrender','truce','other') or not ev['date_start']: continue
        if r.get('date_start') and ev['date_start'][:10] <= (r.get('date_start') or '') <= (ev['date_end'] or ev['date_start']):
            if set(r['party_person_ids']) & set(ev['usa_commander_ids'] + ev['opp_commander_ids']):
                best = ev['event_id']; break
    r['related_event_id'] = best

# carry over chunk-level event conflicts (mapped)
for c, d in chunks.items():
    for x in d['conflicts']:
        if x.get('table') == 'events' and x.get('field') not in ('name_normalized','summary','name_variants'):
            conflicts.append(dict(entity_type='event', entity_id=crosswalk.get(x['local_id']), field=x['field'], value_a=x.get('value_a'),
                source_a=f"{x['local_id']} extraction A (pdf {x.get('pdf_page')})", value_b=x.get('value_b'),
                source_b=f"{x['local_id']} extraction B (pdf {x.get('pdf_page')})", resolution=x.get('resolved_value'),
                rationale='double-extraction disagreement within chunk: ' + str(x.get('rationale'))))

# Known substantive historical reconciliations (manual notes)
MANUAL = [
 ('c01-E6','date_start','1861-01-02','c01-E6 (OR chapter summary / Anderson)','1860-12-29','c03-E8 (SC correspondence pdf 137)','date_start 1860-12-29, date_end 1861-01-02',
  'SC correspondence reports Fort Johnson occupied Dec 29; OR summary of principal events lists Jan 2. Kept as single event spanning both; earliest occupation date retained as date_start.'),
 ('c10-E3','location','Mobile, Ala. (LOC from c10)','c10-E3','Pensacola (presumed)','c08-E21 summary only, low confidence','Mobile','c08 location was presumed from chapter summary (low); c10 cites Bragg-requested seizure at Mobile. Date Mar 20 vs Mar 21 recorded separately.'),
 ('c01-E17','usa_wounded','5 (Foster: sergeant + 3 men + employee Swearer)','Foster report','0 seriously ("no one seriously injured")','Anderson report','see casualty_notes','Union accounts disagree on degree; Confederates (Beauregard, Ripley) report 4 slightly wounded, Foster says 1 in floating battery.'),
 ('c01-E22','casualties','1 killed, 1 mortally, 4 severely wounded (Foster)','Foster report','1 killed, 2 seriously, 3 slightly wounded (Anderson)','Anderson report','Foster figures noted; both recorded','Salute explosion Apr 14 casualty breakdown differs between Union officers.'),
]
for rep, f, a, sa, b, sb, res, rat in MANUAL:
    conflicts.append(dict(entity_type='event', entity_id=crosswalk[rep], field=f, value_a=a, source_a=sa, value_b=b, source_b=sb, resolution=res, rationale=rat))

out = dict(meta=dict(generated=str(datetime.date.today()), n_chunk_events=len(allev), n_events=len(events), n_operations=len(opev),
                    method='Manual cluster review of all chunk events (by date, place, type, participants) + automated field reconciliation; synthetic operation-level parents per chapter region.'),
           events=events, event_phases=phases, event_participants=participants, materiel=materiel, named_casualties=named,
           negotiations=canon, orders=orders, documents=docs, conflicts=conflicts,
           crosswalk=dict(events=crosswalk, docs=doc_x, **{k: v for k, v in crosswalk.items()}))
json.dump(out, open(f'{W}/resolved/events.json', 'w'), indent=1, default=str)
print({k: len(v) for k, v in out.items() if isinstance(v, list)})
