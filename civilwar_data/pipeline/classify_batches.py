#!/usr/bin/env python3
"""Write classification batches for events lacking a curated class.
Usage: python3 -I classify_batches.py <work_dir> [batch_size]  -> <work>/clean/in/batch_NN.csv (input for classify_workflow.js)"""
import csv, collections, sys, os
csv.field_size_limit(10**9)
W = sys.argv[1]; BS = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
os.makedirs(os.path.join(W, 'clean', 'in'), exist_ok=True); os.makedirs(os.path.join(W, 'clean', 'out'), exist_ok=True)
ids = {r['event_id'] for r in csv.DictReader(open(os.path.join(W, 'resolved', 'unclassified_events.csv')))}
E = [e for e in csv.DictReader(open(os.path.join(W, 'resolved', 'events.csv'))) if e['event_id'] in ids]
ex = collections.defaultdict(list)
for r in csv.DictReader(open(os.path.join(W, 'resolved', 'unit_service.csv'))):
    if r['event_id'] in ids and len(ex[r['event_id']]) < 2: ex[r['event_id']].append(r['text'][:160])
P = collections.Counter(p['event_id'] for p in csv.DictReader(open(os.path.join(W, 'resolved', 'event_participants.csv'))) if p['event_id'] in ids)
rows = [dict(event_id=e['event_id'], name=e['name'][:120], type=e['event_type'], start=e['date_start'], end=e['date_end'], state=e['state'], units=P.get(e['event_id'], 0),
             records=e['n_records'], parts=e['parts'], variants=e['name_variants'][:200], service_text=' || '.join(ex.get(e['event_id'], [])), troops=e['union_units_raw'][:150],
             union_losses=e['union_aggregate'] or e['union_killed']) for e in sorted(E, key=lambda e: e['date_start'])]
n = 0
for n, i in enumerate(range(0, len(rows), BS)):
    with open(os.path.join(W, 'clean', 'in', f'batch_{n:02d}.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows[i:i + BS])
print(len(rows), 'events in', (len(rows) + BS - 1) // BS, 'batches; run classify_workflow.js with the batch ids (args: {work, n: <number of batches>})')
