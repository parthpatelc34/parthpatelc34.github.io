#!/usr/bin/env python3
"""or_naval_dyer.py -- owner rule (2026-12-24): only Dyer events on the site.

Official Records naval events are kept only when the incident is also in Dyer:
curation/or_naval_event_map.csv maps the OR event to the Dyer event, whose name and
date the site then shows; the ship names, roles and OR page citations are kept.
OR naval events whose OR event is not in the map are dropped.

Applies to structure/naval_participation.csv and to x/s/navy.json of each site
given, and removes the ships in curation/or_vessel_drop.csv. Idempotent. Usage:
  python -I or_naval_dyer.py <structure_dir> <site_dir> [<site_dir> ...]
structure_navy.py applies the same map when it is re-run.
"""
import csv, hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, '..', 'curation', 'or_naval_event_map.csv')
DROPV = os.path.join(HERE, '..', 'curation', 'or_vessel_drop.csv')   # OR-only ships left with no event (owner, 2026-12-25)
cid = lambda p, k: p + hashlib.sha1(k.encode()).hexdigest()[:10]


def load_map():
    m = {}
    for r in csv.DictReader(open(MAP, encoding='utf8')):
        m[cid('E', 'OR_S1V1|' + r['or_event_id'])] = r['dyer_event_id']
    return m



def main(sdir, sites):
    M = load_map()
    # 1. structure csv
    p = os.path.join(sdir, 'naval_participation.csv')
    rows = list(csv.DictReader(open(p, encoding='utf8')))
    cols = list(rows[0].keys())
    out, seen, drop, moved = [], {}, 0, 0
    for r in rows:
        if r['basis'].startswith('OR'):
            if r['event_id'] in M: r['event_id'] = M[r['event_id']]; moved += 1
            elif r['event_id'] in set(M.values()): pass   # already moved on an earlier run
            else: drop += 1; continue
        k = (r['event_id'], r['vessel_id'])
        if k in seen:   # same ship already at this Dyer event: keep the first, add the sources
            o = seen[k]; o['sources'] = ';'.join(dict.fromkeys((o['sources'] + ';' + r['sources']).split(';')))
            continue
        seen[k] = r; out.append(r)
    with open(p, 'w', encoding='utf8', newline='') as f:
        w = csv.DictWriter(f, cols, lineterminator='\n'); w.writeheader(); w.writerows(out)
    print(f'naval_participation: {moved} moved to Dyer events, {drop} dropped, {len(rows) - len(out) - drop} merged, {len(out)} rows')
    # 1b. ships dropped by the owner: out of every vessel table
    dv = {r['vessel_id'] for r in csv.DictReader(open(DROPV, encoding='utf8'))}
    for t in ('vessel', 'vessel_name', 'vessel_assignment', 'vessel_command', 'naval_participation'):
        p = os.path.join(sdir, t + '.csv')
        rows = list(csv.DictReader(open(p, encoding='utf8'))); cols = list(rows[0].keys())
        out = [r for r in rows if r['vessel_id'] not in dv]
        if len(out) != len(rows):
            with open(p, 'w', encoding='utf8', newline='') as f:
                w = csv.DictWriter(f, cols, lineterminator='\n'); w.writeheader(); w.writerows(out)
        print(f'{t}: {len(rows) - len(out)} rows of dropped ships removed')
    # 2. site navy.json
    for s in sites:
        p = os.path.join(s, 'x', 's', 'navy.json')
        n = json.load(open(p, encoding='utf8'))
        core = {e[0] for e in json.load(open(os.path.join(s, 'core.json'), encoding='utf8'))['events']}
        d = mv = 0
        for v in n['ve'].values():
            if not v.get('ev'): continue
            keep, at = [], {}
            for x in v['ev']:
                if x[0] in M: x = [M[x[0]]] + x[1:]; mv += 1
                if x[0] not in core: d += 1; continue          # OR-only event, not in Dyer
                if x[0] in at:                                  # duplicate ship at one event
                    o = at[x[0]]
                    if len(x) > 3 and x[3]: o[3] = ';'.join(dict.fromkeys(((o[3] if len(o) > 3 else '') + ';' + x[3]).strip(';').split(';')))
                    continue
                x = list(x); at[x[0]] = x; keep.append(x)
            if keep: v['ev'] = keep
            else: v.pop('ev')
        nv = len(n['ve']); n['ve'] = {k: v for k, v in n['ve'].items() if k not in dv}
        n['as'] = [a for a in n.get('as', []) if a[0] not in dv]
        print(f'{s}: {nv - len(n["ve"])} ships removed')
        json.dump(n, open(p, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
        print(f'{s}: {mv} ship entries moved, {d} dropped')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
