#!/usr/bin/env python3
"""Sample records for an independent spot check. Usage: python3 -I spot_sample.py <master_csv_dir> <work_dir> [source_prefix] [n_batches]
Writes <work>/spot/batch_*.json; verify them with spot_workflow.js, saving <work>/spot/results.json."""
import csv, random, json, sys, os
csv.field_size_limit(10**9)
M, W = sys.argv[1], sys.argv[2]; PFX = sys.argv[3] if len(sys.argv) > 3 else ''; NB = int(sys.argv[4]) if len(sys.argv) > 4 else 8
os.makedirs(os.path.join(W, 'spot'), exist_ok=True); random.seed(int(os.environ.get('SPOT_SEED','42')))
def R(n): return list(csv.DictReader(open(os.path.join(M, n + '.csv'))))
def has(r): return PFX in (r.get('sources') or '')
U = {u['unit_id']: u['designation'] for u in R('units')}; E = {e['event_id']: e for e in R('events')}
L = {l['location_id']: l['name'] + (', ' + l['state'] if l['state'] else '') for l in R('locations')}
C = {c['command_id']: c['name'] for c in R('commands')}; Pn = {p['person_id']: p['name'] for p in R('persons')}
def samp(rows, k): rows = [r for r in rows if has(r)]; return random.sample(rows, min(k, len(rows)))
S = []
for r in samp(R('unit_service'), 70):
    S.append(dict(kind='unit_service', claim=f"Unit '{U.get(r['unit_id'])}': {r['text']} | parsed date {r['date_start']}..{r['date_end']} | type {r['service_type']} | places {[L.get(x) for x in r['location_ids'].split(';') if x]}", src=r['sources']))
for e in samp(list(E.values()), 50):
    S.append(dict(kind='event', claim=f"Event '{e['name']}' type {e['event_type']} {e['date_start']}..{e['date_end']} state {e['state']}; union killed/wounded/captured {e['union_killed']}/{e['union_wounded']}/{e['union_captured_missing']} aggregate {e['union_aggregate']}; union units: {e['union_units_raw'][:300]}", src=';'.join(x for x in e['sources'].split(';') if x.startswith(PFX))[:200]))
for r in samp(R('unit_attachments'), 50):
    S.append(dict(kind='attachment', claim=f"Unit '{U.get(r['unit_id'])}' attached to: {r['command_path_raw']} (brigade {r['brigade']}, division {r['division']}, corps {r['corps']}, dept {r['department']}) from {r['date_from']} to {r['date_to']}", src=r['sources']))
for r in samp(R('event_participants'), 40):
    e = E[r['event_id']]; S.append(dict(kind='participation', claim=f"Unit '{U.get(r['unit_id'])}' took part in '{e['name']}' ({e['date_start']}..{e['date_end']})", src=r['sources'][:200]))
for r in samp([r for r in R('command_commanders') if r['person_id'] and r['command_id']], 30):
    S.append(dict(kind='commander', claim=f"'{Pn.get(r['person_id'])}' (rank {r['rank']}) commanded '{C.get(r['command_id'])}' from {r['date_from']} to {r['date_to']}", src=r['sources']))
random.shuffle(S)
for i, s in enumerate(S): s['id'] = i
for b in range(NB): json.dump(S[b::NB], open(os.path.join(W, 'spot', f'batch_{b}.json'), 'w'), indent=1)
print(len(S), 'claims in', NB, 'batches')
