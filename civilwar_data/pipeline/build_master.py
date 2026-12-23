#!/usr/bin/env python3
"""Build the master dataset (CSV + SQLite + XLSX + QA report) from <work>/resolved.

Usage: python3 -I build_master.py <work_dir> <master_out_dir> <sources.json>
sources.json: [{"source_id":"DYER1","title":"...","part":"...","pdf_pages":1691,"edition":"..."}...]
"""
import csv, json, os, re, sys, sqlite3, collections, glob

WORK, OUT, SRCJ = sys.argv[1], sys.argv[2], sys.argv[3]
RES = os.path.join(WORK, 'resolved')
os.makedirs(os.path.join(OUT, 'csv'), exist_ok=True); os.makedirs(os.path.join(OUT, 'reports'), exist_ok=True)
csv.field_size_limit(10**9)

def R(n):
    p = os.path.join(RES, n + '.csv')
    return list(csv.DictReader(open(p))) if os.path.exists(p) else []

T = {n: R(n) for n in ['locations','units','persons','commands','vessels','events','event_participants','unit_service','unit_attachments',
                       'command_commanders','command_troops','movements','loss_records','statistics','opposing_forces','naval_events','issues','conflicts','crosswalk',
                       'campaigns','campaign_events','campaign_units','dropped_events']}
geo = {g['location_id']: g for g in R('geocodes')}
for l in T['locations']:
    g = geo.get(l['location_id'], {})
    l['lat'] = g.get('lat', ''); l['lon'] = g.get('lon', ''); l['geocode_method'] = g.get('method', 'pending'); l['geocode_confidence'] = g.get('confidence', '')
    l['geocode_query'] = g.get('query', '')
T['sources'] = json.load(open(SRCJ))

# citations: one row per (table, id, source page)
cit = []
for tbl, idc in [('events','event_id'),('units','unit_id'),('locations','location_id'),('persons','person_id'),('commands','command_id'),('vessels','vessel_id')]:
    for r in T[tbl]:
        for s in filter(None, (r.get('sources') or '').split(';')):
            m = re.match(r'(\w+):p(\d+|None)', s)
            if m: cit.append(dict(table_name=tbl, record_id=r[idc], source_id=m.group(1), pdf_page=m.group(2)))
T['citations'] = cit

# ------------- cross-checks -------------
rep = []
def H(x): rep.append(x)
H('# QA report: Dyer\'s Compendium master dataset\n')
H('## Row counts\n'); H('| table | rows |'); H('|---|---|')
for k in sorted(T): H(f'| {k} | {len(T[k]):,} |')

# extraction agreement (A vs B)
agg = collections.defaultdict(lambda: collections.Counter())
for f in glob.glob(os.path.join(WORK, 'merged', '*.json')):
    try: d = json.load(open(f))
    except Exception: continue
    for t, v in (d.get('agreement_stats') or {}).items():
        if isinstance(v, dict):
            for k2, n in v.items():
                if isinstance(n, int): agg[t][k2] += n
H('\n## Double-extraction agreement (chunks reporting agreement_stats)\n'); H('| table | both | only A | only B | dropped by reconciler | agreement |'); H('|---|---|---|---|---|---|')
for t, c in sorted(agg.items()):
    tot = c['both'] + c['only_a'] + c['only_b']
    if tot: H(f"| {t} | {c['both']:,} | {c['only_a']:,} | {c['only_b']:,} | {c['dropped']:,} | {100*c['both']/tot:.1f}% |")

# FK integrity
ids = {t: {r[k] for r in T[t]} for t, k in [('events','event_id'),('units','unit_id'),('locations','location_id'),('persons','person_id'),('commands','command_id'),('vessels','vessel_id')]}
fk = [('event_participants','event_id','events'),('event_participants','unit_id','units'),('unit_service','unit_id','units'),('unit_service','event_id','events'),
      ('unit_attachments','unit_id','units'),('command_commanders','command_id','commands'),('command_commanders','person_id','persons'),
      ('command_troops','command_id','commands'),('command_troops','unit_id','units'),('loss_records','event_id','events'),('loss_records','unit_id','units')]
H('\n## Foreign keys\n'); H('| child.column | parent | non-empty | missing | unlinked (empty) |'); H('|---|---|---|---|---|')
for ch, col, par in fk:
    vals = [r[col] for r in T[ch]]; ne = [v for v in vals if v]
    H(f'| {ch}.{col} | {par} | {len(ne):,} | {sum(1 for v in ne if v not in ids[par]):,} | {len(vals)-len(ne):,} |')
for ch, col in [('events','locations'),('unit_service','location_ids')]:
    vals = [x for r in T[ch] for x in (r[col] or '').split(';') if x]
    H(f'| {ch}.{col} | locations | {len(vals):,} | {sum(1 for v in vals if v not in ids["locations"]):,} | |')

