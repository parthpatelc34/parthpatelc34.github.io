#!/usr/bin/env python3
"""Paged browse indexes: every collection listed in full, 100 rows a page.
Usage: prep_browse.py <master_csv_dir> <structure_dir> <site_dir>
Writes <site>/x/b/index.json and <site>/x/b/<entity>/{meta.json, page-NNNN.json, by/<sort>/page-NNNN.json, f/<facet>/<value>/page-NNNN.json}.
See BROWSE_DATA.md for the formats."""
import csv, json, os, re, sys, shutil, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_norm import cname, front_matter

M, S, SITE = sys.argv[1], sys.argv[2], sys.argv[3]
B = os.path.join(SITE, 'x', 'b')
PAGE = 100
MAX_BYTES = 150_000
csv.field_size_limit(10**9)
def R(d, n): return list(csv.DictReader(open(os.path.join(d, n + '.csv'), encoding='utf-8')))
def num(x):
    try: return int(float(x))
    except Exception: return None
def yr(s): m = re.match(r'(\d{4})', s or ''); return m[1] if m else ''
def sh(i): return '%02x' % (int(i[1:3], 16) % 64)     # same shard rule as prep_detail / prep_structure
def ids(s): return [x for x in (s or '').split(';') if x]
def dumps(o): return json.dumps(o, ensure_ascii=False, separators=(',', ':'))
def slug(v): return re.sub(r'[^a-z0-9]+', '-', str(v).lower()).strip('-') or '_'
def natkey(s):
    s = (s or '').lower()
    return [(0, int(t), '') if t.isdigit() else (1, 0, t) for t in re.findall(r'\d+|[a-z]+', s)] or [(2, 0, '')]
def first_letter(s):
    m = re.search(r'[A-Za-z0-9]', s or '')
    if not m: return '#'
    c = m[0].upper()
    return c if c.isalpha() else '#'

def total_deaths(js):
    try: d = json.loads(js) if js else None
    except Exception: return None
    if not isinstance(d, dict): return None
    for k in ('total', 'total_deaths', 'aggregate', 'grand_total'):
        if isinstance(d.get(k), (int, float)): return int(d[k])
    v = [d[k] for k in d if isinstance(d[k], (int, float))]
    return int(sum(v)) if v else None

if os.path.isdir(B): shutil.rmtree(B)
os.makedirs(B)
report = {}

