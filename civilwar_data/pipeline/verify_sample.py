#!/usr/bin/env python3
"""Sample curation decisions for agent verification.
Usage: python3 -I verify_sample.py <work> <round_dir> <master_csv> [per_file=35] [batches=6]
Writes <round_dir>/verify/v_N.json: items {id, file, row, records}; run the verify workflow on them,
then drop decisions judged wrong/unsure before appending the round's files to curation/."""
import csv, json, random, glob, os, sys
csv.field_size_limit(10**9)
WK, RD, M = sys.argv[1:4]; PER = int(sys.argv[4]) if len(sys.argv) > 4 else 35; NB = int(sys.argv[5]) if len(sys.argv) > 5 else 6
def load(t, k):
    p = f'{M}/{t}.csv'
    return {r[k]: r for r in csv.DictReader(open(p))} if os.path.exists(p) else {}
T = {'event': load('events', 'event_id'), 'location': load('locations', 'location_id'), 'unit': load('units', 'unit_id'),
     'person': load('persons', 'person_id'), 'command': load('commands', 'command_id'), 'vessel': load('vessels', 'vessel_id'),
     'opp_force': load('opposing_forces', 'opp_force_id'), 'opp': load('opposing_forces', 'opp_force_id'), 'naval_event': load('naval_events', 'naval_event_id')}
SV = load('unit_service', 'row_id'); LS = load('loss_records', 'row_id')
def slim(r): return {k: v[:250] for k, v in r.items() if v and k != 'chunks'}
random.seed(len(RD)); items = []
for f in sorted(glob.glob(os.path.join(RD, '*.csv'))):
    rows = list(csv.DictReader(open(f))); b = os.path.basename(f)
    for r in random.sample(rows, min(PER, len(rows))):
        ctx = {}
        for c, v in r.items():
            for k in T:
                if c and v and c.endswith(k + '_id') and v in T[k]: ctx[c] = slim(T[k][v])
        if 'row_id' in r: ctx['row'] = slim((SV if b.startswith('service') else LS).get(r['row_id'], {}))
        if r.get('field') == 'event_id' and r.get('value') in T['event']: ctx['new_event'] = slim(T['event'][r['value']])
        if r.get('field') == 'merge_into' and r.get('value') in T['naval_event']: ctx['into'] = slim(T['naval_event'][r['value']])
        if r.get('field') == 'locations': ctx['new_locations'] = [slim(T['location'].get(x, {'location_id': x})) for x in r['value'].split(';')]
        if r.get('action') == 'merge': ctx['into'] = slim(T['location'].get(r.get('value'), {}))
        items.append({'file': b, 'row': r, 'records': ctx})
for i, x in enumerate(items): x['id'] = i
random.shuffle(items); os.makedirs(os.path.join(RD, 'verify'), exist_ok=True)
for b in range(NB): json.dump(items[b::NB], open(os.path.join(RD, 'verify', f'v_{b}.json'), 'w'))
print(len(items), 'items')
