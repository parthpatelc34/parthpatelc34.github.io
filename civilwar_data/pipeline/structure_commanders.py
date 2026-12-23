#!/usr/bin/env python3
"""P4 of STRUCTURE_DESIGN.md: commanders and persons.

Reads master/csv (read-only) and writes to work/structure/:
  person.csv, person_alias.csv, command_assignment.csv, rank_held.csv,
  succession.csv, commanders_conflicts.csv, commanders_validation.csv
and to work/curation/structure/:
  person_merge.csv (scored dedupe review file; status=applied|review)

Deterministic and idempotent: no randomness, sorted output, ids are hashes.

ID scheme
  node_id   = legacy command_id (C + 10 hex). P1's org_node keeps
              legacy_command_id, so joins work either way.
  assign_id = 'A' + sha1(node_id|person_id|valid_from|valid_to|role_seed)[:10]
  person_id = master person_id (merged-away ids are remapped to the survivor).
Run with: python3 -I structure_commanders.py
"""
import csv, hashlib, json, os, re, sys, calendar
from collections import defaultdict
from datetime import date, timedelta

ROOT = '/Users/parthp/Downloads/DYER'
MASTER = f'{ROOT}/master/csv'
OUT = f'{ROOT}/work/structure'
CUR = f'{ROOT}/work/curation/structure'
AUTO_MERGE = 0.90      # apply person merges only at or above this score
REVIEW_MIN = 0.40      # below this, pairs are not listed
TEMP_DAYS = 7

csv.field_size_limit(10**9)


def read(name):
    with open(f'{MASTER}/{name}.csv', newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def write(path, cols, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, '') for c in cols})
    return len(rows)


def h(*parts):
    return hashlib.sha1('|'.join(parts).encode()).hexdigest()[:10]


def joinsrc(*ss):
    out = set()
    for s in ss:
        for t in (s or '').split(';'):
            t = t.strip()
            if t:
                out.add(t)
    def k(t):
        m = re.match(r'(\w+):p(\d+)', t)
        return (m.group(1), int(m.group(2))) if m else (t, 0)
    return ';'.join(sorted(out, key=k))


# ---------------------------------------------------------------- dates
def prec(d):
    return {10: 'day', 7: 'month', 4: 'year'}.get(len(d or ''), '')


def lo(d):
    if not d:
        return None
    try:
        if len(d) == 10:
            return date.fromisoformat(d)
        if len(d) == 7:
            return date(int(d[:4]), int(d[5:7]), 1)
        if len(d) == 4:
            return date(int(d), 1, 1)
    except ValueError:
        return None


def hi(d):
    if not d:
        return None
    try:
        if len(d) == 10:
            return date.fromisoformat(d)
        if len(d) == 7:
            y, m = int(d[:4]), int(d[5:7])
            return date(y, m, calendar.monthrange(y, m)[1])
        if len(d) == 4:
            return date(int(d), 12, 31)
    except ValueError:
        return None


def combine_prec(a, b):
    ps = {p for p in (a, b) if p}
    if not ps:
        return ''
    if len(ps) == 1:
        return ps.pop()
    return 'mixed'


# ---------------------------------------------------------------- ranks
def norm_rank(raw):
    """-> (rank_norm, rank_kind). kind '' when Dyer does not say."""
    r = (raw or '').strip()
    if not r:
        return '', ''
    s = re.sub(r'\s+', ' ', r.lower().replace(',', ' ').replace('-', ' ')).strip()
    kind = ''
    if re.search(r'\b(bvt|brevet)\b', s):
        kind = 'brevet'
    elif re.search(r'u\.? ?s\.? ?a\b', s):
        kind = 'regular'
    s2 = re.sub(r'\b(bvt\.?|brevet|\(brevet\)|u\.? ?s\.? ?a\.?)', ' ', s)
    s2 = re.sub(r'[().]', ' ', s2)
    s2 = re.sub(r'\s+', ' ', s2).strip()
    table = [
        (r'^(lieut|lt) ?gen', 'lieutenant_general'),
        (r'^lieutenant general', 'lieutenant_general'),
        (r'^maj(or)? ?gen', 'major_general'),
        (r'^brig(adier)? ?gen', 'brigadier_general'),
        (r'^general$', 'general'),
        (r'^(lieut|lt|lieutenant) ?col', 'lieutenant_colonel'),
        (r'^col(onel)?$', 'colonel'),
        (r'^maj(or)?$', 'major'),
        (r'^capt(ain)?$', 'captain'),
    ]
    for pat, val in table:
        if re.search(pat, s2):
            return val, kind
    return '', kind