def write_pages(dirpath, rows):
    os.makedirs(dirpath, exist_ok=True)
    n = max(1, (len(rows) + PAGE - 1) // PAGE)
    big = 0
    for p in range(n):
        s = dumps({'p': p + 1, 'pages': n, 'rows': rows[p * PAGE:(p + 1) * PAGE]})
        b = len(s.encode()); big = max(big, b)
        if b > MAX_BYTES: raise SystemExit(f'{dirpath} page {p+1} is {b} bytes')
        open(os.path.join(dirpath, 'page-%04d.json' % (p + 1)), 'w', encoding='utf-8').write(s)
    return n, big

def emit(entity, label, cols, rows, sorts, facets, detail, name_col='name', min_facet=1, detail_alt=None):
    """rows: list of dicts with every col. sorts: [(key, label, keyfunc)], first is default.
    facets: [(key, label, col or func returning list of values)]."""
    ci = {c: i for i, c in enumerate(cols)}
    d = os.path.join(B, entity)
    meta = {'v': 1, 'entity': entity, 'label': label, 'total': len(rows), 'page_size': PAGE, 'cols': cols,
            'id_col': 'id', 'name_col': name_col, 'detail': detail, 'sorts': [], 'facets': []}
    if detail_alt: meta['detail_alt'] = detail_alt   # {col, values:{value: detail}}: a row whose <col> is set opens that target instead
    biggest = 0; files = 0
    order = {}
    for k, lab, f in sorts:
        srt = sorted(rows, key=f)
        order[k] = srt
        arr = [[r.get(c) for c in cols] for r in srt]
        path = d if k == sorts[0][0] else os.path.join(d, 'by', k)
        n, big = write_pages(path, arr); biggest = max(biggest, big); files += n
        ent = {'key': k, 'label': lab, 'pages': n, 'path': '' if k == sorts[0][0] else f'by/{k}/', 'default': k == sorts[0][0]}
        if k == 'name':
            alpha = {}
            for i, r in enumerate(srt):
                alpha.setdefault(first_letter(r[name_col]), i // PAGE + 1)
            ent['alpha'] = alpha
        meta['sorts'].append(ent)
    dsrt = order[sorts[0][0]]
    for fk, flab, fx in facets:
        groups = collections.OrderedDict()
        for r in dsrt:
            vals = fx(r) if callable(fx) else [r.get(fx)]
            for v in vals:
                v = '' if v is None else str(v)
                groups.setdefault(v, []).append(r)
        vals = []
        for v, rs in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[0])):
            if len(rs) < min_facet: continue
            n, big = write_pages(os.path.join(d, 'f', fk, slug(v) if v else '_none'), [[r.get(c) for c in cols] for r in rs])
            biggest = max(biggest, big); files += n
            vals.append({'v': v, 'n': len(rs), 'pages': n, 'path': f'f/{fk}/{slug(v) if v else "_none"}/'})
        meta['facets'].append({'key': fk, 'label': flab, 'values': vals})
    open(os.path.join(d, 'meta.json'), 'w', encoding='utf-8').write(dumps(meta))
    mb = os.path.getsize(os.path.join(d, 'meta.json'))
    if mb > MAX_BYTES: raise SystemExit(f'{entity} meta.json is {mb} bytes')
    report[entity] = {'label': label, 'total': len(rows), 'pages': meta['sorts'][0]['pages'], 'files': files + 1,
                      'max_page_bytes': biggest, 'meta_bytes': mb}

# ---------------- load ----------------
U = R(M, 'units'); E = R(M, 'events'); CP = R(M, 'campaigns'); P = R(M, 'persons'); L = R(M, 'locations')
EP = R(M, 'event_participants'); CC = R(M, 'command_commanders'); NE = R(M, 'naval_events')
NODE = R(S, 'army_org_node'); EDGE = R(S, 'army_org_edge') if os.path.exists(os.path.join(S, 'army_org_edge.csv')) else []
CA = R(S, 'command_assignment'); VES = R(S, 'vessel'); NP = R(S, 'naval_participation')
lstate = {l['location_id']: l['state'] for l in L}
lmeta = {l['location_id']: l for l in L}
def der(*names): return ','.join(n for n in names if n) or None   # 'der' column: fields computed rather than recorded

# ---------------- Confederate structure (OR vol. 1 + Dyer opposing forces) ----------------
CN = R(S, 'csa_org_node'); CPER = R(S, 'csa_person'); CCA = R(S, 'csa_command_assignment')
CED = [e for e in R(S, 'csa_org_edge') if not e['superseded_by']]
CAL = R(S, 'csa_person_alias'); CEP = R(S, 'csa_event_participation')
CONF_SIDES = lambda sd: sd == 'CSA' or sd.startswith('STATE-') or sd in ('GUERRILLA', 'INDIAN-NATION')
PFX = {'DYER1': '1', 'DYER2': '2', 'DYER3': '3', 'OR_S1V1': 'OR'}
def src(s_, n=12):   # same compact citation as prep_structure.src
    out = collections.OrderedDict(); raw = []
    for x in re.split(r'[;|]', s_ or ''):
        x = x.strip()
        if not x: continue
        m = re.match(r'(DYER\d|OR_S1V1):p(\d+)$', x)
        if m: out.setdefault(PFX[m[1]], set()).add(int(m[2]))
        elif x not in raw: raw.append(x)
    return ';'.join([f"{k}:{','.join(map(str, sorted(v)[:n]))}" for k, v in out.items()] + raw)
