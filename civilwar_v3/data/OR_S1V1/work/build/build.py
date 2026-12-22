#!/usr/bin/env python3
"""Build final CSV / SQLite / XLSX deliverables from work/resolved/*.json."""
import json, re, csv, os, sqlite3, collections
BASE = '/Users/parthp/Downloads/OR_S1V1'
R = BASE + '/work/resolved/'
OUT = BASE + '/csv/'
REP = BASE + '/reports/'
def L(n): return json.load(open(R + n + '.json'))
P, U, LOC, NV, EV, MV = L('persons'), L('units'), L('locations'), L('naval'), L('events'), L('movements')

LOCAL = re.compile(r'^c\d+-[A-Za-z]+\d+[a-z]?$')
xw = {'P': P['crosswalk'], 'U': U['crosswalk'], 'L': LOC['crosswalk'], 'V': NV['crosswalk'],
      'E': EV['crosswalk']['events'], 'D': EV['crosswalk']['docs']}
def kind(lid):
    t = re.sub(r'\d+[a-z]?$', '', lid.split('-', 1)[1])
    return {'BP': 'P', 'BE': 'E', 'Da': 'D', 'D': 'D'}.get(t, t)
unresolved = []
def res(lid, table, rowid, field):
    if lid is None or lid == '': return None
    if not isinstance(lid, str) or not LOCAL.match(lid): return lid  # already canonical / free text
    k = kind(lid)
    c = xw.get(k, {}).get(lid)
    if c is None:
        unresolved.append(dict(table=table, row_id=rowid, field=field, local_id=lid, ref_kind=k, reason='no crosswalk entry'))
    return c

# ---------- tables ----------
T = collections.OrderedDict()
T['documents'] = EV['documents']; T['persons'] = P['persons']; T['person_service'] = P['person_service']
T['defections'] = P['defections']; T['assignments'] = MV['assignments']; T['units'] = U['units']
T['unit_commanders'] = U['unit_commanders']; T['strength_returns'] = U['strength_returns']
T['locations'] = LOC['locations']; T['events'] = EV['events']; T['event_phases'] = EV['event_phases']
T['event_participants'] = EV['event_participants']; T['materiel'] = EV['materiel']
T['named_casualties'] = EV['named_casualties']; T['negotiations'] = EV['negotiations']; T['orders'] = EV['orders']
T['movements'] = MV['movements']; T['vessels'] = NV['vessels']; T['naval_events'] = NV['naval_events']
T['vessel_movements'] = NV['vessel_movements']; T['naval_facilities'] = NV['naval_facilities']
T['conflicts'] = EV['conflicts']

# add surrogate ids where missing
def addid(t, col, pfx):
    for i, r in enumerate(T[t], 1): r.setdefault(col, f'{pfx}-{i:04d}'); r.pop(col, None) if False else None
for t, col, pfx in [('person_service', 'service_id', 'PSV'), ('defections', 'defection_id', 'DEF'), ('assignments', 'assignment_id', 'ASG'),
                    ('unit_commanders', 'unit_commander_id', 'UCM'), ('strength_returns', 'strength_return_id', 'STR'),
                    ('event_phases', 'phase_id', 'PHS'), ('event_participants', 'participant_id', 'EPT'),
                    ('orders', 'order_id', 'ORD'), ('conflicts', 'conflict_id', 'CNF')]:
    T[t] = [dict([(col, r.get(col) or f'{pfx}-{i:04d}')] + [(k, v) for k, v in r.items() if k != col]) for i, r in enumerate(T[t], 1)]

PK = {'documents': 'doc_id', 'persons': 'person_id', 'person_service': 'service_id', 'defections': 'defection_id',
      'assignments': 'assignment_id', 'units': 'unit_id', 'unit_commanders': 'unit_commander_id',
      'strength_returns': 'strength_return_id', 'locations': 'loc_id', 'events': 'event_id', 'event_phases': 'phase_id',
      'event_participants': 'participant_id', 'materiel': 'materiel_id', 'named_casualties': 'casualty_id',
      'negotiations': 'negotiation_id', 'orders': 'order_id', 'movements': 'movement_id', 'vessels': 'vessel_id',
      'naval_events': 'naval_event_id', 'vessel_movements': 'vessel_movement_id',
      'naval_facilities': 'naval_facility_event_id', 'conflicts': 'conflict_id', 'merge_log': 'merge_id'}

