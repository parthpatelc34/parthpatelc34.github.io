#!/usr/bin/env python3
"""structure_navy.py -- STRUCTURE_DESIGN.md section 4 / phase P8 (Navy).

Reads (read-only):
  master/csv/{vessels,naval_events,events,persons}.csv
  OR_S1V1/OR_S1V1.sqlite  (vessels, persons, naval_events, commander links)
  work/chunks (only for source-supported squadron assignments, cited by page)
Writes:
  work/structure/{naval_org,vessel,vessel_name,vessel_assignment,vessel_command,
                  naval_participation,navy_conflicts}.csv
  work/curation/structure/{naval_squadrons,vessel_assignment_seed,vessel_type_map,
                           vessel_rename_seed}.csv   (written only if absent, then read back)

Deterministic and idempotent: no clocks, no randomness, sorted output.
Run with: python3 -I structure_navy.py

ID scheme (data_dictionary.md: letter + sha1[:10], as resolve.cid):
  vessel      Dyer V-id kept; OR-only vessel -> cid('V', 'OR_S1V1|SHP-xxxx')
  naval_org   cid('S', 'naval_org|<name>')          (S = squadron/flotilla; new letter)
  OR person   master P-id if exact unique name match, else cid('P', 'OR_S1V1|PER-xxxx')
  OR event    cid('E', 'OR_S1V1|EVT-xxxx'); OR naval event cid('N', 'OR_S1V1|NEV-xxxx')
Sources: Dyer 'DYERn:p<pdf>'; OR 'OR_S1V1:p<pdf>'; curated seeds 'CURATED:historical'.
"""
import csv, hashlib, os, re, sqlite3, sys
from collections import defaultdict

ROOT = '/Users/parthp/Downloads/DYER'
MASTER = f'{ROOT}/master/csv'
CHUNKS = f'{ROOT}/work/chunks'
OR_DB = '/Users/parthp/Downloads/OR_S1V1/OR_S1V1.sqlite'
OUT = f'{ROOT}/work/structure'
CUR = f'{ROOT}/work/curation/structure'
HIST = 'CURATED:historical'   # hand-made from general historical knowledge; verify against ORN


def cid(prefix, key):
    return prefix + hashlib.sha1(key.encode()).hexdigest()[:10]


# OR event -> Dyer event (owner rule: only Dyer events on the site); see or_naval_dyer.py
OR_TO_DYER = {cid('E', 'OR_S1V1|' + r['or_event_id']): r['dyer_event_id']
              for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'curation', 'or_naval_event_map.csv'), encoding='utf8'))}
DROP_V = {r['vessel_id'] for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'curation', 'or_vessel_drop.csv'), encoding='utf8'))}