def trim(l):
    while l and l[-1] in (None, '', [], 0) and len(l) > 1: l.pop()
    return l
_oi = os.path.join(SITE, 'x', 's', 'org', 'index.json')
_oi = json.load(open(_oi)) if os.path.exists(_oi) else {'echelons': [], 'bases': []}
ECI = {e: i for i, e in enumerate(_oi['echelons'])}; BAI = {b: i for i, b in enumerate(_oi['bases'])}
ONODE = {n['node_id']: n for n in R(S, 'org_node')}
cnode = {n['node_id']: n for n in CN}
PALL = {p['person_id']: p for p in R(S, 'person_all')}
def nname_s(i): return (cnode.get(i) or ONODE.get(i) or {}).get('canonical_name') or i
def ech_s(i): return (cnode.get(i) or ONODE.get(i) or {}).get('echelon', '')

# ---------------- units ----------------
skip_u = {u['unit_id'] for u in U if u['designation'].lower().startswith('unidentified')}
evid = {e['event_id'] for e in E}
uev = collections.defaultdict(set); eun = collections.defaultdict(set)
for p in EP:
    if p['unit_id'] and p['unit_id'] not in skip_u and p['event_id'] in evid:
        uev[p['unit_id']].add(p['event_id']); eun[p['event_id']].add(p['unit_id'])
first_sv = {}
for r in R(M, 'unit_service'):
    d_ = r['date_start']
    if re.match(r'\d{4}', d_ or '') and (r['unit_id'] not in first_sv or d_ < first_sv[r['unit_id']]): first_sv[r['unit_id']] = d_
GAPS = collections.Counter()
rows = []
for u in U:
    if u['unit_id'] in skip_u: continue
    org_d = None
    if not u['organized_date'] and first_sv.get(u['unit_id']): org_d = first_sv[u['unit_id']]; GAPS['units.org'] += 1
    if not u['organized_date']: GAPS['units.org_missing_before'] += 1
    rows.append(dict(id=u['unit_id'], name=u['designation'], side=u['side'], state=u['state'], arm=u['arm'], echelon=u['echelon'],
                     num=num(u['number']), org=u['organized_date'] or org_d, der=der('org' if org_d else ''), out=u['mustered_out'] or None,
                     ev=len(uev[u['unit_id']]), deaths=total_deaths(u['losses']), sh=sh(u['unit_id'])))
emit('units', 'Units', ['id', 'name', 'side', 'state', 'arm', 'echelon', 'org', 'out', 'ev', 'deaths', 'sh', 'der'], rows,
     [('state', 'State, arm, number', lambda r: (r['state'] or '~', r['arm'] or '~', r['num'] if r['num'] is not None else 9999, natkey(r['name']))),
      ('name', 'Name', lambda r: (natkey(r['name']), r['id'])),
      ('events', 'Most engagements', lambda r: (-r['ev'], natkey(r['name']))),
      ('deaths', 'Most deaths', lambda r: (-(r['deaths'] or -1), natkey(r['name']))),
      ('organized', 'Date organized', lambda r: (r['org'] or '9', natkey(r['name'])))],
     [('side', 'Side', 'side'), ('state', 'State', 'state'), ('arm', 'Arm', 'arm'), ('echelon', 'Echelon', 'echelon'),
      ('year', 'Year organized', lambda r: [yr(r['org'])])],
     {'kind': 'unit', 'shard': 'x/unit/{sh}.json', 'key': 'id'})

# ---------------- events ----------------
cpst = {c['campaign_id']: ids(c['states']) for c in CP}
def estate(e):
    """(state, derived?) : recorded state, else the state of the first located place, else the campaign's only state."""
    if e['state']: return e['state'], ''
    s_ = next((lstate[x] for x in ids(e['locations']) if lstate.get(x)), '')
    if s_: return s_, 'state'
    c_ = cpst.get(e.get('campaign_id') or '', [])
    return (c_[0], 'state') if len(c_) == 1 else ('', '')
