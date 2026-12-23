#!/usr/bin/env python3
"""structure_events.py -- STRUCTURE_DESIGN.md phase P5 (event hierarchy, participation, casualties).

Reads   DYER/master/csv (read-only), optional DYER/work/structure/org_node.csv + org_edge.csv
        (from the P1/P3 parts, used only for echelon_at_event_node_id), and the curation seed
        DYER/work/curation/structure/event_part_of.csv (child,parent,relation; relation=drop removes).
Writes  DYER/work/structure/
          event.csv                  event(event_id,name,level,event_type,date_start,date_end,precision,
                                           theater,state,location_ids,sources)   (campaigns folded in)
          event_part_of.csv          (child_id,parent_id,relation,basis,confidence)  several parents allowed
          event_participation.csv    (event_id,node_id,side,role,echelon_at_event_node_id,detachment,
                                      basis,sources,corroboration)
          event_casualties.csv       (event_id,side,scope,node_id,killed,wounded,captured_missing,aggregate,
                                      inclusive_of_children,source_kind,sources)
          event_casualty_rollup.csv  derived rollup (event_id,side,killed,wounded,captured_missing,aggregate,
                                      basis,n_counted,counted_event_ids)
          events_conflicts.csv       review queue
          events_validation.csv      V9-V12 results
Deterministic and idempotent: no randomness, sorted outputs, ids from sha1 of stable keys.
Run: python3 -I structure_events.py
"""
import csv, os, re, sys, hashlib, datetime, collections

csv.field_size_limit(10**9)
ROOT = '/Users/parthp/Downloads/DYER'
MASTER = f'{ROOT}/master/csv'
OUT = f'{ROOT}/work/structure'
CUR = f'{ROOT}/work/curation/structure'
SEED = f'{CUR}/event_part_of.csv'

AGG_CONF = {'high', 'curated'}   # only these edges drive casualty aggregation


def rd(name, d=MASTER):
    with open(os.path.join(d, name), newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def wr(name, cols, rows):
    rows = sorted(rows, key=lambda r: tuple(str(r.get(c, '')) for c in cols))
    tmp = os.path.join(OUT, name + '.tmp')
    with open(tmp, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, '') for c in cols})
    os.replace(tmp, os.path.join(OUT, name))
    return len(rows)


def hid(prefix, key):
    return prefix + hashlib.sha1(key.encode()).hexdigest()[:10]


# ---------------- dates ----------------
def d_lo(s):
    s = (s or '').strip()
    try:
        if re.fullmatch(r'\d{4}-\d{2}-\d{2}', s):
            return datetime.date.fromisoformat(s)
        if re.fullmatch(r'\d{4}-\d{2}', s):
            return datetime.date(int(s[:4]), int(s[5:7]), 1)
        if re.fullmatch(r'\d{4}', s):
            return datetime.date(int(s), 1, 1)
    except ValueError:
        return None
    return None


def d_hi(s):
    s = (s or '').strip()
    try:
        if re.fullmatch(r'\d{4}-\d{2}-\d{2}', s):
            return datetime.date.fromisoformat(s)
        if re.fullmatch(r'\d{4}-\d{2}', s):
            y, m = int(s[:4]), int(s[5:7])
            nxt = datetime.date(y + (m == 12), m % 12 + 1, 1)
            return nxt - datetime.timedelta(days=1)
        if re.fullmatch(r'\d{4}', s):
            return datetime.date(int(s), 12, 31)
    except ValueError:
        return None
    return None


def interval(e):
    lo = d_lo(e['date_start'])
    hi = d_hi(e['date_end'] or e['date_start'])
    if lo and hi and hi < lo:
        hi = lo
    return lo, hi


ONE = datetime.timedelta(days=1)


def inside(c, p, slack=ONE):
    (cl, ch), (pl, ph) = c, p
    if not (cl and ch and pl and ph):
        return None
    return cl >= pl - slack and ch <= ph + slack


# ---------------- names ----------------
TYPE_WORDS = (r'battles?|skirmish(?:es)?|actions?|engagements?|assaults?|affairs?|siege|operations?|'
              r'combats?|capture|attack|bombardment|repulse|defen[cs]e|sortie|demonstrations?|'
              r'reconnaissance|scout|raid|expedition|pursuit|occupation|evacuation|campaign|mine explosion')
