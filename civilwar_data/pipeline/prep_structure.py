#!/usr/bin/env python3
"""Build lazy structure JSON (order of battle, formations, chains of command,
event hierarchy, navy, Confederate refs) for the civilwar_v3 site.

Usage: python3 -I prep_structure.py <work_structure_dir> <master_csv_dir> <site_dir>
Writes <site>/x/s/... . Formats are documented in DETAIL_DATA.md ("Structure data").
Every fact carries a compact citation `src` (see DETAIL_DATA.md).
"""
import csv, json, os, re, sys, collections
csv.field_size_limit(10**9)
S, M, SITE = sys.argv[1], sys.argv[2], sys.argv[3]
X = os.path.join(SITE, 'x', 's')
MAXB = 1_450_000
for d in ('org', 'form', 'chain', 'oob'): os.makedirs(os.path.join(X, d), exist_ok=True)
def R(d, n):
    p = os.path.join(d, n + '.csv')
    return list(csv.DictReader(open(p, encoding='utf-8'))) if os.path.exists(p) else []
def sh(i): return '%02x' % (int(i[1:3], 16) % 64)
SIZES = {}
def dump(obj, *p):
    path = os.path.join(X, *p)
    s = json.dumps(obj, ensure_ascii=False, separators=(',', ':'))
    open(path, 'w', encoding='utf-8').write(s)
    SIZES['/'.join(p)] = len(s.encode())
def trim(l):
    while l and l[-1] in (None, '', [], 0) and len(l) > 1: l.pop()
    return l
PFX = {'DYER1': '1', 'DYER2': '2', 'DYER3': '3', 'OR_S1V1': 'OR'}
def src(s, n=12):
    """'DYER1:p5;DYER1:p7;OR_S1V1:p82' -> '1:5,7;OR:82'. Unknown tokens kept verbatim."""
    out = collections.OrderedDict(); raw = []
    for x in re.split(r'[;|]', s or ''):
        x = x.strip()
        if not x: continue
        m = re.match(r'(DYER\d|OR_S1V1):p(\d+)$', x)
        if m: out.setdefault(PFX[m[1]], set()).add(int(m[2]))
        elif x not in raw: raw.append(x)
    return ';'.join([f"{k}:{','.join(map(str, sorted(v)[:n]))}" for k, v in out.items()] + raw)
def msrc(*ss): return src(';'.join(s for s in ss if s))
def mk(d, end=False):
    """date -> month key 'YYYY-MM' ('' if none)."""
    if not d: return ''
    return d[:7] if len(d) >= 7 else d[:4] + ('-12' if end else '-01')
CONF = {'high': .9, 'medium': .6, 'low': .3, 'curated': 1.0}
def conf(c):
    try: return float(c)
    except Exception: return CONF.get(c, .5)

# ---------------- load ----------------
N = R(S, 'org_node'); NN = R(S, 'org_node_name') + R(S, 'org_node_name_formerly')
ED = [e for e in R(S, 'org_edge') if not e['superseded_by']]
LIN = R(S, 'org_lineage'); CA = R(S, 'command_assignment_all'); SUC = R(S, 'succession')
PA = R(S, 'person_all'); EV = R(S, 'event'); EPO = R(S, 'event_part_of')
CAS = R(S, 'event_casualties'); ROL = R(S, 'event_casualty_rollup')
EPA = R(S, 'event_participation_all'); CEP = R(S, 'csa_event_participation')
OPP = R(S, 'opposing_ref')
NAV = R(S, 'naval_org'); VES = R(S, 'vessel'); VNM = R(S, 'vessel_name'); VAS = R(S, 'vessel_assignment')
VCM = R(S, 'vessel_command'); NPA = R(S, 'naval_participation')
MU = {u['unit_id']: u for u in R(M, 'units')}

node = {n['node_id']: n for n in N}
ECH = sorted({n['echelon'] for n in N})
ECI = {e: i for i, e in enumerate(ECH)}
BAS = sorted({e['basis'] for e in ED})
BAI = {b: i for i, b in enumerate(BAS)}
def nname(i):
    n = node.get(i)
    if n: return n['canonical_name']
    u = MU.get(i); return u['designation'] if u else i
