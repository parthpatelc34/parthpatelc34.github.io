"""P3 attachment reconciliation (STRUCTURE_DESIGN.md 1.3 step 4-5).

Resolves master unit_attachments string paths (corps -> division -> brigade) top-down by
date against the P1 tree (work/structure/army_org_node.csv / army_org_edge.csv), then
reconciles them against Part I troop-line edges by source priority.

Outputs (work/structure/):
  attach_resolved.csv     one row per attachment row: resolution status + resolved node
  attach_org_edge.csv     NEW unit->command edges (org_edge schema) for windows with no Part I edge
  attach_conflicts.csv    org_edge_conflict rows (conflict_id, child_id, month, candidate_parents,
                          chosen_parent, rule, curator_note)
  attach_unparsed_corps.csv  distinct corps strings that the grammar does not resolve (curation)
  attach_validation.json
Deterministic: sorted inputs, sha1 ids. Run: python3 -I structure_attach.py
"""
import csv, hashlib, json, os, re, sys, collections

ROOT = '/Users/parthp/Downloads/DYER'
MASTER = f'{ROOT}/master/csv'
OUT = f'{ROOT}/work/structure'
csv.field_size_limit(10**9)

def h(p, s):
    return p + hashlib.sha1(s.encode()).hexdigest()[:10]

