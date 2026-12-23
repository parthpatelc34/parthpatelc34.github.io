"""Structure build driver (STRUCTURE_DESIGN.md 6.2 / 6.4).

Runs every structure part in dependency order, integrates their outputs into combined tables,
fixes cross-part inconsistencies (id scheme, dangling references, cycles, echelon order) and
runs validation checks V1-V14, writing work/structure/validation.json.

Usage: python3 -I structure.py [--no-run]     (--no-run: integrate + validate existing part outputs)
Order: army (P1) -> lineage (P2) -> attach (P3) -> commanders (P4) -> events (P5) -> csa (P7) -> navy (P8)
Exit code 1 if a hard error check (V1, V9 cycles, V14, dangling references) fails.

Combined outputs (work/structure/):
  org_node.csv, org_node_name.csv, org_edge.csv, org_edge_conflict.csv,
  person_all.csv, person_alias_all.csv, command_assignment_all.csv, event_participation_all.csv,
  integration_conflicts.csv, validation.json
"""
import csv, hashlib, json, os, subprocess, sys, collections, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = '/Users/parthp/Downloads/DYER'
MASTER = f'{ROOT}/master/csv'
OUT = f'{ROOT}/work/structure'
csv.field_size_limit(10**9)
sys.path.insert(0, HERE)
from structure_common import ECHELON_RANK  # noqa: E402

PARTS = ['structure_army.py', 'structure_lineage.py', 'structure_attach.py', 'structure_commanders.py',
         'structure_events.py', 'structure_csa.py', 'structure_navy.py']

def h(p, s):
    return p + hashlib.sha1(s.encode()).hexdigest()[:10]