pname = {p['person_id']: p['display_name'] for p in PA}

# edges by child / parent with month keys
class Ed: __slots__ = ('c', 'p', 'f', 't', 'w', 'r')
by_child = collections.defaultdict(list); by_par = collections.defaultdict(list)
for e in ED:
    o = Ed(); o.c, o.p, o.r = e['child_id'], e['parent_id'], e
    o.f, o.t = mk(e['valid_from']), mk(e['valid_to'], True)
    o.w = conf(e['confidence']) + (0.05 if o.f else 0) - (0.2 if e['detachment'] else 0)
    by_child[o.c].append(o); by_par[o.p].append(o)
def valid(o, m): return (not o.f or o.f <= m) and (not o.t or m <= o.t)
def parent_at(i, m):
    best = None
    for o in by_child.get(i, ()):
        if valid(o, m) and (best is None or o.w > best.w): best = o
    return best
CH = {}
def chain(i, m):
    """[(node, edge_src)] upward from i (exclusive) at month m."""
    k = (i, m)
    if k in CH: return CH[k]
    out, seen, cur = [], {i}, i
    while len(out) < 10:
        o = parent_at(cur, m)
        if not o or o.p in seen: break
        out.append((o.p, o.r['sources'])); seen.add(o.p); cur = o.p
    CH[k] = out; return out

# ---------------- org tree shards ----------------
# dominant parent = the parent with the longest summed coverage; root = follow it up.
def span(o):
    if not o.f: return 1
    a, b = o.f, o.t or o.f
    return max(1, (int(b[:4]) - int(a[:4])) * 12 + int(b[5:7]) - int(a[5:7]) + 1) * 2
domp = {}
for c, os_ in by_child.items():
    w = collections.Counter()
    for o in os_: w[o.p] += span(o)
    domp[c] = w.most_common(1)[0][0]
rootc = {}
def root(i):
    path, cur = [], i
    while cur in domp and cur not in rootc and cur not in path:
        path.append(cur); cur = domp[cur]
    r = rootc.get(cur, cur)
    for p in path: rootc[p] = r
    rootc[cur] = r; return r
allnodes = set(node) | set(by_child) | set(by_par)
for i in allnodes: root(i)
groups = collections.defaultdict(list)
for i in allnodes: groups[rootc[i]].append(i)
def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')[:40] or 'x'
def node_row(i):
    n = node.get(i, {})
    return trim([n.get('kind', 'unit')[:1], ECI.get(n.get('echelon'), -1), n.get('side', ''), nname(i),
                 n.get('short_name', ''), n.get('valid_from', ''), n.get('valid_to', ''), src(n.get('sources', '')),
                 n.get('rep_node_id', '') if n.get('rep_node_id', i) != i else ''])
names = collections.defaultdict(list)
for r in NN:
    if r['name'] != nname(r['node_id']) or r['valid_from']:
        names[r['node_id']].append(trim([r['name'], r['name_kind'], r['valid_from'], r['valid_to'], src(r['sources'])]))
def edge_row(o):
    e = o.r
    return trim([o.c, o.p, e['valid_from'], e['valid_to'], BAI[e['basis']], round(conf(e['confidence']), 2),
                 e['detachment'][:40], src(e['sources'])])
def shard_obj(ids):
    ids = sorted(ids)
    return {'nodes': {i: node_row(i) for i in ids},
            'names': {i: names[i] for i in ids if names.get(i)},
            'edges': [edge_row(o) for i in ids for o in by_child.get(i, ())]}
def osize(o): return len(json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode())
# big roots get own shard; CSA together; rest packed
shards = collections.OrderedDict(); small = []
for r, ids in sorted(groups.items(), key=lambda kv: -len(kv[1])):
    side = node.get(r, {}).get('side', 'USA')
    if node.get(r, {}).get('origin', '').startswith('csa') or side not in ('USA', ''):
        shards.setdefault('csa', []).extend(ids); continue
    if len(ids) >= 150: shards[slug(nname(r))] = list(ids)
    else: small.append((r, ids))