NAME_RE = re.compile(r'^(?:(?:' + TYPE_WORDS + r')\s*(?:,|and)?\s*)+(?:of|at|near|on|about|in|before|from|to|around)?\s*(?:the\s+)?', re.I)
STATE_RE = re.compile(r',\s*(?:[A-Z][a-z]{0,6}\.\s*)+(?:[A-Z][a-z]*\.?)?$|,\s*(?:N|S|W)\.\s*[A-Z]\.?\s*$|,\s*(?:Va|Md|Pa|Ga|Tenn|Ky|Mo|Ark|La|Miss|Ala|Fla|Tex|Kan|Kans)\.?$')


def core(name):
    n = re.sub(r'\([^)]*\)', ' ', name or '')
    n = n.split(';')[0]
    n = STATE_RE.sub('', n.strip())
    n = NAME_RE.sub('', n.strip())
    n = re.sub(r"[^\w' ]", ' ', n.lower())
    n = re.sub(r'\b(court house|c h)\b', 'courthouse', n)
    return ' '.join(n.split())


def name_match(child, parent):
    """child core equals parent core, or begins with it as whole words (Chickamauga Creek ~ Chickamauga)."""
    c, p = core(child), core(parent)
    if len(p) < 4 or not c:
        return False
    return c == p or c.startswith(p + ' ')


# ---------------- levels ----------------
def level_of(e):
    cat, et = e['category'], e['event_type']
    if cat == 'campaign':
        return 'campaign'
    if cat == 'operation':
        return 'operation'
    if cat == 'minor_combat':
        return 'skirmish'
    if cat == 'occupation' or et in ('garrison', 'occupation'):
        return 'garrison_action'
    if cat == 'combat':
        if et == 'battle':
            return 'battle'
        if et == 'siege':
            return 'operation'
        if et == 'skirmish':
            return 'skirmish'
        return 'engagement'
    return 'engagement'   # seizure, surrender, naval, other


LEVEL_RANK = {'campaign': 6, 'operation': 5, 'battle': 4, 'phase': 3, 'day': 3,
              'engagement': 2, 'skirmish': 1, 'garrison_action': 1}