# local ref field -> canonical field
REF = {
 'person_service': {'unit_local_id': 'unit_id'},
 'unit_commanders': {'person_local_id': 'person_id'},
 'strength_returns': {'loc_local_id': 'loc_id', 'unit_local_id': 'unit_id'},
 'documents': {'author_local_id': 'author_person_id', 'recipient_local_id': 'recipient_person_id',
               'enclosure_of': 'enclosure_of_doc_id', 'co_author_local_ids': 'co_author_person_ids',
               'co_recipient_local_ids': 'co_recipient_person_ids'},
 'materiel': {'event_local_id': 'event_id', 'location_local_id': 'loc_id'},
 'named_casualties': {'event_local_id': 'event_id', 'person_local_id': 'person_id'},
 'negotiations': {'parties_local_ids': 'party_person_ids'},
 'orders': {'doc_local_id': 'doc_id', 'issued_by_local_id': 'issued_by_person_id', 'issued_to_local_id': 'issued_to_person_id'},
 'movements': {'order_doc_local_ids': 'order_doc_ids'},
 'naval_events': {'linked_event_local_ids': 'linked_event_ids', 'location_local_ids': 'location_ids'},
 'naval_facilities': {'location_local_id': 'loc_id'},
 'vessel_movements': {'from_local_ids': 'from_loc_ids', 'to_local_ids': 'to_loc_ids', 'local_unit_ids': 'unit_ids',
                      'orders_doc_local_id': 'orders_doc_id', 'vessel_local_id': 'vessel_id'},
 'vessels': {'commanders_local_person_ids': 'commander_person_ids'},
}
# provenance columns: keep chunk-local ids as audit trail (renamed with prov_ prefix semantics documented)
PROV = {'local_ids', 'merged_local_ids', 'member_local_ids', 'local_id', 'local_unit', 'doc_local_id', 'merged', 'name_variants_merge'}

def dedup(xs):
    o = []
    for x in xs:
        if x is not None and x not in o: o.append(x)
    return o

for t, m in REF.items():
    for r in T[t]:
        rid = r.get(PK[t])
        for lf, cf in m.items():
            if lf not in r: continue
            v = r.pop(lf)
            if t == 'orders' and lf == 'doc_local_id': r['doc_local_id'] = v  # provenance too
            if t == 'orders' and lf == 'issued_to_local_id' and isinstance(v, str) and LOCAL.match(v) and kind(v) == 'U':
                r['issued_to_unit_id'] = r.get('issued_to_unit_id') or res(v, t, rid, lf); continue
            if isinstance(v, list):
                new = dedup(res(x, t, rid, lf) for x in v)
                old = r.get(cf) or []
                r[cf] = dedup(list(old) + new) if isinstance(old, list) else old
            else:
                if not r.get(cf): r[cf] = res(v, t, rid, lf)
# vessel commander spans
for r in T['vessels']:
    sp = []
    for s in r.pop('commander_spans', []) or []:
        pid = res(s.get('person_local_id'), 'vessels', r['vessel_id'], 'commander_spans')
        e = f"{pid}:{s.get('from') or ''}..{s.get('to') or ''}"
        if e not in sp: sp.append(e)
    r['commander_spans'] = sp
# unit_station_timeline exploded
ust = []
for u in MV['unit_station_timeline']:
    for i, s in enumerate(u['stations'], 1):
        ust.append(dict(station_id=f"{u['unit_id']}-S{i:02d}", unit_id=u['unit_id'], designation=u['designation'], side=u['side'],
                        seq=i, loc_id=s.get('loc_id'), loc_name=s.get('loc_name'), lat=s.get('lat'), lon=s.get('lon'),
                        date_from=s.get('date_from'), date_to=s.get('date_to'), basis=s.get('basis'),
                        movement_refs=s.get('refs'), src=s.get('src')))
T['unit_station_timeline'] = ust; PK['unit_station_timeline'] = 'station_id'
# movement flags -> column
fl = collections.defaultdict(list)
for f in MV['flags']:
    for m in ([f['movement_id']] if f.get('movement_id') else [f['ref']] if f.get('ref') else (f.get('refs') or [])):
        if f['type'] not in fl[m]: fl[m].append(f['type'])
