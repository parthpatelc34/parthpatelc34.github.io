#!/usr/bin/env python3
"""Candidate duplicate-event clusters for agent review (same state, start dates within 4 days, shared
name token or shared place). Usage: python3 -I dedupe_candidates.py <work_dir> [n_batches]
-> <work>/clean/dedupe/in_NN.json; review with dedupe_workflow.js; verdicts go to curation/event_merges.csv."""
import csv, re, collections, datetime, json, os, sys
csv.field_size_limit(10**9)
LOOSE = '--loose' in sys.argv; sys.argv = [a for a in sys.argv if a != '--loose']
WK = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 16
done = set()
mf = os.path.join(WK, 'curation', 'event_merges.csv')
if os.path.exists(mf):
    for r in csv.DictReader(open(mf)): done.update([r['event_id'], r['into_event_id']])
E = [e for e in csv.DictReader(open(os.path.join(WK, 'resolved', 'events.csv'))) if e['event_class'] in ('combat', 'operation', 'movement')]
STOP = re.compile(r"\b(battle|battles|skirmish(es)?|actions?|engagements?|affair|combat|siege|assaults?|attacks?|operations?|expedition|scout|reconn?aissance|raid|capture|defen[cs]e|surrender|and|of|at|on|near|the|from|to|about|in|fight|penna|heights?|station|ford|creek|river|road|mountain|ferry|court|house|gap|hill|church|landing|bridge|cross|roads|mills?|county)\b")
def toks(n): return {t for t in STOP.sub(' ', re.sub(r'[^a-z ]', ' ', n.lower())).split() if len(t) > 3}
def d(s):
    try: return datetime.date.fromisoformat(s[:10])
    except Exception:
        try: return datetime.date.fromisoformat(s[:7] + '-01')
        except Exception: return None
for e in E: e['_t'] = toks(e['name'] + ' ' + ' '.join(e['name_variants'].split(';')[:3])); e['_d'] = d(e['date_start']); e['_e'] = d(e['date_end']) or e['_d']
by = collections.defaultdict(list)
for i, e in enumerate(E):
    if e['_d']: by[e['state'] or '?'].append(i)
par = list(range(len(E)))
def f(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
for st, idx in by.items():
    idx.sort(key=lambda i: E[i]['_d'])
    for a in range(len(idx)):
        for b in range(a + 1, len(idx)):
            x, y = E[idx[a]], E[idx[b]]
            if (y['_d'] - x['_d']).days > 4: break
            if (x['_t'] & y['_t']) or (set(x['locations'].split(';')) & set(y['locations'].split(';')) - {''}): par[f(idx[a])] = f(idx[b])
if LOOSE:   # round 2: ignore state (W.Va./Va., blank), pair on a shared distinctive token + overlapping date ranges; only same-class pairs
    tk = collections.defaultdict(list)
    for i, e in enumerate(E):
        if e['_d']:
            for t in e['_t']: tk[t].append(i)
    par = list(range(len(E)))
    for t, idx in tk.items():
        if len(idx) > 400: continue
        idx.sort(key=lambda i: E[i]['_d'])
        for a in range(len(idx)):
            for b in range(a + 1, len(idx)):
                x, y = E[idx[a]], E[idx[b]]
                if (y['_d'] - x['_d']).days > 31: break
                if x['event_class'] != y['event_class']: continue
                if y['_d'] <= x['_e'] + datetime.timedelta(days=1) and x['state'] != y['state'] or (x['_d'] == y['_d'] and x['_e'] == y['_e'] is not None and len(x['_t'] & y['_t']) >= 1 and (x['_e'] - x['_d']).days >= 1): par[f(idx[a])] = f(idx[b])
G = collections.defaultdict(list)
for i in range(len(E)): G[f(i)].append(i)
P = collections.Counter(p['event_id'] for p in csv.DictReader(open(os.path.join(WK, 'resolved', 'event_participants.csv'))))
cl = []
for g in G.values():
    if len(g) < 2: continue
    g.sort(key=lambda i: (E[i]['_d'], E[i]['name']))
    for k in range(0, len(g), 30):   # big chained clusters are split into date-ordered windows (overlapping by 5)
        w = g[max(0, k - 5):k + 30]
        if len(w) > 1: cl.append(w)
rows = []
for k, g in enumerate(cl):
    rows.append({'cluster': k, 'events': [{'event_id': E[i]['event_id'], 'name': E[i]['name'], 'class': E[i]['event_class'], 'type': E[i]['event_type'], 'start': E[i]['date_start'],
        'end': E[i]['date_end'], 'state': E[i]['state'], 'units': P[E[i]['event_id']], 'records': E[i]['n_records'], 'parts': E[i]['parts'], 'variants': E[i]['name_variants'][:150],
        'troops': E[i]['union_units_raw'][:120], 'losses': E[i]['union_aggregate']} for i in g if E[i]['event_id'] not in done or True]})
os.makedirs(os.path.join(WK, 'clean', 'dedupe'), exist_ok=True)
for b in range(N): json.dump(rows[b::N], open(os.path.join(WK, 'clean', 'dedupe', f'in_{b:02d}.json'), 'w'), indent=0)
print(len(rows), 'clusters,', sum(len(r['events']) for r in rows), 'event slots, in', N, 'batches')