pack, k = [], 0
for r, ids in small:
    pack.extend(ids)
    if len(pack) > 1500: shards[f'misc-{k}'] = pack; pack = []; k += 1
if pack: shards[f'misc-{k}'] = pack
# split any oversize shard by id hash
final = collections.OrderedDict()
for name, ids in shards.items():
    parts = [ids]
    while any(osize(shard_obj(p)) > MAXB for p in parts):
        n = len(parts) * 2; parts = [[i for i in ids if int(i[1:3], 16) % n == j] for j in range(n)]
    for j, p in enumerate(parts): final[name if len(parts) == 1 else f'{name}-{j}'] = p
node_shard = {}
idx_roots = []
for name, ids in final.items():
    dump(shard_obj(ids), 'org', name + '.json')
    for i in ids: node_shard[i] = name
    rs = sorted({rootc[i] for i in ids}, key=lambda r: -len(groups[r]))
    idx_roots.append([name, len(ids), [[r, nname(r)] for r in rs[:40]]])
dump({'v': 1, 'echelons': ECH, 'bases': BAS, 'shards': idx_roots,
      'node': {i: s for i, s in sorted(node_shard.items())}}, 'org', 'index.json')

# ---------------- formation pages ----------------
asg = {a['assign_id']: a for a in CA}
seq = collections.defaultdict(list)
for s_ in SUC: seq[s_['node_id']].append((int(s_['seq']), s_['assign_id']))
cmd_by_node = collections.defaultdict(list)
for a in CA: cmd_by_node[a['node_id']].append(a)
lin_out = collections.defaultdict(list); lin_in = collections.defaultdict(list)
for l in LIN:
    row = trim([l['date'], l['lineage_type'], l['raw'], l['n_units'], l['share'], src(l['sources'])])
    lin_out[l['from_node']].append([l['to_node'], nname(l['to_node'])] + row)
    lin_in[l['to_node']].append([l['from_node'], nname(l['from_node'])] + row)
form = collections.defaultdict(dict)
for i, n in node.items():
    if n['kind'] != 'command': continue
    order = [a for _, a in sorted(seq.get(i, []))]
    rest = sorted((a['assign_id'] for a in cmd_by_node.get(i, []) if a['assign_id'] not in order),
                  key=lambda a: asg[a]['valid_from'] or '9')
    cmdrs = []
    for aid in order + rest:
        a = asg[aid]
        cmdrs.append(trim([a['person_id'], pname.get(a['person_id'], ''), a['role'], a['rank_raw'] or a['rank_norm'],
                           a['valid_from'], a['valid_to'], 1 if a['inferred'] in ('True', '1') else 0,
                           src(a['sources']), a['conflict_flag']]))
    par = sorted((trim([o.p, nname(o.p), o.r['valid_from'], o.r['valid_to'], BAI[o.r['basis']], o.r['detachment'][:40],
                        src(o.r['sources'])]) for o in by_child.get(i, ())), key=lambda r: r[2] if len(r) > 2 else '')
    comp = sorted((trim([o.c, nname(o.c), ECI.get(node.get(o.c, {}).get('echelon'), -1), o.r['valid_from'], o.r['valid_to'],
                         BAI[o.r['basis']], o.r['detachment'][:40], src(o.r['sources'])]) for o in by_par.get(i, ())),
                  key=lambda r: (r[3] if len(r) > 3 else '', r[1]))
    d = {'n': n['canonical_name'], 'sn': n['short_name'], 'ec': n['echelon'], 'sd': n['side'], 'vf': n['valid_from'],
         'vt': n['valid_to'], 'th': n['theater'], 'src': src(n['sources']), 'rep': n['rep_node_id'] if n['rep_node_id'] != i else '',
         'nm': names.get(i), 'par': par, 'comp': comp, 'cmd': cmdrs, 'lf': lin_in.get(i), 'lt': lin_out.get(i)}
    form[sh(i)][i] = {k: v for k, v in d.items() if v not in (None, '', [])}
for s_, d in form.items(): dump(d, 'form', s_ + '.json')