for r in T['movements']: r['qa_flags'] = fl.get(r['movement_id'], [])
# merge_log combined
ml = []
for r in P['merge_log']: ml.append(dict(entity_type='person', canonical_id=r['person_id'], canonical_name=r['name'], merged_local_ids=r['merged_local_ids'], basis=r['rationale'], confidence=None))
for r in U['merge_log']: ml.append(dict(entity_type='unit', canonical_id=r['unit_id'], canonical_name=r['canonical'], merged_local_ids=r['merged_local_ids'], basis=r['basis'], confidence=r.get('confidence')))
for r in LOC['merge_log']: ml.append(dict(entity_type='location', canonical_id=r.get('loc_id'), canonical_name='; '.join(r.get('names') or []) or None, merged_local_ids=r.get('merged_local_ids') or [], basis=r.get('reason') or r.get('note'), confidence=None))
for r in NV['merge_log']: ml.append(dict(entity_type=r['type'].replace('_merge',''), canonical_id=r.get('into'), canonical_name=r.get('name'), merged_local_ids=r.get('merged') or [], basis=r['type'] + (' key=' + '|'.join(map(str, r['key'])) if r.get('key') else '') + (' dates_reported=' + '|'.join(r['dates_reported']) if r.get('dates_reported') else ''), confidence=None))
for r in EV['events']:
    if len(r.get('merged_local_ids') or []) > 1: ml.append(dict(entity_type='event', canonical_id=r['event_id'], canonical_name=r['name_normalized'], merged_local_ids=r['merged_local_ids'], basis='event cluster review', confidence=r.get('confidence')))
for r in EV['documents']:
    if len(r.get('merged_local_ids') or []) > 1: ml.append(dict(entity_type='document', canonical_id=r['doc_id'], canonical_name=r.get('title_or_heading'), merged_local_ids=r['merged_local_ids'], basis='duplicate doc across chunk overlap', confidence=None))
for i, r in enumerate(ml, 1): r['merge_id'] = f'MRG-{i:04d}'
T['merge_log'] = [dict([('merge_id', r['merge_id'])] + [(k, v) for k, v in r.items() if k != 'merge_id']) for r in ml]

# ---------- FK validation of canonical ids ----------
ids = {t: {r[PK[t]] for r in T[t]} for t in T}
FK = {  # table: {col: target_table}
 'documents': {'author_person_id': 'persons', 'recipient_person_id': 'persons', 'enclosure_of_doc_id': 'documents', 'co_author_person_ids': 'persons', 'co_recipient_person_ids': 'persons', 'related_event_ids': 'events'},
 'person_service': {'person_id': 'persons', 'unit_id': 'units'},
 'defections': {'person_id': 'persons'},
 'assignments': {'person_id': 'persons', 'unit_id': 'units'},
 'units': {'parent_unit_id': 'units'},
 'unit_commanders': {'unit_id': 'units', 'person_id': 'persons'},
 'strength_returns': {'unit_id': 'units', 'loc_id': 'locations'},
 'locations': {'parent_loc_id': 'locations'},
 'events': {'parent_event_id': 'events', 'primary_loc_id': 'locations', 'location_ids': 'locations', 'usa_commander_ids': 'persons', 'opp_commander_ids': 'persons'},
 'event_phases': {'event_id': 'events'},
 'event_participants': {'event_id': 'events', 'person_id': 'persons', 'unit_id': 'units'},
 'materiel': {'event_id': 'events', 'loc_id': 'locations'},
 'named_casualties': {'event_id': 'events', 'person_id': 'persons'},
 'negotiations': {'party_person_ids': 'persons', 'related_event_id': 'events'},
 'orders': {'doc_id': 'documents', 'issued_by_person_id': 'persons', 'issued_to_person_id': 'persons', 'issued_to_unit_id': 'units'},
 'movements': {'unit_id': 'units', 'person_id': 'persons', 'vessel_id': 'vessels', 'carried_by_vessel_id': 'vessels', 'from_loc_id': 'locations', 'to_loc_id': 'locations', 'ordered_by_person_id': 'persons', 'order_doc_ids': 'documents', 'carried_unit_ids': 'units', 'waypoint_loc_ids': 'locations'},
 'unit_station_timeline': {'unit_id': 'units', 'loc_id': 'locations'},
 'vessels': {'commander_person_ids': 'persons'},
 'naval_events': {'vessel_ids': 'vessels', 'linked_event_ids': 'events', 'location_ids': 'locations'},
 'vessel_movements': {'vessel_id': 'vessels', 'from_loc_ids': 'locations', 'to_loc_ids': 'locations', 'unit_ids': 'units', 'orders_doc_id': 'documents'},
 'naval_facilities': {'loc_id': 'locations'},
}
for t, m in FK.items():
    for r in T[t]:
        for c, tgt in m.items():
            v = r.get(c)
            for x in (v if isinstance(v, list) else [v]):
                if x in (None, ''): continue
                if LOCAL.match(str(x)) or x not in ids[tgt]:
                    unresolved.append(dict(table=t, row_id=r[PK[t]], field=c, local_id=x, ref_kind=tgt, reason='local id' if LOCAL.match(str(x)) else 'canonical id not found in target table'))
