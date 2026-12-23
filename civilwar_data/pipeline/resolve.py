#!/usr/bin/env python3
"""Stage 2: deterministic global resolution of merged chunk outputs into a master dataset.

Usage: python3 -I resolve.py <work_dir> [<more_merged_dir> ...] [--out <dir>] [--splits <csv>]
--out defaults to <work>/resolved; --splits defaults to <work>/curation/record_splits.csv (optional file:
local_id,table,new_key,reason -- see PIPELINE.md step 5 'record_splits').
Reads <work>/merged/*.json (and *.json.gz) plus every extra merged dir (e.g. the repo's
civilwar_data/<dataset>/merged/ folders for sources already in the master), and writes
<work>/resolved/*.csv plus crosswalk.csv. Canonical IDs are hashes of normalized keys, so
re-running is idempotent and adding a source keeps existing IDs unless a merge changes them
(build_master.py reports those in id_changes.csv).
"""
import csv, glob, json, os, re, sys, collections, hashlib

_args = sys.argv[1:]; _opt = {}
for _o in ('--out', '--splits'):
    if _o in _args:
        _i = _args.index(_o); _opt[_o] = _args[_i + 1]; del _args[_i:_i + 2]
WORK = _args[0]
EXTRA = _args[1:]
import gzip
OUT = _opt.get('--out') or os.path.join(WORK, 'resolved'); os.makedirs(OUT, exist_ok=True)
# record_splits: local records that resolve.py wrongly fused; each listed local record resolves under new_key instead.
SPLIT_U, SPLIT_E = {}, {}
_sp = _opt.get('--splits') or os.path.join(WORK, 'curation', 'record_splits.csv')
if os.path.exists(_sp):
    for _r in csv.DictReader(open(_sp, newline='')):
        _l, _t, _k = (_r.get('local_id') or '').strip(), (_r.get('table') or '').strip(), (_r.get('new_key') or '').strip()
        if not (_l and _k): continue
        if _t == 'unit': SPLIT_U[_l] = _k
        elif _t == 'event':
            _n, _, _d = _k.rpartition(' | ')
            if _n.strip() and _d.strip(): SPLIT_E[_l] = (_n.strip(), _d.strip())
            else: print('record_splits: bad event new_key (need "name | date")', _l, _k)
        else: print('record_splits: unknown table', _t, _l)
print('record_splits', len(SPLIT_U), 'units', len(SPLIT_E), 'events')

STATES = {
 'AL':['ala','alabama'],'AZ':['ariz','arizona'],'AR':['ark','arkansas'],'CA':['cal','calif','california'],
 'CO':['colo','colorado'],'CT':['conn','connecticut'],'DE':['del','delaware'],'DC':['d c','dc','district of columbia'],
 'FL':['fla','florida'],'GA':['ga','georgia'],'ID':['idaho'],'IL':['ill','illinois'],'IN':['ind','indiana'],
 'IA':['ia','iowa'],'KS':['kan','kans','kansas'],'KY':['ky','kentucky'],'LA':['la','louisiana'],'ME':['me','maine'],
 'MD':['md','maryland'],'MA':['mass','massachusetts'],'MI':['mich','michigan'],'MN':['minn','minnesota'],
 'MS':['miss','mississippi'],'MO':['mo','missouri'],'MT':['mont','montana'],'NE':['neb','nebr','nebraska'],
 'NV':['nev','nevada'],'NH':['n h','nh','new hampshire'],'NJ':['n j','nj','new jersey'],'NM':['n m','n mex','nm','new mexico'],
 'NY':['n y','ny','new york'],'NC':['n c','nc','north carolina'],'ND':['dakota','dak','d t','north dakota'],'OH':['ohio'],
 'OK':['ind ter','indian territory','i t','oklahoma'],'OR':['ore','oregon'],'PA':['pa','penn','pennsylvania'],
 'RI':['r i','ri','rhode island'],'SC':['s c','sc','south carolina'],'TN':['tenn','tennessee'],'TX':['tex','texas'],
 'UT':['utah'],'VT':['vt','vermont'],'VA':['va','virginia'],'WA':['wash','washington territory','w t'],
 'WV':['w va','wv','west virginia'],'WI':['wis','wisc','wisconsin'],'WY':['wyo','wyoming'],'US':['us','u s','united states','regulars']}
SMAP = {}
for k, vs in STATES.items():
    SMAP[k.lower()] = k
    for v in vs: SMAP[v] = k

def st(s):
    if not s or not isinstance(s, str): return None
    t = re.sub(r'[^a-z ]', ' ', s.lower()); t = re.sub(r'\s+', ' ', t).strip()
    return SMAP.get(t) or SMAP.get(t.replace(' ', ''))