# ---------------- chain of command per unit ----------------
def months(a, b):
    y, m = int(a[:4]), int(a[5:7]); out = []
    while f'{y:04d}-{m:02d}' <= b and len(out) < 120:
        out.append(f'{y:04d}-{m:02d}'); m += 1
        if m > 12: y, m = y + 1, 1
    return out
def msrc_cache(a, b): return a if a == b else src(_unsrc(a) + ';' + _unsrc(b))
def _unsrc(s):
    out = []
    for part in s.split(';'):
        if ':' in part:
            k, v = part.split(':', 1)
            inv = {vv: kk for kk, vv in PFX.items()}
            if k in inv and re.match(r'^[\d,]+$', v): out += [f'{inv[k]}:p{p}' for p in v.split(',')]; continue
        out.append(part)
    return ';'.join(out)
chains = collections.defaultdict(dict)
for i, n in node.items():
    if n['kind'] != 'unit' or i not in by_child: continue
    ms = sorted({m for o in by_child[i] if o.f for m in months(o.f, o.t or o.f)})
    iv, prev = [], None
    for m in ms:
        c = chain(i, m)
        if not c: prev = None; continue
        ids_ = [p for p, _ in c]; s0 = src(';'.join(s for _, s in c[:3]))
        nxt = months(prev, '9999-12')[1] if prev else None
        if iv and iv[-1][2] == ids_ and nxt == m: iv[-1][1] = m; iv[-1][3] = msrc_cache(iv[-1][3], s0)
        else: iv.append([m, m, ids_, s0])
        prev = m
    if iv: chains[sh(i)][i] = iv
for s_, d in chains.items(): dump(d, 'chain', s_ + '.json')

# ---------------- event hierarchy ----------------
ev = {e['event_id']: e for e in EV}
LEV = ['campaign', 'operation', 'battle', 'engagement', 'skirmish', 'garrison_action']
parent_of = {}; kids = collections.defaultdict(list)
RANK = {'curated': 3, 'high': 2, 'medium': 1, 'low': 0}
for r in sorted(EPO, key=lambda r: -RANK.get(r['confidence'], 0)):
    if r['child_id'] in parent_of: continue
    parent_of[r['child_id']] = r; kids[r['parent_id']].append(r['child_id'])
cas = collections.defaultdict(dict)
for c in CAS:
    if c['scope'] != 'event_total': continue
    cas[c['event_id']][c['side']] = c
roll = collections.defaultdict(dict)
for r in ROL:
    cnt = [x for x in r['counted_event_ids'].split(';') if x]
    s0 = msrc(*(cas.get(x, {}).get(r['side'], {}).get('sources', '') for x in cnt))
    roll[r['event_id']][r['side']] = trim([r['killed'] and int(float(r['killed'])), r['wounded'] and int(float(r['wounded'])),
        r['captured_missing'] and int(float(r['captured_missing'])), r['aggregate'] and int(float(r['aggregate'])),
        r['basis'], int(r['n_counted'] or 0), s0, cnt if r['basis'] != 'own_total' else []])
hier = set(parent_of) | set(kids) | set(roll)
EH = {}
for i in sorted(hier):
    e = ev.get(i)
    if not e: continue
    p = parent_of.get(i)
    EH[i] = trim([e['name'], LEV.index(e['level']) if e['level'] in LEV else -1, e['date_start'], e['date_end'],
                  p['parent_id'] if p else '', p['relation'] if p else '', p['confidence'] if p else '',
                  sorted(kids.get(i, []), key=lambda k: ev.get(k, {}).get('date_start', '')),
                  roll.get(i, {}), src(e['sources'])])
roots = sorted((i for i in EH if i not in parent_of and kids.get(i)), key=lambda i: ev[i]['date_start'] or '9')
dump({'v': 1, 'levels': LEV, 'roots': roots, 'ev': EH}, 'events.json')