rows = []
for e in E:
    st_, dv_ = estate(e)
    if not e['state']: GAPS['events.state_missing_before'] += 1
    if dv_: GAPS['events.state'] += 1
    rows.append(dict(der=der(dv_), id=e['event_id'], name=cname(e['name']), type=e['event_type'], cls=e.get('event_class', ''), d0=e['date_start'] or None,
                     d1=e['date_end'] or None, state=st_, cp=e.get('campaign_id') or None, units=len(eun[e['event_id']]),
                     ua=num(e['union_aggregate']), oa=num(e['opp_aggregate']), sh=sh(e['event_id'])))
emit('events', 'Battles & events', ['id', 'name', 'type', 'cls', 'd0', 'd1', 'state', 'cp', 'units', 'ua', 'oa', 'sh', 'der'], rows,
     [('date', 'Date', lambda r: (r['d0'] or '9', natkey(r['name']))),
      ('name', 'Name', lambda r: (natkey(r['name']), r['d0'] or '9')),
      ('losses', 'Union losses', lambda r: (-(r['ua'] or -1), r['d0'] or '9')),
      ('units', 'Most units engaged', lambda r: (-r['units'], r['d0'] or '9'))],
     [('cls', 'Class', 'cls'), ('type', 'Type', 'type'), ('year', 'Year', lambda r: [yr(r['d0'])]), ('state', 'State', 'state'),
      ('cp', 'Campaign', 'cp')],
     {'kind': 'event', 'shard': 'x/event/{sh}.json', 'key': 'id'})

# ---------------- campaigns ----------------
rows = [dict(id=c['campaign_id'], name=c['name'], theater=c['theater'], kind=c['kind'], d0=c['start'] or None, d1=c['end'] or None,
             states=c['states'], parent=c['parent_id'] or None, ev=num(c['n_events']) or 0, combat=num(c['n_combat']) or 0,
             units=num(c['n_units']) or 0) for c in CP]
emit('campaigns', 'Campaigns', ['id', 'name', 'theater', 'kind', 'd0', 'd1', 'states', 'parent', 'ev', 'combat', 'units'], rows,
     [('date', 'Date', lambda r: (r['d0'] or '9', r['name'])), ('name', 'Name', lambda r: (natkey(r['name']), r['id'])),
      ('units', 'Most units', lambda r: (-r['units'], r['name']))],
     [('theater', 'Theater', 'theater'), ('kind', 'Kind', 'kind'), ('year', 'Year', lambda r: [yr(r['d0'])]),
      ('state', 'State', lambda r: ids(r['states']) or [''])],
     {'kind': 'campaign', 'shard': 'x/campaigns.json', 'key': 'id'})

# ---------------- persons ----------------
pc = collections.Counter(r['person_id'] for r in CC if r['person_id'])
prank = {}
for r in sorted(CC, key=lambda r: r['date_from'] or '0'):
    if r['person_id'] and r['rank']: prank[r['person_id']] = r['rank']
rows = []
for p in P:
    if front_matter(p['sources']): continue
    f_ = (p['fate'] or '').lower()
    fate = next((lab for k, lab in (('mortally', 'mortally wounded'), ('killed', 'killed'), ('died', 'died'), ('captured', 'captured'), ('surrender', 'surrendered'),
                                     ('resign', 'resigned'), ('dismiss', 'dismissed'), ('wounded', 'wounded')) if k in f_), 'other' if f_ else '')
    rows.append(dict(id=p['person_id'], name=p['name'], side=p['side'], branch=p['branch'], rank=prank.get(p['person_id']) or (ids(p['ranks'])[-1:] or [None])[0],
                     fate=fate or None, cmds=pc[p['person_id']], sh=sh(p['person_id'])))