def norm(s):
    if not s: return ''
    if isinstance(s, list): s = s[0] if s else ''
    s = s.lower().replace('&', ' and ')
    s = re.sub(r"\b(the|of|at|near|on|in)\b", ' ', s)
    s = re.sub(r"'s\b", 's', s)
    s = re.sub(r'\bft\b\.?', 'fort', s); s = re.sub(r'\bmt\b\.?', 'mount', s); s = re.sub(r'\bst\b\.?', 'saint', s)
    s = re.sub(r'\bc ?h\b', 'court house', s); s = re.sub(r'courthouse', 'court house', s)
    s = re.sub(r'\bx[-\s]?roads\b|\bcross[-\s]?roads\b', 'crossroads', s)
    s = re.sub(r'[^a-z0-9 ]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()

def ordn(s):
    return re.sub(r'(\d+)(st|nd|rd|th|d)\b', r'\1', s)

def cid(prefix, key):
    return prefix + hashlib.sha1(key.encode()).hexdigest()[:10]

def srcs(r):
    out = []
    for s in r.get('src') or []:
        if isinstance(s, dict): out.append(f"{s.get('source')}:p{s.get('pdf_page')}")
    return out

def J(v): return json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v

data = {}
for dd_ in [os.path.join(WORK, 'merged')] + EXTRA:
    for f in sorted(glob.glob(os.path.join(dd_, '*.json')) + glob.glob(os.path.join(dd_, '*.json.gz'))):
        name = os.path.basename(f).replace('.json.gz', '').replace('.json', '')
        if name in data: continue  # a chunk id is unique across sources; first copy wins
        data[name] = json.load(gzip.open(f, 'rt') if f.endswith('.gz') else open(f))
print('chunks loaded', len(data))

xw = []  # crosswalk local_id -> canonical id
def X(local, canon, table):
    if local: xw.append((local, canon, table))

# ---------------- LOCATIONS ----------------
MONTHS = r'(jan|feb|mar|apr|may|june?|july?|aug|sept?|oct|nov|dec)[a-z]*\.?'
def clean_place(nm):
    if not nm: return nm
    x = re.sub(r'\s+' + MONTHS + r'\s*\d.*$', '', nm, flags=re.I)
    x = re.sub(r'\s+\d{1,2}(-\d{1,2})?,?\s*(18\d\d)?\s*$', '', x)
    x = re.sub(r'^(surrender(ed)?|capture|siege|battle|skirmish|action|engagement|affair|occupation|evacuation|assault|expedition|scout|reconnaissance|raid|advance|march|moved?|duty|operations?)( of| at| on| near| to| from)?\s+', '', x, flags=re.I)
    x = re.sub(r'\s+(and|&)\s+.*$', '', x) if len(x) > 40 else x
    return x.strip(' ,.;') or nm
def split_state(nm):
    m = re.match(r'^(.*?),\s*([A-Za-z. ]{2,16})\.?$', nm or '')
    if m and st(m.group(2)): return m.group(1).strip(), st(m.group(2))
    return nm, None

loc_by_key = {}; loc_local = {}
name_states = collections.defaultdict(collections.Counter)
for c, d in data.items():
    for r in d.get('locations', []):
        if not isinstance(r, dict): continue
        nm0 = r.get('name_normalized') or r.get('name_raw')
        nm1, s2 = split_state(clean_place(nm0 if isinstance(nm0, str) else (nm0[0] if nm0 else '')))
        n = norm(nm1)
        s = st(r.get('state_normalized')) or st(r.get('state')) or s2
        if n and s: name_states[n][s] += 1
for c, d in data.items():
    for r in d.get('locations', []):
        if not isinstance(r, dict): continue
        name = r.get('name_normalized') or (r.get('name_raw') if isinstance(r.get('name_raw'), str) else None)
        name, s2 = split_state(clean_place(name))
        n = norm(name)
        if not n: continue
        s = st(r.get('state_normalized')) or st(r.get('state')) or s2
        inferred = False
        if not s and len(name_states[n]) == 1:
            s = next(iter(name_states[n])); inferred = True
        key = f"{n}|{s or ''}"
        L = loc_by_key.get(key)
        if not L:
            L = loc_by_key[key] = dict(location_id=cid('L', key), name=name, norm=n, state=s or '', county=r.get('county') or '',
                loc_type=r.get('loc_type') or '', variants=set(), sources=set(), mentions=0, state_inferred=inferred)
        L['mentions'] += 1; L['variants'].add(name)
        if isinstance(r.get('name_raw'), str): L['variants'].add(r['name_raw'].strip())
        L['sources'].update(srcs(r))
        if not L['county'] and r.get('county'): L['county'] = r['county']
        loc_local[r['local_id']] = L['location_id']; X(r['local_id'], L['location_id'], 'location')

# ---------------- UNITS ----------------
ARM = {'infantry':'Infantry','cavalry':'Cavalry','artillery':'Artillery','light artillery':'Light Artillery',
       'heavy artillery':'Heavy Artillery','engineers':'Engineers','sharpshooters':'Sharpshooters'}
STATE_WORDS = sorted({w for vs in STATES.values() for w in vs if len(w) > 2} | {'n y','n j','n h','r i','w va','u s','s c','n c'}, key=len, reverse=True)
TOK = [('heavy artillery','HA'),('heavy arty','HA'),('light artillery','LA'),('light arty','LA'),('horse artillery','HORSEA'),
       ('colored troops','COL INF'),('colored','COL'),('african descent','COL'),('veteran reserve','VRC'),('invalid corps','VRC'),
       ('national guard','NG'),('enrolled militia','EM'),('provisional','PROV'),('state militia','SM'),('emergency','EMERG'),('militia','MIL'),
       ('home guard','HG'),('sharpshooters','SS'),('mounted rifles','MR'),('mounted infantry','INF'),('engineers','ENG'),('pioneers','PION'),
       ('infantry','INF'),('cavalry','CAV'),('artillery','ART'),('battery','BTY'),('battalion','BN'),('company','CO'),('squadron','SQ'),
       ('veteran volunteers','VV'),('hancock','HANCOCK'),('3 months','3MO'),('100 days','100D'),('1 year','1Y'),('one year','1Y'),
       ('3 years','3Y'),('9 months','9MO'),('6 months','6MO'),('30 days','30D'),('60 days','60D'),('90 days','90D')]
def unit_key(r):
    dn = r.get('designation_normalized') or (r.get('designation_raw') or '')
    s = st(r.get('state')) or ''
    raw = dn.lower()
    # term parentheticals matter (3-month vs 3-year regiments); drop other parentheticals (nicknames)
    terms = re.findall(r'(colored|african descent|3 months|100 days|one year|1 year|9 months|6 months|30 days|60 days|90 days|3 years|militia|emergency|national guard)', raw)
    raw = re.sub(r'\([^)]*\)', ' ', raw) + ' ' + ' '.join(terms)
    raw = re.sub(r'\b(u\.?\s?s\.?|united states)\b', ' us ', raw)
    n = ' ' + ordn(norm(raw)) + ' '
    for w in STATE_WORDS: n = n.replace(' ' + w + ' ', ' ')
    termtoks = set()
    for p_, t_ in [('3 months','3MO'),('100 days','100D'),('1 year','1Y'),('one year','1Y'),('3 years','3Y'),('9 months','9MO'),
                   ('6 months','6MO'),('30 days','30D'),('60 days','60D'),('90 days','90D')]:
        if re.search(r'\b' + p_ + r'\b', n): termtoks.add(t_); n = re.sub(r'\b' + p_ + r'\b', ' ', n)
    n = re.sub(r'\b1[86]\d\d\b', ' ', n)
    nums = re.findall(r'\b\d+\b', n)
    letters = re.findall(r'\b(?:battery|company|co)\s+([a-m])\b', n) + re.findall(r'\b([a-m])\s+(?:battery|company)\b', n)
    toks = set()
    for p, t in TOK:
        if re.search(r'\b' + p + r'\b', n):
            toks.update(t.split()); n = re.sub(r'\b' + p + r'\b', ' ', n)
    toks |= termtoks
    if toks & {'MIL','EM','SM','PROV','NG','EMERG','HG'} and not toks & {'CAV','ART','HA','LA','BTY','ENG','SS','MR'}: toks.add('INF')
    if 'COL' in toks and not toks & {'CAV','ART','HA','LA','BTY'}: toks.add('INF')
    if 'BTY' in toks: toks -= {'LA', 'ART'}
    if 'HA' in toks or 'LA' in toks: toks.discard('ART')
    toks -= {'VV'} if s else set()
    rest = re.sub(r'\b(\d+|regiment|regt|volunteers?|vols?|independent|unattached|unassigned|the|us|a-m)\b', ' ', n)
    GEN = {'regiment','regt','infantry','cavalry','artillery','battery','company','battalion','volunteers','volunteer','vols','independent',
           'unattached','unassigned','light','heavy','state','troops','corps','the','and','for','service','reorganized','organization','veteran','vet'}
    rest = ' '.join(sorted(w for w in rest.split() if len(w) > 2 and w not in GEN))
    key = f"{r.get('side') or 'USA'}|{s}|{'.'.join(nums[:2])}|{''.join(letters[:1])}|{'.'.join(sorted(toks))}|{rest}"
    return key, dn, s

unit_by_key = {}; unit_local = {}; split_ukeys = set()
def split_unit_key(r, new):
    # new_key goes through the same normalization; its trailing ', <State>' (if any) sets the state.
    st_ = st(new.rsplit(',', 1)[1]) if ',' in new else None
    k, dn, s = unit_key(dict(designation_normalized=new, state=st_ or r.get('state'), side=r.get('side')))
    if k == unit_key(r)[0]:
        # normalization cannot tell the two apart (e.g. 'Veteran' is a generic word): force a distinct key
        k = k + '|split:' + ordn(norm(re.sub(r'\([^)]*\)', ' ', new)))
    return k, new, s
for c, d in data.items():
    for r in d.get('units', []):
        if not isinstance(r, dict) or not r.get('local_id'): continue
        if r['local_id'] in SPLIT_U:
            key, dn, s = split_unit_key(r, SPLIT_U[r['local_id']]); split_ukeys.add(key)
        else:
            key, dn, s = unit_key(r)
        U = unit_by_key.get(key)
        if not U:
            U = unit_by_key[key] = dict(unit_id=cid('U', key), designation=dn, side=r.get('side') or 'USA', state=s,
                number=r.get('number'), arm=r.get('arm') or '', echelon=r.get('echelon') or '', type_detail=r.get('regiment_type_detail') or '',
                nicknames=set(), variants=set(), organized_place='', organized_date='', mustered_in='', mustered_out='',
                mustered_out_place='', term='', fate='', designation_changes=[], consolidated_with=[], losses=None, strength=[],
                sources=set(), chunks=set())
        U['variants'].add((r.get('designation_raw') or '').strip()); U['chunks'].add(c); U['sources'].update(srcs(r))
        U['nicknames'].update(x for x in (r.get('nicknames') or []) if isinstance(x, str))
        for f_, g in [('organized_place','organized_place_raw'),('organized_date','organized_date'),('mustered_in','mustered_in_date'),
                      ('mustered_out','mustered_out_date'),('mustered_out_place','mustered_out_place_raw'),('term','term_of_service'),('fate','fate_raw')]:
            if not U[f_] and r.get(g): U[f_] = r[g] if isinstance(r[g], str) else J(r[g])
        for f_, g in [('designation_changes','designation_changes'),('consolidated_with','consolidated_with')]:
            for x in r.get(g) or []:
                if x not in U[f_]: U[f_].append(x)
        if r.get('losses') and (U['losses'] is None or c.startswith('DYER3')): U['losses'] = r['losses']
        if r.get('strength_mentions'): U['strength'] += r['strength_mentions']
        unit_local[r['local_id']] = U['unit_id']; X(r['local_id'], U['unit_id'], 'unit')

# bare designation -> unique 3-year (or plain-term) twin: "3rd Ohio Infantry" == "3rd Ohio Infantry (3 years)"
TERMTOK = {'3Y','1Y','3MO','100D','9MO','6MO','30D','60D','90D'}
bykey = {}
for k in unit_by_key:
    if k in split_ukeys: continue  # curated split targets never take part in the bare->3yr fold
    side, s_, nums, let, toks, rest = k.split('|')
    tset = set(toks.split('.')) - {''}
    bykey.setdefault((side, s_, nums, let, '.'.join(sorted(tset - TERMTOK)), rest), []).append((k, tset & TERMTOK))
remap = {}
for base, lst in bykey.items():
    bare = [k for k, t in lst if not t]; y3 = [k for k, t in lst if t == {'3Y'}]
    if len(bare) == 1 and len(y3) == 1: remap[bare[0]] = y3[0]
for a, b in remap.items():
    A = unit_by_key.pop(a); B = unit_by_key[b]
    B['variants'] |= A['variants']; B['sources'] |= A['sources']; B['chunks'] |= A['chunks']; B['nicknames'] |= A['nicknames']
    for f_ in ['organized_place','organized_date','mustered_in','mustered_out','mustered_out_place','fate']:
        if not B[f_]: B[f_] = A[f_]
    if B['losses'] is None: B['losses'] = A['losses']
    for l, u in list(unit_local.items()):
        if u == A['unit_id']: unit_local[l] = B['unit_id']
    xw[:] = [(l, B['unit_id'] if c_ == A['unit_id'] else c_, t) for l, c_, t in xw]
print('bare->3yr merges', len(remap))

# ---------------- PERSONS ----------------
def pkey(n):
    n = n if isinstance(n, str) else (n[0] if n else '')
    n = re.sub(r'\b(gen|genl|col|maj|capt|lieut|lt|brig|major|general|colonel|captain|adm|commodore)\b\.?', ' ', n, flags=re.I)
    n = re.sub(r'[^A-Za-z, ]', ' ', n); n = re.sub(r'\s+', ' ', n).strip().lower()
    if ',' in n:
        last, first = [x.strip() for x in n.split(',', 1)]
    else:
        parts = n.split(); last = parts[-1] if parts else ''; first = ' '.join(parts[:-1])
    ini = ''.join(w[0] for w in first.split() if w)
    return last, ini
person_by_key = {}; person_local = {}
for c, d in data.items():
    for r in d.get('persons', []):
        if not isinstance(r, dict) or not r.get('local_id'): continue
        name = r.get('name_normalized') or r.get('name_raw')
        if isinstance(name, list): name = name[0] if name else ''
        last, ini = pkey(name)
        if not last: continue
        key = f"{r.get('side') or ''}|{last}|{ini}"
        P = person_by_key.get(key)
        if not P:
            P = person_by_key[key] = dict(person_id=cid('P', key), name=name, side=r.get('side') or '', branch=r.get('branch') or '',
                ranks=set(), roles=[], fate='', variants=set(), sources=set())
        P['variants'].add(name)
        P['ranks'].update(x for x in (r.get('ranks_seen') or []) if isinstance(x, str))
        P['roles'] += [x for x in (r.get('roles') or []) if isinstance(x, dict)][:50]
        if r.get('fate_raw') and not P['fate']: P['fate'] = r['fate_raw'] if isinstance(r['fate_raw'], str) else J(r['fate_raw'])
        P['sources'].update(srcs(r))
        person_local[r['local_id']] = P['person_id']; X(r['local_id'], P['person_id'], 'person')

# ---------------- COMMANDS ----------------
cmd_by_key = {}; cmd_local = {}
for c, d in data.items():
    for r in d.get('commands', []):
        if not isinstance(r, dict) or not r.get('local_id'): continue
        name = r.get('name_normalized') or r.get('name_raw') or ''
        key = f"{r.get('side') or 'USA'}|{r.get('command_type') or ''}|{ordn(norm(name))}"
        C = cmd_by_key.get(key)
        if not C:
            C = cmd_by_key[key] = dict(command_id=cid('C', key), name=name, command_type=r.get('command_type') or '', side=r.get('side') or 'USA',
                number=r.get('number'), parent_raw=r.get('parent_raw') or '', parent_local=r.get('parent_local_id'), created=r.get('created_date') or '',
                discontinued=r.get('discontinued_date') or '', boundaries=r.get('boundaries_raw') or '', merged_into=r.get('merged_into_raw') or '',
                lifecycle=[], notes=r.get('notes_raw') or '', sources=set())
        C['lifecycle'] += r.get('lifecycle') or []; C['sources'].update(srcs(r))
        cmd_local[r['local_id']] = C['command_id']; X(r['local_id'], C['command_id'], 'command')

# ---------------- VESSELS ----------------
ves_by_key = {}; ves_local = {}
for c, d in data.items():
    for r in d.get('vessels', []):
        if not isinstance(r, dict) or not r.get('local_id'): continue
        name = r.get('name_normalized') or r.get('name_raw') or ''
        if isinstance(name, list): name = name[0]
        key = f"{r.get('side') or ''}|{norm(re.sub(r'(?i)^(u\.?s\.?s?\.?|c\.?s\.?s\.?)\s+', '', name))}"
        V = ves_by_key.get(key)
        if not V:
            V = ves_by_key[key] = dict(vessel_id=cid('V', key), name=name, side=r.get('side') or '', service=r.get('service') or '',
                vessel_type=r.get('vessel_type') or '', sources=set())
        V['sources'].update(srcs(r)); ves_local[r['local_id']] = V['vessel_id']; X(r['local_id'], V['vessel_id'], 'vessel')

# ---------------- EVENTS ----------------
# Key: start date + primary location (canonical) ; fall back to normalized name.
TYPEGRP = {'battle':'B','engagement':'B','action':'B','skirmish':'B','affair':'B','assault':'B','attack':'B','siege':'S',
           'bombardment':'S','expedition':'X','scout':'X','reconnaissance':'X','raid':'X','campaign':'C','operation':'C','operations':'C'}
ev_by_key = {}; ev_local = {}; split_ekeys = {}
def ekey(r):
    ds = r.get('date_start') or ''
    locs = [loc_local.get(x) for x in (r.get('location_local_ids') or []) if loc_local.get(x)]
    et = (r.get('event_type') or '').lower()
    grp = 'C' if et in ('campaign','operations','operation','siege','occupation') else ('X' if et in ('expedition','scout','reconnaissance','raid','pursuit','march') else 'B')
    if locs and ds:
        return f"{grp}|{ds}|{locs[0]}"
    return f"{grp}|{ds}|{ordn(norm(r.get('name_normalized') or r.get('place_raw') or ''))}"
def split_ekey(r, nm, ds):
    # same form as ekey's name fallback, so it can match an existing name-keyed event
    return ekey(dict(event_type=r.get('event_type'), date_start=ds, name_normalized=nm))
for c, d in data.items():
    for r in d.get('events', []):
        if not isinstance(r, dict) or not r.get('local_id'): continue
        if r['local_id'] in SPLIT_E:
            nm_, ds_ = SPLIT_E[r['local_id']]; key = split_ekey(r, nm_, ds_); split_ekeys[key] = (nm_, ds_)
        else:
            key = ekey(r)
        E = ev_by_key.get(key)
        locs = [loc_local.get(x) for x in (r.get('location_local_ids') or []) if loc_local.get(x)]
        if not E:
            E = ev_by_key[key] = dict(event_id=cid('E', key), name=r.get('name_normalized') or r.get('place_raw') or '', event_type=r.get('event_type') or '',
                category=r.get('category') or '', date_start=r.get('date_start') or '', date_end=r.get('date_end') or r.get('date_start') or '',
                date_precision=r.get('date_precision') or '', date_raw=r.get('date_raw') or '', state=st(r.get('state_normalized')) or st(r.get('state')) or '',
                locations=[], name_variants=set(), campaign=r.get('campaign_raw') or '', union_units_raw=set(), opp_units_raw=set(),
                union_commanders=set(), opp_commanders=set(), opp_side=r.get('opp_side') or '', result=r.get('result') or '',
                union_killed=None, union_wounded=None, union_captured_missing=None, union_aggregate=None,
                opp_killed=None, opp_wounded=None, opp_captured_missing=None, opp_aggregate=None, union_strength=None, opp_strength=None,
                losses_raw=set(), summary=set(), sources=set(), chunks=set(), n_records=0, parts=set())
        E['n_records'] += 1; E['chunks'].add(c); E['parts'].add(c.split('_')[0]); E['sources'].update(srcs(r))
        for l in locs:
            if l not in E['locations']: E['locations'].append(l)
        nm = r.get('name_normalized')
        if nm: E['name_variants'].add(nm)
        for v in r.get('name_variants') or []:
            if isinstance(v, str): E['name_variants'].add(v)
        # Prefer Part 2 (chronology) naming/typing.
        if c.startswith('DYER2') and nm and not E.get('_p2'):
            E['name'] = nm; E['event_type'] = r.get('event_type') or E['event_type']; E['category'] = r.get('category') or E['category']; E['_p2'] = True
        E.setdefault('_starts', collections.Counter())[r.get('date_start') or ''] += 5 if c.startswith('DYER2') else 1
        E.setdefault('_ends', collections.Counter())[(r.get('date_end') or r.get('date_start') or '')] += 5 if c.startswith('DYER2') else 1
        if not E['state']: E['state'] = st(r.get('state_normalized')) or st(r.get('state')) or ''
        for f_ in ['union_units_raw','opp_units_raw','losses_raw']:
            if r.get(f_) and isinstance(r[f_], str): E[f_].add(r[f_].strip())
        for f_ in ['union_commanders','opp_commanders']:
            for x in r.get(f_) or []:
                E[f_].add(x if isinstance(x, str) else (x.get('name_raw') or x.get('name') or J(x)) if isinstance(x, dict) else str(x))
        if r.get('summary'): E['summary'].add(r['summary'])
        for f_ in ['union_killed','union_wounded','union_captured_missing','union_aggregate','opp_killed','opp_wounded','opp_captured_missing','opp_aggregate','union_strength','opp_strength']:
            v = r.get(f_)
            if isinstance(v, (int, float)) and (E[f_] is None or (c.startswith('DYER2') and not E.get('_l2_'+f_))):
                E[f_] = v
                if c.startswith('DYER2'): E['_l2_'+f_] = True
        if r.get('result') and not E['result']: E['result'] = r['result']
        if r.get('campaign_raw') and not E['campaign']: E['campaign'] = r['campaign_raw']
        ev_local[r['local_id']] = E['event_id']; X(r['local_id'], E['event_id'], 'event')
for key, (nm_, ds_) in split_ekeys.items():
    # a curated split event keeps the given name and start date and is kept out of the second pass
    E = ev_by_key[key]; E['_split'] = True
    if nm_ != E['name']: E['name_variants'].add(E['name']); E['name'] = nm_
    E['_starts'] = collections.Counter({ds_: 10 ** 6}); E['date_start'] = ds_

# ---- second pass: union events with same core name / shared location, compatible state, overlapping dates ----
TYPEW = r'\b(battle|battles|skirmish|skirmishes|action|actions|engagement|affair|combat|siege|assault|assaults|attack|attacks|operations?|' \
        r'expedition|scout|reconnaissance|raid|capture|occupation|pursuit|demonstration|bombardment|evacuation|march|campaign|' \
        r'about|from|to|and|vicinity|county|co|near|fight|fighting|surrender|investment|defense|' + '|'.join(re.escape(w) for w in STATE_WORDS) + r'|penna|tenn|ark)\b'
def core(nm):
    n = norm(re.sub(r'\([^)]*\)', ' ', nm or ''))
    n = re.sub(TYPEW, ' ', n)
    return re.sub(r'\s+', ' ', n).strip()
evl = list(ev_by_key.items())
par = list(range(len(evl)))
def fnd(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
def ovl(a, b):
    a0, a1 = a['date_start'][:10], (a['date_end'] or a['date_start'])[:10]
    b0, b1 = b['date_start'][:10], (b['date_end'] or b['date_start'])[:10]
    if not a0 or not b0: return False
    if len(a0) < 10 or len(b0) < 10: return a0[:7] == b0[:7] and a0[:7] == a1[:7] == b1[:7]
    return a0 <= b1 and b0 <= a1
def compat(a, b, ka, kb):
    if ka[0] != kb[0]: return False
    if a['state'] and b['state'] and a['state'] != b['state']: return False
    if not ovl(a, b): return False
    import datetime as _d
    def dd(x, y):
        x, y = (x or '')[:10], (y or '')[:10]
        if len(x) < 10 or len(y) < 10: return 0 if x[:7] == y[:7] else 999
        try: return abs((_d.date.fromisoformat(x) - _d.date.fromisoformat(y)).days)
        except Exception: return 999
    ds_, de_ = dd(a['date_start'], b['date_start']), dd(a['date_end'] or a['date_start'], b['date_end'] or b['date_start'])
    if ka[0] in 'CX': return ds_ <= 21 and de_ <= 31
    if ds_ == 0: return True
    return ds_ <= 1 and de_ == 0
def compound(E):
    return bool(re.search(r'\band\b|&|,\s*\w+\s*,', re.sub(r'\([^)]*\)', '', E['name'] or '')))
buckets = collections.defaultdict(list)
for i, (k, E) in enumerate(evl):
    if E.get('_split'): continue  # never re-fused with the event it was split from
    c_ = core(E['name'])
    if len(c_) >= 4: buckets[('n', c_)].append(i)
    if compound(E): continue
    for v in list(E['name_variants'])[:6]:
        cv = core(v)
        if len(cv) >= 4 and cv != c_ and ' and ' not in v: buckets[('n', cv)].append(i)
    for l in E['locations'][:1]: buckets[('l', l, E['date_start'][:10])].append(i)
for b, idx in buckets.items():
    if len(idx) < 2 or len(idx) > 400: continue
    for x in range(len(idx)):
        for y in range(x + 1, len(idx)):
            i, j = idx[x], idx[y]
            if fnd(i) != fnd(j) and compat(evl[i][1], evl[j][1], evl[i][0], evl[j][0]): par[fnd(i)] = fnd(j)
groups = collections.defaultdict(list)
for i in range(len(evl)): groups[fnd(i)].append(i)
remap_e = {}; new_ev = {}
for root, idx in groups.items():
    idx.sort(key=lambda i: (0 if evl[i][1].get('_p2') else 1, -evl[i][1]['n_records']))
    k0, B = evl[idx[0]]
    for i in idx[1:]:
        A = evl[i][1]
        remap_e[A['event_id']] = B['event_id']
        B['n_records'] += A['n_records']; B['chunks'] |= A['chunks']; B['parts'] |= A['parts']; B['sources'] |= A['sources']
        B['name_variants'] |= A['name_variants'] | {A['name']}
        for f_ in ['union_units_raw','opp_units_raw','losses_raw','union_commanders','opp_commanders','summary']: B[f_] |= A[f_]
        for l in A['locations']:
            if l not in B['locations']: B['locations'].append(l)
        B.setdefault('_starts', collections.Counter()).update(A.get('_starts') or {})
        B.setdefault('_ends', collections.Counter()).update(A.get('_ends') or {})
        for f_ in ['state','campaign','result','event_type','category']:
            if not B[f_]: B[f_] = A[f_]
        for f_ in ['union_killed','union_wounded','union_captured_missing','union_aggregate','opp_killed','opp_wounded','opp_captured_missing','opp_aggregate','union_strength','opp_strength']:
            if B[f_] is None: B[f_] = A[f_]
    new_ev[k0] = B
print('event second-pass merges', len(remap_e))
ev_by_key = new_ev
for l, e in list(ev_local.items()):
    if e in remap_e: ev_local[l] = remap_e[e]
xw[:] = [(l, remap_e.get(c_, c_), t) for l, c_, t in xw]

# participation: from events' union_unit_local_ids and Part3 unit_service.event_local_id
part = {}  # (event_id, unit_id) -> dict
def addpart(e, u, role, srcl, detach=None, via=''):
    if not e or not u: return
    k = (e, u)
    p = part.get(k)
    if not p: p = part[k] = dict(event_id=e, unit_id=u, side='USA' if role == 'union' else 'CSA', detachment=set(), basis=set(), sources=set())
    if detach: p['detachment'].add(detach if isinstance(detach, str) else J(detach))
    p['basis'].add(via); p['sources'].update(srcl)
for c, d in data.items():
    pfx = c.split('_')[0]
    for r in d.get('events', []):
        if not isinstance(r, dict): continue
        e = ev_local.get(r.get('local_id'))
        for u in r.get('union_unit_local_ids') or []:
            addpart(e, unit_local.get(u), 'union', srcs(r), via=f'{pfx}_event')
        for u in r.get('opp_unit_local_ids') or []:
            addpart(e, unit_local.get(u), 'opp', srcs(r), via=f'{pfx}_event')

# unit_service
service = []
for c, d in data.items():
    for r in d.get('unit_service', []):
        if not isinstance(r, dict): continue
        u = unit_local.get(r.get('unit_local_id'))
        e = ev_local.get(r.get('event_local_id'))
        locs = [loc_local.get(x) for x in (r.get('location_local_ids') or []) if loc_local.get(x)]
        service.append(dict(unit_id=u or '', seq=r.get('seq'), date_start=r.get('date_start') or '', date_end=r.get('date_end') or '',
            date_precision=r.get('date_precision') or '', date_raw=r.get('date_raw') or '', service_type=r.get('service_type') or '',
            text=r.get('text_raw') or '', event_name=r.get('event_name_normalized') or '', event_id=e or '', location_ids=';'.join(locs),
            detachment=r.get('detachment_raw') or '', commander_mentioned=r.get('commander_mentioned_raw') or '',
            sources=';'.join(srcs(r)), chunk=c))
        if e and u: addpart(e, u, 'union', srcs(r), r.get('detachment_raw'), via=f"{c.split('_')[0]}_service")

# attachments
attach = []
for c, d in data.items():
    for r in d.get('unit_attachments', []):
        if not isinstance(r, dict): continue
        attach.append(dict(unit_id=unit_local.get(r.get('unit_local_id'), ''), brigade=r.get('brigade') or '', division=r.get('division') or '',
            corps=r.get('corps') or '', army=r.get('army') or '', department=r.get('department') or '', district_or_post=r.get('district_or_post') or '',
            other_command=r.get('other_command') or '', command_path_raw=r.get('command_path_raw') or '', date_from=r.get('date_from') or '',
            date_to=r.get('date_to') or '', date_precision=r.get('date_precision') or '', basis=r.get('basis') or c.split('_')[0],
            detachment=r.get('detachment_raw') or '', sources=';'.join(srcs(r)), chunk=c, part=c.split('_')[0]))

# command commanders and troops
cc = []
for c, d in data.items():
    for r in d.get('command_commanders', []):
        if not isinstance(r, dict): continue
        cc.append(dict(command_id=cmd_local.get(r.get('command_local_id'), ''), person_id=person_local.get(r.get('person_local_id'), ''),
            name_raw=r.get('name_raw') or '', rank=r.get('rank') or '', date_from=r.get('date_from') or '', date_to=r.get('date_to') or '',
            command_raw=r.get('command_raw') or '', inferred=r.get('inferred'), sources=';'.join(srcs(r)), chunk=c))
ct = []
for c, d in data.items():
    for r in d.get('command_troops', []):
        if not isinstance(r, dict): continue
        ct.append(dict(command_id=cmd_local.get(r.get('command_local_id'), ''), unit_id=unit_local.get(r.get('unit_local_id'), ''),
            unit_raw=r.get('unit_raw') or '', date_in=r.get('date_in') or '', date_out=r.get('date_out') or '', to_outcome=r.get('to_outcome') or '',
            detachment=r.get('detachment_raw') or '', sources=';'.join(srcs(r)), chunk=c))

# movements
mv = []
for c, d in data.items():
    for r in d.get('movements', []):
        if not isinstance(r, dict): continue
        us = [unit_local.get(x) for x in (r.get('unit_local_ids') or [r.get('unit_local_id')]) if unit_local.get(x)]
        mv.append(dict(movement_id=cid('M', c + (r.get('local_id') or str(len(mv)))), unit_ids=';'.join(dict.fromkeys(us)),
            vessel_id=ves_local.get(r.get('vessel_local_id'), ''), date_depart=r.get('date_depart') or '', date_arrive=r.get('date_arrive') or '',
            date_precision=r.get('date_precision') or '', from_location_id=loc_local.get(r.get('from_local_id'), ''),
            to_location_id=loc_local.get(r.get('to_local_id'), ''), via_location_ids=';'.join(filter(None, (loc_local.get(x) for x in r.get('via_local_ids') or []))),
            mode=r.get('mode') or '', purpose=r.get('purpose_raw') or '', text=r.get('text_raw') or '', detachment=r.get('detachment_raw') or '',
            confidence=r.get('confidence') or '', sources=';'.join(srcs(r)), chunk=c))

# losses, statistics, opposing forces, naval events, issues, conflicts
loss = []
for c, d in data.items():
    for r in d.get('loss_records', []):
        if not isinstance(r, dict): continue
        loss.append(dict(record_kind=r.get('record_kind') or '', event_id=ev_local.get(r.get('event_local_id'), ''), unit_id=unit_local.get(r.get('unit_local_id'), ''),
            state=st(r.get('state')) or (r.get('state') or ''), date_raw=r.get('date_raw') or '', location_raw=r.get('location_raw') or '',
            killed=r.get('killed'), wounded=r.get('wounded'), captured_missing=r.get('captured_missing'), aggregate=r.get('aggregate'),
            officers_killed=r.get('officers_killed'), enlisted_killed=r.get('enlisted_killed'), disease=r.get('disease'), other_deaths=r.get('other_deaths'),
            died_as_prisoners=r.get('died_as_prisoners'), accident=r.get('accident'), raw=r.get('raw') or '', sources=';'.join(srcs(r)), chunk=c))
stats = []
for c, d in data.items():
    for r in d.get('statistics', []):
        if not isinstance(r, dict): continue
        stats.append(dict(table_name=r.get('table_name') or '', row_label=r.get('row_label') or '', column_label=r.get('column_label') or '',
            value_raw=r.get('value_raw') if not isinstance(r.get('value_raw'), (list, dict)) else J(r.get('value_raw')), value_num=r.get('value_num'),
            unit_of_measure=r.get('unit_of_measure') or '', sources=';'.join(srcs(r)), chunk=c))
opp = {}
for c, d in data.items():
    for r in d.get('opposing_forces', []):
        if not isinstance(r, dict): continue
        name = r.get('name_raw') or ''
        if isinstance(name, list): name = name[0] if name else ''
        key = f"{r.get('side') or 'CSA'}|{r.get('kind') or ''}|{ordn(norm(name))}"
        O = opp.get(key)
        if not O: O = opp[key] = dict(opp_force_id=cid('O', key), name=name, kind=r.get('kind') or '', side=r.get('side') or 'CSA', event_ids=set(), sources=set(), mentions=0)
        O['mentions'] += 1; O['sources'].update(srcs(r))
        O['event_ids'].update(filter(None, (ev_local.get(x) for x in r.get('related_event_local_ids') or [])))
nav = []
for c, d in data.items():
    for r in d.get('naval_events', []):
        if not isinstance(r, dict): continue
        nav.append(dict(naval_event_id=cid('N', c + (r.get('local_id') or '')), name=r.get('name_normalized') or '', date_start=r.get('date_start') or '',
            date_end=r.get('date_end') or '', vessel_ids=';'.join(filter(None, (ves_local.get(x) for x in r.get('vessel_local_ids') or []))),
            location_ids=';'.join(filter(None, (loc_local.get(x) for x in r.get('location_local_ids') or []))), action_type=r.get('action_type') or '',
            event_id=ev_local.get(r.get('linked_event_local_id'), ''), summary=r.get('summary') or '', sources=';'.join(srcs(r)), chunk=c))
issues = []; conflicts = []
for c, d in data.items():
    for r in d.get('issues', []):
        issues.append(dict(chunk=c, issue=J(r) if not isinstance(r, str) else r))
    for r in d.get('conflicts', []):
        conflicts.append(dict(chunk=c, conflict=J(r) if not isinstance(r, str) else r))

# ---- infer state of stateless locations from the events that reference them; fold into stated twin ----
loc_ev_states = collections.defaultdict(collections.Counter)
for E in ev_by_key.values():
    if E['state']:
        for l in E['locations']: loc_ev_states[l][E['state']] += 1
by_id = {L['location_id']: L for L in loc_by_key.values()}
loc_remap = {}
for key, L in list(loc_by_key.items()):
    if L['state']: continue
    c_ = loc_ev_states.get(L['location_id'])
    if not c_: continue
    stt, n = c_.most_common(1)[0]
    if n / sum(c_.values()) < 0.7: continue
    twin = loc_by_key.get(f"{L['norm']}|{stt}")
    if twin:
        twin['mentions'] += L['mentions']; twin['variants'] |= L['variants']; twin['sources'] |= L['sources']
        loc_remap[L['location_id']] = twin['location_id']; del loc_by_key[key]
    else:
        L['state'] = stt; L['state_inferred'] = 'from_events'
def RL(v):
    return ';'.join(dict.fromkeys(loc_remap.get(x, x) for x in v.split(';') if x)) if isinstance(v, str) else v
for E in ev_by_key.values(): E['locations'] = [loc_remap.get(x, x) for x in dict.fromkeys(E['locations'])]
for r in service: r['location_ids'] = RL(r['location_ids'])
for r in mv:
    for f_ in ['from_location_id','to_location_id','via_location_ids']: r[f_] = RL(r[f_])
for r in nav: r['location_ids'] = RL(r['location_ids'])
xw[:] = [(l, loc_remap.get(c_, c_), t) for l, c_, t in xw]
print('stateless locations folded', len(loc_remap))
# per-mention context: neighbouring service/movement rows of the same unit
by_id = {L['location_id']: L for L in loc_by_key.values()}
def ctx_fix(rows, fields, ukey, okey):
    rows_s = sorted(range(len(rows)), key=lambda i: (rows[i][ukey], okey(rows[i])))
    fixed = 0
    def states_of(r):
        out = []
        for f_ in fields:
            for x in (r[f_] or '').split(';'):
                L = by_id.get(x)
                if L and L['state'] and L['state_inferred'] in (False, 'False', ''): out.append(L['state'])
        return out
    order = [rows[i] for i in rows_s]
    last = {}
    prev_state = [None] * len(order); nxt_state = [None] * len(order)
    cur_u = None; cur = None
    for k, r in enumerate(order):
        if r[ukey] != cur_u: cur_u = r[ukey]; cur = None
        prev_state[k] = cur; ss = states_of(r)
        if ss: cur = ss[-1]
    cur_u = None; cur = None
    for k in range(len(order) - 1, -1, -1):
        r = order[k]
        if r[ukey] != cur_u: cur_u = r[ukey]; cur = None
        nxt_state[k] = cur; ss = states_of(r)
        if ss: cur = ss[0]
    for k, r in enumerate(order):
        for f_ in fields:
            ids = (r[f_] or '').split(';'); ch = False
            for j, x in enumerate(ids):
                L = by_id.get(x)
                if not L or L['state']: continue
                for cand in [prev_state[k], nxt_state[k]]:
                    if cand and f"{L['norm']}|{cand}" in loc_by_key:
                        ids[j] = loc_by_key[f"{L['norm']}|{cand}"]['location_id']; ch = True; fixed += 1; break
            if ch: r[f_] = ';'.join(ids)
    return fixed
print('service ctx fixes', ctx_fix(service, ['location_ids'], 'unit_id', lambda r: (r['chunk'], r['seq'] if isinstance(r['seq'], int) else 0)))
print('movement ctx fixes', ctx_fix(mv, ['from_location_id','to_location_id','via_location_ids'], 'unit_ids', lambda r: (r['date_depart'] or r['date_arrive'] or '')))

# ---------------- WRITE ----------------
def W(name, rows, cols=None):
    if not rows: rows = []
    cols = cols or (list(rows[0].keys()) if rows else [])
    with open(os.path.join(OUT, name + '.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); w.writeheader()
        for r in rows:
            w.writerow({k: (';'.join(sorted(v)) if isinstance(v, set) else J(v)) for k, v in r.items() if k in cols})
    print(name, len(rows))

W('locations', list(loc_by_key.values()), ['location_id','name','norm','state','county','loc_type','state_inferred','mentions','variants','sources'])
W('units', list(unit_by_key.values()), ['unit_id','designation','side','state','number','arm','echelon','type_detail','nicknames','organized_place','organized_date',
  'mustered_in','mustered_out','mustered_out_place','term','fate','designation_changes','consolidated_with','losses','strength','variants','sources','chunks'])
W('persons', list(person_by_key.values()), ['person_id','name','side','branch','ranks','roles','fate','variants','sources'])
W('commands', list(cmd_by_key.values()), ['command_id','name','command_type','side','number','parent_raw','created','discontinued','boundaries','merged_into','lifecycle','notes','sources'])
W('vessels', list(ves_by_key.values()), ['vessel_id','name','side','service','vessel_type','sources'])
evs = list(ev_by_key.values())
for E in evs:
    E['locations'] = ';'.join(E['locations'])
    sts = [(n, len(d), d) for d, n in (E.get('_starts') or {}).items() if d]
    if sts: E['date_start'] = max(sts)[2]
    ends = [(n, d) for d, n in (E.get('_ends') or {}).items() if d and d >= E['date_start']]
    if ends: E['date_end'] = max(ends)[1]
W('events', evs, ['event_id','name','event_type','category','date_start','date_end','date_precision','date_raw','state','locations','campaign','result',
  'union_killed','union_wounded','union_captured_missing','union_aggregate','opp_killed','opp_wounded','opp_captured_missing','opp_aggregate',
  'union_strength','opp_strength','opp_side','union_units_raw','opp_units_raw','union_commanders','opp_commanders','losses_raw','summary','name_variants',
  'n_records','parts','sources','chunks'])
W('event_participants', list(part.values()))
W('unit_service', service); W('unit_attachments', attach); W('command_commanders', cc); W('command_troops', ct)
W('movements', mv); W('loss_records', loss); W('statistics', stats); W('opposing_forces', list(opp.values())); W('naval_events', nav)
W('issues', issues); W('conflicts', conflicts)
W('crosswalk', [dict(local_id=a, canonical_id=b, table=t) for a, b, t in xw])
