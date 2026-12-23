#!/usr/bin/env python3
"""Append a verified cleanup round to curation/. Usage: python3 -I apply_round.py <work> <round_dir> <verify_result.json>
verify_result.json = the verify workflow's array [{id, verdict, why}]; decisions sampled and judged wrong/unsure are skipped.
Round files are matched to curation files by prefix (event_merges_*.csv -> event_merges.csv, ...); campaigns.json replaces curation's."""
import csv, json, glob, os, shutil, sys, collections
WK, RD, VR = sys.argv[1:4]
r = json.load(open(VR)); r = r if isinstance(r, list) else r['result']
it = {x['id']: x for f in glob.glob(os.path.join(RD, 'verify', 'v_*.json')) for x in json.load(open(f))}
bad = {json.dumps(it[v['id']]['row'], sort_keys=True) for v in r if v['verdict'] != 'correct'}
by = collections.defaultdict(collections.Counter)
for v in r: by[it[v['id']]['file']][v['verdict']] += 1
for f, k in sorted(by.items()): print(f'  {f}: {dict(k)}')
print('  total', dict(collections.Counter(v['verdict'] for v in r)))
KEYS = {'record_splits': ['local_id'], 'event_merges': ['event_id'], 'event_fixes': ['event_id', 'field'], 'location_fixes': ['location_id'], 'unit_merges': ['unit_id'],
        'person_merges': ['person_id'], 'command_merges': ['command_id'], 'vessel_merges': ['vessel_id'], 'opp_merges': ['opp_force_id'],
        'service_fixes': ['row_id', 'field'], 'loss_fixes': ['row_id', 'field'], 'naval_fixes': ['naval_event_id', 'field'],
        'cc_fixes': ['person_id', 'date_from', 'date_to', 'raw_command'], 'event_splits': ['event_id'], 'unit_fixes': ['unit_id', 'field'], 'opp_fixes': ['opp_force_id', 'field'],
        'participant_fixes': ['event_id', 'unit_id', 'field'], 'attachment_fixes': ['unit_id', 'command_path_raw', 'date_from', 'date_to', 'field'],
        'person_fixes': ['person_id', 'field'], 'person_splits': ['person_id', 'match'], 'vessel_fixes': ['vessel_id', 'field'],
        'commander_fixes': ['person_id', 'command_id', 'date_from', 'date_to', 'field'],
        'station_pins': ['location_id', 'unit_id'], 'participant_adds': ['event_id', 'unit_id']}
# round 12: a location_fixes 'coords' row (applied last, independent of state/merge/rename/drop) keeps its own slot, so one
# location can carry both a state fix and a coords fix; a later coords row still overrides an earlier coords row.
def rkey(kind, key, x):
    k = tuple(x.get(c, '') for c in key)
    return k + ('coords',) if kind == 'location_fixes' and x.get('action') == 'coords' else k
for kind, key in KEYS.items():
    files = sorted(glob.glob(os.path.join(RD, kind + '*.csv')))
    if not files: continue
    p = os.path.join(WK, 'curation', kind + '.csv'); old = list(csv.DictReader(open(p))) if os.path.exists(p) else []
    hdr = list(old[0].keys()) if old else None; seen = {rkey(kind, key, o): i for i, o in enumerate(old)}; n = 0
    for f in files:
        for x in csv.DictReader(open(f)):
            x = {k: v for k, v in x.items() if k is not None}
            if json.dumps(x, sort_keys=True) in bad: continue
            k = rkey(kind, key, x)
            if k in seen: old[seen[k]] = x   # a later round's decision overrides an earlier one
            else: seen[k] = len(old); old.append(x)
            n += 1; hdr = hdr or list(x.keys())
    w = csv.DictWriter(open(p, 'w'), fieldnames=hdr, extrasaction='ignore'); w.writeheader(); w.writerows(old)
    print(f'  {kind}.csv +{n} = {len(old)}')
cj = os.path.join(RD, 'campaigns.json')
if os.path.exists(cj): shutil.copy(cj, os.path.join(WK, 'curation', 'campaigns.json')); print('  campaigns.json replaced')