def rd(name):
    p = name if name.startswith('/') else f'{OUT}/{name}'
    if not os.path.exists(p):
        return []
    with open(p, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def wr(name, rows, cols=None):
    if cols is None:
        cols = []
        for r in rows:
            for k in r:
                if k not in cols:
                    cols.append(k)
    p = f'{OUT}/{name}'
    with open(p + '.tmp', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore', lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow(r)
    os.replace(p + '.tmp', p)

def mi(s):
    """'YYYY-MM[-DD]' -> month index, or None."""
    try:
        return int(s[:4]) * 12 + int(s[5:7]) - 1
    except (ValueError, TypeError, IndexError):
        return None

def di(s):
    try:
        return datetime.date(int(s[:4]), int(s[5:7]), int(s[8:10])).toordinal()
    except (ValueError, TypeError, IndexError):
        return None

def run_parts():
    for p in PARTS:
        t = datetime.datetime.now()
        r = subprocess.run([sys.executable, '-I', os.path.join(HERE, p)], cwd=HERE,
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        print(f'{p}: rc={r.returncode} {(datetime.datetime.now() - t).seconds}s', file=sys.stderr)
        if r.returncode != 0:
            print(r.stderr[-3000:], file=sys.stderr)
            sys.exit(f'part failed: {p}')

# --------------------------------------------------------------------------- integration
DISTRICT_LIKE = {'district', 'sub_district', 'post', 'defenses', 'other', 'detachment'}
BRIGADE_LIKE_OK_UNDER = {'separate_brigade', 'brigade', 'artillery_reserve'}
ECH = dict(ECHELON_RANK)
ECH.update({'separate_brigade': 4, 'independent_company': 1, 'cavalry_corps': 6, 'artillery_reserve': 4,
            'squadron': 2, 'legion': 3, 'nation': None, 'band': None})

def echelon_ok(c, p):
    """V2 rule with named exceptions. None = not checkable."""
    if c in DISTRICT_LIKE or p in DISTRICT_LIKE:
        return None
    rc, rp = ECH.get(c), ECH.get(p)
    if rc is None or rp is None:
        return None
    if c in BRIGADE_LIKE_OK_UNDER and p in ('department', 'army', 'military_division', 'corps', 'cavalry_corps', 'wing', 'division'):
        return True
    if c == 'army' and p in ('department', 'military_division'):
        return True          # army <= department
    if c in ('corps', 'cavalry_corps') and p in ('wing',):
        return False
    if c == 'wing' and p in ('corps', 'army', 'department'):
        return True          # "Right Wing, XIV Corps": wing of a corps is a sub-corps formation
    if c in ('division',) and p == 'wing':
        return True
    return rc < rp

CUR = f'{ROOT}/work/curation/structure'

def apply_edge_overrides(edges, nodes, ic):
    """Apply curation/structure/org_edge_override.csv (child,parent,from,to,action,source_page).

    action add  : new child->parent edge, basis 'curated', confidence 1.0; from/to default to the
                  child node's validity. Skips the echelon-order gate (checked by hand against the
                  source page) but not the dangling/self/cycle checks. Idempotent: an add whose
                  child->parent edge already exists only fills in missing dates.
    action drop : remove every child->parent edge (parent '*' = every edge of the child).
    action clip : set valid_from/valid_to (non-empty values only) on the child->parent edges.
    match_from  : optional (YYYY-MM). When set, drop/clip touch only the child->parent edge whose
                  current valid_from equals it; blank keeps the all-edges behaviour.
    Returns (edges, {child: parent} for adds) so army conflicts can show chosen_parent.
    """
    p = os.path.join(CUR, 'org_edge_override.csv')
    if not os.path.exists(p):
        return edges, {}
    added = {}
    for o in rd(p):
        c, par, act = o.get('child', '').strip(), o.get('parent', '').strip(), o.get('action', '').strip().lower()
        if not c or not act:
            continue
        match = [e for e in edges if e['child_id'] == c and (par == '*' or e['parent_id'] == par)]
        mf = (o.get('match_from') or '').strip()
        if mf and act in ('drop', 'clip'):
            # round 23: restrict drop/clip to the single edge whose current valid_from == match_from
            match = [e for e in match if (e.get('valid_from') or '') == mf]
        if act == 'drop':
            ids = {e['edge_id'] for e in match}
            edges = [e for e in edges if e['edge_id'] not in ids]
        elif act == 'clip':
            for e in match:
                if o.get('from'):
                    e['valid_from'] = o['from']
                if o.get('to'):
                    e['valid_to'] = o['to']
        elif act == 'add':
            if c not in nodes or par not in nodes:
                ic.append({'kind': 'override_dangling', 'ref': c + '>' + par, 'detail': 'unknown node',
                           'origin': 'curated'}); continue
            n = nodes[c]
            vf, vt = o.get('from') or n.get('valid_from', ''), o.get('to') or n.get('valid_to', '')
            # round 13: an add with explicit from AND to that no existing child->parent edge covers
            # (e.g. Part III attachment months outside the Part I troop-line dates) gets its own
            # dated edge instead of being absorbed; date-less adds keep the fill-only behaviour.
            of, ot = mi(o.get('from', '')), mi(o.get('to', ''))
            extend = match and of is not None and ot is not None and not any(
                mi(e['valid_from']) is not None and mi(e['valid_from']) <= of
                and ot <= (mi(e['valid_to']) if mi(e['valid_to']) is not None else mi(e['valid_from']))
                for e in match)
            if match and not extend:
                for e in match:
                    e['valid_from'] = e['valid_from'] or vf
                    e['valid_to'] = e['valid_to'] or vt
            elif extend:
                edges.append({'edge_id': h('G', 'curated|' + c + '|' + par + '|' + o['from'] + '|' + o['to']),
                              'child_id': c, 'parent_id': par, 'valid_from': o['from'], 'valid_to': o['to'],
                              'precision': 'month', 'basis': 'curated', 'confidence': '1.0', 'detachment': '',
                              'sources': o.get('source_page', '') or n.get('sources', ''), 'superseded_by': '',
                              'origin': 'curated'})
            else:
                edges.append({'edge_id': h('G', 'curated|' + c + '|' + par), 'child_id': c, 'parent_id': par,
                              'valid_from': vf, 'valid_to': vt, 'precision': 'month' if vf else '',
                              'basis': 'curated', 'confidence': '1.0', 'detachment': '',
                              'sources': o.get('source_page', '') or n.get('sources', ''), 'superseded_by': '',
                              'origin': 'curated'})
            added[c] = par
    return edges, added

def integrate():
    ic = []   # integration conflicts
    # ---- nodes
    army_nodes = rd('army_org_node.csv')
    csa_nodes = rd('csa_org_node.csv')
    nodes, order = {}, []
    for r in army_nodes:
        r['origin'] = 'army'
        nodes[r['node_id']] = r; order.append(r['node_id'])
    for r in csa_nodes:
        if r['node_id'] in nodes:
            continue
        r.setdefault('rep_node_id', r['node_id'])
        r['rep_node_id'] = r.get('rep_node_id') or r['node_id']
        r['origin'] = 'csa:' + r.get('origin', '')
        nodes[r['node_id']] = r; order.append(r['node_id'])
    # every master unit becomes a node (id scheme: legacy U... id), so participation/lineage never dangle
    units = rd(f'{MASTER}/units.csv')
    added_units = 0
    for u in units:
        if u['unit_id'] not in nodes:
            nodes[u['unit_id']] = {'node_id': u['unit_id'], 'kind': 'unit', 'echelon': u['echelon'] or 'other',
                                   'side': u['side'], 'number': u['number'], 'canonical_name': u['designation'],
                                   'short_name': u['designation'], 'valid_from': u['mustered_in'],
                                   'valid_to': u['mustered_out'], 'date_precision': '',
                                   'validity_basis': 'unit_muster', 'legacy_command_id': '',
                                   'legacy_unit_id': u['unit_id'], 'theater': '', 'rep_node_id': u['unit_id'],
                                   'sources': u['sources'], 'origin': 'units'}
            order.append(u['unit_id']); added_units += 1
    unit_info = {u['unit_id']: u for u in units}
    # ---- names
    names, seen = [], set()
    for f in ('army_org_node_name.csv', 'org_node_name_formerly.csv', 'csa_org_node_name.csv'):
        for r in rd(f):
            k = (r['node_id'], r['name'], r['name_kind'])
            if k not in seen and r['node_id'] in nodes:
                seen.add(k); names.append(r)
    # ---- edges
    edges = []
    for f, origin in (('army_org_edge.csv', 'army'), ('attach_org_edge.csv', 'attach'), ('csa_org_edge.csv', 'csa')):
        for r in rd(f):
            r['origin'] = origin; edges.append(r)
    edges, curated_children = apply_edge_overrides(edges, nodes, ic)
    kept = []
    seen_e = set()
    for e in edges:
        if e['edge_id'] in seen_e:
            continue
        seen_e.add(e['edge_id'])
        miss = [x for x in (e['child_id'], e['parent_id']) if x not in nodes]
        if miss:
            ic.append({'kind': 'dangling_edge', 'ref': e['edge_id'], 'detail': 'missing ' + ';'.join(miss),
                       'origin': e['origin']}); continue
        if e['child_id'] == e['parent_id']:
            ic.append({'kind': 'self_edge', 'ref': e['edge_id'], 'detail': e['child_id'], 'origin': e['origin']}); continue
        ok = echelon_ok(nodes[e['child_id']]['echelon'], nodes[e['parent_id']]['echelon'])
        if ok is False and e.get('basis') != 'curated':   # curated edges were checked against the source
            ic.append({'kind': 'echelon_order', 'ref': e['edge_id'],
                       'detail': f"{nodes[e['child_id']]['echelon']} {e['child_id']} under {nodes[e['parent_id']]['echelon']} {e['parent_id']}",
                       'origin': e['origin']}); continue
        kept.append(e)
    # ---- cycles: drop the lowest-confidence edge of every cycle that is co-valid in some month
    def conf(e):
        try:
            return float(e.get('confidence') or 0)
        except ValueError:
            return 0.0
    dropped = True
    while dropped:
        dropped = False
        adj = collections.defaultdict(list)
        for e in kept:
            adj[e['child_id']].append(e)
        color, stack_e, cyc = {}, [], None
        sys.setrecursionlimit(100000)
        def dfs(u):
            nonlocal cyc
            color[u] = 1
            for e in adj.get(u, ()):
                v = e['parent_id']
                if cyc:
                    return
                if color.get(v) == 1:
                    path = stack_e[[x['child_id'] for x in stack_e].index(v):] if v in [x['child_id'] for x in stack_e] else []
                    cyc = path + [e]; return
                if not color.get(v):
                    stack_e.append(e); dfs(v); stack_e.pop()
            color[u] = 2
        for n in sorted(adj):
            if not color.get(n):
                dfs(n)
            if cyc:
                break
        if cyc:
            lo = max(mi(e['valid_from']) or 0 for e in cyc)
            hi = min(mi(e['valid_to']) if mi(e['valid_to']) is not None else 10**6 for e in cyc)
            victim = min(cyc, key=lambda e: (conf(e), e['edge_id']))
            ic.append({'kind': 'cycle_break' if lo <= hi else 'cycle_static_only', 'ref': victim['edge_id'],
                       'detail': ' -> '.join([cyc[0]['child_id']] + [e['parent_id'] for e in cyc]), 'origin': victim['origin']})
            kept = [e for e in kept if e['edge_id'] != victim['edge_id']]
            dropped = True
    # ---- edge conflicts (design schema)
    econf = []
    for r in rd('attach_conflicts.csv'):
        r['origin'] = 'attach'; econf.append(r)
    for r in rd('army_conflicts.csv'):
        econf.append({'conflict_id': r['conflict_id'], 'child_id': r['child_id'], 'month': '',
                      'candidate_parents': r['candidate_parents'],
                      'chosen_parent': r['chosen_parent'] or curated_children.get(r['child_id'], ''),
                      'rule': 'parent_raw:' + r['reason'], 'curator_note': r['parent_raw'], 'origin': 'army'})
    # ---- V4 queue: overlapping non-detachment parents of one unit (strict interior overlap)
    byc = collections.defaultdict(list)
    for e in kept:
        if e['child_id'].startswith('U') and not e.get('detachment') and nodes[e['parent_id']]['kind'] == 'command':
            byc[e['child_id']].append(e)
    for c in sorted(byc):
        es = sorted(byc[c], key=lambda e: (e['valid_from'], e['edge_id']))
        for i in range(len(es)):
            for j in range(i + 1, len(es)):
                a, b = es[i], es[j]
                if a['parent_id'] == b['parent_id']:
                    continue
                fa, ta, fb, tb = mi(a['valid_from']), mi(a['valid_to']), mi(b['valid_from']), mi(b['valid_to'])
                if None in (fa, fb):
                    continue
                ta = ta if ta is not None else fa + 1
                tb = tb if tb is not None else fb + 1
                if fa < tb and fb < ta:
                    cand = sorted([{'parent': a['parent_id'], 'basis': a['basis'], 'edge_id': a['edge_id']},
                                   {'parent': b['parent_id'], 'basis': b['basis'], 'edge_id': b['edge_id']}],
                                  key=lambda x: x['edge_id'])
                    month = max(a['valid_from'], b['valid_from'])[:7]
                    econf.append({'conflict_id': h('X', 'v4|' + c + '|' + a['edge_id'] + '|' + b['edge_id']),
                                  'child_id': c, 'month': month, 'candidate_parents': json.dumps(cand, sort_keys=True),
                                  'chosen_parent': '', 'rule': 'overlap_' + '_'.join(sorted({a['basis'], b['basis']})),
                                  'curator_note': f"{max(fa, fb) and month}: {min(ta, tb) - max(fa, fb)} month(s) overlap",
                                  'origin': 'integration'})
    # ---- persons / assignments / participation unions
    persons, pseen = [], set()
    for f in ('person.csv', 'csa_person.csv'):
        for r in rd(f):
            if r['person_id'] not in pseen:
                pseen.add(r['person_id']); persons.append(r)
    aliases = rd('person_alias.csv') + rd('csa_person_alias.csv')
    assigns = []
    for f in ('command_assignment.csv', 'csa_command_assignment.csv'):
        for r in rd(f):
            if r['node_id'] not in nodes:
                ic.append({'kind': 'dangling_assignment_node', 'ref': r['assign_id'], 'detail': r['node_id'], 'origin': f}); continue
            if r['person_id'] not in pseen:
                ic.append({'kind': 'dangling_assignment_person', 'ref': r['assign_id'], 'detail': r['person_id'], 'origin': f}); continue
            assigns.append(r)
    parts = []
    for f in ('event_participation.csv', 'csa_event_participation.csv'):
        for r in rd(f):
            if r['node_id'] and r['node_id'] not in nodes:
                ic.append({'kind': 'dangling_participation_node', 'ref': r['event_id'], 'detail': r['node_id'], 'origin': f})
            parts.append(r)
    lineage = rd('org_lineage.csv')
    for r in lineage:
        for k in ('from_node', 'to_node'):
            if r[k] not in nodes:
                ic.append({'kind': 'dangling_lineage', 'ref': r[k], 'detail': r['raw'][:120], 'origin': 'lineage'})
    for r in ic:
        r['conflict_id'] = h('I', '|'.join([r['kind'], r['ref'], r['detail']]))
    node_rows = [nodes[k] for k in sorted(order)]
    wr('org_node.csv', node_rows, ['node_id', 'kind', 'echelon', 'side', 'number', 'canonical_name', 'short_name',
                                   'valid_from', 'valid_to', 'date_precision', 'legacy_command_id', 'legacy_unit_id',
                                   'theater', 'sources', 'rep_node_id', 'validity_basis', 'origin'])
    wr('org_node_name.csv', sorted(names, key=lambda r: (r['node_id'], r['name_kind'], r['name'])),
       ['node_id', 'name', 'name_kind', 'valid_from', 'valid_to', 'sources'])
    wr('org_edge.csv', sorted(kept, key=lambda e: e['edge_id']),
       ['edge_id', 'child_id', 'parent_id', 'valid_from', 'valid_to', 'precision', 'basis', 'confidence',
        'detachment', 'sources', 'superseded_by', 'origin'])
    wr('org_edge_conflict.csv', sorted(econf, key=lambda r: r['conflict_id']),
       ['conflict_id', 'child_id', 'month', 'candidate_parents', 'chosen_parent', 'rule', 'curator_note', 'origin'])
    wr('person_all.csv', sorted(persons, key=lambda r: r['person_id']),
       ['person_id', 'side', 'surname', 'given', 'initials', 'suffix', 'display_name', 'birth', 'death',
        'wikidata_qid', 'branch', 'sources'])
    wr('person_alias_all.csv', sorted(aliases, key=lambda r: (r['person_id'], r['alias'], r['alias_kind'])),
       ['person_id', 'alias', 'alias_kind', 'sources'])
    wr('command_assignment_all.csv', sorted(assigns, key=lambda r: r['assign_id']),
       ['assign_id', 'person_id', 'node_id', 'role', 'rank_raw', 'rank_norm', 'rank_kind', 'valid_from',
        'valid_to', 'precision', 'inferred', 'sources', 'conflict_flag'])
    wr('event_participation_all.csv', sorted(parts, key=lambda r: (r['event_id'], r['node_id'], r['basis'])),
       ['event_id', 'node_id', 'side', 'role', 'echelon_at_event_node_id', 'detachment', 'basis', 'sources', 'corroboration'])
    wr('integration_conflicts.csv', sorted(ic, key=lambda r: (r['kind'], r['conflict_id'])),
       ['conflict_id', 'kind', 'ref', 'detail', 'origin'])
    return dict(nodes=nodes, edges=kept, assigns=assigns, parts=parts, lineage=lineage, units=unit_info,
                ic=ic, added_units=added_units, econf=econf)

# --------------------------------------------------------------------------- validation
def validate(D):
    nodes, edges = D['nodes'], D['edges']
    res = {}
    def put(k, status, **kw):
        res[k] = dict(status=status, **kw)
    def ev(e):
        return (mi(e['valid_from']), mi(e['valid_to']))
    # V1 acyclic per month (static check after cycle breaking implies monthly acyclicity)
    adj = collections.defaultdict(set)
    for e in edges:
        adj[e['child_id']].add(e['parent_id'])
    state, cyc = {}, 0
    for s in sorted(adj):
        if state.get(s):
            continue
        st = [(s, iter(sorted(adj[s])))]; state[s] = 1
        while st:
            u, it = st[-1]
            v = next(it, None)
            if v is None:
                state[u] = 2; st.pop(); continue
            if state.get(v) == 1:
                cyc += 1
            elif not state.get(v):
                state[v] = 1; st.append((v, iter(sorted(adj.get(v, ())))))
    broken = sum(1 for r in D['ic'] if r['kind'].startswith('cycle'))
    put('V1_acyclic', 'PASS' if cyc == 0 else 'FAIL', cycles_remaining=cyc, cycle_edges_dropped=broken)
    # V2 echelon order
    bad = sum(1 for e in edges if echelon_ok(nodes[e['child_id']]['echelon'], nodes[e['parent_id']]['echelon']) is False)
    dropped = sum(1 for r in D['ic'] if r['kind'] == 'echelon_order')
    put('V2_echelon_order', 'PASS' if bad == 0 else 'FAIL', violations=bad, edges_dropped_to_queue=dropped,
        unchecked_edges=sum(1 for e in edges if echelon_ok(nodes[e['child_id']]['echelon'], nodes[e['parent_id']]['echelon']) is None))
    # V3 edge interval inside both nodes' validity (+-1 month)
    v3 = chk = 0
    for e in edges:
        f, t = ev(e)
        for n in (nodes[e['child_id']], nodes[e['parent_id']]):
            nf, nt = mi(n['valid_from']), mi(n['valid_to'])
            if f is None or (nf is None and nt is None):
                continue
            chk += 1
            if (nf is not None and f < nf - 1) or (nt is not None and t is not None and t > nt + 1):
                v3 += 1
    put('V3_edge_in_node_validity', 'PASS' if v3 == 0 else 'WARN', violations=v3, checked=chk,
        rate=round(v3 / max(1, chk), 4))
    # V4 one non-detachment parent per month for units (strict interior overlap)
    by = collections.defaultdict(list)
    for e in edges:
        if e['child_id'].startswith('U') and not e.get('detachment') and nodes[e['parent_id']]['kind'] == 'command':
            by[e['child_id']].append(e)
    queued = {(r['child_id'], r['month']) for r in D['econf']}
    queued_children = {r['child_id'] for r in D['econf']}
    v4 = v4q = 0
    for c, es in by.items():
        months = collections.defaultdict(set)
        for e in es:
            f, t = ev(e)
            if f is None:
                continue
            t = t if t is not None else f
            # valid_to is the boundary month: a transfer out at M and in at M is not an overlap
            for m in (range(f, t) if t > f else [f]):
                months[m].add(e['parent_id'])
        for m, ps in months.items():
            if len(ps) > 1:
                v4 += 1
                if c in queued_children:
                    v4q += 1
    put('V4_single_parent_per_month', 'PASS' if v4 == 0 else 'WARN', child_months_with_multiple_parents=v4,
        of_which_child_in_conflict_queue=v4q)
    # V5 regiment/battery coverage between muster-in and muster-out
    cov_tot = cov_hit = 0
    edges_by_child = collections.defaultdict(list)
    for e in edges:
        edges_by_child[e['child_id']].append(ev(e))
    for uid, u in D['units'].items():
        if u['echelon'] not in ('regiment', 'battery') or u['side'] != 'USA':
            continue
        a, b = mi(u['mustered_in']), mi(u['mustered_out'])
        if a is None or b is None or b < a or b - a > 72:
            continue
        iv = edges_by_child.get(uid, [])
        for m in range(a, b + 1):
            cov_tot += 1
            if any(f is not None and f <= m <= (t if t is not None else f) for f, t in iv):
                cov_hit += 1
    pct = round(100 * cov_hit / max(1, cov_tot), 2)
    put('V5_unit_parent_coverage', 'PASS' if pct >= 90 else 'WARN', coverage_pct=pct, unit_months=cov_tot, target_pct=90)
    # V6 one commanding assignment at a time (day precision, > 7 day overlaps)
    byn = collections.defaultdict(list)
    for a in D['assigns']:
        if a['role'] == 'commanding':
            f, t = di(a['valid_from']), di(a['valid_to'])
            if f and t:
                byn[a['node_id']].append((f, t, a['assign_id']))
    ov = ov7 = 0
    for n, L in byn.items():
        L.sort()
        for i in range(len(L)):
            for j in range(i + 1, len(L)):
                if L[j][0] > L[i][1]:
                    break
                d = min(L[i][1], L[j][1]) - L[j][0]
                if d > 0:
                    ov += 1
                    ov7 += d > 7
    put('V6_single_commander', 'PASS' if ov7 == 0 else 'WARN', day_overlaps=ov, overlaps_gt_7d=ov7,
        note='overlaps >7d are queued in commanders_conflicts.csv / csa_conflicts.csv')
    # V7 tenure within node validity +-1 month
    v7 = chk = 0
    for a in D['assigns']:
        n = nodes[a['node_id']]
        nf, nt = mi(n['valid_from']), mi(n['valid_to'])
        f, t = mi(a['valid_from']), mi(a['valid_to'])
        if f is None or (nf is None and nt is None):
            continue
        chk += 1
        if (nf is not None and f < nf - 1) or (nt is not None and t is not None and t > nt + 1):
            v7 += 1
    put('V7_tenure_in_node_validity', 'PASS' if v7 == 0 else 'WARN', violations=v7, checked=chk)
    # V8 lineage target begins within 1 month of source end
    v8 = chk = 0
    for r in D['lineage']:
        if r['from_node'] not in nodes or r['to_node'] not in nodes:
            continue
        se, ts = mi(nodes[r['from_node']]['valid_to']), mi(nodes[r['to_node']]['valid_from'])
        d = mi(r['date'])
        if r['lineage_type'] == 'dispersed':
            continue   # dispersed units go to already-existing commands; rule applies to redesignations
        if se is None or ts is None:
            continue
        chk += 1
        if abs(ts - se) > 1 and not (d is not None and abs(ts - d) <= 1):
            v8 += 1
    put('V8_lineage_timing', 'PASS' if v8 == 0 else 'WARN', violations=v8, checked_redesignations=chk)
    # V9 event_part_of acyclic and date containment
    evs = {r['event_id']: r for r in rd('event.csv')}
    pof = rd('event_part_of.csv')
    g = collections.defaultdict(set)
    dang9 = 0
    for r in pof:
        if r['child_id'] not in evs or r['parent_id'] not in evs:
            dang9 += 1; continue
        g[r['child_id']].add(r['parent_id'])
    state, cyc9 = {}, 0
    for s in sorted(g):
        if state.get(s):
            continue
        st = [(s, iter(sorted(g[s])))]; state[s] = 1
        while st:
            u, it = st[-1]
            v = next(it, None)
            if v is None:
                state[u] = 2; st.pop(); continue
            if state.get(v) == 1:
                cyc9 += 1
            elif not state.get(v):
                state[v] = 1; st.append((v, iter(sorted(g.get(v, ())))))
    v9d = chk = 0
    for r in pof:
        if r['confidence'] not in ('high', 'curated') or r['child_id'] not in evs or r['parent_id'] not in evs:
            continue
        c, p = evs[r['child_id']], evs[r['parent_id']]
        cs, ce = di(c['date_start']), di(c['date_end'] or c['date_start'])
        ps, pe = di(p['date_start']), di(p['date_end'] or p['date_start'])
        if None in (cs, ce, ps, pe):
            continue
        chk += 1
        if cs < ps - 1 or ce > pe + 1:
            v9d += 1
    put('V9_event_tree', 'PASS' if cyc9 == 0 and dang9 == 0 else 'FAIL', cycles=cyc9, dangling=dang9,
        date_containment_violations_high_conf=v9d, checked=chk)
    # V10/V12 casualties
    cas = rd('event_casualties.csv')
    def agg(r):
        try:
            return int(float(r['aggregate'] or 0))
        except ValueError:
            return 0
    tot = {}
    unit_sum = collections.Counter()
    for r in cas:
        if r['scope'] == 'event_total':
            tot[(r['event_id'], r['side'])] = agg(r)
        elif r['scope'] == 'unit':
            unit_sum[(r['event_id'], r['side'])] += agg(r)
    kids = collections.defaultdict(set)
    for r in pof:
        if r['confidence'] in ('high', 'curated'):
            kids[r['parent_id']].add(r['child_id'])
    v10 = chk = 0
    for (eid, side), t in tot.items():
        ch = [tot[(c, side)] for c in kids.get(eid, ()) if (c, side) in tot]
        if ch and t:
            chk += 1
            if sum(ch) > 1.1 * t:
                v10 += 1
    put('V10_no_double_count', 'PASS' if v10 == 0 else 'WARN', violations=v10, parents_checked=chk,
        note='violations mean children sum > parent total x1.1; the rollup (event_casualty_rollup.csv) uses own totals first, so it does not double count')
    v12 = sum(1 for k, s in unit_sum.items() if k in tot and tot[k] and s > tot[k])
    put('V12_unit_losses_le_event_total', 'PASS' if v12 == 0 else 'WARN', violations=v12,
        checked=sum(1 for k in unit_sum if k in tot and tot[k]))
    # V11 participation echelon join coverage (combined org_edge)
    ebc = collections.defaultdict(list)
    for e in edges:
        if nodes[e['parent_id']]['kind'] == 'command':
            ebc[e['child_id']].append(ev(e))
    n11 = hit = filled = 0
    for p in D['parts']:
        if not p['node_id'].startswith('U') or p['event_id'] not in evs:
            continue
        m = mi(evs[p['event_id']]['date_start'])
        if m is None:
            continue
        n11 += 1
        filled += bool(p.get('echelon_at_event_node_id'))
        if any(f is not None and f <= m <= (t if t is not None else f) for f, t in ebc.get(p['node_id'], ())):
            hit += 1
    put('V11_participation_echelon_coverage', 'PASS' if n11 and hit / n11 >= 0.9 else 'WARN',
        coverage_pct_combined_edges=round(100 * hit / max(1, n11), 2),
        echelon_at_event_filled_pct=round(100 * filled / max(1, n11), 2), rows=n11)
    # V13 navy
    va = rd('vessel_assignment.csv')
    vs = {r['vessel_id']: r for r in rd('vessel.csv')}
    byv = collections.defaultdict(list)
    for r in va:
        byv[r['vessel_id']].append((mi(r['valid_from']), mi(r['valid_to'])))
    v13a = 0
    for L in byv.values():
        L.sort(key=lambda x: (x[0] or 0))
        for i in range(1, len(L)):
            if L[i][0] is not None and L[i - 1][1] is not None and L[i][0] < L[i - 1][1]:
                v13a += 1
    v13b = 0
    for r in rd('vessel_command.csv'):
        v = vs.get(r['vessel_id'])
        if not v:
            v13b += 1; continue
        fd, c = mi(v.get('fate_date', '')), mi(v.get('commissioned', ''))
        f = mi(r['valid_from'])
        if f is not None and ((fd is not None and f > fd) or (c is not None and f < c)):
            v13b += 1
    put('V13_navy', 'PASS' if v13a == 0 and v13b == 0 else 'WARN', squadron_overlaps=v13a,
        command_outside_service=v13b, assignments=len(va))
    # V14 opposing refs resolved or raw
    orf = rd('opposing_ref.csv')
    bad14 = sum(1 for r in orf if r['status'] not in ('resolved', 'raw', 'ambiguous'))
    put('V14_opposing_ref_status', 'PASS' if bad14 == 0 else 'FAIL', bad=bad14,
        status_counts=dict(sorted(collections.Counter(r["status"] for r in orf).items())))
    # cross-part referential integrity
    dk = collections.Counter(r['kind'] for r in D['ic'])
    dangling = {k: v for k, v in dk.items() if k.startswith('dangling')}
    res['X_referential_integrity'] = dict(status='PASS' if not dangling else 'FAIL', dangling=dangling,
                                          units_added_as_nodes=D['added_units'])
    return res

def main():
    os.makedirs(OUT, exist_ok=True)
    if '--no-run' not in sys.argv:
        run_parts()
    D = integrate()
    V = validate(D)
    counts = {}
    for f in sorted(os.listdir(OUT)):
        if f.endswith('.csv'):
            with open(f'{OUT}/{f}', newline='', encoding='utf-8') as fh:
                counts[f] = sum(1 for _ in csv.reader(fh)) - 1
    queues = {k: v for k, v in counts.items() if 'conflict' in k}
    hard = [k for k, v in V.items() if v['status'] == 'FAIL']
    out = {'checks': V, 'hard_failures': hard, 'table_rows': counts, 'conflict_queues': queues,
           'integration_conflicts': dict(sorted(collections.Counter(r['kind'] for r in D['ic']).items()))}
    with open(f'{OUT}/validation.json', 'w') as f:
        json.dump(out, f, indent=1, sort_keys=True)
    for k, v in V.items():
        print(k, v['status'], {a: b for a, b in v.items() if a != 'status'})
    print('hard failures:', hard or 'none')
    sys.exit(1 if hard else 0)

if __name__ == '__main__':
    main()
