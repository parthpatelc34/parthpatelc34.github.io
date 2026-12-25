#!/usr/bin/env python3
"""browse_vessels.py -- rebuild only x/b/vessels (and its entry in x/b/index.json) with
prep_browse.py's own helpers, for data rounds that touch vessels and nothing else.
Usage: python -I browse_vessels.py <master_csv_dir> <structure_dir> <site_dir>"""
import ast, collections, csv, json, os, re, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
src = open(os.path.join(HERE, 'prep_browse.py'), encoding='utf-8').read()
tree = ast.parse(src)
keep = [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.Import, ast.ImportFrom))
        or (isinstance(n, ast.Assign) and all(isinstance(t, ast.Name) and t.id in ('PAGE', 'MAX_BYTES') for t in n.targets))]
g = {'__name__': 'prep_browse_helpers'}
exec(compile(ast.Module(body=keep, type_ignores=[]), 'prep_browse.py', 'exec'), g)
M, S, SITE = sys.argv[1:4]
g['B'] = B = os.path.join(SITE, 'x', 'b'); g['report'] = report = {}
csv.field_size_limit(10**9)
R, ids, num, natkey = g['R'], g['ids'], g['num'], g['natkey']
VES = R(S, 'vessel'); NP = R(S, 'naval_participation'); NE = R(M, 'naval_events')
# --- same as prep_browse.py "vessels" section ---
vev = collections.defaultdict(set)
for r in NP:
    if r['vessel_id']: vev[r['vessel_id']].add(r['naval_event_id'] or r['event_id'])
for n in NE:
    for v in ids(n['vessel_ids']): vev[v].add(n['naval_event_id'])
rows = [dict(id=v['vessel_id'], name=v['name'], side=v['side'], service=v['service'], type=v['vessel_type_norm'], guns=num(v['guns']),
             tons=num(v['tonnage']), fate=v['fate'][:60] or None, ev=len(vev[v['vessel_id']])) for v in VES]
d = os.path.join(B, 'vessels')
if os.path.isdir(d): shutil.rmtree(d)
g['emit']('vessels', 'Vessels', ['id', 'name', 'side', 'service', 'type', 'guns', 'tons', 'fate', 'ev'], rows,
     [('name', 'Name', lambda r: (natkey(r['name']), r['id'])), ('events', 'Most actions', lambda r: (-r['ev'], natkey(r['name'])))],
     [('side', 'Side', 'side'), ('service', 'Service', 'service'), ('type', 'Type', 'type')],
     {'kind': 'vessel', 'shard': 'x/s/navy.json', 'path': 've', 'key': 'id'})
ip = os.path.join(B, 'index.json'); ix = json.load(open(ip, encoding='utf-8'))
for e in ix['entities']:
    if e['key'] == 'vessels': e['total'] = report['vessels']['total']; e['pages'] = report['vessels']['pages']
open(ip, 'w', encoding='utf-8').write(g['dumps'](ix))
print('vessels', report['vessels'])