# ---------------- order of battle per event ----------------
ROLE = sorted({p['role'] for p in EPA + CEP})
oob = collections.defaultdict(dict)
parts = collections.defaultdict(list)
for p in EPA + CEP: parts[p['event_id']].append(p)
for eid, ps in parts.items():
    e = ev.get(eid); m = mk(e['date_start']) if e else ''
    up, nm, rows = {}, {}, []
    for p in ps:
        u = p['node_id']; att = p['echelon_at_event_node_id']
        c = chain(u, m) if m else []
        if not att and c: att = c[0][0]
        rows.append(trim([u, att, ROLE.index(p['role']), p['side'] if p['side'] != 'USA' else '', p['detachment'][:40],
                          src(p['sources']), p['corroboration']]))
        cur = att
        if cur:
            cc = chain(cur, m) if m else []
            prev = cur
            for nid, s0 in cc:
                if prev in up: break
                up[prev] = [nid, src(s0)]; prev = nid
            for x in [cur] + [n for n, _ in cc]: nm[x] = [nname(x), ECI.get(node.get(x, {}).get('echelon'), -1)]
    oob[sh(eid)][eid] = {'d': m, 'p': rows, 'up': up, 'nm': nm}
for s_, d in oob.items(): dump(d, 'oob', s_ + '.json')

# ---------------- navy ----------------
vn = collections.defaultdict(list)
for r in VNM:
    if r['name_kind'] != 'canonical': vn[r['vessel_id']].append(trim([r['name'], r['name_kind'], r['valid_from'], r['valid_to'], src(r['sources'])]))
vc = collections.defaultdict(list)
for r in VCM: vc[r['vessel_id']].append(trim([r['person_id'], r['person_name'], r['rank'], r['valid_from'], r['valid_to'], src(r['sources'])]))
vp = collections.defaultdict(list)
for r in NPA: vp[r['vessel_id']].append(trim([r['event_id'], r['naval_event_id'], r['role'], src(r['sources'])]))
dump({'v': 1,
      'sq': {r['node_id']: trim([r['name'], r['kind'], r['side'], r['service'], r['valid_from'], r['valid_to'], r['basis'], r['note'], src(r['sources'])]) for r in NAV},
      'as': [trim([r['vessel_id'], r['naval_org_id'], r['valid_from'], r['valid_to'], r['basis'], src(r['sources']), r['quote']]) for r in VAS],
      've': {r['vessel_id']: {k: v for k, v in {'n': r['name'], 'sd': r['side'], 'sv': r['service'], 't': r['vessel_type_norm'],
             'tr': r['type_raw'], 'g': r['guns'], 'tn': r['tonnage'], 'cm': r['commissioned'], 'f': r['fate'], 'fd': r['fate_date'],
             'src': src(r['sources']), 'al': vn.get(r['vessel_id']), 'co': vc.get(r['vessel_id']), 'ev': vp.get(r['vessel_id'])}.items()
             if v not in (None, '', [])} for r in VES}}, 'navy.json')

# ---------------- Confederate / opposing refs ----------------
refs = collections.defaultdict(list); rp = set(); rn = set()
for r in OPP:
    refs[r['event_id']].append(trim([r['ref_kind'], r['raw'], r['cleaned'] if r['cleaned'] != r['raw'] else '', r['status'],
                                     r['person_id'], r['node_id'], r['confidence'], r['opp_force_id'], src(r['sources'])]))
    if r['person_id']: rp.add(r['person_id'])
    if r['node_id']: rn.add(r['node_id'])
dump({'v': 1, 'ref': refs,
      'person': {i: pname.get(i, '') for i in sorted(rp)},
      'node': {i: [nname(i), node_shard.get(i, '')] for i in sorted(rn)}}, 'csa.json')

tot = sum(SIZES.values())
big = max(SIZES.items(), key=lambda kv: kv[1])
grp = collections.defaultdict(lambda: [0, 0])
for k, v in SIZES.items(): g = k.split('/')[0]; grp[g][0] += 1; grp[g][1] += v
for g, (n, b) in sorted(grp.items()): print(f'{g:12s} files={n:3d} {b // 1024} KB')
print('largest', big[0], big[1] // 1024, 'KB; total x/s/', tot // 1024, 'KB')
assert big[1] <= 1_500_000, 'shard over 1.5 MB'