RANK_ORDER = {'captain': 1, 'major': 2, 'lieutenant_colonel': 3, 'colonel': 4,
              'brigadier_general': 5, 'major_general': 6,
              'lieutenant_general': 7, 'general': 8}


# ---------------------------------------------------------------- names
ABBR = {'wm': 'w', 'jos': 'j', 'thos': 't', 'chas': 'c', 'geo': 'g', 'jas': 'j',
        'benj': 'b', 'saml': 's', 'robt': 'r', 'jno': 'j', 'edw': 'e',
        'alex': 'a', 'jeff': 'j', 'danl': 'd', 'richd': 'r', 'fred': 'f',
        'nathl': 'n', 'isaac': 'i'}
SUFFIX = {'jr', 'sr', 'ii', 'iii', '2d', '2nd'}


def parse_name(name):
    """'Smith, Wm. F.' -> (surname, [given tokens], initials str, suffix)."""
    name = (name or '').strip()
    if ',' in name:
        sur, given = name.split(',', 1)
    else:
        parts = name.split()
        if len(parts) <= 1:
            sur, given = name, ''
        else:
            sur, given = parts[-1], ' '.join(parts[:-1])
    sur = sur.strip()
    toks = [t for t in re.split(r'[\s.]+', given.replace('(unidentified)', '')) if t]
    suffix = ''
    gt = []
    for t in toks:
        tl = t.lower().rstrip('.')
        if tl in SUFFIX:
            suffix = tl
            continue
        gt.append(t)
    # "McD" stays a token; initial of each token
    ini = ''.join((ABBR.get(t.lower(), t[0].lower())) for t in gt if t[0].isalpha())
    full = [t for t in gt if len(t) > 2 and t.lower() not in ABBR and not t.isupper()]
    return sur, gt, ini, suffix, full


def surkey(s):
    return re.sub(r'[^a-z]', '', s.lower())