def num(x):
    x = (x or '').replace(',', '').strip()
    try:
        return int(float(x))
    except ValueError:
        return None


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(CUR, exist_ok=True)
    if not os.path.exists(SEED):
        with open(SEED, 'w', newline='', encoding='utf-8') as f:
            csv.writer(f, lineterminator='\n').writerow(['child', 'parent', 'relation', 'note'])

    events = rd('events.csv')
    ev = {e['event_id']: e for e in events}
    camps = rd('campaigns.csv')
    cev = rd('campaign_events.csv')
    parts = rd('event_participants.csv')
    losses = rd('loss_records.csv')
    conflicts = []

    def conflict(kind, event_id, other_id, detail):
        conflicts.append({'conflict_id': hid('X', f'{kind}|{event_id}|{other_id}|{detail}'),
                          'kind': kind, 'event_id': event_id, 'other_id': other_id, 'detail': detail})

    # ---------- 1. events + campaigns folded ----------
    out_ev = {}
    for e in events:
        out_ev[e['event_id']] = {
            'event_id': e['event_id'], 'name': e['name'], 'level': level_of(e),
            'event_type': e['event_type'], 'date_start': e['date_start'], 'date_end': e['date_end'],
            'precision': e['date_precision'], 'theater': '', 'state': e['state'],
            'location_ids': e['locations'], 'sources': e['sources']}
    camp_eid = {}          # campaign_id -> event_id
    secondary_record = {}  # duplicate record event -> primary
    member_record = set()
    for c in camps:
        recs = sorted(r for r in c['record_event_ids'].split(';') if r)
        found = [r for r in recs if r in ev]
        for r in recs:
            if r not in ev:
                conflict('campaign_record_missing', '', r, f"campaign {c['campaign_id']} lists record event {r} absent from events.csv")
        camp_recs = sorted((r for r in found if ev[r]['category'] == 'campaign'),
                           key=lambda r: (-int(ev[r]['n_records'] or 0), r))
        for r in found:
            if ev[r]['category'] != 'campaign':
                member_record.add(r)   # a battle/operation listed as the record: ordinary member
        if camp_recs:
            prim = camp_recs[0]
            for r in camp_recs[1:]:
                secondary_record[r] = prim
                conflict('campaign_duplicate_record', prim, r,
                         f"campaign {c['campaign_id']} has several campaign-category record events; {r} not linked (possible duplicate of {prim})")
        else:
            prim = hid('E', 'campaign|' + c['campaign_id'])
            out_ev[prim] = {'event_id': prim, 'name': c['name'], 'event_type': c['kind'],
                            'date_start': c['start'], 'date_end': c['end'],
                            'precision': 'day' if len(c['start']) == 10 else ('month' if c['start'] else ''),
                            'state': c['states'], 'location_ids': '', 'sources': ''}
        camp_eid[c['campaign_id']] = prim
        o = out_ev[prim]
        o['level'] = 'campaign'
        o['theater'] = c['theater']
        if c['name'] and prim in ev and o['name'] != c['name']:
            pass  # keep event's printed name; campaign name stays in campaigns compatibility view
    camp_by_id = {c['campaign_id']: c for c in camps}

    iv = {k: interval(v) for k, v in out_ev.items()}

    # ---------- 2. event_part_of ----------
    edges = {}   # (child,parent) -> row

    def add_edge(child, parent, relation, basis, confidence):
        if child == parent or child not in out_ev or parent not in out_ev:
            return
        k = (child, parent)
        rank = {'curated': 4, 'high': 3, 'medium': 2, 'low': 1}
        if k in edges and rank[edges[k]['confidence']] >= rank[confidence]:
            return
        edges[k] = {'child_id': child, 'parent_id': parent, 'relation': relation,
                    'basis': basis, 'confidence': confidence}

    for c in camps:
        if c['parent_id']:
            if c['parent_id'] in camp_eid:
                add_edge(camp_eid[c['campaign_id']], camp_eid[c['parent_id']], 'in_campaign', 'campaign_list', 'high')
            else:
                conflict('campaign_parent_missing', camp_eid[c['campaign_id']], c['parent_id'], 'parent campaign id not found')
    for r in cev:
        cid, eid = r['campaign_id'], r['event_id']
        if cid not in camp_eid:
            conflict('campaign_missing', eid, cid, 'campaign_events row names unknown campaign')
            continue
        if eid in secondary_record or eid == camp_eid[cid]:
            continue
        if eid not in ev:
            conflict('event_missing', eid, cid, 'campaign_events row names unknown event')
            continue
        rel = 'in_campaign'
        if r['basis'] == 'curated':
            basis, conf = 'curated', 'high'
        elif r['basis'] == 'hint':
            basis, conf = 'campaign_list', 'high'
        else:   # units+dates: inferred membership, not used for totals
            basis, conf = 'campaign_list', 'medium'
        # campaign-level event inside another campaign
        add_edge(eid, camp_eid[cid], rel, basis, conf)

    # campaign membership index (high) for theater and for in_operation candidates
    camp_of = collections.defaultdict(set)
    for (ch, pa), r in edges.items():
        if r['relation'] == 'in_campaign':
            camp_of[ch].add(pa)

    # date + state + name containment candidates
    by_state = collections.defaultdict(list)
    for k, o in out_ev.items():
        for st in (o['state'] or '').split(';'):
            if st:
                by_state[st].append(k)
    for st, ids in by_state.items():
        parents = [p for p in ids if out_ev[p]['level'] in ('battle', 'operation', 'engagement') and iv[p][0]]
        for p in parents:
            plev = out_ev[p]['level']
            pl, ph = iv[p]
            span = (ph - pl).days
            if plev == 'engagement' and span < 1:
                continue   # one-day engagements are not containers
            for c in ids:
                if c == p or not iv[c][0]:
                    continue
                clev = out_ev[c]['level']
                if clev in ('campaign', 'operation') or LEVEL_RANK[clev] > LEVEL_RANK[plev]:
                    continue
                if plev == 'engagement' and clev != 'skirmish':
                    continue
                if not inside(iv[c], iv[p]):
                    continue
                if iv[c] == iv[p] and LEVEL_RANK[clev] == LEVEL_RANK[plev]:
                    continue
                nm = name_match(out_ev[c]['name'], out_ev[p]['name'])
                if plev == 'operation':
                    if not nm:
                        continue
                    add_edge(c, p, 'in_operation', 'name', 'high')
                elif nm:
                    add_edge(c, p, 'component_of', 'name', 'high')
                elif span <= 31 and clev in ('skirmish', 'engagement', 'garrison_action') and LEVEL_RANK[clev] < LEVEL_RANK[plev] \
                        and (ev.get(c, {}).get('campaign_id') or '') == (ev.get(p, {}).get('campaign_id') or 'x'):
                    add_edge(c, p, 'component_of', 'date_containment', 'low')

    # a child with high component_of edges to two non-nested parents is ambiguous -> demote
    hi_par = collections.defaultdict(list)
    for (ch, pa), r in edges.items():
        if r['relation'] in ('component_of', 'in_operation') and r['confidence'] == 'high':
            hi_par[ch].append(pa)
    for ch, ps in hi_par.items():
        if len(ps) < 2:
            continue
        ps = sorted(ps)
        nested = all(any((a, b) in edges or (b, a) in edges for b in ps if b != a) for a in ps)
        if not nested:
            for pa in ps:
                edges[(ch, pa)]['confidence'] = 'medium'
            conflict('ambiguous_container', ch, ';'.join(ps), 'name+date match to several unrelated containers; demoted to medium')

    # curated seed
    for r in rd(os.path.basename(SEED), CUR):
        ch, pa, rel = r.get('child', ''), r.get('parent', ''), r.get('relation', '')
        if rel == 'drop':
            edges.pop((ch, pa), None)
        elif ch in out_ev and pa in out_ev and rel:
            edges.pop((ch, pa), None)
            add_edge(ch, pa, rel, 'curated', 'curated')
        else:
            conflict('seed_unresolved', ch, pa, f'curation row not applied: {rel}')

    # V9 part 2 (dates): aggregating edge with child outside parent (+-1 day) -> demote + queue
    for k, r in sorted(edges.items()):
        if r['confidence'] == 'high':
            ok = inside(iv[k[0]], iv[k[1]])
            if ok is False:
                r['confidence'] = 'medium'
                conflict('part_of_dates_outside', k[0], k[1],
                         f"child {out_ev[k[0]]['date_start']}..{out_ev[k[0]]['date_end']} outside parent "
                         f"{out_ev[k[1]]['date_start']}..{out_ev[k[1]]['date_end']}; demoted to medium")

    # cycle removal (V9 part 1): drop lowest-confidence edge in any cycle among aggregating edges
    def find_cycle(es):
        g = collections.defaultdict(list)
        for (ch, pa) in es:
            g[ch].append(pa)
        for v in g:
            g[v].sort()
        color = {}
        for s in sorted(g):
            if s in color:
                continue
            stack = [(s, iter(g[s]))]
            path = [s]
            color[s] = 1
            while stack:
                v, it = stack[-1]
                nx = next(it, None)
                if nx is None:
                    color[v] = 2
                    stack.pop()
                    path.pop()
                elif color.get(nx) == 1:
                    i = path.index(nx)
                    cyc = path[i:] + [nx]
                    return list(zip(cyc[:-1], cyc[1:]))
                elif nx not in color:
                    color[nx] = 1
                    stack.append((nx, iter(g.get(nx, []))))
                    path.append(nx)
        return None
    while True:
        cyc = find_cycle(list(edges))
        if not cyc:
            break
        rank = {'curated': 4, 'high': 3, 'medium': 2, 'low': 1}
        worst = min(cyc, key=lambda k: (rank[edges[k]['confidence']], k))
        conflict('part_of_cycle', worst[0], worst[1], 'edge removed to break cycle ' + ' > '.join(a for a, _ in cyc))
        edges.pop(worst)

    # theater from unique campaign
    for k, o in out_ev.items():
        if not o['theater']:
            th = {out_ev[p]['theater'] for p in camp_of.get(k, ()) if out_ev[p]['theater']}
            if len(th) == 1:
                o['theater'] = th.pop()

    # ---------- 3. participation ----------
    svc = collections.defaultdict(list)
    with open(f'{MASTER}/unit_service.csv', newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            if r['event_id']:
                svc[(r['event_id'], r['unit_id'])].append(r)
    unit_loss_pairs = {(r['event_id'], r['unit_id']) for r in losses if r['event_id'] and r['unit_id']}

    # optional echelon join from P1/P3 outputs
    node_of_unit, parent_edges, node_echelon = {}, collections.defaultdict(list), {}
    on, oe = f'{OUT}/org_node.csv', f'{OUT}/org_edge.csv'
    if not (os.path.exists(on) and os.path.exists(oe)):   # P1/P3 part writes army_ prefixed files
        on, oe = f'{OUT}/army_org_node.csv', f'{OUT}/army_org_edge.csv'
    if os.path.exists(on) and os.path.exists(oe):
        for r in rd(os.path.basename(on), OUT):
            node_echelon[r.get('node_id', '')] = r.get('echelon', '')
            if r.get('legacy_unit_id'):
                node_of_unit[r['legacy_unit_id']] = r['node_id']
        for r in rd(os.path.basename(oe), OUT):
            if r.get('superseded_by'):
                continue
            parent_edges[r.get('child_id', '')].append(r)

    def echelon_at(node, date):
        if not node or not date:
            return ''
        hits = set()
        for r in parent_edges.get(node, ()):
            lo, hi = d_lo(r.get('valid_from')), d_hi(r.get('valid_to'))
            if lo and lo <= date and (hi is None or date <= hi) and node_echelon.get(r['parent_id']) == 'brigade' \
                    and not r.get('detachment'):
                hits.add(r['parent_id'])
        return hits.pop() if len(hits) == 1 else ''

    REV = re.compile(r'\(reserve[sd]?\)|\bin reserve\b|\bas reserve\b', re.I)
    RSUP = re.compile(r'\bin support of\b|\bsupporting\b|\(support\)', re.I)
    RDEF = re.compile(r'^\s*defen[cs]e of\b', re.I)
    PART2_LIST = re.compile(r'[A-Z]{4,}\s*-{2,}')
    ENG_TYPES = {'battle', 'engagement', 'action', 'assault', 'skirmish', 'affair'}
    part_rows = []
    for p in parts:
        eid, uid = p['event_id'], p['unit_id']
        rows = svc.get((eid, uid), [])
        texts = [r['text'] for r in rows]
        types = {r['service_type'] for r in rows}
        role = 'unknown'
        if any(REV.search(t) for t in texts):
            role = 'reserve'
        elif any(RSUP.search(t) for t in texts):
            role = 'support'
        elif any(RDEF.search(t) for t in texts) or (ev.get(eid, {}).get('category') == 'occupation') \
                or types & {'garrison', 'guard', 'occupation'}:
            role = 'garrison'
        elif (eid, uid) in unit_loss_pairs or any(r['service_type'] in ENG_TYPES and not PART2_LIST.search(r['text'])
                                                  for r in rows):
            role = 'engaged'
        elif 'pursuit' in types:
            role = 'pursuit'
        elif 'demonstration' in types:
            role = 'demonstration'
        elif p['detachment']:
            role = 'detachment'
        node = node_of_unit.get(uid, uid)
        part_rows.append({'event_id': eid, 'node_id': node, 'side': p['side'], 'role': role,
                          'echelon_at_event_node_id': echelon_at(node_of_unit.get(uid), iv.get(eid, (None,))[0]),
                          'detachment': p['detachment'], 'basis': p['basis'], 'sources': p['sources'],
                          'corroboration': p['corroboration']})

    # ---------- 4. casualties ----------
    cas = []
    lr_tot = collections.defaultdict(list)
    for r in losses:
        if r['event_id'] and not r['unit_id'] and r['record_kind'] in ('event_losses', 'other'):
            lr_tot[r['event_id']].append(r)
        elif r['event_id'] and r['unit_id']:
            cas.append({'event_id': r['event_id'], 'side': 'USA', 'scope': 'unit', 'node_id': node_of_unit.get(r['unit_id'], r['unit_id']),
                        'killed': r['killed'], 'wounded': r['wounded'], 'captured_missing': r['captured_missing'],
                        'aggregate': r['aggregate'], 'inclusive_of_children': 'False',
                        'source_kind': 'loss_records:' + r['record_kind'], 'sources': r['sources']})
    tot = {}   # (event, side) -> row
    for e in events:
        eid = e['event_id']
        if eid in secondary_record:
            continue
        for side, pre in (('USA', 'union_'), (e['opp_side'] or 'CSA', 'opp_')):
            vals = {k: e[pre + k] for k in ('killed', 'wounded', 'captured_missing', 'aggregate')}
            if not any(vals.values()):
                continue
            src, kind = e['sources'], 'events'
            if side == 'USA':
                rs = lr_tot.get(eid, [])
                same = [r for r in rs if r['aggregate'] == vals['aggregate']]
                if same:
                    src, kind = ';'.join(sorted({r['sources'] for r in same})), 'loss_records:event_losses'
                if rs and not same:
                    conflict('loss_total_disagree', eid, ';'.join(sorted(r['row_id'] for r in rs)),
                             f"events.union_aggregate={vals['aggregate']} vs loss_records {[r['aggregate'] for r in rs]}")
                if len({r['aggregate'] for r in rs}) > 1:
                    conflict('loss_total_multiple', eid, ';'.join(sorted(r['row_id'] for r in rs)),
                             f"several event_losses totals {[r['aggregate'] for r in rs]}")
            tot[(eid, side)] = dict(event_id=eid, side=side, scope='event_total', node_id='', **vals,
                                    inclusive_of_children='False', source_kind=kind, sources=src)

    agg = collections.defaultdict(list)   # parent -> children (aggregating edges)
    par = collections.defaultdict(list)
    for (ch, pa), r in edges.items():
        if r['confidence'] in AGG_CONF:
            agg[pa].append(ch)
            par[ch].append(pa)
    for k in agg:
        agg[k].sort()

    def descendants(n, seen=None):
        seen = set() if seen is None else seen
        for c in agg.get(n, ()):
            if c not in seen:
                seen.add(c)
                descendants(c, seen)
        return seen

    def counted(n, side, memo):
        """events whose own totals are counted for n (stop descending at an own total)."""
        if (n, side) in memo:
            return memo[(n, side)]
        memo[(n, side)] = set()   # cycle guard
        if (n, side) in tot:
            res = {n}
        else:
            res = set()
            for c in agg.get(n, ()):
                res |= counted(c, side, memo)
            # drop any counted event that is a descendant of another counted event
            res = {x for x in res if not any(x in descendants(y) for y in res if y != x)}
        memo[(n, side)] = res
        return res

    FIELDS = ('killed', 'wounded', 'captured_missing', 'aggregate')

    def ssum(ids, side):
        s = {f: 0 for f in FIELDS}
        for i in ids:
            for f in FIELDS:
                s[f] += num(tot[(i, side)][f]) or 0
        return s

    rollup, v10 = [], []
    disputed = set()
    memo = {}
    sides = sorted({s for (_, s) in tot})
    for (eid, side), row in sorted(tot.items()):
        if agg.get(eid):
            kids = set()
            for c in agg[eid]:
                kids |= counted(c, side, memo)
            kids = {x for x in kids if not any(x in descendants(y) for y in kids if y != x)}
            if kids:
                row['inclusive_of_children'] = 'True'
                s = ssum(kids, side)
                pa = num(row['aggregate'])
                ok = pa is None or s['aggregate'] <= pa * 1.1
                v10.append((eid, side, pa, s['aggregate'], len(kids), ok))
                if not ok:
                    disputed.add((eid, side))
                    row['inclusive_of_children'] = 'False'
                    conflict('casualty_children_exceed_parent', eid, ';'.join(sorted(kids)),
                             f"{side}: children sum {s['aggregate']} > parent {pa} x1.1; inclusive flag withheld")
    for n in sorted(out_ev):
        for side in sides:
            ids = counted(n, side, memo)
            if not ids:
                continue
            s = ssum(ids, side)
            basis = 'own_total' if ids == {n} else 'children_sum'
            if basis == 'own_total':
                s = {f: tot[(n, side)][f] for f in FIELDS}
                if (n, side) in disputed:
                    basis = 'own_total_disputed'   # children exceed it; see events_conflicts
            rollup.append(dict(event_id=n, side=side, **s, basis=basis, n_counted=len(ids),
                               counted_event_ids=';'.join(sorted(ids)) if basis == 'children_sum' else n))
    cas.extend(tot.values())

    # V12: unit-level losses at an event <= event total
    v12 = []
    unit_sum = collections.Counter()
    for r in cas:
        if r['scope'] == 'unit':
            unit_sum[r['event_id']] += num(r['aggregate']) or 0
    for eid, s in sorted(unit_sum.items()):
        t = tot.get((eid, 'USA'))
        if t and num(t['aggregate']) is not None:
            ok = s <= num(t['aggregate'])
            v12.append((eid, s, num(t['aggregate']), ok))
            if not ok:
                conflict('unit_losses_exceed_event_total', eid, '', f'unit sum {s} > event total {t["aggregate"]}')

    # ---------- write ----------
    n = {}
    n['event.csv'] = wr('event.csv', ['event_id', 'name', 'level', 'event_type', 'date_start', 'date_end', 'precision',
                                      'theater', 'state', 'location_ids', 'sources'], out_ev.values())
    n['event_part_of.csv'] = wr('event_part_of.csv', ['child_id', 'parent_id', 'relation', 'basis', 'confidence'],
                                edges.values())
    n['event_participation.csv'] = wr('event_participation.csv',
                                      ['event_id', 'node_id', 'side', 'role', 'echelon_at_event_node_id', 'detachment',
                                       'basis', 'sources', 'corroboration'], part_rows)
    n['event_casualties.csv'] = wr('event_casualties.csv',
                                   ['event_id', 'side', 'scope', 'node_id', 'killed', 'wounded', 'captured_missing',
                                    'aggregate', 'inclusive_of_children', 'source_kind', 'sources'], cas)
    n['event_casualty_rollup.csv'] = wr('event_casualty_rollup.csv',
                                        ['event_id', 'side', 'killed', 'wounded', 'captured_missing', 'aggregate',
                                         'basis', 'n_counted', 'counted_event_ids'], rollup)
    n['events_conflicts.csv'] = wr('events_conflicts.csv', ['conflict_id', 'kind', 'event_id', 'other_id', 'detail'],
                                   {c['conflict_id']: c for c in conflicts}.values())

    # validation summary
    val = []
    aggedges = [k for k, r in edges.items() if r['confidence'] in AGG_CONF]
    val.append({'check': 'V9a_acyclic', 'result': 'pass' if not find_cycle(list(edges)) else 'fail', 'detail': f'{len(edges)} edges'})
    bad = [k for k in aggedges if inside(iv[k[0]], iv[k[1]]) is False]
    val.append({'check': 'V9b_child_dates_in_parent_aggregating', 'result': 'pass' if not bad else 'fail',
                'detail': f'{len(bad)} of {len(aggedges)} aggregating edges outside +-1 day'})
    allbad = [k for k in edges if inside(iv[k[0]], iv[k[1]]) is False]
    val.append({'check': 'V9c_child_dates_in_parent_all', 'result': 'info',
                'detail': f'{len(allbad)} of {len(edges)} edges (medium/low incl.) outside +-1 day'})
    f10 = [x for x in v10 if not x[5]]
    val.append({'check': 'V10_no_double_count', 'result': 'pass' if not f10 else 'flagged',
                'detail': f'{len(v10)} parents with counted children; {len(f10)} exceed x1.1 (queued, inclusive flag withheld)'})
    cov = sum(1 for r in part_rows if r['echelon_at_event_node_id'])
    val.append({'check': 'V11_echelon_join_coverage', 'result': 'info' if node_of_unit else 'not_run',
                'detail': f'{cov}/{len(part_rows)} participation rows joined' + ('' if node_of_unit else ' (org_node/org_edge absent)')})
    f12 = [x for x in v12 if not x[3]]
    val.append({'check': 'V12_unit_losses_le_event_total', 'result': 'pass' if not f12 else 'flagged',
                'detail': f'{len(v12)} events checked; {len(f12)} exceed'})
    wr('events_validation.csv', ['check', 'result', 'detail'], val)
    for k, v in n.items():
        print(f'{k}\t{v}')
    for r in val:
        print(r['check'], r['result'], r['detail'], sep='\t')


if __name__ == '__main__':
    main()