# null out dangling single-valued FKs so SQLite FKs hold (they're listed in unresolved_refs)
for t, m in FK.items():
    for r in T[t]:
        for c, tgt in m.items():
            v = r.get(c)
            if isinstance(v, list): r[c] = [x for x in v if x in ids[tgt]]
            elif v not in (None, '') and v not in ids[tgt]: r[c] = None
# remaining local ids anywhere outside provenance columns
for t, rows in T.items():
    if t in ('conflicts', 'merge_log'): continue
    for r in rows:
        for c, v in r.items():
            if c in PROV or c == 'src' or c.endswith('_raw'): continue
            for x in (v if isinstance(v, list) else [v]):
                if isinstance(x, str) and LOCAL.match(x):
                    c2 = res(x, t, r[PK[t]], c)
                    if c2 and isinstance(v, list): r[c] = [c2 if y == x else y for y in r[c]]
                    elif c2: r[c] = c2

# ---------- flatten ----------
docxw = EV['crosswalk']['docs']
def flat(r):
    o = collections.OrderedDict()
    for k, v in r.items():
        if k == 'src':
            v = v or []
            if isinstance(v, dict): v = [v]
            if isinstance(v, str): v = [v]
            txt = [x for x in v if not isinstance(x, dict)]
            v = [x for x in v if isinstance(x, dict)]
            if txt: o['src_note'] = ';'.join(map(str, txt))
            o['src_pdf_pages'] = ';'.join(dedup(str(s.get('pdf_page')) for s in v if s.get('pdf_page') is not None))
            o['src_or_pages'] = ';'.join(dedup(str(s.get('or_page')) for s in v if s.get('or_page') is not None))
            o['src_doc_ids'] = ';'.join(dedup((s.get('doc_id') or docxw.get(s.get('doc_local_id') or '')) for s in v if (s.get('doc_id') or docxw.get(s.get('doc_local_id') or ''))))
        elif isinstance(v, list):
            o[k] = ';'.join(json.dumps(x, ensure_ascii=False) if isinstance(x, (dict, list)) else str(x) for x in v if x is not None)
        elif isinstance(v, dict):
            o[k] = json.dumps(v, ensure_ascii=False)
        else:
            o[k] = v
    return o
F = collections.OrderedDict()
for t, rows in T.items():
    fr = [flat(r) for r in rows]
    cols = []
    for r in fr:
        for k in r:
            if k not in cols: cols.append(k)
    F[t] = (cols, fr)

# ---------- derived views ----------
units = {u['unit_id']: u for u in T['units']}; persons = {p['person_id']: p for p in T['persons']}
locs = {l['loc_id']: l for l in T['locations']}
def chain(uid):
    c, seen = [], set()
    while uid and uid in units and uid not in seen:
        seen.add(uid); c.append(units[uid]); uid = units[uid].get('parent_unit_id')
    return c[::-1]
def side_group(s):
    if s == 'USA': return 'Union'
    if s == 'CSA' or (s or '').startswith('STATE-'): return 'Confederate/Secessionist'
    return 'Other'
TOPLEVEL = {'department', 'army', 'district'}
obh = []
for s in T['person_service']:
    p = persons.get(s['person_id']); uid = s.get('unit_id'); ch = chain(uid)
    dep = next((u for u in ch if u['echelon'] in TOPLEVEL and 'Synthetic' not in (u.get('notes') or '')), ch[0] if ch else None)
    side = s.get('side_at_time') or (p or {}).get('side')
    obh.append(dict(side_group=side_group(side), side=side, department_or_army_id=dep['unit_id'] if dep else None,
        department_or_army=dep['designation_normalized'] if dep else None,
        unit_hierarchy_path=' > '.join(u['designation_normalized'] for u in ch) or None,
        unit_id=uid, unit=units[uid]['designation_normalized'] if uid in units else None, unit_echelon=units[uid]['echelon'] if uid in units else None,
        unit_text=s.get('unit_text'), person_id=s['person_id'], name=(p or {}).get('name_normalized'), rank=s.get('rank'), brevet=s.get('brevet'),
        rank_grade_order=s.get('rank_grade_order'), rank_grade_label=s.get('rank_grade_label'), role=s.get('role'),
        branch=(p or {}).get('branch'), date_from=s.get('date_from') or None, date_to=s.get('date_to') or None,
        highest_rank_in_volume=(p or {}).get('highest_rank_in_volume'), src_pdf_pages=';'.join(dedup(str(x['pdf_page']) for x in s.get('src') or [] if x.get('pdf_page') is not None))))