# ---------------------------------------------------------------- main
def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(CUR, exist_ok=True)
    persons = read('persons')
    cc = read('command_commanders')
    commands = {c['command_id']: c for c in read('commands')}
    troops = read('command_troops')
    conflicts = []

    def conflict(kind, **kw):
        row = {'kind': kind}
        row.update(kw)
        row['conflict_id'] = 'K' + h(kind, json.dumps(kw, sort_keys=True))
        conflicts.append(row)

    pmap = {p['person_id']: p for p in persons}
    keep = []
    for r in cc:
        if r['person_id'] not in pmap or r['command_id'] not in commands:
            conflict('unresolved_commander_row', node_id=r['command_id'], person_id=r['person_id'],
                     detail=f"name_raw={r['name_raw']!r} {r['date_from']}..{r['date_to']} "
                            f"({'no person' if r['person_id'] not in pmap else 'no node'})",
                     sources=r['sources'])
        else:
            keep.append(r)
    n_cc_in = len(cc)
    cc = keep

    # ---------------- per-person evidence for dedupe
    p_nodes = defaultdict(set)
    p_span = {}
    p_geo = defaultdict(set)

    def geo_tokens(cid):
        c = commands.get(cid)
        if not c:
            return set()
        segs = [s.strip().lower() for s in (c['name'] + ',' + c['parent_raw']).split(',')]
        out = set()
        for s in segs:
            if not s or re.search(r'\b(brig|div|corps|first|second|third|fourth|fifth|sixth|\d)', s):
                continue
            out.add(re.sub(r'[^a-z ]', '', s).strip())
        return {t for t in out if len(t) > 2}

    for r in cc:
        pid = r['person_id']
        p_nodes[pid].add(r['command_id'])
        p_geo[pid] |= geo_tokens(r['command_id'])
        a, b = lo(r['date_from']), hi(r['date_to'] or r['date_from'])
        if a:
            s = p_span.get(pid)
            p_span[pid] = (min(a, s[0]) if s else a, max(b or a, s[1]) if s else (b or a))

    # ---------------- person dedupe (blocking on surname)
    parsed = {p['person_id']: parse_name(p['name']) for p in persons}
    blocks = defaultdict(list)
    for pid, (sur, gt, ini, suf, full) in parsed.items():
        blocks[surkey(sur)].append(pid)

    def score(a, b):
        sa, ga, ia, xa, fa = parsed[a]
        sb, gb, ib, xb, fb = parsed[b]
        pa, pb = pmap[a], pmap[b]
        reasons = []
        if pa['side'] != pb['side']:
            return 0.0, 'side differs'
        if not ia or not ib:
            return 0.0, 'surname only (never merged)'
        if xa and xb and xa != xb:
            return 0.0, 'suffix differs'
        # full-name conflict at same position
        for i in range(min(len(ga), len(gb))):
            ta, tb = ga[i], gb[i]
            if len(ta) > 2 and len(tb) > 2 and ta.lower() not in ABBR and tb.lower() not in ABBR \
                    and ta.lower() != tb.lower():
                return 0.0, f'given names differ ({ta}/{tb})'
        s = 0.0
        if ia == ib:
            s += 0.55
            reasons.append('initials equal')
        elif ia.startswith(ib) or ib.startswith(ia):
            s += 0.30
            reasons.append('initials prefix-compatible')
        elif ia.endswith(ib) or ib.endswith(ia):
            s += 0.20
            reasons.append('initials suffix-compatible')
        else:
            return 0.0, 'initials conflict'
        s += 0.05
        reasons.append('same side')
        shared = p_nodes[a] & p_nodes[b]
        if shared:
            s += 0.30
            reasons.append(f'{len(shared)} shared command(s)')
        sa_, sb_ = p_span.get(a), p_span.get(b)
        if sa_ and sb_:
            gap = max((sb_[0] - sa_[1]).days, (sa_[0] - sb_[1]).days)
            if gap <= 0:
                s += 0.05
                reasons.append('service dates overlap')
            elif gap <= 365:
                s += 0.03
                reasons.append('service within a year')
            elif gap > 3 * 365:
                s -= 0.15
                reasons.append('service >3y apart')
        g = p_geo[a] & p_geo[b]
        if g:
            s += 0.10
            reasons.append('same geography: ' + ','.join(sorted(g)[:3]))
        if pa['branch'] and pb['branch'] and pa['branch'] != pb['branch']:
            s -= 0.05
            reasons.append('branch differs')
        if bool(xa) != bool(xb):
            s = min(s, AUTO_MERGE - 0.01)
            reasons.append('suffix on one name only (capped below auto-merge)')
        return round(min(s, 1.0), 3), '; '.join(reasons)

    merge_rows = []
    for k in sorted(blocks):
        ids = sorted(blocks[k])
        if len(ids) < 2:
            continue
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                a, b = ids[i], ids[j]
                sc, why = score(a, b)
                if sc < REVIEW_MIN:
                    continue
                # survivor: more assignments, then longer name, then id
                ka = (len(p_nodes[a]), len(pmap[a]['name']), a)
                kb = (len(p_nodes[b]), len(pmap[b]['name']), b)
                keep, drop = (a, b) if ka >= kb else (b, a)
                merge_rows.append({'person_id': drop, 'into_person_id': keep,
                                   'name': pmap[drop]['name'], 'into_name': pmap[keep]['name'],
                                   'side': pmap[keep]['side'], 'score': f'{sc:.3f}',
                                   'status': 'applied' if sc >= AUTO_MERGE else 'review',
                                   'evidence': why})
    # apply: a drop id may only merge once, into a survivor that is not itself dropped
    remap = {}
    for m in sorted(merge_rows, key=lambda r: (-float(r['score']), r['person_id'])):
        if m['status'] != 'applied':
            continue
        d, kp = m['person_id'], m['into_person_id']
        if d in remap or kp in remap or d in remap.values():
            m['status'] = 'review'
            m['evidence'] += '; chained merge held for review'
            continue
        remap[d] = kp
    for m in merge_rows:
        if m['status'] == 'review':
            conflict('person_merge_review', person_id=m['person_id'],
                     other_id=m['into_person_id'], detail=f"{m['name']} ~ {m['into_name']} score={m['score']}: {m['evidence']}")

    def P(pid):
        return remap.get(pid, pid)

    # ---------------- command_assignment: interval merge per (node, person)
    groups = defaultdict(list)
    for r in cc:
        groups[(r['command_id'], P(r['person_id']))].append(r)

    assigns = []
    dup_pairs = sum(1 for g in groups.values() if len(g) > 1)
    for (nid, pid), rows in sorted(groups.items()):
        dated, undated = [], []
        for r in rows:
            rn, rk = norm_rank(r['rank'])
            rec = {'node_id': nid, 'person_id': pid, 'rank_raw': r['rank'].strip(),
                   'rank_norm': rn, 'rank_kind': rk,
                   'valid_from': r['date_from'], 'valid_to': r['date_to'],
                   'precision': combine_prec(prec(r['date_from']), prec(r['date_to'])),
                   'inferred': r['inferred'] == 'True', 'sources': r['sources'],
                   'raw_names': {r['name_raw']}, 'n_rows': 1,
                   '_lo': lo(r['date_from']), '_hi': hi(r['date_to'] or r['date_from'])}
            (dated if rec['_lo'] else undated).append(rec)
        dated.sort(key=lambda x: (x['_lo'], x['_hi'] or x['_lo'], x['rank_norm'], x['sources']))
        # inferred (Part III possessive) rows never move the bounds of a printed
        # Part I tenure: if one touches a printed tenure it only adds sources.
        printed = [x for x in dated if not x['inferred']]
        rest = []
        for rec in dated:
            if not rec['inferred']:
                continue
            host = None
            for m in printed:
                mh = m['_hi'] or m['_lo']
                rh_ = rec['_hi'] or rec['_lo']
                if rec['_lo'] <= mh + timedelta(days=31) and m['_lo'] <= rh_ + timedelta(days=31):
                    host = m
                    break
            if host is None:
                rest.append(rec)
            else:
                host['sources'] = joinsrc(host['sources'], rec['sources'])
                host['raw_names'] |= rec['raw_names']
                host['n_rows'] += 1
        dated = sorted(printed + rest, key=lambda x: (x['_lo'], x['_hi'] or x['_lo'], x['rank_norm'], x['sources']))
        merged = []
        for rec in dated:
            if merged:
                m = merged[-1]
                mh = m['_hi'] or m['_lo']
                touch = rec['_lo'] <= mh + timedelta(days=1)
                rank_ok = (not m['rank_norm'] or not rec['rank_norm'] or
                           (m['rank_norm'], m['rank_kind']) == (rec['rank_norm'], rec['rank_kind']))
                if touch and rank_ok:
                    rh = rec['_hi'] or rec['_lo']
                    if rh > mh:
                        m['_hi'] = rh
                        m['valid_to'] = rec['valid_to'] or rec['valid_from']
                    if not m['rank_norm'] and rec['rank_norm']:
                        for f in ('rank_raw', 'rank_norm', 'rank_kind'):
                            m[f] = rec[f]
                    m['precision'] = combine_prec(m['precision'], rec['precision'])
                    m['inferred'] = m['inferred'] and rec['inferred']
                    m['sources'] = joinsrc(m['sources'], rec['sources'])
                    m['raw_names'] |= rec['raw_names']
                    m['n_rows'] += 1
                    continue
                if touch and not rank_ok:
                    # promotion inside a tenure: keep both, note the rank change
                    pass
            merged.append(dict(rec))
        if undated:
            u = undated[0]
            for x in undated[1:]:
                u['sources'] = joinsrc(u['sources'], x['sources'])
                u['raw_names'] |= x['raw_names']
                u['n_rows'] += 1
                u['inferred'] = u['inferred'] and x['inferred']
                if not u['rank_norm'] and x['rank_norm']:
                    for f in ('rank_raw', 'rank_norm', 'rank_kind'):
                        u[f] = x[f]
            if merged:
                # fold undated rows into the earliest dated tenure (sources only)
                tgt = merged[0]
                tgt['sources'] = joinsrc(tgt['sources'], u['sources'])
                tgt['raw_names'] |= u['raw_names']
                tgt['n_rows'] += u['n_rows']
                if not tgt['rank_norm'] and u['rank_norm'] and len(merged) == 1:
                    for f in ('rank_raw', 'rank_norm', 'rank_kind'):
                        tgt[f] = u[f]
            else:
                merged.append(u)
        assigns.extend(merged)

    for a in assigns:
        a['role'] = 'commanding'
        a['conflict_flag'] = ''
        a['assign_id'] = 'A' + h(a['node_id'], a['person_id'], a['valid_from'], a['valid_to'])
    # unique ids (should already be unique)
    seen = defaultdict(int)
    for a in sorted(assigns, key=lambda a: (a['assign_id'], a['sources'])):
        seen[a['assign_id']] += 1
        if seen[a['assign_id']] > 1:
            a['assign_id'] = 'A' + h(a['assign_id'], str(seen[a['assign_id']]))

    # ---------------- overlap rule (temporary detection)
    by_node = defaultdict(list)
    for a in assigns:
        if a['_lo'] and a['_hi']:
            by_node[a['node_id']].append(a)
    for nid, L in by_node.items():
        L.sort(key=lambda a: (a['_lo'], a['_hi'], a['assign_id']))
        for i, x in enumerate(L):
            for y in L[i + 1:]:
                if y['_lo'] > x['_hi']:
                    break
                if x['person_id'] == y['person_id']:
                    continue
                ov = (min(x['_hi'], y['_hi']) - max(x['_lo'], y['_lo'])).days + 1
                if ov <= 0:
                    continue
                for s, o in ((x, y), (y, x)):
                    ln = (s['_hi'] - s['_lo']).days + 1
                    if (ln <= TEMP_DAYS and s['precision'] == 'day' and o['precision'] == 'day'
                            and o['_lo'] <= s['_lo'] and s['_hi'] <= o['_hi']
                            and (o['_hi'] - o['_lo']).days + 1 > ln):
                        s['role'] = 'temporary'
                if x['role'] == 'temporary' or y['role'] == 'temporary':
                    continue
                if x['precision'] == 'day' and y['precision'] == 'day' and ov > TEMP_DAYS:
                    for s in (x, y):
                        s['conflict_flag'] = 'overlap'
                    conflict('tenure_overlap', node_id=nid, assign_id=x['assign_id'],
                             other_id=y['assign_id'],
                             detail=f"{pmap.get(x['person_id'], {}).get('name')} {x['valid_from']}..{x['valid_to']} vs "
                                    f"{pmap.get(y['person_id'], {}).get('name')} {y['valid_from']}..{y['valid_to']} ({ov}d)",
                             sources=joinsrc(x['sources'], y['sources']))
    # promotions inside one pair's touching tenures, for the record
    # rank regressions per person (soft queue)
    # ---------------- rank_held
    rh = {}
    for a in assigns:
        if not a['rank_norm']:
            continue
        k = (a['person_id'], a['rank_norm'], a['rank_kind'])
        cur = rh.get(k)
        df = a['valid_from']
        if cur is None:
            rh[k] = {'person_id': k[0], 'rank_norm': k[1], 'rank_kind': k[2],
                     'date_from': df, 'basis': 'assignment', 'sources': a['sources']}
        else:
            if df and (not cur['date_from'] or lo(df) < lo(cur['date_from'])):
                cur['date_from'] = df
            cur['sources'] = joinsrc(cur['sources'], a['sources'])
    person_unit = []
    for p in persons:
        pid = P(p['person_id'])
        try:
            roles = json.loads(p['roles'] or '[]')
        except ValueError:
            roles = []
        for ro in roles:
            role = (ro.get('role') or '').strip()
            m = re.match(r'(?i)^(colonel|col\.|lieut(?:enant)?\.? ?-?col(?:onel)?\.?|major|captain)\b,?\s*(.*)$', role)
            if not m:
                continue
            rn, rk = norm_rank(m.group(1))
            if not rn:
                continue
            unit_raw = (ro.get('command_or_unit_raw') or m.group(2) or '').strip()
            k = (pid, rn, rk)
            if k not in rh:
                rh[k] = {'person_id': pid, 'rank_norm': rn, 'rank_kind': rk,
                         'date_from': ro.get('date_from') or '', 'basis': 'person_role',
                         'sources': p['sources']}
            if unit_raw:
                person_unit.append((pid, rn, unit_raw))
    rank_rows = sorted(rh.values(), key=lambda r: (r['person_id'], r['date_from'] or '9999', RANK_ORDER.get(r['rank_norm'], 0), r['rank_kind']))
    # rank regression: a later dated non-brevet rank lower than an earlier one
    byp = defaultdict(list)
    for r in rank_rows:
        if r['date_from'] and r['rank_kind'] != 'brevet':
            byp[r['person_id']].append(r)
    for pid, L in byp.items():
        L.sort(key=lambda r: lo(r['date_from']))
        for i in range(1, len(L)):
            if RANK_ORDER.get(L[i]['rank_norm'], 0) < RANK_ORDER.get(L[i - 1]['rank_norm'], 0) \
                    and lo(L[i]['date_from']) > lo(L[i - 1]['date_from']) + timedelta(days=31):
                conflict('rank_regression', person_id=pid,
                         detail=f"{pmap[pid]['name']}: {L[i-1]['rank_norm']} from {L[i-1]['date_from']} then {L[i]['rank_norm']} from {L[i]['date_from']}",
                         sources=L[i]['sources'])

    # ---------------- succession
    succ = []
    for nid, L in sorted(by_node.items()):
        pass
    dn = defaultdict(list)
    for a in assigns:
        if a['_lo']:
            dn[a['node_id']].append(a)
    for nid in sorted(dn):
        L = sorted(dn[nid], key=lambda a: (a['_lo'], a['_hi'] or a['_lo'], a['role'] != 'commanding', a['assign_id']))
        for i, a in enumerate(L, 1):
            succ.append({'node_id': nid, 'seq': i, 'assign_id': a['assign_id']})

    # ---------------- person + alias
    survivors = [p for p in persons if p['person_id'] not in remap]
    prow, arows = [], []
    alias_seen = set()

    def add_alias(pid, alias, kind, src):
        alias = re.sub(r'\s+', ' ', alias or '').strip()
        if not alias:
            return
        k = (pid, alias)
        if k in alias_seen:
            return
        alias_seen.add(k)
        arows.append({'person_id': pid, 'alias': alias, 'alias_kind': kind, 'sources': src})

    absorbed = defaultdict(list)
    for d, kp in remap.items():
        absorbed[kp].append(pmap[d])
    for p in survivors:
        pid = p['person_id']
        sur, gt, ini, suf, full = parse_name(p['name'])
        given = ' '.join(gt)
        srcs = joinsrc(p['sources'], *[x['sources'] for x in absorbed[pid]])
        prow.append({'person_id': pid, 'side': p['side'], 'surname': sur, 'given': given,
                     'initials': '.'.join(ini.upper()) + ('.' if ini else ''),
                     'suffix': suf, 'display_name': p['name'], 'birth': '', 'death': '',
                     'wikidata_qid': '', 'branch': p['branch'], 'sources': srcs,
                     'merged_from': ';'.join(sorted(x['person_id'] for x in absorbed[pid]))})
        for src_p in [p] + absorbed[pid]:
            for v in [src_p['name']] + (src_p['variants'] or '').split(';'):
                v = v.strip()
                if not v:
                    continue
                s2, g2, i2, _, f2 = parse_name(v)
                if re.search(r'[:;!?|]', v) or (surkey(s2) != surkey(sur) and s2):
                    kind = 'ocr_variant'
                elif f2:
                    kind = 'full'
                elif i2:
                    kind = 'initials'
                else:
                    kind = 'raw'
                add_alias(pid, v, kind, src_p['sources'])
    for a in assigns:
        for n in sorted(a['raw_names']):
            s2 = parse_name(n)[0]
            kind = 'raw' if surkey(s2) == surkey(parse_name(pmap[a['person_id']]['name'])[0]) else 'ocr_variant'
            add_alias(a['person_id'], n, kind, a['sources'])

    # ---------------- validation
    val = []
    # V6: at most one commanding (non-temporary) per node at a time, day-precise only
    v6 = 0
    v6_flagged = 0
    for nid, L in by_node.items():
        C = [a for a in L if a['role'] == 'commanding' and a['precision'] == 'day']
        for i, x in enumerate(C):
            for y in C[i + 1:]:
                if y['_lo'] > x['_hi']:
                    break
                ov = (min(x['_hi'], y['_hi']) - max(x['_lo'], y['_lo'])).days + 1
                if ov > 1 and x['person_id'] != y['person_id']:
                    v6 += 1
                    if x['conflict_flag'] and y['conflict_flag']:
                        v6_flagged += 1
    val.append({'check': 'V6', 'result': 'PASS' if v6 == v6_flagged else 'WARN',
                'detail': f'{v6} day-precise commanding overlaps >1 day; {v6_flagged} of them over {TEMP_DAYS}d sent to conflicts; rest are 2-{TEMP_DAYS} day handover overlaps'})
    # V7: tenure inside node validity +/- 1 month (validity from created/discontinued or troop dates)
    nv = {}
    tlo, thi = defaultdict(list), defaultdict(list)
    for t in troops:
        if lo(t['date_in']):
            tlo[t['command_id']].append(lo(t['date_in']))
        if hi(t['date_out']):
            thi[t['command_id']].append(hi(t['date_out']))
    for cid, c in commands.items():
        a = lo(c['created']) or (min(tlo[cid]) if tlo[cid] else None)
        b = hi(c['discontinued']) or (max(thi[cid]) if thi[cid] else None)
        nv[cid] = (a, b)
    v7_ok = v7_bad = v7_na = 0
    for a in assigns:
        s, e = nv.get(a['node_id'], (None, None))
        if not a['_lo'] or not s or not e:
            v7_na += 1
            continue
        ah = a['_hi'] or a['_lo']
        if a['_lo'] >= s - timedelta(days=31) and ah <= e + timedelta(days=31):
            v7_ok += 1
        else:
            v7_bad += 1
            conflict('tenure_outside_node_validity', node_id=a['node_id'], assign_id=a['assign_id'],
                     detail=f"{a['valid_from']}..{a['valid_to']} vs node {s}..{e}", sources=a['sources'])
    val.append({'check': 'V7', 'result': 'PASS' if v7_bad == 0 else 'WARN',
                'detail': f'{v7_ok} inside, {v7_bad} outside (queued), {v7_na} not checkable (undated or node has no validity)'})
    dangling = sum(1 for a in assigns if a['node_id'] not in commands)
    val.append({'check': 'FK node', 'result': 'PASS' if not dangling else 'FAIL', 'detail': f'{dangling} assignments with unknown node_id'})
    surv = {p['person_id'] for p in survivors}
    dp = sum(1 for a in assigns if a['person_id'] not in surv)
    val.append({'check': 'FK person', 'result': 'PASS' if not dp else 'FAIL', 'detail': f'{dp} assignments with unknown person_id'})
    ids = [a['assign_id'] for a in assigns]
    val.append({'check': 'assign_id unique', 'result': 'PASS' if len(ids) == len(set(ids)) else 'FAIL', 'detail': f'{len(ids)} ids'})
    pairs_left = defaultdict(int)
    for a in assigns:
        pairs_left[(a['node_id'], a['person_id'])] += 1
    val.append({'check': 'dedupe', 'result': 'INFO',
                'detail': f'{n_cc_in} source rows ({n_cc_in-len(cc)} unresolved, queued) -> {len(assigns)} assignments; {dup_pairs} duplicated pairs before, '
                          f'{sum(1 for v in pairs_left.values() if v > 1)} pairs still multi-tenure (non-touching intervals or rank change)'})
    val.append({'check': 'surname-only merges', 'result': 'PASS' if not any(not parsed[d][2] or not parsed[k][2] for d, k in remap.items()) else 'FAIL',
                'detail': f'{len(remap)} merges applied'})

    # ---------------- write
    ac = ['assign_id', 'person_id', 'node_id', 'role', 'rank_raw', 'rank_norm', 'rank_kind',
          'valid_from', 'valid_to', 'precision', 'inferred', 'sources', 'conflict_flag', 'n_source_rows']
    for a in assigns:
        a['inferred'] = 'True' if a['inferred'] is True else ('False' if a['inferred'] is False else a['inferred'])
        a['n_source_rows'] = a['n_rows']
    counts = {}
    counts['command_assignment'] = write(f'{OUT}/command_assignment.csv', ac,
                                         sorted(assigns, key=lambda a: (a['node_id'], a['valid_from'] or '9999', a['assign_id'])))
    counts['succession'] = write(f'{OUT}/succession.csv', ['node_id', 'seq', 'assign_id'], succ)
    counts['rank_held'] = write(f'{OUT}/rank_held.csv', ['person_id', 'rank_norm', 'rank_kind', 'date_from', 'basis', 'sources'], rank_rows)
    counts['person'] = write(f'{OUT}/person.csv', ['person_id', 'side', 'surname', 'given', 'initials', 'suffix', 'display_name',
                                                    'birth', 'death', 'wikidata_qid', 'branch', 'sources', 'merged_from'],
                             sorted(prow, key=lambda r: r['person_id']))
    counts['person_alias'] = write(f'{OUT}/person_alias.csv', ['person_id', 'alias', 'alias_kind', 'sources'],
                                   sorted(arows, key=lambda r: (r['person_id'], r['alias'])))
    pu = sorted(set(person_unit))
    counts['person_unit_rank'] = write(f'{OUT}/person_unit_rank.csv', ['person_id', 'rank_norm', 'unit_raw'],
                                       [{'person_id': a, 'rank_norm': b, 'unit_raw': c} for a, b, c in pu])
    counts['commanders_conflicts'] = write(f'{OUT}/commanders_conflicts.csv',
                                           ['conflict_id', 'kind', 'node_id', 'person_id', 'assign_id', 'other_id', 'detail', 'sources'],
                                           sorted(conflicts, key=lambda r: (r['kind'], r['conflict_id'])))
    counts['person_merge'] = write(f'{CUR}/person_merge.csv',
                                   ['person_id', 'into_person_id', 'name', 'into_name', 'side', 'score', 'status', 'evidence'],
                                   sorted(merge_rows, key=lambda r: (-float(r['score']), r['person_id'], r['into_person_id'])))
    counts['commanders_validation'] = write(f'{OUT}/commanders_validation.csv', ['check', 'result', 'detail'], val)
    for k, v in counts.items():
        print(f'{k}: {v}')
    for v in val:
        print(v['check'], v['result'], v['detail'])
    ck = defaultdict(int)
    for c in conflicts:
        ck[c['kind']] += 1
    print('conflicts by kind:', dict(sorted(ck.items())))
    print('roles:', {r: sum(1 for a in assigns if a['role'] == r) for r in ('commanding', 'temporary')})


if __name__ == '__main__':
    main()
