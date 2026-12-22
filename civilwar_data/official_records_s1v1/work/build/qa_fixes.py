#!/usr/bin/env python3
"""QA fixes applied directly to csv/*.csv (run AFTER build.py, BEFORE rebuild_from_csv.py / build_xlsx.py).
Every fix is logged to reports/qa_fixes_log.csv. Idempotent."""
import csv, json, re, glob, os
BASE = '/Users/parthp/Downloads/OR_S1V1'
C = BASE + '/csv/'
log = []

def load(t):
    with open(C + t + '.csv', encoding='utf-8') as f:
        rd = csv.DictReader(f); return rd.fieldnames, list(rd)
def save(t, cols, rows):
    with open(C + t + '.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
def setv(t, r, pk, col, new, why):
    if r.get(col, '') != new:
        log.append(dict(table=t, row_id=r[pk], column=col, old=r.get(col, ''), new=new, reason=why)); r[col] = new

T = {}
for f in glob.glob(C + '*.csv'):
    t = os.path.basename(f)[:-4]; T[t] = load(t)

# 1. documents.chapter from OR page ranges in the volume CONTENTS (p.V)
CH = [('I', 1, 317), ('II', 318, 325), ('III', 326, 330), ('IV', 331, 473), ('V', 474, 488), ('VI', 489, 501),
      ('VII', 502, 636), ('VIII', 637, 691)]
for r in T['documents'][1]:
    try: o = int(r['or_page_start'])
    except ValueError: continue
    ch = [k for k, a, b in CH if a <= o <= b]
    if ch: setv('documents', r, 'doc_id', 'chapter', ch[0], 'chapter re-derived from OR page vs CONTENTS page ranges')

# 2. events casualties / state
ev = {r['event_id']: r for r in T['events'][1]}
setv('events', ev['EVT-0166'], 'event_id', 'usa_wounded', '4',
     "Foster engineer journal (pdf 27): a sergeant and three men wounded Apr 13 (civilian employee Swearer listed separately in named_casualties)")
setv('events', ev['EVT-0170'], 'event_id', 'usa_wounded', '0',
     'salute-explosion casualties (Apr 14) belong to EVT-0175; were double counted here')
for e in ev.values():
    if e['state'] == 'OK': setv('events', e, 'event_id', 'state', 'IT', 'normalize 1861 Indian Territory code (OK->IT)')
for r in T['event_timeline'][1]:
    if r['source_table'] == 'events' and r['state'] == 'OK': r['state'] = 'IT'

# 3. named_casualties: salute explosion victims -> EVT-0175
for r in T['named_casualties'][1]:
    if r['casualty_id'] in ('CAS-0006', 'CAS-0007', 'CAS-0008', 'CAS-0010'):
        setv('named_casualties', r, 'casualty_id', 'event_id', 'EVT-0175',
             'victim of Apr 14 salute explosion (pdf 29/65), not of the bombardment/surrender')

# 4. locations: modern state for Arizona sites; merge duplicate Indian Territory forts
for r in T['locations'][1]:
    if r['loc_id'] in ('LOC-0391', 'LOC-0400', 'LOC-0405', 'LOC-0410'):
        setv('locations', r, 'loc_id', 'state_modern', 'Arizona', 'site lies in present-day Arizona (1861: New Mexico Territory)')
DUP = {'LOC-0415': 'LOC-0374', 'LOC-0416': 'LOC-0373', 'LOC-0417': 'LOC-0372'}
cols, rows = T['locations']
byid = {r['loc_id']: r for r in rows}
for d, k in DUP.items():
    if d in byid:
        a, b = byid[k], byid[d]
        for c in ('variants', 'src_pdf_pages', 'src_or_pages', 'src_doc_ids', 'local_ids'):
            vals = [x for x in (a[c] + ';' + b[c]).split(';') if x]
            a[c] = ';'.join(dict.fromkeys(vals))
        log.append(dict(table='locations', row_id=d, column='*', old=d, new=k, reason='duplicate location merged (same name and coordinates)'))
        rows.remove(b)
        mcols, mrows = T['merge_log']
        mrows.append(dict(merge_id=f'MRG-QA-{d[-4:]}', entity_type='location', canonical_id=k, canonical_name=a['name_normalized'],
                          merged_local_ids=d, basis='QA: duplicate name+coordinates', confidence='high'))
pat = re.compile(r'\b(' + '|'.join(DUP) + r')\b')
for t, (cols_, rows_) in T.items():
    if t == 'merge_log': continue
    for r in rows_:
        for c in cols_:
            v = r.get(c) or ''
            if pat.search(v):
                nv = pat.sub(lambda m: DUP[m.group(1)], v)
                if ';' in nv: nv = ';'.join(dict.fromkeys(nv.split(';')))
                r[c] = nv

# 5. vessels
for r in T['vessels'][1]:
    if r['vessel_id'] == 'SHP-0127':
        setv('vessels', r, 'vessel_id', 'side', 'CSA/state', 'steamer carried Texas troops from Galveston to Brazos Santiago (pdf 581/583/642)')
        setv('vessels', r, 'vessel_id', 'service', 'STATE-TX_chartered', 'Texas-employed transport')

# 6. movements
for r in T['movements'][1]:
    mid = r['movement_id']
    if mid == 'MOV-0249':
        setv('movements', r, 'movement_id', 'date_depart', '', 'text (pdf 678) gives only arrival at San Antonio on Apr 3')
    if mid == 'MOV-0358':
        setv('movements', r, 'movement_id', 'date_depart', '', 'text (pdf 610) gives only arrival at Indianola Apr 13')
    flags = {'MOV-0320': 'QA: Fort Mason garrison was already at Green Lake camp on Apr 11 (pdf 652); from_loc is garrison origin, not departure point',
             'MOV-0123': 'QA: round trip San Antonio-New Orleans-San Antonio; New Orleans not in waypoints',
             'MOV-0302': 'QA: redirected within Jefferson Barracks reservation; from==to by design',
             'MOV-0009': 'QA: arrival precision month only (1860-11) - not a date inversion'}
    if mid in flags and flags[mid] not in (r.get('qa_flags') or ''):
        setv('movements', r, 'movement_id', 'qa_flags', ';'.join(x for x in [r.get('qa_flags'), flags[mid]] if x), 'QA flag')

# 7. event_participants: re-cite to event source pages where the participant is actually named
fx = json.load(open(BASE + '/work/build/qa_ept_recite.json'))
pdf2or = {}
for o, p in json.load(open(BASE + '/work/or2pdf.json')).items(): pdf2or.setdefault(str(p), o)
for r in T['event_participants'][1]:
    if r['participant_id'] in fx:
        setv('event_participants', r, 'participant_id', 'src_pdf_pages', fx[r['participant_id']],
             'participant not named on cited page(s); re-cited to event source page(s) where named')
        r['src_or_pages'] = ';'.join(pdf2or[p] for p in fx[r['participant_id']].split(';') if p in pdf2or)

for t, (cols_, rows_) in T.items(): save(t, cols_, rows_)
if log:
  with open(BASE + '/reports/qa_fixes_log.csv', 'w', newline='', encoding='utf-8') as f:
      w = csv.DictWriter(f, fieldnames=['table', 'row_id', 'column', 'old', 'new', 'reason']); w.writeheader(); w.writerows(log)
print('fixes logged:', len(log))