def g(x): return x if isinstance(x, (int, float)) else -99
obh.sort(key=lambda r: (r['side_group'], r['side'] or '', r['department_or_army'] or '~', r['unit_hierarchy_path'] or '~', -g(r['rank_grade_order']), r['name'] or '', r['date_from'] or ''))
# order of battle
cmd = collections.defaultdict(list)
for c in T['unit_commanders']:
    p = persons.get(c.get('person_id'))
    e = f"{(p or {}).get('name_normalized') or c.get('person_id')} ({c.get('role') or ''}{', ' if c.get('from') or c.get('to') else ''}{c.get('from') or ''}{'..' if c.get('from') or c.get('to') else ''}{c.get('to') or ''})"
    if e not in cmd[c['unit_id']]: cmd[c['unit_id']].append(e)
strn = collections.defaultdict(list)
for s in T['strength_returns']: strn[s.get('unit_id')].append(s)
kids = collections.defaultdict(list)
for u in T['units']: kids[u.get('parent_unit_id')].append(u)
for k in kids: kids[k].sort(key=lambda u: u['designation_normalized'])
def oob(pred):
    rows = []
    def walk(u, d, path):
        if pred(u):
            sr = sorted(strn.get(u['unit_id'], []), key=lambda s: s.get('date') or '')
            last = sr[-1] if sr else {}
            rows.append(dict(seq=len(rows) + 1, depth=d, indented_designation='    ' * d + u['designation_normalized'], unit_id=u['unit_id'],
                designation=u['designation_normalized'], echelon=u['echelon'], branch=u['branch'], side=u['side'], state=u.get('state'),
                regular_or_militia=u.get('regular_or_militia'), parent_unit_id=u.get('parent_unit_id'), hierarchy_path=' > '.join(path + [u['designation_normalized']]),
                commanders='; '.join(cmd.get(u['unit_id'], [])), n_commander_records=len(cmd.get(u['unit_id'], [])),
                latest_strength_date=last.get('date'), latest_aggregate_present=last.get('aggregate_present'), latest_present_for_duty=last.get('present_for_duty'),
                n_strength_returns=len(sr), date_first_seen=u.get('date_first_seen'), date_last_seen=u.get('date_last_seen'), fate=u.get('fate')))
        for k in kids.get(u['unit_id'], []): walk(k, d + 1, path + [u['designation_normalized']])
    for r in kids.get(None, []): walk(r, 0, [])
    return rows
union_oob = oob(lambda u: u['side'] == 'USA')
conf_oob = oob(lambda u: side_group(u['side']) == 'Confederate/Secessionist')
# timeline
tl = []
for e in T['events']:
    l = locs.get(e.get('primary_loc_id')) or (locs.get(e['location_ids'][0]) if e.get('location_ids') else None) or {}
    tl.append(dict(source_table='events', id=e['event_id'], date_start=e.get('date_start'), date_end=e.get('date_end'), duration_days=e.get('duration_days'),
        name=e['name_normalized'], type=e.get('event_type'), category=e.get('category'), parent_event_id=e.get('parent_event_id'), side_acting=None,
        opp_side=e.get('opp_side'), outcome_side=e.get('outcome_side'), result=e.get('result'), loc_id=l.get('loc_id'), location=l.get('name_normalized'),
        state=e.get('state') or l.get('state_1861'), lat=l.get('lat'), lon=l.get('lon'), chapter=e.get('chapter'), summary=e.get('summary')))