ccnt = collections.Counter(a['person_id'] for a in CCA if a['person_id'])
crank = {}
for a in sorted(CCA, key=lambda a: a['valid_from'] or '0'):
    if a['person_id'] and (a['rank_raw'] or a['rank_norm']): crank[a['person_id']] = a['rank_raw'] or a['rank_norm']
seen_p = {r['id'] for r in rows}
for p in CPER:
    if p['person_id'] in seen_p: continue
    rows.append(dict(id=p['person_id'], name=p['display_name'], side='CSA', aff=p['side'], branch=p['branch'] or None,
                     rank=crank.get(p['person_id']) or (p['note'] if re.match(r'^(Brig|Maj|Lieut|Lt|Col|Capt|Gen|Major|Colonel|Captain|General|Commodore|Commander)', p['note'] or '') else None),
                     fate=None, cmds=ccnt[p['person_id']], sh=sh(p['person_id']), dt='csa'))
    GAPS['persons.csa_added'] += 1
emit('persons', 'Commanders & persons', ['id', 'name', 'side', 'branch', 'rank', 'fate', 'cmds', 'sh', 'aff', 'dt'], rows,
     [('name', 'Name', lambda r: (natkey(r['name']), r['id'])), ('commands', 'Most commands', lambda r: (-r['cmds'], natkey(r['name'])))],
     [('side', 'Side', 'side'), ('branch', 'Branch', 'branch'), ('fate', 'Fate', lambda r: [r['fate'] or ''])],
     {'kind': 'person', 'shard': 'x/person/{sh}.json', 'key': 'id'}, min_facet=3,
     detail_alt={'col': 'dt', 'values': {'csa': {'kind': 'csa_person', 'shard': 'x/csa/{sh}.json', 'key': 'id'}}})

# ---------------- commands / formations ----------------
ncomp = collections.Counter();
pk = next((k for k in ('parent_id', 'parent', 'from_node', 'parent_node') if EDGE and k in EDGE[0]), None)
if pk:
    for e_ in EDGE:
        if not e_.get('superseded_by'): ncomp[e_[pk]] += 1
ncmd = collections.Counter(a['node_id'] for a in CA)
# earliest attachment of any child, over every live edge in the merged org graph
kid0 = {}
for e_ in R(S, 'org_edge') + EDGE + CED:
    if e_.get('superseded_by'): continue
    f_ = e_.get('valid_from') or ''
    p_ = e_.get('parent_id') or (e_.get(pk) if pk else None)
    if p_ and re.match(r'\d{4}', f_) and (p_ not in kid0 or f_ < kid0[p_]): kid0[p_] = f_
rows = []
for n in NODE:
    if n['kind'] != 'command': continue
    d0_ = None if n['valid_from'] else kid0.get(n['node_id'])
    if not n['valid_from']: GAPS['commands.d0_missing_before'] += 1
    if d0_: GAPS['commands.d0'] += 1
    rows.append(dict(id=n['node_id'], name=n['canonical_name'], short=n['short_name'] or None, echelon=n['echelon'], side=n['side'],
                     d0=n['valid_from'] or d0_, der=der('d0' if d0_ else ''), d1=n['valid_to'] or None, theater=n['theater'] or None,
                     comp=ncomp[n['node_id']], cmdrs=ncmd[n['node_id']], sh=sh(n['node_id'])))
ccomp = collections.Counter(e_['parent_id'] for e_ in CED)
ccmd = collections.Counter(a['node_id'] for a in CCA)
for n in CN:
    d0_ = None if n['valid_from'] else kid0.get(n['node_id'])
    if d0_: GAPS['commands.csa_d0'] += 1
    rows.append(dict(id=n['node_id'], name=n['canonical_name'], short=n['short_name'] or None, echelon=n['echelon'], side='CSA', aff=n['side'],
                     d0=n['valid_from'] or d0_, d1=n['valid_to'] or None, theater=n['theater'] or None, comp=ccomp[n['node_id']],
                     cmdrs=ccmd[n['node_id']], sh=sh(n['node_id']), dt='csa', der=der('d0' if d0_ else '')))
    GAPS['commands.csa_added'] += 1