def rcsv(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def wcsv(path, cols, rows, sort_key=None):
    rows = [{c: ('' if r.get(c) is None else str(r.get(c))) for c in cols} for r in rows]
    rows.sort(key=sort_key or (lambda r: tuple(r[c] for c in cols)))
    tmp = path + '.tmp'
    with open(tmp, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, path)
    return len(rows)


def seed(path, cols, rows):
    """Write a curation seed only if it does not exist yet; always return its rows."""
    if not os.path.exists(path):
        wcsv(path, cols, rows)
    return rcsv(path)


# ---------------------------------------------------------------- curated seeds
# Squadrons / flotillas: hand-made from general historical knowledge (cited HIST).
# Month precision. Not derived from Dyer or OR; OR p. cited where OR also names it.
SQUADRONS = [
    # name, kind, side, service, valid_from, valid_to, note, extra_sources
    ('Home Squadron', 'squadron', 'USA', 'USN', '', '1861-05', 'pre-war Gulf/Caribbean squadron; vessels absorbed into blockading squadrons', 'OR_S1V1:p336;OR_S1V1:p496'),
    ('Atlantic Blockading Squadron', 'squadron', 'USA', 'USN', '1861-05', '1861-09', 'split 1861-09-29 into North and South Atlantic BS', ''),
    ('North Atlantic Blockading Squadron', 'squadron', 'USA', 'USN', '1861-09', '1865-06', 'formed 1861-09-29', ''),
    ('South Atlantic Blockading Squadron', 'squadron', 'USA', 'USN', '1861-09', '1865-07', 'formed 1861-09-29', ''),
    ('Gulf Blockading Squadron', 'squadron', 'USA', 'USN', '1861-05', '1862-02', 'split by order of 1862-01-20 into East and West Gulf BS', 'OR_S1V1:p466'),
    ('East Gulf Blockading Squadron', 'squadron', 'USA', 'USN', '1862-01', '1865-06', '', ''),
    ('West Gulf Blockading Squadron', 'squadron', 'USA', 'USN', '1862-01', '1865-07', '', ''),
    ('Western Gunboat Flotilla', 'flotilla', 'USA', 'Army', '1861-05', '1862-09', 'War Dept. flotilla on western rivers; transferred to Navy 1862-10-01', ''),
    ('Mississippi Squadron', 'squadron', 'USA', 'USN', '1862-10', '1865-08', 'successor of Western Gunboat Flotilla', 'DYER3:p181'),
    ('United States Ram Fleet', 'flotilla', 'USA', 'Army', '1862-03', '1862-11', 'Ellet rams; reorganized into Mississippi Marine Brigade', ''),
    ('Mississippi Marine Brigade', 'flotilla', 'USA', 'Army', '1862-11', '1864-08', 'Army rams/transports with embarked troops', ''),
    ('Potomac Flotilla', 'flotilla', 'USA', 'USN', '1861-05', '1865-07', '', 'DYER2:p594'),
    ('James River Squadron', 'squadron', 'CSA', 'CSN', '1862-05', '1865-04', '', ''),
    ('Mobile Squadron', 'squadron', 'CSA', 'CSN', '1862-01', '1865-04', '', ''),
    ('Charleston Squadron', 'squadron', 'CSA', 'CSN', '1862-11', '1865-02', '', ''),
]

# Ship-to-squadron assignments supported by the sources only (quote recorded).
ASSIGN_SEED = [
    # vessel_ref (Dyer V-id or OR SHP-id), squadron name, valid_from, valid_to, source, quote
    ('Vefb0ad80e1', 'Mississippi Squadron', '1863-02', '1863-02', 'DYER3:p181',
     'Attached to gunboats Tuscumbia, Tyler and Petrel, Mississippi Squadron, February, 1863'),
    ('V6efc48770d', 'Mississippi Squadron', '1863-02', '1863-02', 'DYER3:p181',
     'Attached to gunboats Tuscumbia, Tyler and Petrel, Mississippi Squadron, February, 1863'),
    ('V17d9fbdecd', 'Mississippi Squadron', '1863-02', '1863-02', 'DYER3:p181',
     'Attached to gunboats Tuscumbia, Tyler and Petrel, Mississippi Squadron, February, 1863'),
    ('SHP-0096', 'Gulf Blockading Squadron', '1861-05', '1861-06', 'OR_S1V1:p466',
     'U.S. Flag-ship Mississippi ... Flag Officer, Commanding Gulf Blockading Squadron'),
]

# Renamings: hand-made (HIST); Dyer/OR use only one name each.
RENAME_SEED = [
    ('V0223a3b9de', 'Merrimac', '', '1862-02', HIST, 'USS Merrimack (burned 1861-04) rebuilt as ironclad'),
    ('V0223a3b9de', 'Virginia', '1862-02', '1862-05', HIST, 'CSS Virginia; destroyed by her crew 1862-05-11'),
]

TYPE_MAP = {  # (source, type_raw) -> vessel_type_norm ; '' = unknown
    ('DYER', 'gunboat'): 'gunboat', ('DYER', 'steamer'): 'steamer',
    ('DYER', 'steamer (transport)'): 'transport', ('DYER', 'transport'): 'transport',
    ('DYER', 'steamer transport'): 'transport', ('DYER', 'ship (transport)'): 'transport',
    ('DYER', 'chartered merchant steamer'): 'transport', ('DYER', 'monitor'): 'monitor',
    ('DYER', 'warship'): 'warship', ('DYER', 'ironclad'): 'ironclad',
    ('DYER', 'steam frigate/sloop'): 'frigate_or_sloop', ('DYER', 'frigate/sloop'): 'frigate_or_sloop',
    ('DYER', 'ironclad ram'): 'ironclad_ram', ('DYER', 'ram'): 'ram',
    ('DYER', 'privateer'): 'privateer', ('DYER', 'schooner (type not stated in text)'): 'schooner',
    ('DYER', 'blockade runner'): 'blockade_runner', ('DYER', 'flagship (frigate)'): 'frigate',
    ('DYER', 'mortar schooner'): 'mortar_schooner', ('DYER', 'sloop'): 'sloop',
    ('DYER', 'sloop-of-war'): 'sloop', ('DYER', 'bark'): 'bark',
    ('DYER', 'hospital boats'): 'hospital_ship', ('DYER', 'frigate'): 'frigate',
    ('DYER', 'tug'): 'tug', ('DYER', 'commerce raider'): 'commerce_raider',
    ('DYER', 'steamer serving as gunboat'): 'gunboat', ('DYER', ''): '',
    ('OR', 'brig'): 'brig', ('OR', 'frigate'): 'frigate', ('OR', 'gunboat'): 'gunboat',
    ('OR', 'other'): '', ('OR', 'revenue_cutter'): 'revenue_cutter', ('OR', 'schooner'): 'schooner',
    ('OR', 'sloop_of_war'): 'sloop', ('OR', 'steamer'): 'steamer', ('OR', 'steamship'): 'steamer',
    ('OR', 'transport'): 'transport', ('OR', 'tug'): 'tug',
}
WARSHIP = {'gunboat', 'monitor', 'warship', 'ironclad', 'frigate_or_sloop', 'ironclad_ram', 'ram',
           'frigate', 'sloop', 'mortar_schooner', 'revenue_cutter'}


def norm_name(s):
    s = re.sub(r'\(.*?\)', ' ', s or '')
    s = re.sub(r'^\s*(U\.?\s?S\.?\s?S\.?|USRC|U\.S\.|C\.?S\.?S\.?|USS|CSS)\s+', '', s.strip(), flags=re.I)
    return re.sub(r'[^a-z0-9 ]', '', s.lower()).strip()


def dyer_service(v):
    s = v['service']
    if s == 'US_Army':
        return 'Army'
    if s in ('USN', 'CSN', 'merchant'):
        return s
    if v['vessel_type'] in ('privateer', 'commerce raider'):
        return 'privateer'
    return 'other'


def or_service_side(service, side):
    """Map OR multi-valued service to (service, side, ambiguous)."""
    m = []
    for part in [p.strip() for p in (service or '').split(';')]:
        part = part.split('->')[0].strip()
        if part == 'USN': m.append(('USN', 'USA'))
        elif part.startswith('US_Army'): m.append(('Army', 'USA'))
        elif part == 'US_Revenue': m.append(('USRMS', 'USA'))
        elif part == 'CSA_navy': m.append(('CSN', 'CSA'))
        elif part.startswith('STATE-'):
            m.append(('state', part.split('_')[0]))
        elif part == 'merchant': m.append(('merchant', 'OTHER'))
    if not m:
        return 'other', 'OTHER', False
    specific = [x for x in m if x[0] != 'merchant'] or m
    amb = len({x for x in specific}) > 1
    return specific[0][0], specific[0][1], amb


def or_src(pages):
    ps = sorted({int(p) for p in (pages or '').split(';') if p.strip().isdigit()})
    return ';'.join(f'OR_S1V1:p{p}' for p in ps)


def span_bounds(spans, pid):
    """commander_spans 'PER-x:YYYY-MM-DD..YYYY-MM-DD;...' -> (min start, max end) for pid."""
    st, en = [], []
    for s in (spans or '').split(';'):
        if ':' not in s:
            continue
        p, rng = s.split(':', 1)
        if p.strip() != pid or '..' not in rng:
            continue
        a, b = rng.split('..', 1)
        if a.strip(): st.append(a.strip())
        if b.strip(): en.append(b.strip())
    return (min(st) if st else ''), (max(en) if en else '')


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(CUR, exist_ok=True)
    conflicts = []

    def conflict(kind, ref, detail, candidates='', source=''):
        conflicts.append({'conflict_id': cid('X', f'{kind}|{ref}|{detail}'), 'kind': kind, 'ref': ref,
                          'detail': detail, 'candidates': candidates, 'sources': source})

    # ---- seeds
    sq_rows = seed(f'{CUR}/naval_squadrons.csv',
                   ['name', 'kind', 'side', 'service', 'valid_from', 'valid_to', 'note', 'sources'],
                   [dict(name=n, kind=k, side=sd, service=sv, valid_from=a, valid_to=b, note=nt,
                         sources=';'.join(x for x in [HIST, xs] if x))
                    for n, k, sd, sv, a, b, nt, xs in SQUADRONS])
    as_rows = seed(f'{CUR}/vessel_assignment_seed.csv',
                   ['vessel_ref', 'squadron', 'valid_from', 'valid_to', 'sources', 'quote'],
                   [dict(vessel_ref=a, squadron=b, valid_from=c, valid_to=d, sources=e, quote=f)
                    for a, b, c, d, e, f in ASSIGN_SEED])
    rn_rows = seed(f'{CUR}/vessel_rename_seed.csv',
                   ['vessel_ref', 'name', 'valid_from', 'valid_to', 'sources', 'note'],
                   [dict(vessel_ref=a, name=b, valid_from=c, valid_to=d, sources=e, note=f)
                    for a, b, c, d, e, f in RENAME_SEED])
    tm_rows = seed(f'{CUR}/vessel_type_map.csv', ['source', 'type_raw', 'vessel_type_norm'],
                   [dict(source=s, type_raw=t, vessel_type_norm=n) for (s, t), n in TYPE_MAP.items()])
    tmap = {(r['source'], r['type_raw']): r['vessel_type_norm'] for r in tm_rows}

    # ---- naval_org
    naval_org, sq_id = [], {}
    for r in sq_rows:
        nid = cid('S', 'naval_org|' + r['name'])
        sq_id[r['name']] = nid
        naval_org.append(dict(node_id=nid, kind=r['kind'], name=r['name'], side=r['side'],
                              service=r['service'], valid_from=r['valid_from'], valid_to=r['valid_to'],
                              basis='curated_historical', note=r['note'], sources=r['sources']))

    # ---- Dyer vessels
    dv = rcsv(f'{MASTER}/vessels.csv')
    vessel = {}
    for v in dv:
        raw = v['vessel_type']
        if ('DYER', raw) not in tmap:
            conflict('type_unmapped', v['vessel_id'], f'type_raw={raw!r}')
        vessel[v['vessel_id']] = dict(
            vessel_id=v['vessel_id'], name=v['name'], side=v['side'], service=dyer_service(v),
            vessel_type_norm=tmap.get(('DYER', raw), ''), type_raw=raw, guns='', tonnage='',
            commissioned='', fate='', fate_date='', or_vessel_id='', basis='dyer', sources=v['sources'])
    by_name = defaultdict(list)
    for v in vessel.values():
        by_name[norm_name(v['name'])].append(v['vessel_id'])

    # ---- OR vessels (merge into Dyer vessel on unique name+side+service match)
    con = sqlite3.connect(f'file:{OR_DB}?mode=ro', uri=True)
    con.row_factory = sqlite3.Row
    or_map = {}  # SHP -> vessel_id
    FATE_RE = re.compile(r'\b(seized|captured|sunk|scuttled|burned|destroyed|wrecked)\b', re.I)
    for o in con.execute('select * from vessels order by vessel_id'):
        if o['is_generic']:
            conflict('or_generic_vessel_skipped', o['vessel_id'], o['name_normalized'])
            continue
        service, side, amb = or_service_side(o['service'], o['side'])
        if amb or (('USA' in (o['side'] or '')) and ('CSA' in (o['side'] or ''))):
            conflict('or_service_ambiguous', o['vessel_id'],
                     f"{o['name_normalized']}: service={o['service']!r} side={o['side']!r}; took {service}/{side}")
        names = {norm_name(o['name_normalized'])} | {norm_name(x) for x in (o['variants'] or '').split(';')}
        names.discard('')
        cands = sorted({vid for n in names for vid in by_name.get(n, []) if vid.startswith('V') and not vessel[vid]['or_vessel_id']})
        ok = [c for c in cands if vessel[c]['side'] == side and vessel[c]['service'] == service]
        src = or_src(o['src_pdf_pages'])
        fate_kw = ''
        m = FATE_RE.search(o['fate_in_volume'] or '')
        if m:
            fate_kw = m.group(1).lower()
        raw = o['vessel_type'] or ''
        if ('OR', raw) not in tmap:
            conflict('type_unmapped', o['vessel_id'], f'type_raw={raw!r}')
        if len(ok) == 1:
            vid = ok[0]
            v = vessel[vid]
            v['or_vessel_id'] = o['vessel_id']
            v['guns'] = v['guns'] or (o['guns'] or '')
            v['tonnage'] = v['tonnage'] or (o['tonnage'] or '')
            if not v['vessel_type_norm']:
                v['vessel_type_norm'] = tmap.get(('OR', raw), '')
            v['basis'] = 'dyer+OR'
            v['sources'] = ';'.join(x for x in [v['sources'], src] if x)
            if fate_kw and not v['fate']:
                v['fate'] = fate_kw
        else:
            if cands:
                conflict('or_vessel_match', o['vessel_id'],
                         f"{o['name_normalized']} ({service}/{side}) name-matches Dyer vessel(s) with different side/service; kept separate"
                         if not ok else f"{o['name_normalized']} matches several Dyer vessels; kept separate",
                         ';'.join(f"{c}:{vessel[c]['name']}/{vessel[c]['side']}/{vessel[c]['service']}" for c in cands), src)
            vid = cid('V', 'OR_S1V1|' + o['vessel_id'])
            vessel[vid] = dict(vessel_id=vid, name=o['name_normalized'], side=side, service=service,
                               vessel_type_norm=tmap.get(('OR', raw), ''), type_raw=raw,
                               guns=o['guns'] or '', tonnage=o['tonnage'] or '', commissioned='',
                               fate=fate_kw, fate_date='', or_vessel_id=o['vessel_id'], basis='OR', sources=src)
        or_map[o['vessel_id']] = vid

    def vref(ref):
        return or_map.get(ref) if ref.startswith('SHP-') else (ref if ref in vessel else None)

    # ---- naval_participation: Dyer
    events = {e['event_id']: e for e in rcsv(f'{MASTER}/events.csv')}
    part = {}

    def add_part(event_id, vid, role, basis, src, naval_event_id, note=''):
        key = (event_id, vid)
        if key in part:
            return
        part[key] = dict(event_id=event_id, naval_event_id=naval_event_id, vessel_id=vid,
                         side=vessel[vid]['side'], role=role, basis=basis, note=note, sources=src)

    CAPT = re.compile(r'^\s*(Capture|Cap\.|Seizure)\b', re.I)
    DEST = re.compile(r'^\s*(Destruction|Loss of|Sinking|Burning|Blowing up)\b', re.I)
    COMBAT = {'battle', 'engagement', 'action', 'bombardment', 'attack', 'passage', 'siege', 'skirmish', 'affair', 'raid'}
    SUPPORT = {'expedition', 'reconnaissance', 'operations', 'demonstration', 'occupation', 'campaign'}
    csa = [v for v in vessel.values() if v['side'] == 'CSA' and v['basis'] != 'OR']
    for ne in rcsv(f'{MASTER}/naval_events.csv'):
        eid = ne['event_id'] or ''
        if not eid:
            conflict('naval_event_unlinked', ne['naval_event_id'], ne['name'])
            continue
        if eid not in events:
            conflict('naval_event_bad_event', ne['naval_event_id'], f'event_id {eid} not in events.csv')
        name, at = ne['name'], ne['action_type']
        vids = [x for x in (ne['vessel_ids'] or '').split(';') if x]
        text = f"{name} {ne['summary']}"
        # CSA opponents named in name/summary but not listed
        for c in csa:
            if c['vessel_id'] in vids:
                continue
            nm_re = re.escape(c['name'])
            if len(c['name']) >= 5 and re.search(r'(?:"' + nm_re + r'[,."]|\b(?:Ram|C\.\s?S\.|Steamer|Gunboat|Privateer|Str\.)\s+"?' + nm_re + r'\b)', text):
                vids.append(c['vessel_id'])
                conflict('csa_mention_added', ne['naval_event_id'],
                         f"{c['name']} found in name/summary, added with basis dyer_summary_mention", c['vessel_id'], ne['sources'])
        for vid in vids:
            if vid not in vessel:
                conflict('naval_event_bad_vessel', ne['naval_event_id'], f'vessel {vid} not in vessels.csv')
                continue
            v = vessel[vid]
            nm = v['name']
            named = re.search(r'\b' + re.escape(nm) + r'\b', name) is not None
            role = None
            if named and CAPT.search(name):
                role = 'captured'
            elif named and DEST.search(name):
                role = 'destroyed'
            elif v['vessel_type_norm'] == 'transport' or (v['service'] == 'Army' and v['vessel_type_norm'] in ('steamer', '')):
                role = 'transport' if at not in ('capture', 'destruction', 'accident') else None
            elif at in COMBAT and (v['vessel_type_norm'] in WARSHIP or v['service'] in ('USN', 'CSN')):
                role = 'engaged'
            elif at in SUPPORT and (v['vessel_type_norm'] in WARSHIP or v['service'] in ('USN', 'CSN')):
                role = 'support'
            if role is None:
                conflict('participation_role', f"{ne['naval_event_id']}|{vid}",
                         f"{name} / action_type={at} / vessel {nm} ({v['vessel_type_norm'] or '?'}, {v['service']})",
                         'engaged;captured;destroyed;support;transport', ne['sources'])
                continue
            basis = 'dyer_naval_event' if vid in (ne['vessel_ids'] or '') else 'dyer_summary_mention'
            add_part(eid, vid, role, basis, ne['sources'], ne['naval_event_id'])
            if role in ('captured', 'destroyed') and not v['fate']:
                v['fate'] = role
                v['fate_date'] = ne['date_start']

    # ---- naval_participation: OR
    for ne in con.execute('select * from naval_events order by naval_event_id'):
        linked = [x for x in (ne['linked_event_ids'] or '').split(';') if x.strip()]
        eid = cid('E', 'OR_S1V1|' + linked[0].strip()) if linked else ''
        nid = cid('N', 'OR_S1V1|' + ne['naval_event_id'])
        if len(linked) > 1:
            conflict('or_naval_event_multi_link', ne['naval_event_id'], 'linked to ' + ';'.join(linked) + '; used first')
        if not eid:
            conflict('or_naval_event_unlinked', ne['naval_event_id'], ne['name_normalized'] or '')
            continue
        # owner rule 2026-12-24: keep an OR naval event only if Dyer records the incident
        # (curation/or_naval_event_map.csv); it then hangs on the Dyer event and its date.
        if eid not in OR_TO_DYER:
            conflict('or_naval_event_not_in_dyer', ne['naval_event_id'], ne['name_normalized'] or '')
            continue
        eid = OR_TO_DYER[eid]
        at, name = ne['action_type'], ne['name_normalized'] or ''
        src = or_src(ne['src_pdf_pages'])
        for ref in [x.strip() for x in (ne['vessel_ids'] or '').split(';') if x.strip()]:
            vid = or_map.get(ref)
            if not vid:
                continue  # generic vessel (logged above)
            v = vessel[vid]
            o_names = [v['name']] + [r[0] for r in con.execute('select variants from vessels where vessel_id=?', (ref,))]
            nameset = {n.strip() for x in o_names for n in (x or '').split(';') if len(n.strip()) >= 4}
            named = any(re.search(r'\b' + re.escape(re.sub(r'\s*\(.*', '', n)) + r'\b', name, re.I) for n in nameset if re.sub(r'\s*\(.*', '', n))
            role = None
            if at == 'transport': role = 'support' if v['service'] in ('USN', 'CSN') else 'transport'
            elif at == 'fired_upon': role = 'engaged'
            elif at in ('blockade', 'relief', 'landing', 'reconnaissance'): role = 'support'
            elif at in ('seized', 'captured') and named and not name.lower().startswith('planned'): role = 'captured'
            elif at == 'scuttled' and named: role = 'destroyed'
            if role is None:
                conflict('participation_role', f"{ne['naval_event_id']}|{ref}",
                         f"{name} / action_type={at} / vessel {v['name']}", 'engaged;captured;destroyed;support;transport', src)
                continue
            add_part(eid, vid, role, 'OR_naval_event', src, nid, note=f"OR {ne['naval_event_id']}")
            if role in ('captured', 'destroyed') and not v['fate_date'] and v['basis'] == 'OR':
                v['fate'] = v['fate'] or role
                v['fate_date'] = ne['date_start'] or ''

    # ---- vessel_command (OR)
    mp = defaultdict(list)
    for p in rcsv(f'{MASTER}/persons.csv'):
        mp[p['name'].strip().lower()].append(p['person_id'])
    vcmd = []
    q = '''select c.vessel_id, c.commander_person_id pid, c.seq, v.commander_spans, v.src_pdf_pages vp,
                  p.name_normalized pname, p.side pside, p.branch, p.highest_rank_in_volume rank
           from vessels__commander_person_ids c join vessels v using(vessel_id)
           left join persons p on p.person_id = c.commander_person_id order by c.vessel_id, c.seq'''
    for r in con.execute(q):
        vid = or_map.get(r['vessel_id'])
        if not vid:
            conflict('vessel_command_generic_vessel', f"{r['vessel_id']}|{r['pid']}", f"commander {r['pname']} on generic vessel; skipped")
            continue
        m = mp.get((r['pname'] or '').strip().lower(), [])
        person_id = m[0] if len(m) == 1 else cid('P', 'OR_S1V1|' + r['pid'])
        a, b = span_bounds(r['commander_spans'], r['pid'])
        row = dict(vessel_id=vid, person_id=person_id, or_person_id=r['pid'], person_name=r['pname'] or '',
                   rank=r['rank'] or '', valid_from=a, valid_to=b, basis='OR',
                   sources=or_src(r['vp']))
        rk = (r['rank'] or '').lower()
        if r['branch'] == 'army' or 'flag officer' in rk or 'courtesy' in rk:
            conflict('vessel_command_role', f"{r['vessel_id']}|{r['pid']}",
                     f"{r['pname']} ({r['branch']}, {r['rank']}) on {vessel[vid]['name']}: likely troop/expedition/squadron commander, not ship's captain",
                     person_id, row['sources'])
            continue
        vcmd.append(row)

    # ---- vessel_assignment
    vas = []
    for r in as_rows:
        vid = vref(r['vessel_ref'])
        if not vid or r['squadron'] not in sq_id:
            conflict('assignment_seed_unresolved', r['vessel_ref'], f"squadron={r['squadron']}")
            continue
        vas.append(dict(vessel_id=vid, naval_org_id=sq_id[r['squadron']], vessel_name=vessel[vid]['name'],
                        squadron=r['squadron'], valid_from=r['valid_from'], valid_to=r['valid_to'],
                        basis='source_quote', sources=r['sources'], quote=r['quote']))
    # Dyer co-mentions that are NOT stated assignments go to the queue
    conflict('assignment_candidate', 'V3de7366ebd',
             'Ram "Switzerland" listed alongside Miss. Marine Brigade (1863-03..06); assignment not stated',
             sq_id['Mississippi Marine Brigade'], 'DYER2:p561;DYER2:p629;DYER2:p634')
    conflict('assignment_candidate', 'potomac_flotilla_unnamed',
             '"3 Gunboats Potomac Flotilla" 1864-04 (vessels unnamed)', sq_id['Potomac Flotilla'], 'DYER2:p594')

    # ---- vessel_name
    vnames = [dict(vessel_id=v['vessel_id'], name=v['name'], valid_from='', valid_to='',
                   name_kind='canonical', sources=v['sources'].split(';')[0]) for v in vessel.values()]
    renamed = set()
    for r in rn_rows:
        vid = vref(r['vessel_ref'])
        if not vid:
            conflict('rename_seed_unresolved', r['vessel_ref'], r['name'])
            continue
        renamed.add(vid)
        vnames.append(dict(vessel_id=vid, name=r['name'], valid_from=r['valid_from'], valid_to=r['valid_to'],
                           name_kind='renaming', sources=r['sources']))
    vnames = [n for n in vnames if not (n['vessel_id'] in renamed and n['name_kind'] == 'canonical')]
    for o in con.execute("select vessel_id,name_normalized,variants from vessels where variants like '%ex-%' or variants like '%formerly%'"):
        conflict('rename_candidate', o['vessel_id'], f"{o['name_normalized']}: variants={o['variants']}")

    # ---- V13 validation
    val = []
    by_v = defaultdict(list)
    for a in vas:
        by_v[a['vessel_id']].append(a)
    for vid, lst in by_v.items():
        lst.sort(key=lambda a: a['valid_from'])
        for x, y in zip(lst, lst[1:]):
            if y['valid_from'] <= (x['valid_to'] or '9999') and x['naval_org_id'] != y['naval_org_id']:
                val.append(f'V13 overlap squadrons {vid}')
    org = {n['node_id']: n for n in naval_org}
    for a in vas:
        n = org[a['naval_org_id']]
        if (n['valid_from'] and a['valid_from'] < n['valid_from']) or (n['valid_to'] and a['valid_to'] > n['valid_to']):
            val.append(f"V13 assignment outside squadron life {a['vessel_id']} {a['squadron']}")
        if vessel[a['vessel_id']]['side'] != n['side']:
            val.append(f"side mismatch {a['vessel_id']} {a['squadron']}")
    for c in vcmd:
        fd = vessel[c['vessel_id']]['fate_date']
        if fd and c['valid_from'] and c['valid_from'] > fd:
            val.append(f"V13 command after fate {c['vessel_id']} {c['person_id']}")
    allowed = {'engaged', 'captured', 'destroyed', 'support', 'transport'}
    for p in part.values():
        if p['role'] not in allowed:
            val.append(f"bad role {p}")
    ids = [v['vessel_id'] for v in vessel.values()]
    if len(ids) != len(set(ids)):
        val.append('duplicate vessel_id')

    # ---- owner drops (curation/or_vessel_drop.csv): OR-only ships left with no Dyer event
    for vid in DROP_V:
        vessel.pop(vid, None)
    vnames = [r for r in vnames if r['vessel_id'] not in DROP_V]
    vas = [r for r in vas if r['vessel_id'] not in DROP_V]
    vcmd = [r for r in vcmd if r['vessel_id'] not in DROP_V]
    part = {k: r for k, r in part.items() if r['vessel_id'] not in DROP_V}

    # ---- write
    n = {}
    n['naval_org'] = wcsv(f'{OUT}/naval_org.csv', ['node_id', 'kind', 'name', 'side', 'service', 'valid_from', 'valid_to', 'basis', 'note', 'sources'], naval_org)
    n['vessel'] = wcsv(f'{OUT}/vessel.csv', ['vessel_id', 'name', 'side', 'service', 'vessel_type_norm', 'type_raw', 'guns', 'tonnage', 'commissioned', 'fate', 'fate_date', 'or_vessel_id', 'basis', 'sources'], list(vessel.values()))
    n['vessel_name'] = wcsv(f'{OUT}/vessel_name.csv', ['vessel_id', 'name', 'valid_from', 'valid_to', 'name_kind', 'sources'], vnames)
    n['vessel_assignment'] = wcsv(f'{OUT}/vessel_assignment.csv', ['vessel_id', 'naval_org_id', 'vessel_name', 'squadron', 'valid_from', 'valid_to', 'basis', 'sources', 'quote'], vas)
    n['vessel_command'] = wcsv(f'{OUT}/vessel_command.csv', ['vessel_id', 'person_id', 'or_person_id', 'person_name', 'rank', 'valid_from', 'valid_to', 'basis', 'sources'], vcmd)
    n['naval_participation'] = wcsv(f'{OUT}/naval_participation.csv', ['event_id', 'naval_event_id', 'vessel_id', 'side', 'role', 'basis', 'note', 'sources'], list(part.values()))
    seen, cl = set(), []
    for c in conflicts:
        if c['conflict_id'] not in seen:
            seen.add(c['conflict_id']); cl.append(c)
    n['navy_conflicts'] = wcsv(f'{OUT}/navy_conflicts.csv', ['conflict_id', 'kind', 'ref', 'detail', 'candidates', 'sources'], cl)
    for k, v in n.items():
        print(f'{k}: {v}')
    print('validation:', 'PASS' if not val else f'FAIL {len(val)}')
    for x in val:
        print('  ', x)
    return 1 if val else 0


if __name__ == '__main__':
    sys.exit(main())