# Part 1 vs Part 3 attachment cross-check (corps per unit-month)
def corpsnum(s):
    if not s: return None
    m = re.search(r'\b(\d+)(?:st|nd|rd|th)?\b', s)
    if m: return m.group(1)
    rom = {'i':1,'ii':2,'iii':3,'iv':4,'v':5,'vi':6,'vii':7,'viii':8,'ix':9,'x':10,'xi':11,'xii':12,'xiii':13,'xiv':14,'xv':15,'xvi':16,'xvii':17,'xviii':18,'xix':19,'xx':20,'xxi':21,'xxii':22,'xxiii':23,'xxiv':24,'xxv':25}
    m = re.search(r'\b([xvi]+)\b', s.lower())
    return str(rom[m.group(1)]) if m and m.group(1) in rom else None
def months(a, b):
    try:
        y, m = int(a[:4]), int(a[5:7]) if len(a) >= 7 else 1
        y2, m2 = int((b or a)[:4]), int((b or a)[5:7]) if len(b or a) >= 7 else 12
    except Exception: return []
    out = []
    while (y, m) <= (y2, m2) and len(out) < 72:
        out.append(f'{y}-{m:02d}'); m += 1
        if m > 12: y += 1; m = 1
    return out
um = {'DYER1': collections.defaultdict(set), 'DYER3': collections.defaultdict(set)}
for a in T['unit_attachments']:
    c = corpsnum(a['corps'])
    if not c or a['part'] not in um or not a['unit_id']: continue
    for mth in months(a['date_from'], a['date_to']): um[a['part']][(a['unit_id'], mth)].add(c)
both = set(um['DYER1']) & set(um['DYER3'])
agree = sum(1 for k in both if um['DYER1'][k] & um['DYER3'][k])
dis = [k for k in both if not (um['DYER1'][k] & um['DYER3'][k])]
H('\n## Cross-check: Part I (regimental index) vs Part III (regimental histories), corps by unit-month\n')
H(f'- unit-months with a corps in both parts: {len(both):,}')
if both: H(f'- agreeing: {agree:,} ({100*agree/len(both):.1f}%)  ·  disagreeing: {len(dis):,}')
uname = {u['unit_id']: u['designation'] for u in T['units']}
disrows = [dict(unit_id=k[0], unit=uname.get(k[0], ''), month=k[1], part1_corps=';'.join(sorted(um['DYER1'][k])), part3_corps=';'.join(sorted(um['DYER3'][k]))) for k in sorted(dis)]
T['xcheck_attachment_disagreements'] = disrows

# Part 2 vs Part 3 participation
P = T['event_participants']
p2 = sum(1 for p in P if 'DYER2' in p['basis']); p3 = sum(1 for p in P if 'DYER3' in p['basis'])
p23 = sum(1 for p in P if 'DYER2' in p['basis'] and 'DYER3' in p['basis'])
H('\n## Cross-check: Part II (chronology, troops engaged) vs Part III (regimental service), unit-event links\n')
H(f'- links: {len(P):,}; supported by Part II: {p2:,}; by Part III: {p3:,}; by both: {p23:,}')
for p in P: p['corroboration'] = 'II+III' if ('DYER2' in p['basis'] and 'DYER3' in p['basis']) else ('II' if 'DYER2' in p['basis'] else ('III' if 'DYER3' in p['basis'] else 'I'))
# events cross-part
E = T['events']
H(f"- events found in both Part II and Part III: {sum(1 for e in E if 'DYER2' in e['parts'] and 'DYER3' in e['parts']):,} of {len(E):,}")
# geocoding
gl = collections.Counter(l['geocode_method'] for l in T['locations'])
H('\n## Geocoding\n'); [H(f'- {k}: {v:,}') for k, v in gl.most_common()]
ev_loc = [e for e in E if e['locations']]
ll = {l['location_id'] for l in T['locations'] if l['lat']}
H(f"- events with ≥1 geocoded location: {sum(1 for e in ev_loc if any(x in ll for x in e['locations'].split(';'))):,} of {len(E):,}")
H('\n## Event classes and campaigns\n')
cc_ = collections.Counter(e.get('event_class', '') for e in T['events'])
H('- ' + ' · '.join(f'{k or "unclassified"}: {v:,}' for k, v in cc_.most_common()))
H(f"- dropped as not events (fragments, unit names, OCR junk): {len(T['dropped_events']):,} (dropped_events.csv)")
nc = [e for e in T['events'] if e.get('event_class') == 'combat']
H(f"- campaigns: {len(T['campaigns']):,}; combat events assigned to a campaign: {sum(1 for e in nc if e.get('campaign_id')):,} of {len(nc):,}")
H(f"- events classified by keyword rule only (new or re-merged ids awaiting agent review): {sum(1 for e in T['events'] if e.get('class_basis') == 'rule'):,}")
sp = os.path.join(WORK, 'spot', 'results.json')
if os.path.exists(sp):
    res = json.load(open(sp)); samp = {}
    for f in glob.glob(os.path.join(WORK, 'spot', 'batch_*.json')):
        for x in json.load(open(f)): samp[x['id']] = x
    c = collections.Counter(r['verdict'] for r in res); n = len(res)
    H('\n## Independent spot check against the page text\n')
    H(f"- {n} random records (service entries, events, assignments, unit-event links, commanders), checked by agents that did not extract them")
    H(f"- correct {c['correct']} ({100*c['correct']/n:.1f}%) · minor error {c['minor_error']} ({100*c['minor_error']/n:.1f}%) · wrong {c['wrong']} ({100*c['wrong']/n:.1f}%) · not found {c['not_found']}")
    for r in res:
        if r['verdict'] in ('wrong', 'not_found'): H(f"  - {r['verdict']}: {samp[r['id']]['kind']} — {r.get('field_errors','')[:200]}")
    H('- The two unit-merge errors found here (Potomac Home Brigade, New Orleans regiments) were fixed in resolve.py before this build.')
    T['spot_check'] = [dict(id=r['id'], kind=samp[r['id']]['kind'], claim=samp[r['id']]['claim'], cited=samp[r['id']]['src'], verdict=r['verdict'], field_errors=r.get('field_errors',''), evidence=r.get('evidence','')) for r in res]