emit('commands', 'Commands & formations', ['id', 'name', 'short', 'echelon', 'side', 'd0', 'd1', 'theater', 'comp', 'cmdrs', 'sh', 'aff', 'dt', 'der'], rows,
     [('name', 'Name', lambda r: (natkey(r['name']), r['id'])), ('echelon', 'Echelon', lambda r: (r['echelon'], natkey(r['name']))),
      ('date', 'Date formed', lambda r: (r['d0'] or '9', natkey(r['name'])))],
     [('side', 'Side', 'side'), ('echelon', 'Echelon', 'echelon'), ('theater', 'Theater', lambda r: [r['theater'] or '']), ('year', 'Year formed', lambda r: [yr(r['d0'])])],
     {'kind': 'formation', 'shard': 'x/s/form/{sh}.json', 'key': 'id'},
     detail_alt={'col': 'dt', 'values': {'csa': {'kind': 'csa_formation', 'shard': 'x/csa/{sh}.json', 'key': 'id'}}})

# ---------------- x/csa/<sh>.json : Confederate detail records ----------------
# Nodes use the x/s/form shape, persons the x/person shape (see BROWSE_DATA_CSA.md). Keyed by id, sharded by sh().
CD = os.path.join(SITE, 'x', 'csa')
if os.path.isdir(CD): shutil.rmtree(CD)
os.makedirs(CD)
csh = collections.defaultdict(dict)
cby_c = collections.defaultdict(list); cby_p = collections.defaultdict(list)
for e_ in CED: cby_c[e_['child_id']].append(e_); cby_p[e_['parent_id']].append(e_)
cev = collections.defaultdict(set)
for r in CEP: cev[r['node_id']].add(r['event_id'])
evname = {e['event_id']: (cname(e['name']), e['date_start']) for e in E}
cpname = {p['person_id']: p['display_name'] for p in CPER}
def pn(i): return cpname.get(i) or PALL.get(i, {}).get('display_name', '')
ca_by_n = collections.defaultdict(list); ca_by_p = collections.defaultdict(list)
for a in sorted(CCA, key=lambda a: a['valid_from'] or '9'): ca_by_n[a['node_id']].append(a); ca_by_p[a['person_id']].append(a)
for n in CN:
    i = n['node_id']
    par = sorted((trim([e_['parent_id'], nname_s(e_['parent_id']), e_['valid_from'], e_['valid_to'], BAI.get(e_['basis'], -1),
                        e_['detachment'][:40], src(e_['sources'])]) for e_ in cby_c[i]), key=lambda r: r[2] if len(r) > 2 else '')
    comp = sorted((trim([e_['child_id'], nname_s(e_['child_id']), ECI.get(ech_s(e_['child_id']), -1), e_['valid_from'], e_['valid_to'],
                         BAI.get(e_['basis'], -1), e_['detachment'][:40], src(e_['sources'])]) for e_ in cby_p[i]),
                  key=lambda r: (r[3] if len(r) > 3 else '', r[1]))
    cmd = [trim([a['person_id'], pn(a['person_id']), a['role'], a['rank_raw'] or a['rank_norm'], a['valid_from'], a['valid_to'],
                 1 if a['inferred'] in ('True', '1') else 0, src(a['sources']), a['conflict_flag']]) for a in ca_by_n[i]]
    evs = sorted(cev[i], key=lambda x: evname.get(x, ('', '9'))[1] or '9')
    d = {'t': 'node', 'k': n['kind'], 'n': n['canonical_name'], 'sn': n['short_name'], 'ec': n['echelon'], 'sd': n['side'],
         'vf': n['valid_from'], 'vt': n['valid_to'], 'th': n['theater'], 'src': src(n['sources']), 'par': par, 'comp': comp, 'cmd': cmd,
         'ev': [[x, evname[x][0], evname[x][1]] for x in evs if x in evname]}
    csh[sh(i)][i] = {k: v for k, v in d.items() if v not in (None, '', [])}