for n in T['naval_events']:
    l = next((locs[x] for x in n.get('location_ids') or [] if x in locs), {})
    d0, d1 = n.get('date_start'), n.get('date_end')
    tl.append(dict(source_table='naval_events', id=n['naval_event_id'], date_start=d0, date_end=d1, duration_days=None, name=n['name_normalized'],
        type=n.get('action_type'), category='naval', parent_event_id=';'.join(n.get('linked_event_ids') or []) or None, side_acting=n.get('side_acting'),
        opp_side=None, outcome_side=None, result=None, loc_id=l.get('loc_id'), location=l.get('name_normalized'), state=l.get('state_1861'),
        lat=l.get('lat'), lon=l.get('lon'), chapter=None, summary=n.get('summary')))
tl.sort(key=lambda r: (r['date_start'] or '9999', r['date_end'] or '', r['id']))
for i, r in enumerate(tl, 1): r['seq'] = i
VIEWS = {'officers_by_hierarchy': obh, 'union_order_of_battle': union_oob, 'confederate_order_of_battle': conf_oob, 'event_timeline': tl}
for v, rows in VIEWS.items():
    cols = []
    for r in rows:
        for k in r:
            if k not in cols: cols.append(k)
    F[v] = (cols, rows)

# unresolved dedup
seen = set(); ur = []
for u in unresolved:
    k = tuple(u.values())
    if k not in seen: seen.add(k); ur.append(u)

# ---------- write CSV ----------
counts = {}
for t, (cols, rows) in F.items():
    with open(OUT + t + '.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); w.writeheader()
        for r in rows: w.writerow({c: ('' if r.get(c) is None else r.get(c)) for c in cols})
    counts[t] = len(rows)
with open(REP + 'unresolved_refs.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['table', 'row_id', 'field', 'local_id', 'ref_kind', 'reason']); w.writeheader(); w.writerows(ur)
counts['reports/unresolved_refs'] = len(ur)

# ---------- SQLite ----------
db = BASE + '/OR_S1V1.sqlite'
if os.path.exists(db): os.remove(db)
con = sqlite3.connect(db); con.execute('PRAGMA foreign_keys=ON')
def ctype(rows, c):
    vals = [r.get(c) for r in rows if r.get(c) not in (None, '')]
    if vals and all(isinstance(v, bool) for v in vals): return 'INTEGER'
    if vals and all(isinstance(v, int) and not isinstance(v, bool) for v in vals): return 'INTEGER'
    if vals and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in vals): return 'REAL'
    return 'TEXT'
order = list(F.keys())
for t in order:
    cols, rows = F[t]
    defs = []
    for c in cols:
        d = f'"{c}" {ctype(rows, c)}'
        if PK.get(t) == c: d += ' PRIMARY KEY'
        defs.append(d)
    for c, tgt in FK.get(t, {}).items():
        if c in cols and not any(isinstance(r.get(c), str) and ';' in r.get(c) for r in rows) and not c.endswith('_ids'):
            defs.append(f'FOREIGN KEY("{c}") REFERENCES "{tgt}"("{PK[tgt]}")')
    con.execute(f'CREATE TABLE "{t}" ({", ".join(defs)})')
con.execute('PRAGMA foreign_keys=OFF')  # load in any order, then verify
for t in order:
    cols, rows = F[t]
    con.executemany(f'INSERT INTO "{t}" VALUES ({",".join("?" * len(cols))})',
                    [[(int(r.get(c)) if isinstance(r.get(c), bool) else (None if r.get(c) == '' else r.get(c))) for c in cols] for r in rows])
# junction tables for multi-valued refs
for t, m in FK.items():
    for c, tgt in m.items():
        if not c.endswith('_ids'): continue
        jt = f'{t}__{c}'
        con.execute(f'CREATE TABLE "{jt}" ("{PK[t]}" TEXT REFERENCES "{t}"("{PK[t]}"), "{c[:-1]}" TEXT REFERENCES "{tgt}"("{PK[tgt]}"), seq INTEGER)')
        rr = []
        for r in T[t]:
            for i, x in enumerate(r.get(c) or [], 1): rr.append((r[PK[t]], x, i))
        con.executemany(f'INSERT INTO "{jt}" VALUES (?,?,?)', rr)
for t, pkc in PK.items():
    if t in F: con.execute(f'CREATE INDEX IF NOT EXISTS "ix_{t}_pk" ON "{t}"("{pkc}")')
con.commit()
viol = con.execute('PRAGMA foreign_key_check').fetchall()
con.close()
print('FK violations:', len(viol), viol[:5])

json.dump(dict(counts=counts, fk_violations=len(viol), columns={t: F[t][0] for t in F}), open(BASE + '/work/build/build_manifest.json', 'w'), indent=1)
print(json.dumps(counts, indent=1))