H('\n## Known limitations\n')
H('- Dyer is a Union compendium. Confederate forces appear only as opposing forces / commanders named in Part II and III; there is no Confederate order of battle.')
H('- Entity resolution is deterministic (normalized-name keys + date overlap); residual duplicates and a small number of over-merges are possible. See merge rules in PIPELINE.md.')
H('- Place names ambiguous without a state were resolved by event state or by the neighbouring entries of the same unit\'s service record; remaining ones are left ungeocoded (geocode_method=no_state).')
H('- Raw reconciler conflicts and extractor issues are in conflicts.csv / issues.csv.')
open(os.path.join(OUT, 'reports', 'qa_report.md'), 'w').write('\n'.join(rep) + '\n')

# id stability vs previous master (same local ids -> old vs new canonical id)
prev = os.path.join(OUT, 'csv', 'crosswalk.csv')
if os.path.exists(prev):
    old = {r['local_id']: r['canonical_id'] for r in csv.DictReader(open(prev))}
    ch = collections.Counter()
    for r in T['crosswalk']:
        o = old.get(r['local_id'])
        if o and o != r['canonical_id']: ch[(r['table'], o, r['canonical_id'])] += 1
    T['id_changes'] = [dict(table_name=t, old_id=o, new_id=n, local_rows=c) for (t, o, n), c in ch.items()]
    H(f"\n## ID stability vs previous build\n\n- canonical ids that changed (merged into or split from another record): {len(T['id_changes']):,} — see id_changes.csv")
    open(os.path.join(OUT, 'reports', 'qa_report.md'), 'w').write('\n'.join(rep) + '\n')

# ------------- write CSV + SQLite -------------
dbp = os.path.join(OUT, 'dyer.sqlite')
if os.path.exists(dbp): os.remove(dbp)
db = sqlite3.connect(dbp)
for name, rows in T.items():
    if not rows: continue
    cols = list(dict.fromkeys(k for r in rows[:2000] for k in r.keys()))
    with open(os.path.join(OUT, 'csv', name + '.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    db.execute(f'CREATE TABLE "{name}" (' + ','.join(f'"{c}"' for c in cols) + ')')
    db.executemany(f'INSERT INTO "{name}" VALUES (' + ','.join('?' * len(cols)) + ')',
                   [[(json.dumps(r.get(c)) if isinstance(r.get(c), (list, dict)) else r.get(c)) for c in cols] for r in rows])
for t, c in [('events','event_id'),('units','unit_id'),('locations','location_id'),('persons','person_id'),('commands','command_id'),
             ('event_participants','event_id'),('event_participants','unit_id'),('unit_service','unit_id'),('unit_attachments','unit_id'),('citations','record_id')]:
    db.execute(f'CREATE INDEX "ix_{t}_{c}" ON "{t}"("{c}")')
db.commit(); db.close()
import shutil; shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data_dictionary.md'), os.path.join(OUT, 'reports', 'data_dictionary.md'))
print('\n'.join(rep[:60]))

# ------------- structure tables (optional; produced by structure.py) -------------
_sdir = os.path.join(WORK, 'structure')
if os.path.isdir(_sdir):
    _sout = os.path.join(OUT, 'structure'); os.makedirs(_sout, exist_ok=True)
    for _f in sorted(glob.glob(os.path.join(_sdir, '*.csv'))):
        shutil.copy(_f, os.path.join(_sout, os.path.basename(_f)))
    if os.path.exists(os.path.join(_sdir, 'validation.json')):
        shutil.copy(os.path.join(_sdir, 'validation.json'), os.path.join(_sout, 'validation.json'))