al = collections.defaultdict(list)
for a in CAL:
    if a['alias'] not in al[a['person_id']]: al[a['person_id']].append(a['alias'])
for p in CPER:
    i = p['person_id']
    cmd = [trim([a['node_id'], nname_s(a['node_id']), ech_s(a['node_id']), a['rank_raw'] or a['rank_norm'], a['valid_from'], a['valid_to'],
                 src(a['sources']), 1 if a['inferred'] in ('True', '1') else 0]) for a in ca_by_p[i]]
    d = {'t': 'person', 'n': p['display_name'], 'sd': p['side'], 'b': p['branch'], 'rk': p['note'][:200], 'va': ';'.join(al[i])[:300],
         'bi': p['birth'], 'de': p['death'], 'q': p['wikidata_qid'], 'src': src(p['sources']), 'cmd': cmd}
    csh[sh(i)][i] = {k: v for k, v in d.items() if v not in (None, '', [])}
for k, v in csh.items(): open(os.path.join(CD, k + '.json'), 'w', encoding='utf-8').write(dumps(v))
print('x/csa', len(csh), 'shards', sum(len(v) for v in csh.values()), 'records')

# ---------------- vessels ----------------
vev = collections.defaultdict(set)
for r in NP:
    if r['vessel_id']: vev[r['vessel_id']].add(r['naval_event_id'] or r['event_id'])
for n in NE:
    for v in ids(n['vessel_ids']): vev[v].add(n['naval_event_id'])
rows = [dict(id=v['vessel_id'], name=v['name'], side=v['side'], service=v['service'], type=v['vessel_type_norm'], guns=num(v['guns']),
             tons=num(v['tonnage']), fate=v['fate'][:60] or None, ev=len(vev[v['vessel_id']])) for v in VES]
emit('vessels', 'Vessels', ['id', 'name', 'side', 'service', 'type', 'guns', 'tons', 'fate', 'ev'], rows,
     [('name', 'Name', lambda r: (natkey(r['name']), r['id'])), ('events', 'Most actions', lambda r: (-r['ev'], natkey(r['name'])))],
     [('side', 'Side', 'side'), ('service', 'Service', 'service'), ('type', 'Type', 'type')],
     {'kind': 'vessel', 'shard': 'x/s/navy.json', 'path': 've', 'key': 'id'})

# ---------------- locations ----------------
lev = collections.Counter()
for e in E:
    for x in set(ids(e['locations'])): lev[x] += 1
rows = []
for l in L:
    lat = round(float(l['lat']), 4) if l['lat'] else None; lon = round(float(l['lon']), 4) if l['lon'] else None
    rows.append(dict(id=l['location_id'], name=l['name'], state=l['state'], county=l['county'] or None, type=l['loc_type'],
                     ev=lev[l['location_id']], mentions=num(l['mentions']) or 0, lat=lat, lon=lon, geo=1 if lat is not None else 0))
emit('locations', 'Places', ['id', 'name', 'state', 'county', 'type', 'ev', 'mentions', 'lat', 'lon'], rows,
     [('name', 'Name', lambda r: (natkey(r['name']), r['state'], r['id'])), ('state', 'State', lambda r: (r['state'] or '~', natkey(r['name']))),
      ('events', 'Most events', lambda r: (-r['ev'], natkey(r['name'])))],
     [('state', 'State', 'state'), ('type', 'Type', 'type'), ('geo', 'Mapped', lambda r: ['yes' if r['geo'] else 'no'])],
     None)

open(os.path.join(B, 'index.json'), 'w', encoding='utf-8').write(dumps({'v': 1, 'page_size': PAGE, 'entities': [
    {'key': k, 'label': v['label'], 'total': v['total'], 'pages': v['pages']} for k, v in report.items()]}))
for k, v in report.items(): print(k, v)
print('gaps/derived', dict(GAPS))