def rd(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def wr(path, rows, cols):
    tmp = path + '.tmp'
    with open(tmp, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore', lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow(r)
    os.replace(tmp, path)

ROMAN = {'I': 1, 'V': 5, 'X': 10, 'L': 50}
def roman(s):
    t = 0
    for i, c in enumerate(s):
        v = ROMAN[c]
        t += -v if i + 1 < len(s) and ROMAN[s[i + 1]] > v else v
    return t

ARMY_KEYS = ['Potomac', 'Cumberland', 'Tennessee', 'Ohio', 'James', 'Virginia', 'Shenandoah',
             'Gulf', 'Kentucky', 'Mississippi', 'Arkansas', 'North Carolina']
RE_CORPS = re.compile(r'^([IVXL]+) Corps(?: \((Old|New)\))?(?:, (?:Army|Department|Dept\.) of (?:the )?(.+))?$')
RE_ORD = re.compile(r'^(\d+)(?:st|nd|rd|th|d) (Division|Brigade)$')
PRIO = {'curated': 0, 'part1_troop_line': 1, 'part1_header': 2, 'troop_table': 3,
        'part3_history': 4, 'part1_index': 5, 'OR': 6}
BASIS_MAP = {'troop_table': 'troop_table', 'regimental_history': 'part3_history',
             'regimental_index': 'part1_index'}

def m7(d):
    return (d or '')[:7] if re.match(r'^\d{4}-\d{2}', d or '') else ''

def overlap(f1, t1, f2, t2):
    """month strings; valid_to treated as the boundary month (shared boundary is no overlap)."""
    f1, f2 = f1 or '0000-00', f2 or '0000-00'
    t1, t2 = t1 or '9999-99', t2 or '9999-99'
    return f1 < t2 and f2 < t1

def main():
    os.makedirs(OUT, exist_ok=True)
    nodes = {r['node_id']: r for r in rd(f'{OUT}/army_org_node.csv')}
    rep = {k: (v.get('rep_node_id') or k) for k, v in nodes.items()}
    edges = rd(f'{OUT}/army_org_edge.csv')
    kids = collections.defaultdict(set)
    parents = collections.defaultdict(set)
    for e in edges:
        if e['child_id'].startswith('C') and e['parent_id'].startswith('C'):
            c, p = rep.get(e['child_id'], e['child_id']), rep.get(e['parent_id'], e['parent_id'])
            if c != p:
                kids[p].add(c); parents[c].add(p)
    def ancestors(n):
        seen, st = set(), [n]
        while st:
            x = st.pop()
            for p in parents.get(x, ()):
                if p not in seen:
                    seen.add(p); st.append(p)
        return seen
    corps_by_num = collections.defaultdict(list)
    for k, v in nodes.items():
        if v['kind'] == 'command' and v['echelon'] == 'corps' and rep[k] == k and v['number'].isdigit():
            corps_by_num[int(v['number'])].append(v)

    def valid_ok(v, f, t):
        vf, vt = m7(v['valid_from']), m7(v['valid_to'])
        if not vf and not vt:
            return None  # unknown
        # inclusive month comparison for node validity (+-1 month slack handled by month granularity)
        return (not vt or f <= vt) and (not vf or (t or f) >= vf)

    def pick(cands, f, t, army=''):
        if army:
            keys = [k for k in ARMY_KEYS if k.lower() in army.lower()]
            if keys:
                c2 = [c for c in cands if any(k.lower() in c['canonical_name'].lower() for k in keys)]
                if c2:
                    cands = c2
        dated = [c for c in cands if valid_ok(c, f, t)]
        if len(dated) == 1:
            return dated[0], 'dated', []
        if len(dated) > 1:
            return None, 'ambiguous', dated
        anydated = [c for c in cands if valid_ok(c, f, t) is not None]
        undated = [c for c in cands if valid_ok(c, f, t) is None]
        if len(undated) == 1 and not anydated:
            return undated[0], 'undated', []
        if len(undated) >= 1 and not anydated:
            return None, 'ambiguous', undated
        if undated:
            return None, 'ambiguous_undated', undated
        return None, 'none_valid', cands


    def filter_army(cands, army):
        keys = [k for k in ARMY_KEYS if k.lower() in (army or '').lower()]
        if keys:
            c2 = [c for c in cands if any(k.lower() in c['canonical_name'].lower() for k in keys)]
            if c2:
                return c2
        return cands

    def state(v, f, t):
        """'contains' if validity contains f, 'overlaps', 'undated' or 'outside'."""
        vf, vt = m7(v['valid_from']), m7(v['valid_to'])
        if not vf and not vt:
            return 'undated'
        if (not vf or vf <= f) and (not vt or f <= vt):
            return 'contains'
        if (not vt or f <= vt) and (not vf or (t or f) >= vf):
            return 'overlaps'
        return 'outside'

    def narrow(cands, f, t):
        """Return (candidates at best validity tier, tier)."""
        for tier in ('contains', 'overlaps', 'undated', 'outside'):
            c = [x for x in cands if state(x, f, t) == tier]
            if c:
                return c, tier
        return [], 'none'

    def children(node, ech, label):
        mo = RE_ORD.match(label)
        out = []
        for k in sorted(kids.get(node, ())):
            v = nodes[k]
            if mo:
                if v['echelon'] == ech and v['number'] == mo.group(1):
                    out.append(v)
            elif v['short_name'].strip().lower() == label.lower():
                out.append(v)
        return out

    TIER_CONF = {'contains': 0.85, 'overlaps': 0.8, 'undated': 0.7, 'outside': 0.6}

    def full(node, levels, f, t):
        """all full resolutions below node -> list of (chain, conf)."""
        if not levels:
            return [([node], 1.0)]
        ech, label = levels[0]
        cs = children(node['node_id'], ech, label)
        if not cs and ech == 'brigade' and node['echelon'] == 'corps':
            cs = []
        if not cs:
            return []
        cs, tier = narrow(cs, f, t)
        res = []
        for c in cs:
            for chain, conf in full(c, levels[1:], f, t):
                res.append(([node] + chain, min(conf, TIER_CONF[tier])))
        return res

    def resolve_top_down(cands, levels, f, t):
        if not cands:
            return None, ('corps_no_node', [], None)
        tiers = {}
        for c in cands:
            tiers.setdefault(state(c, f, t), []).append(c)
        last_partial = None
        for tier in ('contains', 'overlaps', 'undated'):
            cs = tiers.get(tier, [])
            if not cs:
                continue
            res = []
            for c in cs:
                for chain, conf in full(c, levels, f, t):
                    res.append((chain, min(conf, TIER_CONF[tier])))
            ends = {r[0][-1]['node_id'] for r in res}
            if len(ends) == 1:
                return res[0], None
            if len(ends) > 1:
                return None, ('ambiguous_' + tier, ends, None)
            if len(cs) == 1:
                last_partial = cs[0]
            if tier != 'undated' and len(cs) >= 1:
                # corps exists on date but the lower path did not resolve: stop here (no fallback
                # to undated duplicates which could mask a gap)
                return None, (('path_unresolved' if levels else 'corps_ambiguous'),
                              [c['node_id'] for c in cs],
                              (cs[0]['node_id'], 'corps') if len(cs) == 1 else None)
        return None, ('corps_none_valid' if not last_partial else 'path_unresolved',
                      [c['node_id'] for c in cands], (last_partial['node_id'], 'corps') if last_partial else None)

    att = rd(f'{MASTER}/unit_attachments.csv')
    att.sort(key=lambda r: (r['unit_id'], r['date_from'], r['date_to'], r['corps'], r['division'],
                            r['brigade'], r['basis'], r['sources'], r['command_path_raw']))
    resolved, conflicts, unparsed = [], [], collections.Counter()
    for i, a in enumerate(att):
        f, t = m7(a['date_from']), m7(a['date_to'])
        row = {'att_key': h('T', '|'.join([a['unit_id'], a['date_from'], a['date_to'], a['command_path_raw'],
                                            a['basis'], a['sources'], str(i)])),
               'unit_id': a['unit_id'], 'date_from': f, 'date_to': t, 'corps': a['corps'],
               'division': a['division'], 'brigade': a['brigade'], 'army': a['army'],
               'basis': a['basis'], 'detachment': a['detachment'], 'sources': a['sources'],
               'status': '', 'depth': '', 'node_id': '', 'corps_node': '', 'division_node': '',
               'confidence': '', 'note': ''}
        resolved.append(row)
        if not a['corps']:
            row['status'] = 'not_corps_rooted'; continue
        if not f:
            row['status'] = 'no_date'; continue
        m = RE_CORPS.match(a['corps'].strip())
        if not m:
            row['status'] = 'corps_unparsed'; unparsed[a['corps']] += 1; continue
        num = roman(m.group(1)); army = (m.group(3) or '') + ' ' + a['army']
        cands = corps_by_num.get(num, [])
        if m.group(2):
            c2 = [c for c in cands if m.group(2).lower() in c['canonical_name'].lower()]
            cands = c2 or cands
        cands = filter_army(cands, army)
        levels = []
        if a['division']:
            levels.append(('division', a['division'].strip()))
        if a['brigade']:
            levels.append(('brigade', a['brigade'].strip()))
        best, why = resolve_top_down(cands, levels, f, t)
        if not best:
            row['status'] = why[0]
            row['note'] = ';'.join(sorted(why[1]))[:300]
            if why[2]:
                row['node_id'], row['depth'] = why[2]
            if why[0] == 'corps_unparsed':
                unparsed[a['corps']] += 1
            continue
        chain, conf = best
        row['corps_node'] = chain[0]['node_id']
        if len(chain) > 1 and chain[1]['echelon'] == 'division':
            row['division_node'] = chain[1]['node_id']
        row.update(status='resolved', node_id=chain[-1]['node_id'],
                   depth=chain[-1]['echelon'] if chain[-1]['echelon'] in ('corps', 'division', 'brigade') else 'brigade',
                   confidence=conf)

    # ---- reconcile against Part I troop-line edges
    p1 = collections.defaultdict(list)
    for e in edges:
        if e['basis'] == 'part1_troop_line' and e['child_id'].startswith('U'):
            p1[e['child_id']].append(e)
    anc_cache = {}
    def anc(n):
        if n not in anc_cache:
            anc_cache[n] = ancestors(n)
        return anc_cache[n]

    def sigmap(nid):
        try:
            sg = json.loads(nodes[nid]['signature'] or '[]')
        except Exception:
            return {}
        out = {}
        for seg in sg:
            if seg and seg[0] in ('brigade', 'division', 'corps') and seg[0] not in out and str(seg[1]).isdigit():
                out[seg[0]] = str(seg[1])
        return out

    def sig_consistent(r, Q):
        """attachment path (corps/division/brigade numbers) consistent with the Part I parent's
        parsed echelon signature: same formation under a duplicate / unlinked node."""
        k = sigmap(Q)
        if 'corps' not in k:
            return False
        mc = RE_CORPS.match(r['corps'].strip())
        want = {'corps': str(roman(mc.group(1)))} if mc else {}
        for ech in ('division', 'brigade'):
            mo = RE_ORD.match((r[ech] or '').strip())
            if mo:
                want[ech] = mo.group(1)
            elif r[ech]:
                return False
        return bool(want) and all(k.get(e) == v for e, v in want.items())

    cand = collections.defaultdict(list)  # unit -> proposals with no Part I coverage
    stats = collections.Counter()
    for r in resolved:
        if r['status'] != 'resolved':
            continue
        P = rep.get(r['node_id'], r['node_id'])
        ov = [e for e in p1.get(r['unit_id'], []) if overlap(r['date_from'], r['date_to'] or r['date_from'],
                                                             e['valid_from'], e['valid_to'])]
        if r['detachment']:
            r['reconcile'] = 'detachment_skip'; stats['detachment_skip'] += 1; continue
        if not ov:
            r['reconcile'] = 'new'; stats['new'] += 1
            cand[r['unit_id']].append(r); continue
        verdicts = []
        for e in ov:
            Q = rep.get(e['parent_id'], e['parent_id'])
            if Q == P: verdicts.append('confirms')
            elif P in anc(Q): verdicts.append('confirms_ancestor')
            elif Q in anc(P): verdicts.append('finer_than_part1')
            elif sig_consistent(r, Q): verdicts.append('confirms_signature')
            else: verdicts.append(('disagree', e))
        good = [v for v in verdicts if not isinstance(v, tuple)]
        if good:
            r['reconcile'] = sorted(good)[0]; stats[r['reconcile']] += 1
            continue
        r['reconcile'] = 'disagrees_part1'; stats['disagrees_part1'] += 1
        e = verdicts[0][1]
        conflicts.append({'child_id': r['unit_id'], 'month': r['date_from'],
                          'candidate_parents': json.dumps(sorted([
                              {'parent': e['parent_id'], 'basis': 'part1_troop_line', 'edge_id': e['edge_id']},
                              {'parent': r['node_id'], 'basis': best_basis(r['basis']), 'src': r['sources']}],
                              key=lambda x: x['parent']), sort_keys=True),
                          'chosen_parent': e['parent_id'], 'rule': 'priority_part1_over_' + best_basis(r['basis']),
                          'curator_note': f"attach {r['corps']}/{r['division']}/{r['brigade']} {r['date_from']}..{r['date_to']}"})

    # proposals: resolve overlaps among themselves by priority, emit merged edges
    new_edges = []
    for u in sorted(cand):
        rows = sorted(cand[u], key=lambda r: (PRIO[best_basis(r['basis'])], r['date_from'], r['node_id']))
        kept = []
        for r in rows:
            clash = [k for k in kept if rep.get(k['node_id'], k['node_id']) != rep.get(r['node_id'], r['node_id'])
                     and overlap(r['date_from'], r['date_to'] or r['date_from'], k['date_from'], k['date_to'] or k['date_from'])]
            # finer/coarser same chain is not a clash
            clash = [k for k in clash if rep.get(k['node_id']) not in anc(rep.get(r['node_id'], r['node_id']))
                     and rep.get(r['node_id']) not in anc(rep.get(k['node_id'], k['node_id']))]
            if not clash:
                kept.append(r); continue
            k = clash[0]
            pk, pr = PRIO[best_basis(k['basis'])], PRIO[best_basis(r['basis'])]
            rule = 'priority_' + best_basis(k['basis']) + '_over_' + best_basis(r['basis']) if pk < pr else 'same_priority_unresolved'
            conflicts.append({'child_id': u, 'month': r['date_from'],
                              'candidate_parents': json.dumps(sorted([
                                  {'parent': k['node_id'], 'basis': best_basis(k['basis']), 'src': k['sources']},
                                  {'parent': r['node_id'], 'basis': best_basis(r['basis']), 'src': r['sources']}],
                                  key=lambda x: (x['parent'], x['basis'])), sort_keys=True),
                              'chosen_parent': k['node_id'] if pk < pr else '', 'rule': rule,
                              'curator_note': f"{k['corps']}/{k['division']}/{k['brigade']} vs {r['corps']}/{r['division']}/{r['brigade']}"})
            r['reconcile'] = 'lost_priority' if pk < pr else 'tie_conflict'
            if pk == pr:
                k['reconcile'] = 'tie_conflict'
        kept = [k for k in kept if k.get('reconcile') == 'new']
        # keep only the deepest of a chain within overlapping windows
        deep = []
        for r in kept:
            n = rep.get(r['node_id'], r['node_id'])
            if any(n in anc(rep.get(k['node_id'], k['node_id'])) and overlap(r['date_from'], r['date_to'] or r['date_from'], k['date_from'], k['date_to'] or k['date_from']) for k in kept):
                r['reconcile'] = 'coarser_than_other_attach'; continue
            deep.append(r)
        groups = collections.defaultdict(list)
        for r in deep:
            groups[rep.get(r['node_id'], r['node_id'])].append(r)
        for P in sorted(groups):
            rs = sorted(groups[P], key=lambda r: (r['date_from'], r['date_to']))
            cur = None
            for r in rs + [None]:
                if r and cur and r['date_from'] <= (cur['to'] or cur['from']):
                    cur['to'] = max(cur['to'], r['date_to'] or r['date_from'])
                    cur['src'].add(r['sources']); cur['bases'].add(best_basis(r['basis']))
                    cur['conf'] = max(cur['conf'], float(r['confidence']))
                    cur['n'] += 1
                    continue
                if cur:
                    b = min(cur['bases'], key=lambda x: PRIO[x])
                    conf = min(0.9, cur['conf'] + (0.05 if len(cur['bases']) > 1 else 0))
                    new_edges.append({'edge_id': h('G', f"attach|{u}|{P}|{cur['from']}"), 'child_id': u,
                                      'parent_id': P, 'valid_from': cur['from'], 'valid_to': cur['to'],
                                      'precision': 'month', 'basis': b, 'confidence': round(conf, 2),
                                      'detachment': '', 'sources': ';'.join(sorted(cur['src'])),
                                      'superseded_by': '', 'n_rows': cur['n'],
                                      'all_bases': ';'.join(sorted(cur['bases']))})
                if r:
                    cur = {'from': r['date_from'], 'to': r['date_to'] or r['date_from'], 'src': {r['sources']},
                           'bases': {best_basis(r['basis'])}, 'conf': float(r['confidence']), 'n': 1}
    # Part I vs Part III disagreements from master xcheck
    xp = f'{MASTER}/xcheck_attachment_disagreements.csv'
    if os.path.exists(xp):
        for x in sorted(rd(xp), key=lambda r: (r['unit_id'], r['month'])):
            conflicts.append({'child_id': x['unit_id'], 'month': x['month'],
                              'candidate_parents': json.dumps([{'corps': x['part1_corps'], 'basis': 'part1'},
                                                               {'corps': x['part3_corps'], 'basis': 'part3_history'}]),
                              'chosen_parent': '', 'rule': 'xcheck_part1_part3_corps',
                              'curator_note': f"Part I corps {x['part1_corps']} vs Part III corps {x['part3_corps']}"})
    for c in conflicts:
        c['conflict_id'] = h('X', '|'.join([c['child_id'], c['month'], c['rule'], c['candidate_parents']]))
    seen, uc = set(), []
    for c in sorted(conflicts, key=lambda c: (c['child_id'], c['month'], c['conflict_id'])):
        if c['conflict_id'] not in seen:
            seen.add(c['conflict_id']); uc.append(c)
    new_edges.sort(key=lambda e: e['edge_id'])
    for r in resolved:
        r.setdefault('reconcile', '')
    wr(f'{OUT}/attach_resolved.csv', resolved, list(resolved[0].keys()))
    wr(f'{OUT}/attach_org_edge.csv', new_edges,
       ['edge_id', 'child_id', 'parent_id', 'valid_from', 'valid_to', 'precision', 'basis', 'confidence',
        'detachment', 'sources', 'superseded_by', 'n_rows', 'all_bases'])
    wr(f'{OUT}/attach_conflicts.csv', uc,
       ['conflict_id', 'child_id', 'month', 'candidate_parents', 'chosen_parent', 'rule', 'curator_note'])
    wr(f'{OUT}/attach_unparsed_corps.csv',
       [{'corps_raw': k, 'n_rows': v} for k, v in sorted(unparsed.items(), key=lambda kv: (-kv[1], kv[0]))],
       ['corps_raw', 'n_rows'])
    st = collections.Counter(r['status'] for r in resolved)
    corps_rooted = sum(v for k, v in st.items() if k not in ('not_corps_rooted',))
    rep_json = {'rows': len(resolved), 'status': dict(sorted(st.items())),
                'resolved_share_of_corps_rooted': round(st['resolved'] / max(1, corps_rooted), 4),
                'depth': dict(sorted(collections.Counter(r['depth'] for r in resolved if r['status'] == 'resolved').items())),
                'reconcile': dict(sorted(stats.items())), 'new_edges': len(new_edges),
                'conflicts': dict(sorted(collections.Counter(c['rule'].split('_over_')[0] if c['rule'].startswith('priority') else c['rule'] for c in uc).items()))}
    with open(f'{OUT}/attach_validation.json', 'w') as f:
        json.dump(rep_json, f, indent=1, sort_keys=True)
    print(json.dumps(rep_json, indent=1, sort_keys=True))

def best_basis(b):
    bs = [BASIS_MAP.get(x, 'part1_index') for x in (b or '').split(';') if x]
    return min(bs, key=lambda x: PRIO[x]) if bs else 'part1_index'

if __name__ == '__main__':
    main()
