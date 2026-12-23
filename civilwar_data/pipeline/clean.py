#!/usr/bin/env python3
"""Stage 5d: deterministic cleanup of resolved/*.csv. Run after classify.py, before geocode.py / build_master.py.

Usage: python3 -I pipeline/clean.py <work_dir> <curation_dir> [--res <resolved_dir>]
  --res  directory holding the resolved CSVs (default <work_dir>/resolved). Use a copy while developing.

Reads and rewrites the resolved CSVs in place (atomic temp-file + rename, which also breaks any hard link
to an older master build). Keeps every column and the header order. Idempotent: a second run changes nothing.
Round 28 step U (after the clause split S): every undated unit_service row is dropped as junk, merged into the dated row it
duplicates, dated from a date its text holds, or given an inferred date from its dated neighbours (date_precision 'inferred').
Every curation file is optional. Writes <res>/clean_log.json with every count.

Order of operations
 A. Event-id repair (needed before anything references events):
    - curation/event_merges.csv groups whose target id no longer exists in events.csv (resolve.py renamed it), or
      that form a cycle, leave several members alive and their links dangling. Each such group is collapsed onto
      the surviving member with the most records (classify.py merge semantics), and every reference is remapped.
    - every event reference (unit_service, event_participants, loss_records, naval_events, campaign_events,
      opposing_forces.event_ids, crosswalk) is followed through event_merges transitively; references to ids
      that exist neither in events nor in dropped_events are removed (unit_service/loss_records/naval_events:
      event_id blanked, row kept; participants/campaign_events: row removed; opposing_forces: id removed) and logged.
 B. Curation overlays (each optional, in <curation_dir>):
    location_fixes.csv  location_id,action,value,reason   action: merge (value=into id) | state | rename | drop
    unit_merges.csv     unit_id,into_unit_id,reason
    person_merges.csv   person_id,into_person_id,reason
    command_merges.csv  command_id,into_command_id,reason
    event_fixes.csv     event_id,field,value,reason   field: name,event_type,event_class,state,date_start,
                        date_end,drop (1 = not an event -> dropped_events.csv, links removed),campaign_id
                        (also rewrites campaign_events with basis 'curated'; empty value removes the campaign)
    Merges are union-found (x -> root of into chain); ids that do not exist are skipped and logged.
 C. Deterministic fixes (audit round 1):
    - collapse duplicate unit_service rows for one (unit, event, detachment): DYER1/DYER2 copies fold into the
      DYER3 row (or the longest text), sources merged; distinct DYER3 texts are kept; dates must be compatible.
      Rows with no event collapse when (unit, dates, normalized text, detachment) are identical.
    - exact-duplicate removal (sources/chunk merged): event_participants (event, unit), command_commanders
      (also an undated row absorbed by a dated row of the same command+person), unit_attachments, command_troops.
    - inverted date ranges (compared at shared precision) in events, unit_service, movements, unit_attachments,
      command_commanders, command_troops, naval_events: 19NN year -> 18NN; Nov/Dec -> Jan/Feb wrap in the same
      year -> end year + 1; otherwise the end is blanked.
    - event names: trailing state tokens normalized (N. C / N.C / N. C. -> N.C., Va -> Va., W Va. -> W. Va.),
      two trailing states collapsed keeping the first (old name added to name_variants).
      events.state filled (only when empty) from (a) the name suffix, (b) all stated linked locations in one state.
    - locations.state from an explicit state suffix in the name (', Va', ', Ind. T', ', W' -> WV).
      Geocode rows of locations whose state changed are removed so geocode.py redoes them.
    - unit_attachments.corps -> '<Roman> Corps' (+ ' (Old)'/' (New)'); 'Cav. Corps' -> 'Cavalry Corps',
      'Res. Corps' -> 'Reserve Corps'. Named or compound strings are kept as they are.
    - command_commanders.command_id filled where command_raw matches exactly one command name after normalization.
    - loss_records: rows with the same kind/event/unit/state and the same figures (or a strictly less complete
      copy of them) collapse into one row, sources joined. New column `flag` (documented in PIPELINE.md step 5d):
      'sum_mismatch' when components present do not add up to the aggregate (event_losses k+w+c; unit_total_losses
      and state_summary killed+disease+other_deaths; regiments_50_killed officers+enlisted vs killed), and
      'editor_actual_total' when the raw line carries Dyer's '[Actual total--Ed.]' note. ';'-joined.
    - unit_service.service_type 'skirmish' -> the linked event's event_type when that is battle or siege and the
      row text does not itself say 'skirmish'.
    - campaign_events deduplicated; campaigns.n_events / n_combat recomputed.
 0. (first) unit_service.row_id = sha1(unit_id|chunk|date_raw|text)[:12], loss_records.row_id =
    sha1(record_kind|chunk|raw|event_id|unit_id)[:12], assigned once (kept if present) before any other change.
 B4. service_fixes.csv  row_id,field,value,reason   field: event_id ('' = unlink), date_start, date_end, drop
     loss_fixes.csv     row_id,field,value,reason   field: event_id, unit_id, killed, wounded, captured_missing, aggregate, drop
     A fix applies to every row carrying the id (the formula is not unique for identical lines on one page); rows are also
     matched on the id recomputed from their current values. Curated rows are exempt from the D3 relink.
 D. Deterministic fixes (audit round 3):
    - C4 now lets the name's state suffix win over events.state for single-place combat events (not raids/expeditions,
      not 'I. T.', not VA over WV, not Ind. T. over a non-neighbouring state).
    - event names: '<Type> <Place>' / '<Type>, <Place>' -> '<Type> at|of|in <Place>'; 'Skirmish(es) of X' -> 'at';
      'Battle at X' -> 'Battle of X' (type battle); 'Near X' -> '<Type> near X'; a place-only name -> '<Type> at <name>'
      from event_type ('of' for battle/capture/seizure/siege/..., 'in' for counties/regions). Curated names are left alone.
      Old name goes to name_variants.
    - events with the same punctuation-free name and identical (date_start, date_end) merge (empty state is a wildcard;
      two different non-empty states or two different campaign_ids block it); every reference is remapped.
    - unit_service: DYER1 index lines ('From n-Brig', 'No change to Muster Out') -> service_type attachment_note;
      a DYER2-only row folds into the DYER3 row for the same (unit, event) whatever its date; rows dated >60 days outside
      their event are unlinked and relinked to the one same-name event containing the row date (a one-year offset is
      fixed from a Part II event or left; rows whose text names the event date, and events most of whose rows disagree,
      are left); participants backed only by the unlinked rows are removed; seq renumbered per unit by date.
    - loss_records: a Part II state-table event row (no unit, p<=60) equal to a detail-list row with a unit folds into it.
    - units.losses all-null JSON -> ''. statistics: one table name for the 50-killed list; exact duplicate rows dropped.
    - campaign_events with basis 'hint' whose event state is outside the campaign's states are removed (VA/WV and
      MD/VA/PA borders allowed), as classify.py now also does.
 Round 8: event_fixes field union_units_raw; participant_fixes.csv (event_id,unit_id,field,value: drop / event_id) and
 attachment_fixes.csv (unit_id,command_path_raw,date_from,date_to,field,value: drop / any column), applied last (R8).
 Round 12: participant_adds.csv (event_id,unit_id,role,reason): adds an (event, unit) link named only in the Part II troop
 list (union_units_raw); role -> detachment, basis curated_add; after merges and participant_fixes; existing links untouched (R12).
 Round 4 (see PIPELINE.md 5d): event_fixes field 'locations'; vessel_merges.csv, opp_merges.csv, naval_fixes.csv (B5);
    canonical state suffix per state + state token anywhere in stateless names (C4); 'X Fort' -> 'Fort X', Reconnoissance/Sumpter
    (D1, before the D2 merge); DYER2-only and troop-list service rows fold into the DYER3 row whatever the detachment (D3a);
    service_type from the linked event for 'skirmish' rows and troop lists (D3c); naval action_type vocabulary; cross-basis
    unit_attachments and same-date command_commanders merges (C6); units.losses from the Part III statement; event union
    losses from one record (D4b); campaign_units / n_units recomputed (C9).
 Round 5 (see PIPELINE.md 5d):
    curation: unit_fixes.csv (unit_id,field,value,reason; designation/state/arm/number/type_detail/drop) (B2b);
    event_splits.csv (event_id,into_event_ids,reason; composite dropped, unit links copied to the targets) (B3b);
    service_fixes.csv field location_ids (full ';'-joined list, final) (B4).
    rules: Feb 29 in non-leap years (C3a); events.state_inferred (C4, merges, R5f); brigade/division strings canonical and
    command_troops raw-text twins (C2); state_summary other_deaths = printed 'other causes' and '[Actual total--Ed.]' kept as the
    total (C7, D4b); OCR-split words rejoined (R5a); Part III-only duplicates of one Part II event merged (R5b); default
    'Skirmish at' labels -> event_type 'unspecified' (R5c); DYER1 index rows folded into identical DYER3 rows (R5d); DYER2 index /
    loss-table movement lines dropped and Part I transfer-table lines marked (R5e); campaigns.n_events/n_combat recomputed last (Z).
    Merges made here are remembered in <res>/clean_event_remap.csv (value references only).
 Round 6 (see PIPELINE.md 5d):
    curation: opp_fixes.csv (opp_force_id,field,value,reason; name/side/kind/drop) (B5).
    unit_service.row_id unique: a later row with the same id gets '-2', '-3', ... in file order; the first keeps the base id (0).
    rules (R6): 'Capture at Recapture, X' / 'Occupation of Reoccupation of X' -> 'Recapture of X'; '<Type> <Place>' / '<Type>, <Place>'
    -> preposition inserted for non-combat type words too; 'Battles Seven days before Richmond' -> 'Seven Days Battles before Richmond';
    date phrases in names moved to date_raw (R6a, before D2); stateless events take the one state of same-place events within 30 days
    (R6b); a Part III-only 'unspecified' event with exactly one Part II event at the same place and state within 2 days is merged
    when the two are at most 1 day apart and no guard applies (R6c, after R5c); DYER2 service rows that are only a troop-list fragment dropped or emptied (R6d); unit fate/mustered_out from a
    Part I 'No change to Muster Out' note replaced by the Part III statement, one-character nicknames removed (R6e);
    unit_attachments.army canonical names (R6f, before the duplicate merges); event loss sub-period rows flagged 'sub_period' (R6g).
 Round 8u:
    unit_fixes.csv takes any units column except unit_id/sources/chunks (term, organized_place, organized_date, mustered_in,
    mustered_out, mustered_out_place, fate, side, echelon, ...; aliases organized, muster_out_date/mustered_out_date, mustered_in_date,
    branch -> arm); date columns must be ISO 18xx; a curated fate/mustered_out is kept by R6e (B2b).
    service_fixes.csv field unit_id (canonical id, followed through unit merges): moves the row; B4b then adds the (event, new unit)
    participant if missing and removes the old unit's link only when no other service row of the old unit points at that event
    (loss_fixes unit_id moves only add). loss_fixes.csv may key a row by 'raw|<raw text>' (stripped raw) instead of the row_id, which
    survives a record_split that changes the row's unit (the row_id hash includes unit_id).
    R8u: a Part I-only organizing/mustered_out (organized/mustered_in/muster_out) service row folds into the unit's one Part III row
    of the same type with an equal date_start (or, a date missing, equal normalized text); sources merged, Part III text kept.
    units.term / organized_* / mustered_* are not derived here: resolve.py fills them per run from the unit's own local records (first
    non-empty), so a record_split remainder loses the split-off values on the next resolve.py run.
 Round 9 (see PIPELINE.md 5d):
    location_fixes action coords (value 'lat;lon', or '' = known wrong, leave unmapped: method curated / curated_none), applied last
    (R9); a location merge no longer carries the merged-away copy's geocode (B1).
    person_fixes.csv (person_id,field,value,reason; name/side/branch/fate/ranks/variants) (B2c) and person_splits.csv
    (person_id,match,into_person_id,new_name,reason; match role:<text> | cc:<command_id>|<date_from>|<date_to>) (B2d, after the
    person and command merges).
    commander_fixes.csv (person_id,command_id,date_from,date_to,field,value,reason; drop/command_id/person_id/date_from/date_to),
    after cc_fixes; rows made identical merge.
    naval_fixes fields date_start/date_end; vessel_fixes.csv (vessel_id,field,value,reason; name/side/service/vessel_type/drop) (B5);
    event_fixes fields union_killed/union_wounded/union_captured_missing/union_aggregate, applied after D4b (R9).
"""
import csv, json, os, re, sys, collections

csv.field_size_limit(10**9)
args = [a for a in sys.argv[1:]]
RES = None
if '--res' in args:
    i = args.index('--res'); RES = args[i + 1]; del args[i:i + 2]
if len(args) < 2:
    sys.exit(__doc__)
WORK, CUR = args[0], args[1]
RES = RES or os.path.join(WORK, 'resolved')

LOG = collections.OrderedDict()
def log(k, v=1):
    LOG[k] = LOG.get(k, 0) + v if isinstance(v, int) else v
SAMPLES = collections.defaultdict(list)
def sample(k, x, n=25):
    if len(SAMPLES[k]) < n: SAMPLES[k].append(x)

HEAD = {}
def R(n):
    p = os.path.join(RES, n + '.csv')
    if not os.path.exists(p): HEAD[n] = None; return []
    with open(p, newline='') as f:
        rd = csv.DictReader(f); rows = list(rd); HEAD[n] = list(rd.fieldnames or [])
    return rows
def W(n, rows, extra=()):
    cols = HEAD.get(n)
    if cols is None: return
    cols = cols + [c for c in extra if c not in cols]
    p = os.path.join(RES, n + '.csv'); tmp = p + '.tmp'
    with open(tmp, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); w.writeheader()
        for r in rows: w.writerow({c: r.get(c, '') for c in cols})
    os.replace(tmp, p)
def CR(n):
    p = os.path.join(CUR, n + '.csv')
    if not os.path.exists(p): return None
    with open(p, newline='') as f: return list(csv.DictReader(f))

def split(v): return [x for x in (v or '').split(';') if x]
def ujoin(*vals, sort=False):
    out = list(dict.fromkeys(x for v in vals for x in split(v)))
    return ';'.join(sorted(out) if sort else out)
def srcjoin(*vals): return ujoin(*vals, sort=True)

T = {n: R(n) for n in ['events', 'dropped_events', 'event_participants', 'unit_service', 'loss_records', 'naval_events',
                       'campaign_events', 'campaigns', 'campaign_units', 'opposing_forces', 'crosswalk', 'locations', 'geocodes',
                       'movements', 'units', 'persons', 'commands', 'command_commanders', 'command_troops', 'unit_attachments',
                       'statistics', 'vessels']}
for n, rows in T.items(): LOG[f'rows_in.{n}'] = len(rows)

# ---- 0. stable row ids, computed before anything touches these rows (curated service/loss fixes key on them) ----
import hashlib
def _sha(s): return hashlib.sha1(s.encode('utf-8')).hexdigest()[:12]
def service_rid(r): return _sha(r['unit_id'] + '|' + r['chunk'] + '|' + r['date_raw'] + '|' + (r.get('text_raw') or r['text']))  # round 19: text_raw keeps the id stable after the clause split
def loss_rid(r): return _sha(r['record_kind'] + '|' + r['chunk'] + '|' + r['raw'] + '|' + (r['event_id'] or '') + '|' + (r['unit_id'] or ''))
for t, fn in [('unit_service', service_rid), ('loss_records', loss_rid)]:
    if HEAD.get(t) is None: continue
    if 'row_id' not in HEAD[t]: HEAD[t] = ['row_id'] + HEAD[t]
    for r in T[t]:
        if not r.get('row_id'): r['row_id'] = fn(r); log(f'0.row_id_assigned.{t}')
# round 6: unit_service.row_id unique. The formula repeats for a multi-date line split into several rows (and for identical lines on
# one page): in file order the first row keeps the base id (curated service_fixes written against it still reach that row) and each
# later one gets '-2', '-3', ... Ids already unique are never changed, so this is stable across runs.
def rid_base(x): return (x or '').split('-')[0]
def unique_row_ids(t, tag):
    seen = collections.Counter(r['row_id'] for r in T[t])
    used = set(); n = 0
    for r in T[t]:
        b = r['row_id']
        if b not in used: used.add(b); continue
        base = rid_base(b); k = 2
        while f'{base}-{k}' in used or (seen.get(f'{base}-{k}') and f'{base}-{k}' != b): k += 1
        r['row_id'] = f'{base}-{k}'; used.add(r['row_id']); n += 1
    if n: log(f'{tag}.row_id_suffixed.{t}', n)
if HEAD.get('unit_service') is not None: unique_row_ids('unit_service', '0')

# =====================================================================================
# A. event-id repair
# =====================================================================================
E = T['events']
EV = {e['event_id']: e for e in E}
DROP = {e['event_id']: e for e in T['dropped_events']}
emp = {}
for r in CR('event_merges') or []:
    a, b = r.get('event_id', ''), r.get('into_event_id', '')
    if a and b and a != b: emp[a] = b
def eroot(x):
    seen = set()
    while x in emp and x not in seen: seen.add(x); x = emp[x]
    return x

def merge_event(A, B):
    """fold event A into B (classify.py semantics)"""
    B['name_variants'] = ujoin(B['name_variants'], A['name'], A['name_variants'])
    for f in ['sources', 'parts', 'chunks']: B[f] = srcjoin(B[f], A[f])
    B['locations'] = ujoin(B['locations'], A['locations'])
    B['n_records'] = str(int(B['n_records'] or 0) + int(A['n_records'] or 0))
    if not B.get('state') and A.get('state'): B['state_inferred'] = A.get('state_inferred') or 'context'   # round 5
    for f in ['union_killed', 'union_wounded', 'union_captured_missing', 'union_aggregate', 'opp_killed', 'opp_wounded',
              'opp_captured_missing', 'opp_aggregate', 'union_strength', 'opp_strength', 'campaign', 'result', 'state',
              'campaign_hint', 'campaign_id', 'date_start', 'date_end']:
        if f in B and not B.get(f) and A.get(f): B[f] = A[f]
    for f in ['union_units_raw', 'opp_units_raw', 'union_commanders', 'opp_commanders', 'summary', 'losses_raw']:
        B[f] = ujoin(B[f], A[f])

# groups of curated merges (undirected union-find) with more than one member still alive
par = {}
def uf(x):
    par.setdefault(x, x)
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
for a, b in emp.items(): par[uf(a)] = uf(b)
groups = collections.defaultdict(set)
for a, b in emp.items(): groups[uf(a)] |= {a, b}
ev_remap = {}
for g in sorted(groups, key=lambda k: sorted(groups[k])[0]):
    alive = sorted(x for x in groups[g] if x in EV)
    if len(alive) < 2: continue
    tgt = eroot(sorted(groups[g])[0])
    surv = tgt if tgt in EV else max(alive, key=lambda x: (int(EV[x]['n_records'] or 0), -alive.index(x)))
    for x in alive:
        if x == surv: continue
        merge_event(EV[x], EV[surv]); ev_remap[x] = surv; del EV[x]
    log('A.orphan_merge_groups_collapsed'); log('A.orphan_merge_events_folded', len(alive) - 1)
    sample('A.orphan_merge_groups', {'survivor': surv, 'name': EV[surv]['name'], 'folded': [x for x in alive if x != surv],
                                     'missing_target': tgt if tgt not in EV else ''})
E = [e for e in E if e['event_id'] in EV]

# round 5: event merges made by clean.py itself (A orphan groups, D2 name+date duplicates, R5 Part III duplicates) are remembered in
# <res>/clean_event_remap.csv (event_id,into_event_id), so curation values that name a merged-away id (service_fixes / loss_fixes
# event_id, naval_fixes event_id, event_splits targets) still reach the survivor on a later run. Not used for the subject of an
# event_fixes / event_splits row (a fix meant for the merged-away record must not change the survivor), and never to merge.
PERSIST = {}
_pp = os.path.join(RES, 'clean_event_remap.csv')
if os.path.exists(_pp):
    with open(_pp, newline='') as f:
        for r in csv.DictReader(f):
            if r.get('event_id') and r.get('into_event_id'): PERSIST[r['event_id']] = r['into_event_id']
def eres(x, persist=True):
    """final event id for a reference, '' if it does not exist anywhere"""
    y = _eres(x)
    if y or not x or not persist: return y
    seen = set()
    while x in PERSIST and x not in seen: seen.add(x); x = PERSIST[x]
    return _eres(x) if seen else ''
def _eres(x):
    if not x: return ''
    if x in EV or x in DROP: return x
    if x in ev_remap: return ev_remap[x]
    r = eroot(x)
    r = ev_remap.get(r, r)
    if r in EV or r in DROP: return r
    # chain ends at a missing id: fall back to a surviving member of the merge group
    if x in par:
        alive = [y for y in groups[uf(x)] if y in EV or y in ev_remap]
        alive = sorted({ev_remap.get(y, y) for y in alive})
        if len(alive) == 1: return alive[0]
    return ''

def remap_event_refs(tag):
    """remap every event reference; drop links to ids that no longer exist anywhere"""
    gone = collections.Counter()
    def fix(x, table):
        y = eres(x)
        if x and y != x:
            if y: log(f'{tag}.event_ref_remapped.{table}')
            else: gone[x] += 1; log(f'{tag}.event_ref_removed.{table}')
        return y
    for t in ['unit_service', 'loss_records', 'naval_events']:
        for r in T[t]:
            if r.get('event_id'): r['event_id'] = fix(r['event_id'], t)
    for r in T['event_participants']: r['event_id'] = fix(r['event_id'], 'event_participants')
    T['event_participants'] = [r for r in T['event_participants'] if r['event_id'] and r['event_id'] not in DROP]
    for r in T['campaign_events']: r['event_id'] = fix(r['event_id'], 'campaign_events')
    T['campaign_events'] = [r for r in T['campaign_events'] if r['event_id'] and r['event_id'] not in DROP]
    for r in T['opposing_forces']:
        ids = [fix(x, 'opposing_forces') for x in split(r['event_ids'])]
        r['event_ids'] = ';'.join(dict.fromkeys(x for x in ids if x and x not in DROP))
    for r in T['crosswalk']:
        if r['table'] == 'event' and r['canonical_id'] not in EV and r['canonical_id'] not in DROP:
            y = eres(r['canonical_id'])
            if y: r['canonical_id'] = y; log(f'{tag}.crosswalk_event_remapped')
            else: log(f'{tag}.crosswalk_event_unresolved')
    for x, n in gone.items(): sample(f'{tag}.removed_event_ids', {'event_id': x, 'refs': n})
T['events'] = E
remap_event_refs('A')

# =====================================================================================
# B. curation overlays
# =====================================================================================
def build_uf(rows, a_col, b_col, existing, label):
    mp = {}
    for r in rows or []:
        a, b = r.get(a_col, '').strip(), r.get(b_col, '').strip()
        if not a or not b or a == b: continue
        if a not in existing:
            log(f'B.{label}.skipped_missing_or_already_applied'); continue
        mp[a] = b
    def root(x):
        seen = set()
        while x in mp and x not in seen: seen.add(x); x = mp[x]
        return x
    out = {}
    for a in mp:
        b = root(a)
        if b == a or b not in existing:
            log(f'B.{label}.skipped_bad_target'); sample(f'B.{label}.bad_target', [a, mp[a]]); continue
        out[a] = b
    return out

# ---- B1 location fixes ----
LOC = {l['location_id']: l for l in T['locations']}
lf = CR('location_fixes') or []
lmap = build_uf([r for r in lf if r.get('action') == 'merge'], 'location_id', 'value', LOC, 'location_merge')
ldrop = set()
LCOORDS = {}   # round 9: location_id -> ('coords', 'lat;lon' or '')
state_changed = set()
for a, b in lmap.items():
    A, B = LOC[a], LOC[b]
    B['variants'] = ujoin(B['variants'], A['name'], A['variants'])
    B['sources'] = srcjoin(B['sources'], A['sources'])
    B['mentions'] = str(int(B['mentions'] or 0) + int(A['mentions'] or 0))
    for f in ['state', 'county', 'loc_type']:
        if not B.get(f) and A.get(f): B[f] = A[f]
    log('B.location_merged')
for r in lf:
    a, act, v = r.get('location_id', ''), r.get('action', ''), (r.get('value') or '').strip()
    if act == 'merge': continue
    a = lmap.get(a, a)
    if a not in LOC: log(f'B.location_{act}.skipped_missing'); continue
    L = LOC[a]
    if act == 'state':
        if re.fullmatch(r'[A-Z]{2}(;[A-Z]{2})*', v) and L['state'] != v:
            L['state'] = v; L['state_inferred'] = 'curated'; state_changed.add(a); log('B.location_state_set')
    elif act == 'rename':
        if v and L['name'] != v:
            L['variants'] = ujoin(L['variants'], L['name']); L['name'] = v; log('B.location_renamed')
    elif act == 'drop':
        ldrop.add(a); log('B.location_dropped')
    elif act == 'coords':   # round 9: applied last (R9), after the C4 state-change geocode removal
        if v and not re.fullmatch(r'-?\d{1,3}(\.\d+)?;-?\d{1,3}(\.\d+)?', v):
            log('B.location_coords.bad_value'); sample('B.location_coords.bad_value', [a, v]); continue
        LCOORDS[a] = (act, v)
    else: log('B.location_fix.bad_action'); sample('B.location_fix.bad_action', [a, act])
def lres(x):
    x = lmap.get(x, x)
    return '' if x in ldrop else x
def lres_list(v): return ';'.join(dict.fromkeys(y for y in (lres(x) for x in split(v)) if y))
if lmap or ldrop:
    for e in T['events']: e['locations'] = lres_list(e['locations'])
    for r in T['unit_service']: r['location_ids'] = lres_list(r['location_ids'])
    for r in T['naval_events']: r['location_ids'] = lres_list(r['location_ids'])
    for r in T['movements']:
        r['from_location_id'] = lres(r['from_location_id']); r['to_location_id'] = lres(r['to_location_id'])
        r['via_location_ids'] = lres_list(r['via_location_ids'])
    for r in T['crosswalk']:
        if r['table'] == 'location' and (r['canonical_id'] in lmap or r['canonical_id'] in ldrop):
            r['canonical_id'] = lres(r['canonical_id']); log('B.crosswalk_location_remapped')
    geo = {}
    for g in T['geocodes']:
        lid = g['location_id']
        if lid in ldrop: continue
        if lid in lmap:   # round 9: a merged-away copy's geocode is never carried over (the target keeps its own or stays pending)
            log('B.location_merge.source_geocode_dropped'); continue
        geo.setdefault(g['location_id'], g)
    T['geocodes'] = list(geo.values())
    T['locations'] = [l for l in T['locations'] if l['location_id'] not in lmap and l['location_id'] not in ldrop]
    LOC = {l['location_id']: l for l in T['locations']}

# ---- B2 unit / person / command merges ----
def fold_entity(A, B, union_cols, src_cols, json_list_cols=()):
    for c in B:
        if c in union_cols: B[c] = ujoin(B[c], A.get(c, ''))
        elif c in src_cols: B[c] = srcjoin(B[c], A.get(c, ''))
        elif c in json_list_cols:
            try:
                la, lb = json.loads(A.get(c) or '[]'), json.loads(B[c] or '[]')
                if isinstance(la, list) and isinstance(lb, list):
                    B[c] = json.dumps(lb + [x for x in la if x not in lb])
            except Exception: pass
        elif not B[c] and A.get(c): B[c] = A[c]

UN = {u['unit_id']: u for u in T['units']}
umap = build_uf(CR('unit_merges'), 'unit_id', 'into_unit_id', UN, 'unit_merge')
for a, b in umap.items():
    fold_entity(UN[a], UN[b], {'variants', 'nicknames'}, {'sources', 'chunks'}, ('designation_changes', 'consolidated_with', 'strength'))
    log('B.unit_merged')
if umap:
    T['units'] = [u for u in T['units'] if u['unit_id'] not in umap]
    def ur(x): return umap.get(x, x)
    for t in ['unit_service', 'event_participants', 'unit_attachments', 'command_troops', 'loss_records', 'campaign_units']:
        for r in T[t]:
            if r.get('unit_id'): r['unit_id'] = ur(r['unit_id'])
    for r in T['movements']: r['unit_ids'] = ';'.join(dict.fromkeys(ur(x) for x in split(r['unit_ids'])))
    for r in T['crosswalk']:
        if r['table'] == 'unit': r['canonical_id'] = ur(r['canonical_id'])
    T['campaign_units'] = list({(r['campaign_id'], r['unit_id']): r for r in T['campaign_units']}.values())

# ---- B2b (round 5) unit_fixes.csv: unit_id,field,value,reason ----
# field: any units column except unit_id / sources / chunks (round 8u: term, organized_place, organized_date, mustered_in,
# mustered_out, mustered_out_place, fate, side, echelon, nicknames, ...), aliases organized -> organized_date,
# muster_out_date / mustered_out_date -> mustered_out, mustered_in_date -> mustered_in, branch -> arm; or drop.
# designation: the old designation goes to variants. Date columns take ISO or ''. JSON columns (losses, strength,
# designation_changes, consolidated_with) must parse. A curated fate / mustered_out is not overwritten by R6e.
# drop = 1: the unit row is removed with its service rows, participants,
# attachments and campaign_units rows; command_troops/loss_records keep the row with unit_id blanked; movements lose the id.
UNIT_ALIAS = {'organized': 'organized_date', 'muster_out_date': 'mustered_out', 'mustered_out_date': 'mustered_out', 'muster_out': 'mustered_out',
              'mustered_in_date': 'mustered_in', 'branch': 'arm', 'term_of_service': 'term'}
UNIT_FIELDS = {c for c in (HEAD.get('units') or []) if c not in ('unit_id', 'sources', 'chunks')} | {'drop'}
UNIT_DATES = {'organized_date', 'mustered_in', 'mustered_out'}
UNIT_JSON = {'losses', 'strength', 'designation_changes', 'consolidated_with'}
ARMS = {u.get('arm') for u in T['units'] if u.get('arm')}
udrop = set()
for r in CR('unit_fixes') or []:
    uid, f, v = (r.get('unit_id') or '').strip(), (r.get('field') or '').strip(), (r.get('value') or '').strip()
    f = UNIT_ALIAS.get(f, f)
    uid = umap.get(uid, uid)
    if uid not in UN or uid in umap: log('B.unit_fix.skipped_missing'); sample('B.unit_fix.missing', uid); continue
    if f not in UNIT_FIELDS: log('B.unit_fix.bad_field'); sample('B.unit_fix.bad_field', [uid, f]); continue
    u = UN[uid]
    if f == 'drop':
        if v in ('1', 'true', 'True', 'yes'): udrop.add(uid)
        continue
    bad = ((f == 'state' and v and not re.fullmatch(r'[A-Z]{2}', v)) or (f == 'number' and v and not re.fullmatch(r'\d+', v))
           or (f == 'designation' and not v) or (f in UNIT_DATES and v and not re.fullmatch(r'18\d\d(-(0[1-9]|1[0-2])(-(0[1-9]|[12]\d|3[01]))?)?', v)))
    if not bad and f in UNIT_JSON and v:
        try: json.loads(v)
        except Exception: bad = True
    if bad: log('B.unit_fix.bad_value'); sample('B.unit_fix.bad_value', [uid, f, v]); continue
    if f == 'arm' and v and v not in ARMS: log('B.unit_fix.new_arm_value'); sample('B.unit_fix.new_arm_value', [uid, v])
    u.setdefault('_curf', set()).add(f)
    if u.get(f, '') != v:
        if f == 'designation': u['variants'] = ujoin(u['variants'], u['designation'])
        u[f] = v; log(f'B.unit_fix.{f}')
if udrop:
    T['units'] = [u for u in T['units'] if u['unit_id'] not in udrop]
    for uid in udrop: del UN[uid]
    log('B.unit_fix.dropped', len(udrop))
    for t in ['unit_service', 'event_participants', 'unit_attachments', 'campaign_units']:
        n0 = len(T[t]); T[t] = [r for r in T[t] if r.get('unit_id') not in udrop]
        log(f'B.unit_drop.rows_removed.{t}', n0 - len(T[t]))
    for t in ['command_troops', 'loss_records']:
        for r in T[t]:
            if r.get('unit_id') in udrop: r['unit_id'] = ''; log(f'B.unit_drop.unit_id_blanked.{t}')
    for r in T['movements']:
        ids = [x for x in split(r['unit_ids']) if x not in udrop]
        if ';'.join(ids) != r['unit_ids']: r['unit_ids'] = ';'.join(ids); log('B.unit_drop.movement_unit_removed')

PE = {p['person_id']: p for p in T['persons']}
pmap = build_uf(CR('person_merges'), 'person_id', 'into_person_id', PE, 'person_merge')
for a, b in pmap.items():
    fold_entity(PE[a], PE[b], {'variants', 'ranks'}, {'sources'}, ('roles',)); log('B.person_merged')
if pmap:
    T['persons'] = [p for p in T['persons'] if p['person_id'] not in pmap]
    for r in T['command_commanders']: r['person_id'] = pmap.get(r['person_id'], r['person_id'])
    for r in T['crosswalk']:
        if r['table'] == 'person': r['canonical_id'] = pmap.get(r['canonical_id'], r['canonical_id'])

# ---- B2c (round 9) person_fixes.csv: person_id,field,value,reason  field: name (old name -> variants) | side | branch | fate |
# ranks | variants (full ';'-joined list). Applied after person_merges; an id merged away is followed to its survivor.
PERSON_FIELDS = {'name', 'side', 'branch', 'fate', 'ranks', 'variants'}
for fx in CR('person_fixes') or []:
    pid, f, v = (fx.get('person_id') or '').strip(), (fx.get('field') or '').strip(), (fx.get('value') or '').strip()
    pid = pmap.get(pid, pid)
    if pid not in PE or pid in pmap: log('B.person_fix.skipped_missing'); sample('B.person_fix.missing', pid); continue
    if f not in PERSON_FIELDS: log('B.person_fix.bad_field'); sample('B.person_fix.bad_field', [pid, f]); continue
    if f == 'name' and not v: log('B.person_fix.bad_value'); continue
    P_ = PE[pid]
    if P_.get(f, '') != v:
        if f == 'name': P_['variants'] = ujoin(P_['variants'], P_['name'])
        P_[f] = v; log(f'B.person_fix.{f}')

# ---- B2d (round 9) person_splits.csv: person_id,match,into_person_id,new_name,reason ----
# Moves some roles of a wrongly merged person to another person. match:
#   role:<text>                          every persons.roles entry whose command_or_unit_raw is exactly <text>, and every
#                                        command_commanders row of the person whose command_raw is exactly <text>;
#   cc:<command_id>|<date_from>|<date_to> command_commanders rows of the person with that command_id (followed through command
#                                        merges, '' allowed) and those dates ('*' = any).
# into_person_id: an existing person (followed through person merges); or empty with new_name set: a new person
# 'P' + sha1('split|<person_id>|<new_name>')[:10] (side/branch copied from the source), created once and reused.
# Applied after person_merges (and command_merges, run just below, for the cc: form) and before the commander dedupes.
# Idempotent: on a re-run nothing matches on the source any more; that is logged as already_applied.
def _cc_match(r, cid, df, dt):
    return cmap_get(r['command_id']) == cid and (df == '*' or r['date_from'] == df) and (dt == '*' or r['date_to'] == dt)
PSPLITS = CR('person_splits') or []

CO = {c['command_id']: c for c in T['commands']}
cmap = build_uf(CR('command_merges'), 'command_id', 'into_command_id', CO, 'command_merge')
for a, b in cmap.items():
    fold_entity(CO[a], CO[b], set(), {'sources'}, ('lifecycle',)); log('B.command_merged')
if cmap:
    T['commands'] = [c for c in T['commands'] if c['command_id'] not in cmap]
    for t in ['command_commanders', 'command_troops']:
        for r in T[t]: r['command_id'] = cmap.get(r['command_id'], r['command_id'])
    for r in T['crosswalk']:
        if r['table'] == 'command': r['canonical_id'] = cmap.get(r['canonical_id'], r['canonical_id'])

def cmap_get(x): return cmap.get(x, x)
for fx in PSPLITS:
    pid, m = (fx.get('person_id') or '').strip(), (fx.get('match') or '').strip()
    into, nn = (fx.get('into_person_id') or '').strip(), (fx.get('new_name') or '').strip()
    pid = pmap.get(pid, pid)
    if pid not in PE: log('B.person_split.skipped_missing'); sample('B.person_split.missing', [pid, m]); continue
    if into:
        into = pmap.get(into, into)
        if into not in PE or into == pid: log('B.person_split.bad_target'); sample('B.person_split.bad_target', [pid, m, into]); continue
    elif nn:
        into = 'P' + _sha('split|' + pid + '|' + nn)[:10]
        if into not in PE:
            src = PE[pid]; np_ = {c: '' for c in HEAD['persons']}
            np_.update(person_id=into, name=nn, side=src.get('side', ''), branch=src.get('branch', ''), roles='[]', variants=nn)
            T['persons'].append(np_); PE[into] = np_; log('B.person_split.person_created')
    else: log('B.person_split.bad_target'); continue
    src, dst = PE[pid], PE[into]
    if m.startswith('role:'):
        txt = m[5:].strip()
        try: roles = json.loads(src.get('roles') or '[]')
        except Exception: roles = []
        mv = [x for x in roles if isinstance(x, dict) and (x.get('command_or_unit_raw') or '').strip() == txt]
        ccs = [r for r in T['command_commanders'] if r['person_id'] == pid and r['command_raw'].strip() == txt]
    elif m.startswith('cc:') and m.count('|') == 2:
        cid, df, dt = [y.strip() for y in m[3:].split('|')]
        cid = cmap_get(cid); mv = []
        ccs = [r for r in T['command_commanders'] if r['person_id'] == pid and _cc_match(r, cid, df, dt)]
    else: log('B.person_split.bad_match'); sample('B.person_split.bad_match', [pid, m]); continue
    if not mv and not ccs: log('B.person_split.already_applied_or_missing'); sample('B.person_split.nothing_matched', [pid, m]); continue
    if mv:
        src['roles'] = json.dumps([x for x in roles if x not in mv])
        try: droles = json.loads(dst.get('roles') or '[]')
        except Exception: droles = []
        dst['roles'] = json.dumps(droles + [x for x in mv if x not in droles]); log('B.person_split.roles_moved', len(mv))
    for r in ccs: r['person_id'] = into
    if ccs: log('B.person_split.cc_rows_moved', len(ccs))
    srcs = {x for r in ccs for x in split(r.get('sources'))}
    if srcs: dst['sources'] = srcjoin(dst['sources'], ';'.join(sorted(srcs)))

# ---- B3 event fixes ----
CLASSES = {'combat', 'operation', 'movement', 'campaign', 'administrative'}
CAMPS = {c['campaign_id'] for c in T['campaigns']}
ISO = re.compile(r'^\d{4}(-\d{2}(-\d{2})?)?$')
EV_LOSS_F = {'union_killed', 'union_wounded', 'union_captured_missing', 'union_aggregate'}; EV_LOSS_CUR = {}
ef_drop = set(); camp_override = {}; CURATED_NAME = set(); CURATED_TYPE = set(); CUR_LOCS = {}
if HEAD.get('events') is not None and 'state_inferred' not in HEAD['events']: HEAD['events'].append('state_inferred')
for r in CR('event_fixes') or []:
    eid, f, v = eres(r.get('event_id', '').strip(), persist=False), r.get('field', '').strip(), (r.get('value') or '').strip()
    if eid in DROP:
        log('B.event_fix.already_dropped'); continue
    if eid not in EV: log('B.event_fix.skipped_missing'); sample('B.event_fix.missing', r.get('event_id')); continue
    e = EV[eid]
    if f == 'drop':
        if v in ('1', 'true', 'True', 'yes'): ef_drop.add(eid)
        continue
    if f == 'event_class' and v not in CLASSES: log('B.event_fix.bad_value'); continue
    if f in ('date_start', 'date_end') and v and not ISO.match(v): log('B.event_fix.bad_value'); continue
    if f == 'state' and v and not re.fullmatch(r'[A-Z]{2}(;[A-Z]{2})*', v): log('B.event_fix.bad_value'); continue
    if f == 'campaign_id':
        if v and v not in CAMPS: log('B.event_fix.bad_value'); continue
        camp_override[eid] = v
        if e.get('campaign_id') != v: e['campaign_id'] = v; log('B.event_fix.campaign_id')
        continue
    if f == 'locations':   # round 4: the full location list to keep (ids followed through location merges/drops)
        ls = [y for y in (lres(x.strip()) for x in v.split(';')) if y]
        bad = [x for x in ls if x not in LOC]
        if bad: log('B.event_fix.bad_value'); sample('B.event_fix.bad_locations', [eid, bad]); continue
        CUR_LOCS[eid] = ';'.join(dict.fromkeys(ls))
        if e['locations'] != CUR_LOCS[eid]: e['locations'] = CUR_LOCS[eid]; log('B.event_fix.locations')
        continue
    if f in EV_LOSS_F:   # round 9: curated union loss figures, applied after D4b (R9) so the record-derived tuple does not replace them
        if v and not re.fullmatch(r'\d+', v): log('B.event_fix.bad_value'); sample('B.event_fix.bad_value', [eid, f, v]); continue
        EV_LOSS_CUR[(eid, f)] = v; continue
    if f not in ('name', 'event_type', 'event_class', 'state', 'date_start', 'date_end', 'union_units_raw'):   # round 8: union_units_raw
        log('B.event_fix.bad_field'); continue
    if f == 'name': CURATED_NAME.add(eid)
    if f == 'event_type': CURATED_TYPE.add(eid)
    if f == 'state': e['state_inferred'] = ''       # round 5: a curated state is not an inference
    if e.get(f, '') != v:
        if f == 'name': e['name_variants'] = ujoin(e['name_variants'], e['name'])
        e[f] = v; log(f'B.event_fix.{f}')
for eid, cid in camp_override.items():
    if eid in ef_drop: continue
    mine = [r for r in T['campaign_events'] if r['event_id'] == eid]
    if cid and len(mine) == 1 and mine[0]['campaign_id'] == cid: continue   # round 6: already right; keep its place (stable order)
    T['campaign_events'] = [r for r in T['campaign_events'] if r['event_id'] != eid or (r['role'] == 'campaign_record' and r['campaign_id'] == cid)]
    if cid and not any(r['event_id'] == eid for r in T['campaign_events']):
        T['campaign_events'].append(dict(campaign_id=cid, event_id=eid, role=EV[eid].get('event_class') or '', basis='curated'))
if ef_drop:
    for eid in ef_drop:
        e = EV.pop(eid); DROP[eid] = e; T['dropped_events'].append(e); log('B.event_fix.dropped')
    T['events'] = [e for e in T['events'] if e['event_id'] in EV]
    for t in ['unit_service', 'loss_records', 'naval_events']:
        for r in T[t]:
            if r.get('event_id') in ef_drop: r['event_id'] = ''; log(f'B.event_drop.link_blanked.{t}')
    n0 = len(T['event_participants'])
    T['event_participants'] = [r for r in T['event_participants'] if r['event_id'] not in ef_drop]
    log('B.event_drop.participants_removed', n0 - len(T['event_participants']))
    T['campaign_events'] = [r for r in T['campaign_events'] if r['event_id'] not in ef_drop]
    for r in T['opposing_forces']: r['event_ids'] = ';'.join(x for x in split(r['event_ids']) if x not in ef_drop)

# ---- B3b (round 5) event_splits.csv: event_id,into_event_ids,reason (';'-joined existing event ids) ----
# A composite event ('Skirmishes at A and B') is dropped (-> dropped_events.csv) after its unit links are copied to every target:
# event_participants are copied to each target; a unit_service row moves to the one target whose place word appears in its text
# (else the first target listed); opposing_forces.event_ids get every target; loss_records / naval_events links are blanked (a
# composite's figures cannot be divided); campaign_events rows of the composite are removed. Targets are followed through merges.
def _ptok(name):
    stem = re.sub(r'^\s*(?:[A-Z][a-z]+\s+(?:at|of|near|on|in|about)\s+)', '', name or '')
    stem = re.split(r',|\band\b|\(', stem)[0]
    return ' '.join(stem.lower().split())
n_split = 0
for r in CR('event_splits') or []:
    src = eres((r.get('event_id') or '').strip(), persist=False)
    tg = [eres(x.strip()) for x in (r.get('into_event_ids') or '').split(';') if x.strip()]
    tg = list(dict.fromkeys(x for x in tg if x))
    if src in DROP: log('B.event_split.already_applied'); continue
    if src not in EV: log('B.event_split.skipped_missing'); sample('B.event_split.missing', r.get('event_id')); continue
    if not tg or any(x not in EV or x == src for x in tg):
        log('B.event_split.bad_targets'); sample('B.event_split.bad_targets', [src, r.get('into_event_ids')]); continue
    pk_ = {(p['event_id'], p['unit_id']) for p in T['event_participants']}
    for p in [p for p in T['event_participants'] if p['event_id'] == src]:
        for x in tg:
            if (x, p['unit_id']) not in pk_:
                T['event_participants'].append(dict(p, event_id=x)); pk_.add((x, p['unit_id'])); log('B.event_split.participant_copied')
    toks = {x: _ptok(EV[x]['name']) for x in tg}
    for s_ in T['unit_service']:
        if s_.get('event_id') != src: continue
        txt = (s_['text'] or '').lower()
        hit = [x for x in tg if toks[x] and toks[x] in txt]
        s_['event_id'] = hit[0] if len(hit) == 1 else tg[0]; log('B.event_split.service_relinked')
        sample('B.event_split.service_relinked', [s_['row_id'], src, s_['event_id'], s_['text'][:60]])
    for t in ['loss_records', 'naval_events']:
        for q in T[t]:
            if q.get('event_id') == src: q['event_id'] = ''; log(f'B.event_split.link_blanked.{t}')
    for o in T['opposing_forces']:
        ids = split(o['event_ids'])
        if src in ids: o['event_ids'] = ';'.join(dict.fromkeys(y for x in ids for y in (tg if x == src else [x])))
    T['event_participants'] = [p for p in T['event_participants'] if p['event_id'] != src]
    T['campaign_events'] = [c for c in T['campaign_events'] if c['event_id'] != src]
    e = EV.pop(src); DROP[src] = e; T['dropped_events'].append(e); n_split += 1; log('B.event_split.applied')
if n_split: T['events'] = [e for e in T['events'] if e['event_id'] in EV]

# ---- B4 row-level fixes: service_fixes.csv / loss_fixes.csv (keyed on row_id) ----
def _row_index(t, fn):
    """row_id -> rows. The id formula is not unique (identical text lines on one page share it): a fix applies to every
    row carrying the id. Rows are also found by the id recomputed on their current (post-merge) values."""
    ix = collections.defaultdict(list)
    for r in T[t]:
        ix[r['row_id']].append(r)
        k = fn(r)
        if k != rid_base(r['row_id']): ix[k].append(r)   # round 6: a '-2' sibling is not reached through its base formula
        if t == 'loss_records' and r.get('raw'): ix['raw|' + r['raw'].strip()].append(r)   # round 8u: key by raw text
    return ix
UNIT_IDS = {u['unit_id'] for u in T['units']}
INTRE = re.compile(r'^\d+$')
SVC_MOVES = []   # round 8u: (row, old unit_id) for service_fixes field unit_id
LOSS_MOVES = []
for t, cur, fn, fields in [('unit_service', 'service_fixes', service_rid, {'event_id', 'date_start', 'date_end', 'drop', 'location_ids', 'unit_id'}),
                           ('loss_records', 'loss_fixes', loss_rid, {'event_id', 'unit_id', 'killed', 'wounded', 'captured_missing', 'aggregate', 'drop'})]:
    rows = CR(cur)
    if not rows or HEAD.get(t) is None: continue
    ix = _row_index(t, fn); gone = set()
    for fx in rows:
        rid, f, v = (fx.get('row_id') or '').strip(), (fx.get('field') or '').strip(), (fx.get('value') or '').strip()
        rs = ix.get(rid)
        if rs and rid.startswith('raw|'): log(f'B.{cur}.matched_by_raw')
        if not rs: log(f'B.{cur}.skipped_missing'); sample(f'B.{cur}.missing', rid); continue
        if len(rs) > 1: log(f'B.{cur}.row_id_shared_by_several_rows')
        if f not in fields: log(f'B.{cur}.bad_field'); continue
        if f == 'drop':
            if v in ('1', 'true', 'True', 'yes'):
                for r in rs: gone.add(id(r))
                log(f'B.{cur}.drop')
            continue
        if f == 'event_id' and v:
            y = eres(v)
            if y not in EV: log(f'B.{cur}.bad_value'); sample(f'B.{cur}.bad_value', [rid, f, v]); continue
            v = y
        if f == 'unit_id':
            v = umap.get(v, v)
            if v not in UNIT_IDS: log(f'B.{cur}.bad_value'); sample(f'B.{cur}.bad_value', [rid, f, v]); continue
        if f in ('date_start', 'date_end') and v and not ISO.match(v): log(f'B.{cur}.bad_value'); continue
        if f == 'location_ids':   # round 5: the full ';'-joined list to keep ('' = none); merged/dropped ids are followed
            ls = [y for y in (lres(x.strip()) for x in v.split(';')) if y]
            bad = [x for x in ls if x not in LOC]
            if bad: log(f'B.{cur}.bad_value'); sample(f'B.{cur}.bad_value', [rid, f, v]); continue
            v = ';'.join(dict.fromkeys(ls))
            for r in rs: r['_curloc'] = v
        if f in ('killed', 'wounded', 'captured_missing', 'aggregate') and v and not INTRE.match(v.replace(',', '')):
            log(f'B.{cur}.bad_value'); continue
        if f == 'unit_id' and not v: log(f'B.{cur}.bad_value'); continue
        for r in rs:
            r['_cur'] = 1
            if r.get(f, '') != v:
                if f == 'unit_id': (SVC_MOVES if t == 'unit_service' else LOSS_MOVES).append((r, r[f]))
                r[f] = v; log(f'B.{cur}.{f}')
    if gone: T[t] = [r for r in T[t] if id(r) not in gone]

# ---- B4b (round 8u) unit moves: keep event_participants consistent with service rows / loss rows moved to another unit.
# The new unit gets the (event, unit) link if it has none (basis 'curated_move', side from the unit, detachment and sources from
# the row). The old unit's link is removed only when no remaining service row of that unit points at the event (loss moves never
# remove a link). Moved rows keep their row_id (curation keyed on it still reaches them). Idempotent: on a re-run the row is
# already on the new unit, so nothing is recorded as moved; the link added on the first run is already there.
if SVC_MOVES or LOSS_MOVES:
    PX = {(p['event_id'], p['unit_id']): p for p in T['event_participants']}
    svc_ev = collections.Counter((r['unit_id'], r['event_id']) for r in T['unit_service'] if r.get('event_id'))
    for svc, (r, old) in [(1, m) for m in SVC_MOVES] + [(0, m) for m in LOSS_MOVES]:
        e = r.get('event_id')
        if not e or e not in EV: continue
        if (e, r['unit_id']) not in PX:
            p = {c: '' for c in HEAD['event_participants']}
            p.update(event_id=e, unit_id=r['unit_id'], side=UN.get(r['unit_id'], {}).get('side', ''), detachment=r.get('detachment', ''),
                     basis='curated_move', sources=r.get('sources', ''))
            T['event_participants'].append(p); PX[(e, r['unit_id'])] = p; log('B4b.participant_added_for_new_unit')
        if svc and svc_ev[(old, e)] == 0 and (e, old) in PX:
            T['event_participants'].remove(PX.pop((e, old))); log('B4b.participant_removed_for_old_unit')

# ---- B5 (round 4) vessels / opposing forces / naval events ----
# naval_events.action_type: lower case, one small vocabulary (curated naval_fixes action_type below still wins)
NAVAL_TYPES = {'engagement', 'battle', 'action', 'affair', 'skirmish', 'attack', 'assault', 'bombardment', 'capture', 'destruction',
               'passage', 'expedition', 'reconnaissance', 'operations', 'raid', 'occupation', 'siege', 'demonstration', 'campaign',
               'accident', 'other'}
NAVAL_MAP = [(r'^(naval|ironclad) battle$', 'battle'), (r'^engagement\b|^ironclad engagement$', 'engagement'), (r'^ship action$', 'action'),
             (r'^affairs$', 'affair'), (r'^skirmishes$', 'skirmish'), (r'^reconn\.?$', 'reconnaissance'),
             (r'^passage\b|^running\b', 'passage'), (r'^accident\b|^shipwreck$|^explosion$', 'accident'),
             (r'\battack\b|^land forces vs\.? gunboat$', 'attack'), (r'\bexpedition\b', 'expedition'), (r'^destr', 'destruction'),
             (r'^siege\b', 'siege'), (r'^unspecified$', 'other')]
def naval_type(v):
    t = ' '.join((v or '').lower().split())
    if not t or t in NAVAL_TYPES: return t
    for pat, out in NAVAL_MAP:
        if re.search(pat, t): return out
    return t
for r in T['naval_events']:
    t = naval_type(r.get('action_type'))
    if t != r.get('action_type', ''):
        log('B5.naval.action_type_canonicalized'); r['action_type'] = t
for r in T['naval_events']:
    if r['action_type'] and r['action_type'] not in NAVAL_TYPES:
        log('B5.naval.action_type_outside_vocab'); sample('B5.naval.action_type_outside_vocab', [r['naval_event_id'], r['action_type']])

VE = {v['vessel_id']: v for v in T['vessels']}
vmap = build_uf(CR('vessel_merges'), 'vessel_id', 'into_vessel_id', VE, 'vessel_merge')
for a, b in vmap.items():
    A, B = VE[a], VE[b]
    for c in B:
        if c == 'sources': B[c] = srcjoin(B[c], A.get(c, ''))
        elif not B[c] and A.get(c): B[c] = A[c]
    log('B5.vessel_merged')
if vmap:
    T['vessels'] = [v for v in T['vessels'] if v['vessel_id'] not in vmap]
    for r in T['naval_events']:
        nv = ';'.join(dict.fromkeys(vmap.get(x, x) for x in split(r['vessel_ids'])))
        if nv != r['vessel_ids']: r['vessel_ids'] = nv; log('B5.naval.vessel_ids_remapped')
    for r in T['crosswalk']:
        if r['table'] == 'vessel' and r['canonical_id'] in vmap: r['canonical_id'] = vmap[r['canonical_id']]; log('B5.crosswalk_vessel_remapped')

# round 9: vessel_fixes.csv: vessel_id,field,value,reason  field: name (old name kept nowhere: vessels have no variants column) |
# side (CSA, USA, or another value already present) | service | vessel_type | drop (1 = row removed, naval_events lose the id).
# Applied after vessel_merges; a merged-away id is followed to its survivor.
vdrop = set()
for fx in CR('vessel_fixes') or []:
    vid, f, v = (fx.get('vessel_id') or '').strip(), (fx.get('field') or '').strip(), (fx.get('value') or '').strip()
    vid = vmap.get(vid, vid)
    if vid not in VE or vid in vmap: log('B5.vessel_fix.skipped_missing'); sample('B5.vessel_fix.missing', vid); continue
    if f == 'drop':
        if v in ('1', 'true', 'True', 'yes'): vdrop.add(vid); log('B5.vessel_fix.drop')
        continue
    if f not in ('name', 'side', 'service', 'vessel_type'): log('B5.vessel_fix.bad_field'); continue
    if f == 'name' and not v: log('B5.vessel_fix.bad_value'); continue
    if VE[vid].get(f, '') != v: VE[vid][f] = v; log(f'B5.vessel_fix.{f}')
if vdrop:
    T['vessels'] = [v for v in T['vessels'] if v['vessel_id'] not in vdrop]
    for r in T['naval_events']:
        nv = ';'.join(x for x in split(r['vessel_ids']) if x not in vdrop)
        if nv != r['vessel_ids']: r['vessel_ids'] = nv; log('B5.vessel_drop.naval_vessel_removed')

OPP = {o['opp_force_id']: o for o in T['opposing_forces']}
omap = build_uf(CR('opp_merges'), 'opp_force_id', 'into_opp_force_id', OPP, 'opp_merge')
for a, b in omap.items():
    A, B = OPP[a], OPP[b]
    B['event_ids'] = ujoin(B['event_ids'], A['event_ids']); B['sources'] = srcjoin(B['sources'], A['sources'])
    B['mentions'] = str(int(B['mentions'] or 0) + int(A['mentions'] or 0))
    for c in B:
        if c not in ('event_ids', 'sources', 'mentions') and not B[c] and A.get(c): B[c] = A[c]
    log('B5.opp_merged')
if omap: T['opposing_forces'] = [o for o in T['opposing_forces'] if o['opp_force_id'] not in omap]
# round 6: opp_fixes.csv: opp_force_id,field,value,reason  field: name | side (CSA, USA, STATE-XX, OTHER:<text>) | kind (lower-case
# word) | drop (1 = the row is removed). Applied after opp_merges; a fix whose subject was merged away is skipped (never applied to
# the survivor) and logged, as for event_fixes.
ofx = CR('opp_fixes') or []
if ofx:
    odrop = set()
    for fx in ofx:
        oid, f, v = (fx.get('opp_force_id') or '').strip(), (fx.get('field') or '').strip(), (fx.get('value') or '').strip()
        if oid in omap: log('B5.opp_fixes.skipped_merged_away'); sample('B5.opp_fixes.merged_away', [oid, f, v]); continue
        o = OPP.get(oid)
        if o is None: log('B5.opp_fixes.skipped_missing'); sample('B5.opp_fixes.missing', oid); continue
        if f == 'drop':
            if v in ('1', 'true', 'True', 'yes'): odrop.add(oid); log('B5.opp_fixes.drop')
            continue
        if f not in ('name', 'side', 'kind'): log('B5.opp_fixes.bad_field'); continue
        if (f == 'name' and not v) or (f == 'side' and not re.fullmatch(r'CSA|USA|STATE-[A-Z]{2}|OTHER:.+', v)) \
                or (f == 'kind' and not re.fullmatch(r'[a-z_]+', v)):
            log('B5.opp_fixes.bad_value'); sample('B5.opp_fixes.bad_value', [oid, f, v]); continue
        if o.get(f, '') != v: o[f] = v; log(f'B5.opp_fixes.{f}')
    if odrop: T['opposing_forces'] = [o for o in T['opposing_forces'] if o['opp_force_id'] not in odrop]

# naval_fixes.csv: naval_event_id,field,value,reason  field: drop | merge_into (value = naval_event_id) | event_id | action_type |
# date_start / date_end (round 9; ISO or '')
# A fix reaches every row carrying the id (one id was emitted for two rows).
nf = CR('naval_fixes') or []
if nf:
    def nix():
        ix = collections.defaultdict(list)
        for r in T['naval_events']: ix[r['naval_event_id']].append(r)
        return ix
    NX = nix(); ngone = set()
    nmp = {}
    for fx in nf:
        if (fx.get('field') or '').strip() == 'merge_into':
            a, b = (fx.get('naval_event_id') or '').strip(), (fx.get('value') or '').strip()
            if a and b and a != b: nmp[a] = b
    def nroot(x):
        seen = set()
        while x in nmp and x not in seen: seen.add(x); x = nmp[x]
        return x
    for fx in nf:
        nid, f, v = (fx.get('naval_event_id') or '').strip(), (fx.get('field') or '').strip(), (fx.get('value') or '').strip()
        rs = [r for r in NX.get(nid, []) if id(r) not in ngone]
        if not rs: log('B5.naval_fixes.skipped_missing_or_already_applied'); continue
        if f == 'drop':
            if v in ('1', 'true', 'True', 'yes'):
                for r in rs: ngone.add(id(r))
                log('B5.naval_fixes.drop')
        elif f == 'merge_into':
            b = nroot(nid)
            tg = [r for r in NX.get(b, []) if id(r) not in ngone]
            if b == nid or not tg: log('B5.naval_fixes.bad_target'); sample('B5.naval_fixes.bad_target', [nid, v]); continue
            B = tg[0]
            for A in rs:
                if A is B: continue
                B['vessel_ids'] = ujoin(B['vessel_ids'], A['vessel_ids']); B['location_ids'] = ujoin(B['location_ids'], A['location_ids'])
                B['sources'] = srcjoin(B['sources'], A['sources']); B['chunk'] = srcjoin(B['chunk'], A['chunk'])
                for c in ('name', 'date_start', 'date_end', 'action_type', 'event_id', 'summary'):
                    if not B.get(c) and A.get(c): B[c] = A[c]
                ngone.add(id(A)); log('B5.naval_fixes.merged')
        elif f == 'event_id':
            y = eres(v) if v else ''
            if v and y not in EV: log('B5.naval_fixes.bad_value'); sample('B5.naval_fixes.bad_value', [nid, f, v]); continue
            for r in rs:
                if r['event_id'] != y: r['event_id'] = y; log('B5.naval_fixes.event_id')
        elif f == 'action_type':
            v = naval_type(v)
            for r in rs:
                if r['action_type'] != v: r['action_type'] = v; log('B5.naval_fixes.action_type')
        elif f in ('date_start', 'date_end'):   # round 9
            if v and not ISO.match(v): log('B5.naval_fixes.bad_value'); sample('B5.naval_fixes.bad_value', [nid, f, v]); continue
            for r in rs:
                if r[f] != v: r[f] = v; log(f'B5.naval_fixes.{f}')
        else: log('B5.naval_fixes.bad_field')
    if ngone: T['naval_events'] = [r for r in T['naval_events'] if id(r) not in ngone]

# =====================================================================================
# C. deterministic fixes
# =====================================================================================
def parts_of(s): return {x.split(':')[0] for x in split(s)}
def ntext(s): return re.sub(r'[^a-z0-9]+', '', (s or '').lower())
def dcompat(a, b): return not a or not b or a.startswith(b) or b.startswith(a)

# ---- C1 unit_service duplicates ----
def collapse_service(tag='C'):
    US = T['unit_service']
    for i, r in enumerate(US): r['_i'] = i
    grp = collections.defaultdict(list)
    for r in US:
        if r['event_id']: grp[('E', r['unit_id'], r['event_id'], r['detachment'])].append(r)
        else: grp[('T', r['unit_id'], r['date_start'], r['date_end'], ntext(r['text']), r['detachment'])].append(r)
    dead = set()
    for k, rows in grp.items():
        if len(rows) < 2: continue
        if k[0] == 'T':
            keep = rows[0]
            for r in rows[1:]:
                keep['sources'] = srcjoin(keep['sources'], r['sources']); dead.add(r['_i']); log(f'{tag}.unit_service.dup_text_collapsed')
            continue
        order = sorted(rows, key=lambda r: (-('DYER3' in parts_of(r['sources'])), -len(r['text'] or ''), r['_i']))
        kept = []
        for r in order:
            d3 = 'DYER3' in parts_of(r['sources'])
            tgt = next((k_ for k_ in kept if dcompat(r['date_start'], k_['date_start']) and (not d3 or ntext(r['text']) == ntext(k_['text']))), None)
            if tgt is None: kept.append(r); continue
            tgt['sources'] = srcjoin(tgt['sources'], r['sources'])
            tgt['location_ids'] = ujoin(tgt['location_ids'], r['location_ids'])
            for f in ['date_end', 'commander_mentioned', 'event_name', 'date_raw']:
                if not tgt.get(f) and r.get(f): tgt[f] = r[f]
            if len(r['date_start']) > len(tgt['date_start']) and tgt['date_start'] and r['date_start'].startswith(tgt['date_start']):
                tgt['date_start'] = r['date_start']; tgt['date_precision'] = r['date_precision']
            dead.add(r['_i']); log(f'{tag}.unit_service.dup_event_collapsed')
    T['unit_service'] = [r for r in US if r['_i'] not in dead]
collapse_service()

# ---- C2 exact duplicates ----
def dedupe(t, key_cols, merge_cols=('sources',), union_cols=(), keyf=None):
    seen = {}; out = []
    for r in T[t]:
        k = tuple(r.get(c, '') for c in key_cols) + (keyf(r) if keyf else ())
        if k in seen:
            q = seen[k]
            for c in merge_cols: q[c] = srcjoin(q.get(c, ''), r.get(c, ''))
            for c in union_cols: q[c] = ujoin(q.get(c, ''), r.get(c, ''))
            log(f'C.dedupe.{t}')
        else: seen[k] = r; out.append(r)
    T[t] = out
dedupe('event_participants', ['event_id', 'unit_id'], ('basis', 'sources'))
cc_cols = [c for c in HEAD['command_commanders'] if c not in ('sources', 'chunk', 'name_raw', 'command_raw', 'rank', 'inferred')]
def cc_extra(r):  # rows with no command_id are told apart by the raw command text
    return () if r['command_id'] else (' '.join(re.sub(r'[^a-z0-9]+', ' ', (r['command_raw'] or '').lower()).split()),)
dedupe('command_commanders', cc_cols, ('sources', 'chunk'), keyf=cc_extra)
# round 5: unit_attachments.brigade / division in one form: '1 Brig.', '1st Brig', '1st BRIGADE', 'First Brigade' -> '1st Brigade';
# '2 Cav. Div.' -> '2nd Cavalry Division'; 'Arty. Brig.' -> 'Artillery Brigade'; "Casey's Div." -> "Casey's Division". Only whole-field
# forms (an ordinal and/or qualifier words, or one possessive name, then the level word); anything else is left as it is.
ORDINAL_W = {w: i for i, w in enumerate(['', 'first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth',
             'eleventh', 'twelfth'])}
LVL_QUAL = {'cav': 'Cavalry', 'cavalry': 'Cavalry', 'arty': 'Artillery', 'artillery': 'Artillery', 'res': 'Reserve', 'reserve': 'Reserve',
            'sep': 'Separate', 'separate': 'Separate', 'vol': 'Volunteer', 'volunteer': 'Volunteer', "prov'l": 'Provisional',
            'prov': 'Provisional', 'provisional': 'Provisional', 'infy': 'Infantry', 'infantry': 'Infantry', 'indpt': 'Independent',
            'independent': 'Independent', 'colored': 'Colored', 'engineer': 'Engineer', 'pioneer': 'Pioneer', 'mounted': 'Mounted',
            'consolidated': 'Consolidated', 'detached': 'Detached', 'light': 'Light', 'provisionals': 'Provisional'}
def ordn(n): return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"
def canon_level(v, word):
    s = v.strip().strip("'\u00a7 -").rstrip('.:;,\u00b7 ').strip()
    lv = r'(?:Brig|Brigade|Brag)' if word == 'Brigade' else r'(?:Div|Division)'
    m = re.fullmatch(r"(?:(\d{1,2})\s*(?:st|nd|rd|th|d)?\.?\s+|(\d{1,2})(?:st|nd|rd|th|d)\.?|([A-Za-z']+)\s+)?((?:[A-Za-z']+\.?\s+)*?)" + lv + r"\.?", s, re.I)
    if not m: return v
    num = m.group(1) or m.group(2); w = m.group(3); quals = m.group(4).split()
    out = []
    if num: out.append(ordn(int(num)))
    elif w:
        if w.lower() in ORDINAL_W and ORDINAL_W[w.lower()]: out.append(ordn(ORDINAL_W[w.lower()]))
        elif w.lower().rstrip('.') in LVL_QUAL: quals = [w] + quals
        elif re.fullmatch(r"[A-Z][a-z]+(?:'s|s'|')", w) and not quals: return f'{w} {word}'     # "Casey's Div." -> "Casey's Division"
        else: return v
    for q in quals:
        k = q.lower().rstrip('.')
        if k not in LVL_QUAL: return v
        out.append(LVL_QUAL[k])
    if not out: return v
    return ' '.join(out + [word])
for r in T['unit_attachments']:
    for f, word in (('brigade', 'Brigade'), ('division', 'Division')):
        if r.get(f):
            c = canon_level(r[f], word)
            if c != r[f]: r[f] = c; log(f'C.unit_attachments.{f}_canonicalized')
for f in ('brigade', 'division'): LOG[f'C.unit_attachments.{f}_distinct_after'] = len({r[f] for r in T['unit_attachments'] if r[f]})
# ---- R6f (round 6) unit_attachments.army: one name per army ('Potomac', 'Army Potomac' -> 'Army of the Potomac'; "Cumb'd" -> 'Army of
# the Cumberland'; 'Army S. W. Mo.' -> 'Army of Southwest Missouri'; "Sherman's Yazoo Exp" -> "Sherman's Yazoo Expedition"; compound
# 'Potomac and Army Shenandoah' -> 'Army of the Potomac and Army of the Shenandoah'). Whole-field forms only. A bare word without
# 'Army' (the regimental index '2 Brig., 1 Div., 17 Corps, Tenn') is read as an army only for Potomac / Cumb'd (always) and
# Cumberland / Tenn / Ohio / James / Shenandoah when the row also has a corps, division or brigade ('Johnson's Island, Sandusky,
# Ohio' and 'Franklin, Tenn., Dept. Cumb'd' are places); bare state names ('Tenn.', 'Va.', 'W. Va.', 'Ky', 'Ark', 'Gulf', 'Miss')
# are left. Runs before the duplicate merges below, so rows that now agree collapse.
ARMY_KEY = {'potomac': 'Army of the Potomac', 'cumberland': 'Army of the Cumberland', 'cumbd': 'Army of the Cumberland',
            'cumberlaud': 'Army of the Cumberland', 'tennessee': 'Army of the Tennessee', 'tenn': 'Army of the Tennessee',
            'ohio': 'Army of the Ohio', 'james': 'Army of the James', 'shenandoah': 'Army of the Shenandoah',
            'virginia': 'Army of Virginia', 'va': 'Army of Virginia', 'kentucky': 'Army of Kentucky', 'ky': 'Army of Kentucky',
            'mississippi': 'Army of the Mississippi', 'miss': 'Army of the Mississippi', 'frontier': 'Army of the Frontier',
            'southwest missouri': 'Army of Southwest Missouri', 's w mo': 'Army of Southwest Missouri',
            'southwest mo': 'Army of Southwest Missouri', 'southeast missouri': 'Army of Southeast Missouri',
            's e mo': 'Army of Southeast Missouri', 'southeast mo': 'Army of Southeast Missouri',
            'west virginia': 'Army of West Virginia', 'w va': 'Army of West Virginia', 'west va': 'Army of West Virginia',
            'arkansas': 'Army of Arkansas', 'ark': 'Army of Arkansas', 'west': 'Army of the West', 'occupation': 'Army of Occupation',
            'northeast virginia': 'Army of Northeastern Virginia', 'northeastern virginia': 'Army of Northeastern Virginia',
            'n e va': 'Army of Northeastern Virginia', 'gulf': 'Army of the Gulf', 'georgia': 'Army of Georgia'}
ARMY_BARE = {'potomac', 'cumberland', 'cumbd', 'cumberlaud', 'tenn', 'ohio', 'james', 'shenandoah'}
ARMY_OTHER = {'yazoo exp': 'Yazoo Expedition', 'yazoo expedition': 'Yazoo Expedition', 'exp': 'Expedition', 'expedition': 'Expedition',
              's c exp': 'S.C. Expedition', 'new orleans exp': 'New Orleans Expedition', 'army': 'Army'}
ARMY_FIXED = {'ark exp': 'Arkansas Expedition', 'arkansas exp': 'Arkansas Expedition', 'arkansas expedition': 'Arkansas Expedition',
              'military division west mississippi': 'Military Division of West Mississippi',
              'military division of west mississippi': 'Military Division of West Mississippi',
              'm d w m': 'Military Division of West Mississippi',
              'military division mississippi': 'Military Division of the Mississippi',
              'military division of the mississippi': 'Military Division of the Mississippi'}
def _akey(s):
    s = s.replace('\u00b7', '').replace('- ', '').replace('-', '').replace('Array ', 'Army ')
    s = re.sub(r"(?i)^army(?=[A-Z])", 'Army ', s.strip())
    return ' '.join(re.sub(r"[^a-z' ]+", ' ', s.lower()).replace("'", '').split())
def _army_one(part, has_corps):
    k = _akey(part)
    if k in ARMY_FIXED: return ARMY_FIXED[k]
    m = re.fullmatch(r"(detachment|detach|det) army (?:of )?(?:the )?(.+)", k)
    if m and ARMY_KEY.get(m.group(2)) == 'Army of the Tennessee': return 'Detachment Army of the Tennessee'
    m = re.fullmatch(r"army (?:of )?(?:the )?(.+)", k)
    if m: return ARMY_KEY.get(m.group(1))
    if k in ARMY_BARE and (has_corps or k in ('potomac', 'cumbd')): return ARMY_KEY[k]
    return None
def canon_army(v, has_corps):
    s = v.strip().rstrip('.').strip()
    if not s: return v
    m = re.fullmatch(r"([A-Z][a-zA-Z]+(?:-[A-Z][a-z]+)?)\s*(?:'\s*s|s'|')\s+(.+)", s)   # "McDowell's Army N. E. Va", "Sturgis' Exp"
    if m:
        who = m.group(1).replace('Me-Dowell', 'McDowell').replace('Lyons', 'Lyon')
        who = who + ("'" if who.endswith('s') else "'s")
        rest = m.group(2).strip().rstrip('.')
        k = _akey(rest)
        tail = ARMY_OTHER.get(k) or _army_one(rest, True)
        return f'{who} {tail}' if tail else v
    parts = [p for p in re.split(r',?\s+and\s+', s) if p]
    if len(parts) > 1:
        out = [_army_one(p, True) for p in parts]
        return ' and '.join(out) if all(out) else v
    return _army_one(s, has_corps and not v.strip().endswith('.')) or v   # 'Tenn.' with a period is the place's state suffix
for r in T['unit_attachments']:
    if r.get('army'):
        c = canon_army(r['army'], bool(r.get('corps') or r.get('division') or r.get('brigade')))
        if c != r['army']: sample('R6.army_canonicalized', [r['army'], c], 60); r['army'] = c; log('R6.unit_attachments.army_canonicalized')
LOG['R6.unit_attachments.army_distinct_after'] = len({r['army'] for r in T['unit_attachments'] if r['army']})
ua_cols = [c for c in HEAD['unit_attachments'] if c not in ('sources', 'chunk')]
dedupe('unit_attachments', ua_cols, ('sources', 'chunk'))
ct_cols = [c for c in HEAD['command_troops'] if c not in ('sources', 'chunk')]
dedupe('command_troops', ct_cols, ('sources', 'chunk'))
# round 5: rows for the same resolved unit that differ only in the raw unit text are one roster entry
dedupe('command_troops', [c for c in ct_cols if c != 'unit_raw'], ('sources', 'chunk'), keyf=lambda r: () if r['unit_id'] else (r['unit_raw'],))

# ---- C3a (round 5) 'February 29' in a non-leap year -> February 28 (day precision kept) ----
import calendar as _cal
DATE_COLS = [('events', 'date_start', 'date_end'), ('unit_service', 'date_start', 'date_end'), ('movements', 'date_depart', 'date_arrive'),
             ('unit_attachments', 'date_from', 'date_to'), ('command_commanders', 'date_from', 'date_to'),
             ('command_troops', 'date_in', 'date_out'), ('naval_events', 'date_start', 'date_end')]
def _noleap(y): return y.isdigit() and not _cal.isleap(int(y))
for t, s_, e_ in DATE_COLS:
    for r in T[t]:
        for f in (s_, e_):
            v = r.get(f) or ''
            if v[4:10] == '-02-29' and _noleap(v[:4]): r[f] = v[:4] + '-02-28' + v[10:]; log(f'C.dates.feb29_clamped.{t}')
# unit_service rows whose 'February 14-29' range lost its end day (stored '1863-02' after a 'February ... 29' that was not a date,
# which reads as an end before the start) or whose start 'February 29-' fell back to the month
F29_END = re.compile(r'\bFeb(?:ruary|y)?\.?\s+\d{1,2}\s*-\s*29\b')
F29_START = re.compile(r'^\s*Feb(?:ruary|y)?\.?\s+29\b')
for r in T['unit_service']:
    a, b, raw = r['date_start'], r['date_end'], (r['date_raw'] or '') + ' ' + (r['text'] or '')
    if len(a) == 10 and a[5:7] == '02' and b == a[:7] and _noleap(a[:4]) and F29_END.search(raw):
        r['date_end'] = a[:4] + '-02-28'; log('C.dates.feb29_range_end_fixed.unit_service')
    if len(a) == 7 and a[5:7] == '02' and _noleap(a[:4]) and F29_START.match(r['date_raw'] or ''):
        r['date_start'] = a + '-28'; r['date_precision'] = 'day'; log('C.dates.feb29_range_start_fixed.unit_service')

# ---- C3 inverted date ranges ----
def fix_range(r, s, e, t):
    a, b = r.get(s) or '', r.get(e) or ''
    for f in (s, e):
        v = r.get(f) or ''
        if re.match(r'^19\d\d', v): r[f] = '18' + v[2:]; log(f'C.dates.19xx_fixed.{t}')
    a, b = r.get(s) or '', r.get(e) or ''
    if not a or not b: return
    n = min(len(a), len(b))
    if a[:n] <= b[:n]: return
    if len(a) >= 7 and len(b) >= 7 and a[:4] == b[:4] and int(a[5:7]) >= 11 and int(b[5:7]) <= 2:
        r[e] = str(int(b[:4]) + 1) + b[4:]; log(f'C.dates.year_wrap.{t}'); return
    sample(f'C.dates.end_blanked.{t}', [a, b, (r.get('name') or r.get('text') or r.get('command_path_raw') or r.get('unit_raw') or r.get('name_raw') or '')[:80]], 8)
    r[e] = ''; log(f'C.dates.end_blanked.{t}')
for t, s, e in [('events', 'date_start', 'date_end'), ('unit_service', 'date_start', 'date_end'), ('movements', 'date_depart', 'date_arrive'),
                ('unit_attachments', 'date_from', 'date_to'), ('command_commanders', 'date_from', 'date_to'),
                ('command_troops', 'date_in', 'date_out'), ('naval_events', 'date_start', 'date_end')]:
    for r in T[t]: fix_range(r, s, e, t)


# ---- C4 state suffixes ----
ST = {'va': 'VA', 'virginia': 'VA', 'wva': 'WV', 'westva': 'WV', 'westvirginia': 'WV', 'tenn': 'TN', 'tennessee': 'TN',
      'mo': 'MO', 'missouri': 'MO', 'ark': 'AR', 'arkansas': 'AR', 'miss': 'MS', 'mississippi': 'MS', 'la': 'LA', 'louisiana': 'LA',
      'ga': 'GA', 'georgia': 'GA', 'ky': 'KY', 'kentucky': 'KY', 'ala': 'AL', 'alabama': 'AL', 'nc': 'NC', 'sc': 'SC',
      'md': 'MD', 'maryland': 'MD', 'fla': 'FL', 'florida': 'FL', 'indt': 'OK', 'it': 'OK', 'cn': 'OK', 'cal': 'CA', 'cali': 'CA',
      'calif': 'CA', 'california': 'CA', 'kan': 'KS', 'kans': 'KS', 'kansas': 'KS', 'tex': 'TX', 'texas': 'TX', 'pa': 'PA',
      'penn': 'PA', 'penna': 'PA', 'nmex': 'NM', 'nm': 'NM', 'newmex': 'NM', 'nmext': 'NM', 'dak': 'ND', 'dakt': 'ND', 'dt': 'ND',
      'dakotater': 'ND', 'ohio': 'OH', 'colo': 'CO', 'colot': 'CO', 'ariz': 'AZ', 'arizona': 'AZ', 'arizt': 'AZ', 'neb': 'NE',
      'nebt': 'NE', 'minn': 'MN', 'dc': 'DC', 'nev': 'NV', 'nevt': 'NV', 'ind': 'IN', 'ore': 'OR', 'oregon': 'OR', 'oregont': 'OR',
      'oret': 'OR', 'idaho': 'ID', 'idahot': 'ID', 'utah': 'UT', 'utaht': 'UT', 'mont': 'MT', 'montt': 'MT', 'ill': 'IL', 'ills': 'IL',
      'washt': 'WA', 'ny': 'NY', 'nj': 'NJ', 'mass': 'MA', 'ri': 'RI', 'wis': 'WI', 'mich': 'MI', 'iowa': 'IA'}
CANON = {'nc': 'N.C.', 'sc': 'S.C.', 'dc': 'D.C.', 'wva': 'W. Va.', 'westva': 'W. Va.', 'indt': 'Ind. T.', 'dakt': 'Dak. T.',
         'it': 'I. T.', 'dt': 'D. T.', 'colot': 'Colo. T.', 'nebt': 'Neb. T.', 'nevt': 'Nev. T.', 'utaht': 'Utah T.', 'arizt': 'Ariz. T.',
         'idahot': 'Idaho T.', 'washt': 'Wash. T.', 'montt': 'Mont. T.', 'nmext': 'N. Mex. T.', 'nmex': 'N. Mex.', 'texas': 'Texas',
         'ohio': 'Ohio', 'kansas': 'Kansas', 'utah': 'Utah', 'arizona': 'Arizona', 'idaho': 'Idaho', 'iowa': 'Iowa', 'oregon': 'Oregon'}
WORDS = {'virginia', 'tennessee', 'missouri', 'arkansas', 'mississippi', 'louisiana', 'georgia', 'kentucky', 'alabama', 'maryland',
         'florida', 'california', 'kansas', 'texas', 'ohio', 'arizona', 'oregon', 'idaho', 'utah', 'iowa', 'westvirginia'}
def skey(tok): return re.sub(r'[^a-z]', '', tok.lower())
def sdisplay(tok):
    k = skey(tok)
    if k in CANON: return CANON[k]
    if k in WORDS: return tok.rstrip('.').strip()
    t = tok.strip()
    return t if t.endswith('.') else t + '.'
# round 4: one suffix form per state (Cali./Calif. -> Cal., N. M./New Mex. -> N. Mex., Dak. T./D. T. -> Dak., Texas -> Tex., ...).
# 'I. T.' is Idaho Territory on some rows: it becomes 'Ind. T.' only when the event's state is OK.
STATE_SUFFIX = {'VA': 'Va.', 'WV': 'W. Va.', 'TN': 'Tenn.', 'MO': 'Mo.', 'AR': 'Ark.', 'MS': 'Miss.', 'LA': 'La.', 'GA': 'Ga.', 'KY': 'Ky.',
                'AL': 'Ala.', 'NC': 'N.C.', 'SC': 'S.C.', 'MD': 'Md.', 'FL': 'Fla.', 'OK': 'Ind. T.', 'CA': 'Cal.', 'KS': 'Kan.',
                'TX': 'Tex.', 'PA': 'Pa.', 'NM': 'N. Mex.', 'ND': 'Dak.', 'OH': 'Ohio', 'CO': 'Colo.', 'AZ': 'Ariz.', 'NE': 'Neb.',
                'MN': 'Minn.', 'DC': 'D.C.', 'NV': 'Nev.', 'IN': 'Ind.', 'OR': 'Ore.', 'ID': 'Idaho', 'UT': 'Utah', 'MT': 'Mont.',
                'IL': 'Ill.', 'WA': 'Wash.', 'NY': 'N.Y.', 'NJ': 'N.J.', 'MA': 'Mass.', 'RI': 'R.I.', 'WI': 'Wis.', 'MI': 'Mich.',
                'IA': 'Iowa'}
def scanon(tok, state):
    k = skey(tok)
    if k == 'it' and state != 'OK': return sdisplay(tok)
    return STATE_SUFFIX.get(ST[k]) or sdisplay(tok)
SUF = re.compile(r'^(.*?),\s*([A-Za-z][A-Za-z. ]{0,14}?)\s*$')
def suffixes(name):
    """list of trailing state tokens (outermost last) and the stem"""
    toks = []; stem = name
    while True:
        m = SUF.match(stem)
        if not m or skey(m.group(2)) not in ST or len(toks) >= 3: break
        toks.insert(0, m.group(2)); stem = m.group(1)
    return stem, toks

MULTI_TYPES = {'raid', 'pursuit', 'campaign', 'expedition', 'operations', 'march', 'movement', 'scout', 'reconnaissance', 'other',
               'garrison', 'review', 'demonstration'}
MULTI_RE = re.compile(r"\b(to|from|and|between|via|into|through|toward|towards|across|up|down|in|raid|campaign|expedition|march|"
                      r"operations|pursuit|invasion)\b|-|&", re.I)
def single_place(e):
    """one-place combat event: one state code, combat class, no route/compound wording in the stem"""
    if ';' in (e['state'] or '') or e.get('event_class') != 'combat' or (e['event_type'] or '') in MULTI_TYPES: return False
    stem = suffixes(e['name'])[0]
    return not MULTI_RE.search(stem)
for e in T['events']:
    stem, toks = suffixes(e['name'])
    if not toks: continue
    newname = e['name']
    if len(toks) >= 2:
        if ST[skey(toks[0])] != ST[skey(toks[-1])]:
            log('C.event_name.double_state_collapsed_diff'); sample('C.event_name.double_state', [e['event_id'], e['name'], e['state']])
        else: log('C.event_name.double_state_collapsed_same')
    code = ST[skey(toks[0])]
    st_after = e['state'] or code
    newname = stem + ', ' + (sdisplay(toks[0]) if e['event_id'] in CURATED_NAME else scanon(toks[0], st_after))
    if newname != e['name']:
        if len(toks) >= 2: e['name_variants'] = ujoin(e['name_variants'], e['name'])
        elif skey(newname.rsplit(',', 1)[1]) != skey(toks[0]):   # a different form, not just spacing/periods
            e['name_variants'] = ujoin(e['name_variants'], e['name']); log('C.event_name.suffix_canonicalized')
            sample('C.event_name.suffix_canonicalized', [e['event_id'], e['name'], newname], 30)
        else: log('C.event_name.suffix_normalized')
        e['name'] = newname
    if not e['state']: e['state'] = code; e['state_inferred'] = 'name'; log('C.event_state.filled_from_name')
    elif code not in e['state'].split(';'):
        if single_place(e) and not (code == 'VA' and e['state'] == 'WV') and skey(toks[0]) != 'it' \
                and not (code == 'OK' and e['state'] not in ('KS', 'AR', 'MO', 'TX')):   # round 3: for a single-place event the name suffix wins
            sample('C.event_state.suffix_wins', [e['event_id'], e['name'], e['state'], code], 40)
            e['state'] = code; log('C.event_state.suffix_wins_single_place')
        else: log('C.event_state.name_suffix_disagrees'); sample('C.event_state.disagree', [e['event_id'], e['name'], e['state']])

# round 4: a state token anywhere in a stateless name (', Ky.)', ', Miss., via'): followed by punctuation or the end,
# so 'Mississippi River' does not count; filled only when every token names the same state
ANYST = re.compile(r'(?:,|\()\s*(W\. ?Va|Va|Tenn|Mo|Ark|Miss|La|Ga|Ky|Ala|N\. ?C|S\. ?C|Md|Fla|Ind\. ?T|Cal|Cali|Calif|Kans?|Tex|Pa|'
                   r'N\. ?Mex|N\. ?M|Dak|Colo|Ariz|Neb|Minn|D\. ?C|Nev|Ind|Ore|Mont|Ills?|Ohio|Texas|Kansas|Virginia|Tennessee|'
                   r'Missouri|Kentucky|Georgia|Alabama|Arkansas|Mississippi|Louisiana|Maryland|Florida|Utah|Idaho|Iowa)'
                   r'(?=\.?\s*(?:[),;]|$))')
for e in T['events']:
    if e['state']: continue
    codes = {ST.get(skey(t)) for t in ANYST.findall(e['name'])}
    if len(codes) == 1 and None not in codes:
        e['state'] = codes.pop(); e['state_inferred'] = 'name'; log('C.event_state.filled_from_token_in_name')
        sample('C.event_state.token_in_name', [e['event_id'], e['name'][:90], e['state']])

for l in T['locations']:
    m = re.search(r',\s*([A-Za-z][A-Za-z. ]{0,14}?)\s*$', l['name'])
    if not m: continue
    k = skey(m.group(1))
    code = ST.get(k) or ('WV' if k == 'w' and l['state'] in ('', 'VA', 'WV') else None)
    if not code or code == l['state']: continue
    if l['state']: log('C.location_state.overridden_from_name'); sample('C.location_state.override', [l['location_id'], l['name'], l['state'], code])
    else: log('C.location_state.filled_from_name')
    l['state'] = code; l['state_inferred'] = 'from_name'; state_changed.add(l['location_id'])
LOC = {l['location_id']: l for l in T['locations']}

# a location's state is trusted for this only if no other row with the same norm has as many mentions in
# another state (stray copies such as 'Mt. Jackson' PA beside the 40-mention VA row are skipped)
normst = collections.defaultdict(collections.Counter)
for l in T['locations']:
    if l['state']: normst[l['norm']][l['state']] += int(l['mentions'] or 0)
def loc_state_ok(l):
    c = normst.get(l['norm']) or {}
    mine = c.get(l['state'], 0)
    return all(n < mine for s, n in c.items() if s != l['state'])
for e in T['events']:
    if e['state']: continue
    ls = [LOC[x] for x in split(e['locations']) if x in LOC and LOC[x]['state']]
    if any(not loc_state_ok(l) for l in ls):
        log('C.event_state.skipped_ambiguous_location'); continue
    sts = {l['state'] for l in ls}
    if len(sts) == 1:
        s = sts.pop()
        if ';' not in s: e['state'] = s; e['state_inferred'] = 'location'; log('C.event_state.filled_from_locations')
if state_changed:
    n0 = len(T['geocodes'])
    T['geocodes'] = [g for g in T['geocodes'] if g['location_id'] not in state_changed]
    log('C.geocodes_removed_for_state_change', n0 - len(T['geocodes']))

# ---- C5 corps names ----
ROM = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX',
       'XX', 'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV']
ORDW = {w: i for i, w in enumerate(['', 'first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth',
        'eleventh', 'twelfth', 'thirteenth', 'fourteenth', 'fifteenth', 'sixteenth', 'seventeenth', 'eighteenth', 'nineteenth',
        'twentieth', 'twenty-first', 'twenty-second', 'twenty-third', 'twenty-fourth', 'twenty-fifth'])}
RNUM = {r: i for i, r in enumerate(ROM) if r}
CORPS_RE = re.compile(r"^\s*([0-9]{1,2}|[IVX]{1,6}|[A-Za-z-]+)\s*(?:st|nd|rd|th|d)?\.?\s*(?:Army\s+)?(?:Corps|Corp|Cores)\.?\s*"
                      r"(\((?:Old|New|old|new)\)|\(Seventh Army Corps\))?\s*\.?\s*$")
def canon_corps(v):
    s = v.strip()
    if re.fullmatch(r'(?i)cav\.?\s*corps\.?', s): return 'Cavalry Corps'
    if re.fullmatch(r'(?i)(res\.|reservo|renerve|re- serve)\s*corps\.?', s): return 'Reserve Corps'
    if re.fullmatch(r"(?i)corps\s+(de|d')\s*afri-?que", s): return 'Corps de Afrique'
    m = CORPS_RE.match(s)
    if not m: return v
    tok = m.group(1); n = None
    if tok.isdigit(): n = int(tok)
    elif tok in RNUM: n = RNUM[tok]
    elif tok.lower() in ORDW: n = ORDW[tok.lower()]
    if not n or n > 25: return v
    tail = m.group(2) or ''
    tail = ' (' + tail.strip('()').capitalize() + ')' if tail and 'Seventh' not in tail else ''
    return f'{ROM[n]} Corps{tail}'
for r in T['unit_attachments']:
    if r['corps']:
        c = canon_corps(r['corps'])
        if c != r['corps']: r['corps'] = c; log('C.corps_canonicalized')
LOG['C.corps_distinct_after'] = len({r['corps'] for r in T['unit_attachments'] if r['corps']})
dedupe('unit_attachments', ua_cols, ('sources', 'chunk'))

# ---- C6 command_commanders.command_id ----
ORD2 = {w: str(i) for w, i in ORDW.items() if w}
def ckey(s):
    s = (s or '').lower().replace('&', ' and ')
    s = re.sub(r"\barmy of the\b", ' ', s)
    for a, b in [(r'\bbrig\b\.?', 'brigade'), (r'\bdiv\b\.?', 'division'), (r'\bdist\b\.?', 'district'), (r'\bdept\b\.?', 'department'),
                 (r'\bcav\b\.?', 'cavalry'), (r'\bres\b\.?', 'reserve'), (r'\bmil\b\.?', 'military'), (r'\barty\b\.?', 'artillery')]:
        s = re.sub(a, b, s)
    s = re.sub(r'\b(\d+)(st|nd|rd|th|d)\b', r'\1', s)
    for w, n in sorted(ORD2.items(), key=lambda x: -len(x[0])): s = re.sub(r'\b' + w + r'\b', n, s)
    s = re.sub(r'\b([ivx]+)\s+(army\s+)?corps\b', lambda m: (str(RNUM[m.group(1).upper()]) if m.group(1).upper() in RNUM else m.group(1)) + ' corps', s)
    s = re.sub(r'\barmy\s+corps\b', 'corps', s)
    return ' '.join(re.sub(r'[^a-z0-9]+', ' ', s).split())
ck = collections.defaultdict(set)
for c in T['commands']: ck[ckey(c['name'])].add(c['command_id'])
for r in T['command_commanders']:
    if r['command_id'] or not r['command_raw']: continue
    hits = ck.get(ckey(r['command_raw'])) or set()
    if len(hits) == 1: r['command_id'] = next(iter(hits)); log('C.command_commanders.command_id_filled')
LOG['C.command_commanders.still_no_command_id'] = sum(1 for r in T['command_commanders'] if not r['command_id'])
dedupe('command_commanders', cc_cols, ('sources', 'chunk'), keyf=cc_extra)
# command_commanders: undated row absorbed into a dated row for the same command+person
dated = collections.defaultdict(list)
for r in T['command_commanders']:
    if r['command_id'] and r['person_id'] and (r['date_from'] or r['date_to']): dated[(r['command_id'], r['person_id'])].append(r)
out = []
for r in T['command_commanders']:
    k = (r['command_id'], r['person_id'])
    if r['command_id'] and r['person_id'] and not r['date_from'] and not r['date_to'] and dated.get(k):
        q = dated[k][0]; q['sources'] = srcjoin(q['sources'], r['sources']); log('C.command_commanders.undated_absorbed'); continue
    out.append(r)
T['command_commanders'] = out
# round 4: same command (or, with no command_id, same person) and identical dates: one row. Rows with no command_id merge only
# when one has no command_raw or both raw texts normalize the same; the row with a command_id / command_raw / longer name is kept.
def cc_merge_key(r): return (r['command_id'], r['person_id'], r['date_from'], r['date_to'])
grp = collections.defaultdict(list)
for i, r in enumerate(T['command_commanders']):
    if r['person_id'] and (r['date_from'] or r['date_to']): grp[cc_merge_key(r)].append(i)
cc_dead = set()
for k, idx in grp.items():
    if len(idx) < 2: continue
    rows = sorted((T['command_commanders'][i] for i in idx), key=lambda r: (-bool(r['command_raw']), -len(r['name_raw'] or '')))
    kept = []
    for r in rows:
        q = next((q for q in kept if k[0] or not r['command_raw'] or ckey(q['command_raw']) == ckey(r['command_raw'])), None)
        if q is None: kept.append(r); continue
        q['sources'] = srcjoin(q['sources'], r['sources']); q['chunk'] = srcjoin(q['chunk'], r['chunk'])
        for c in ('rank', 'command_raw'):
            if not q.get(c) and r.get(c): q[c] = r[c]
        if q.get('inferred') != r.get('inferred') and 'False' in (q.get('inferred'), r.get('inferred')): q['inferred'] = 'False'
        cc_dead.add(id(r)); log('C.command_commanders.same_dates_merged')
T['command_commanders'] = [r for r in T['command_commanders'] if id(r) not in cc_dead]

# R13 (round 13): garbled unit_attachments command fields. The DYER1 index and Part III histories sometimes run a date
# clause or the next assignment into a field ('to October, 1863, and Army of the Cumberland', '8 Corps Middle Dept. (July',
# '1863, Det'). Each of brigade..other_command is cut at the first date clause, loses parentheticals holding a year or an
# OCR note, a trailing company list and unbalanced parentheses; a field left with no letters, or only company letters / 'Det', is blanked.
# command_path_raw (the text as printed) is kept.
_R13_MON = r"(?:Jan(?:uary|y)?|Feb(?:ruary|y)?|March|Mar|April|Apr|May|June|July|Aug(?:ust)?|Sept(?:ember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?"
_R13_CUT = re.compile(r"[,;.]?\s*(?:\b(?:to|from|until|till)\s+" + _R13_MON + r"(?=\W|$)|\b" + _R13_MON + r"(?:\s*-\s*" + _R13_MON + r")?[,;]?\s+(?:\d{1,2},?\s+)?1[86]\d\d\b|(?<![\w'])1[86]\d\d\b)")
def r13_clean(v):
    s = re.sub(r"\s*\([^()]*(?:\b1[86]\d\d\b|OCR|\bCo\.?'?s?\b|\bCos\b)[^()]*\)", '', v)
    m = _R13_CUT.search(s)
    if m: s = s[:m.start()]
    s = re.sub(r"[,;]?\s*\b(?:Co\.?'?s?|Cos)\.?\s+[A-M1](?:\s*[,;.]\s*(?:and\s+)?[A-M1]\b)*\.?\)?\s*$", '', s)
    while s.count('(') > s.count(')'): s = s[:s.rfind('(')]
    while s.count(')') > s.count('('): i = s.find(')'); s = s[:i] + s[i + 1:]
    s = s.strip(' ,;:-')
    if not re.search(r'[A-Za-z]', s) or re.fullmatch(r'[A-M1](?:\s*[,;]\s*(?:and\s+)?[A-M1]\b)+\.?|Det\.?|and', s): s = ''
    return s
for r in T['unit_attachments']:
    for f in ('brigade', 'division', 'corps', 'army', 'department', 'district_or_post', 'other_command'):
        v = r.get(f) or ''
        if not v: continue
        c = r13_clean(v)
        if c != v: sample('R13.attachment_field_cleaned', [f, v, c], 80); r[f] = c; log('R13.unit_attachments.field_cleaned' if c else 'R13.unit_attachments.field_blanked')

# round 4: unit_attachments rows with the same (unit, brigade, division, corps, army, dates, detachment) from different bases
# (regimental index / history / troop table) -> one row; department/district/other must agree or be blank (blanks filled);
# basis and part become ';'-joined lists, sources/chunk merged.
grp = collections.defaultdict(list)
UA_KEY = ('unit_id', 'brigade', 'division', 'corps', 'army', 'date_from', 'date_to', 'detachment')
UA_SOFT = ('department', 'district_or_post', 'other_command')
for r in T['unit_attachments']: grp[tuple(r[c] for c in UA_KEY)].append(r)
ua_dead = set()
for k, rows in grp.items():
    if len(rows) < 2: continue
    kept = []
    for r in rows:
        q = next((q for q in kept if all(not q[c] or not r[c] or q[c] == r[c] for c in UA_SOFT)), None)
        if q is None: kept.append(r); continue
        for c in UA_SOFT:
            if not q[c] and r[c]: q[c] = r[c]
        for c in ('command_path_raw', 'date_precision'):
            if not q.get(c) and r.get(c): q[c] = r[c]
        q['basis'] = ujoin(q['basis'], r['basis'], sort=True); q['part'] = ujoin(q['part'], r['part'], sort=True)
        q['sources'] = srcjoin(q['sources'], r['sources']); q['chunk'] = srcjoin(q['chunk'], r['chunk'])
        ua_dead.add(id(r)); log('C.unit_attachments.cross_basis_merged')
T['unit_attachments'] = [r for r in T['unit_attachments'] if id(r) not in ua_dead]

# ---- C7 loss_records ----
NUM = ['killed', 'wounded', 'captured_missing', 'aggregate', 'officers_killed', 'enlisted_killed', 'disease', 'other_deaths',
       'died_as_prisoners', 'accident']
def ival(x):
    try: return int(str(x).replace(',', ''))
    except Exception: return None
def collapse_losses(tag='C'):
    LR = T['loss_records']
    bykey = collections.defaultdict(list)
    for i, r in enumerate(LR):
        r['_i'] = i
        if any(r[f] for f in NUM) and (r['event_id'] or r['unit_id'] or r['record_kind'] == 'state_summary'):
            bykey[(r['record_kind'], r['event_id'], r['unit_id'], r['state'] if r['record_kind'] == 'state_summary' else '')].append(r)
    dead = set()
    for k, rows in bykey.items():
        if len(rows) < 2: continue
        rows = sorted(rows, key=lambda r: (-sum(1 for f in NUM if r[f]), r['_i']))
        kept = []
        for r in rows:
            nz = {f: r[f] for f in NUM if r[f]}
            cands = [q for q in kept if all(q[f] == v for f, v in nz.items())]
            if len(cands) == 1 or (cands and all(sum(1 for f in NUM if q[f]) == len(nz) for q in cands)):
                q = cands[0]; q['sources'] = srcjoin(q['sources'], r['sources'])
                for f in ['date_raw', 'location_raw', 'state']:
                    if not q.get(f) and r.get(f): q[f] = r[f]
                dead.add(r['_i']); log(f'{tag}.loss_records.dup_collapsed')
            else: kept.append(r)
    LR = [r for r in LR if r['_i'] not in dead]
    T['loss_records'] = LR
# round 5: Part I state table (DYER1 p8-9: killed, disease, prisoners, accident, other causes, total). other_deaths held the sum of
# the last three columns; it becomes the printed 'other causes' figure, checked against the five other numbers of the raw line.
# The 'tabletemp' extraction prefix is stripped from raw.
NUMTOK = re.compile(r'(?<![\w,])(\d{1,3}(?:,\d{3})+|\d+|\.{3,})(?![\w,])')
def tokval(x): return None if x.startswith('.') else int(x.replace(',', ''))
for r in T['loss_records']:
    if r['record_kind'] != 'state_summary': continue
    if (r['raw'] or '').startswith('tabletemp'): r['raw'] = r['raw'][len('tabletemp'):]; log('C.loss_records.tabletemp_prefix_stripped')
    toks = NUMTOK.findall(re.sub(r'^\D*?(?=\d|\.{3})', '', r['raw'] or '', count=1))
    if len(toks) != 6: continue
    k, d, p_, a, o, t = (tokval(x) for x in toks)
    if (ival(r['killed']), ival(r['disease']), ival(r['died_as_prisoners']), ival(r['accident']), ival(r['aggregate'])) != (k, d, p_, a, t): continue
    if ival(r['other_deaths']) == o or (o is None and not r['other_deaths']): continue
    if ival(r['other_deaths']) != sum(x or 0 for x in (p_, a, o)): log('C.loss_records.state_other_deaths_unexpected'); continue
    sample('C.loss_records.state_other_deaths', [r['row_id'], r['state'], r['other_deaths'], o], 60)
    r['other_deaths'] = '' if o is None else str(o); log('C.loss_records.state_other_deaths_from_printed_column')
# round 5: Dyer's editor correction '[Actual total--Ed.] N' / '{Actual--Ed.} N' is the figure kept, on every record that carries it:
# aggregate (killed for the 50-killed list, whose total is the killed figure); flag editor_actual_total is set below.
ACTUAL_RE = re.compile(r'[\[{(]\s*Actual(?:\s+total)?\s*-+\s*Ed\.?\s*[\]})]\s*(?:(?:\.{2,}|-{2,})\s*)*([\d,]+)', re.I)
def actual_total(raw):
    vals = {int(x.replace(',', '')) for x in ACTUAL_RE.findall(raw or '')}
    return vals.pop() if len(vals) == 1 else None
for r in T['loss_records']:
    n = actual_total(r['raw'])
    if n is None: continue
    f = 'killed' if r['record_kind'] == 'regiments_50_killed' else 'aggregate'
    if ival(r[f]) != n:
        sample('C.loss_records.actual_total_applied', [r['row_id'], r['record_kind'], f, r[f], n]); r[f] = str(n); log('C.loss_records.actual_total_applied')
collapse_losses()
LR = T['loss_records']
FORM = {'event_losses': (['killed', 'wounded', 'captured_missing'], 'aggregate'),
        'unit_total_losses': (['killed', 'disease', 'other_deaths'], 'aggregate'),
        'state_summary': (['killed', 'disease', 'other_deaths', 'died_as_prisoners', 'accident'], 'aggregate'),   # round 5: + prisoners, accident
        'regiments_50_killed': (['officers_killed', 'enlisted_killed'], 'killed')}
for r in LR:
    fl = []
    fm = FORM.get(r['record_kind'])
    if fm:
        comps = [ival(r[f]) for f in fm[0]]; tot = ival(r[fm[1]])
        if tot is not None and sum(c is not None for c in comps) >= 2 and sum(c or 0 for c in comps) != tot: fl.append('sum_mismatch')
    if re.search(r'actual(?:\s+tot\w*)?\s*-+\s*ed\b', r['raw'] or '', re.I): fl.append('editor_actual_total')   # round 5: also '{Actual--Ed.}'
    r['flag'] = ';'.join(fl)
    for f in fl: log(f'C.loss_records.flag.{f}')
T['loss_records'] = LR

# ---- C8 service_type from linked battle/siege ----
for r in T['unit_service']:
    if r['service_type'] == 'skirmish' and r['event_id'] in EV and not re.search(r'skirmish', r['text'] or '', re.I):
        et = EV[r['event_id']]['event_type']
        if et in ('battle', 'siege'): r['service_type'] = et; log(f'C.unit_service.service_type_from_event.{et}')

# =====================================================================================
# D. deterministic fixes (audit round 3)
# =====================================================================================
import datetime, calendar
# ---- R5a (round 5) OCR-split words rejoined in event and place names ('Ream's Statio n', 'Scouting on the Rappahann ock',
# 'Brash ear City'): '<Word> <frag>' is joined when the joined word occurs in the location-name vocabulary (mention-weighted, >= 2)
# more often than either piece and the fragment is not a short function word. Old names go to name_variants / variants.
# A renamed location that now equals another location (same norm and state) is folded into it.
def apply_loc_map(m, tag):
    """fold locations a -> b (both existing) in every referencing table"""
    if not m: return
    for a, b in m.items():
        A, B = LOC[a], LOC[b]
        B['variants'] = ujoin(B['variants'], A['name'], A['variants']); B['sources'] = srcjoin(B['sources'], A['sources'])
        B['mentions'] = str(int(B['mentions'] or 0) + int(A['mentions'] or 0))
        for f in ['county', 'loc_type']:
            if not B.get(f) and A.get(f): B[f] = A[f]
        log(f'{tag}.location_folded')
    def one(x): return m.get(x, x)
    def many(v): return ';'.join(dict.fromkeys(one(x) for x in split(v)))
    for e in T['events']: e['locations'] = many(e['locations'])
    for eid in CUR_LOCS: CUR_LOCS[eid] = many(CUR_LOCS[eid])
    for r in T['unit_service']:
        r['location_ids'] = many(r['location_ids'])
        if r.get('_curloc') is not None: r['_curloc'] = many(r['_curloc'])
    for r in T['naval_events']: r['location_ids'] = many(r['location_ids'])
    for r in T['movements']:
        r['from_location_id'] = one(r['from_location_id']); r['to_location_id'] = one(r['to_location_id']); r['via_location_ids'] = many(r['via_location_ids'])
    for r in T['crosswalk']:
        if r['table'] == 'location': r['canonical_id'] = one(r['canonical_id'])
    T['geocodes'] = [g for g in T['geocodes'] if g['location_id'] not in m]
    T['locations'] = [l for l in T['locations'] if l['location_id'] not in m]
    for a in m: del LOC[a]
VOC = collections.Counter()
for l in T['locations']:
    for w in re.findall(r"[A-Za-z][A-Za-z']*", l['name']): VOC[w.lower()] += int(l['mentions'] or 1)
OCR_STOP = {'and', 'of', 'at', 'to', 'on', 'in', 'the', 'near', 'from', 'by', 'or', 'via', 'for', 'a', 'an', 'de', 'la', 'le', 'du', 'des',
            'st', 'mt', 'ft', 'co', 'is', 'as', 'it', 'be', 'up', 'no', 'cos', 'old', 'new'}
OCR_RX = re.compile(r"\b([A-Za-z][A-Za-z']*) ([a-z]{1,5})\b")
OCR_PAIRS = []
def ocr_join(n):
    def rep(m):
        a, b = m.group(1), m.group(2); j = (a + b).lower()
        if b in OCR_STOP or VOC.get(j, 0) < 2 or VOC.get(b, 0) >= VOC[j] or VOC.get(a.lower(), 0) >= VOC[j]: return m.group(0)
        OCR_PAIRS.append((a, b)); return a + b
    return OCR_RX.sub(rep, n or '')
for e in T['events']:
    if e['event_id'] in CURATED_NAME: continue
    n = ocr_join(e['name'])
    if n != e['name']:
        sample('R5.ocr_join.event', [e['event_id'], e['name'], n]); e['name_variants'] = ujoin(e['name_variants'], e['name']); e['name'] = n
        log('R5.ocr_join.event_name')
for l in T['locations']:
    OCR_PAIRS.clear(); n = ocr_join(l['name'])
    if n != l['name']:
        sample('R5.ocr_join.location', [l['location_id'], l['name'], n]); l['variants'] = ujoin(l['variants'], l['name']); l['name'] = n
        for a, b in OCR_PAIRS:
            ka = re.sub(r'[^a-z0-9]', '', a.lower())
            l['norm'] = re.sub(r'\b' + re.escape(ka) + ' ' + re.escape(b) + r'\b', ka + b, l.get('norm') or '')
        log('R5.ocr_join.location_name')
        twin = [x for x in T['locations'] if x is not l and x['norm'] == l['norm'] and x['state'] == l['state']]
        if len(twin) == 1: l['_fold_into'] = twin[0]['location_id']
fold = {l['location_id']: l.pop('_fold_into') for l in T['locations'] if l.get('_fold_into')}
apply_loc_map(fold, 'R5.ocr_join')

# ---- D1 event-name normalizer ----
TYPE_ANY = re.compile(r"\b(skirmish\w*|actions?|affairs?|engage\w*|battles?|combats?|expedition\w*|scout\w*|operat\w*|reconn?[ao]iss?ance\w*|"
                      r"occup\w*|captur\w*|pursu\w*|sieges?|raids?|attack\w*|assault\w*|campaign\w*|march\w*|seiz\w*|evacuat\w*|"
                      r"demonstrat\w*|bombard\w*|surrender\w*|movements?|moved?|destr\w*|abandon\w*|retreat\w*|advance\w*|defen[cs]e\w*|"
                      r"passage|burn\w*|garrison\w*|duty|review\w*|accident|fight\w*|picket\w*|guard\w*|cover\w*|invasion|mutiny|"
                      r"explosion|massacre|ambush\w*|repuls\w*|landing|crossing|return\w*|withdraw\w*|transfer\w*|embark\w*|"
                      r"evacuation|expulsion|investment|relief|defeat|victory|occupied|siege|reconnoitr\w*|sortie|foray|"
                      r"encounter|fired|firing|shelled|shelling|wreck\w*|destruction|seizure|disaster|massacre|demonstration)\b", re.I)
PREFIX_TYPES = {'skirmish', 'action', 'affair', 'engagement', 'battle', 'assault', 'capture', 'seizure', 'siege', 'bombardment',
                'occupation', 'evacuation', 'affairs', 'battles', 'engagements'}
OF_TYPES = {'battle', 'battles', 'capture', 'seizure', 'siege', 'bombardment', 'occupation', 'evacuation', 'surrender', 'destruction',
            'abandonment'}
LEAD_WORDS = {'Skirmish': 'skirmish', 'Skirmishes': 'skirmishes', 'Action': 'action', 'Actions': 'actions', 'Affair': 'affair',
              'Affairs': 'affairs', 'Engagement': 'engagement', 'Engagements': 'engagements', 'Combat': 'combat', 'Combats': 'combats',
              'Attack': 'attack', 'Attacks': 'attacks', 'Assault': 'assault', 'Assaults': 'assaults', 'Battle': 'battle',
              'Battles': 'battles', 'Siege': 'siege', 'Capture': 'capture', 'Seizure': 'seizure',
              'Occupation': 'occupation', 'Evacuation': 'evacuation', 'Bombardment': 'bombardment', 'Surrender': 'surrender',
              'Destruction': 'destruction', 'Abandonment': 'abandonment'}
PLACEWORDS = {'Creek', 'Mountain', 'Mountains', 'Run', 'Ridge', 'Hill', 'Hills', 'Ground', 'Station', 'House', 'Gap', 'Point', 'Mills',
              'Mill', 'Lake', 'River', 'Island', 'Field', 'Branch', 'Spring', 'Springs', 'Grove', 'Church', 'Bluff', 'Bridge', 'Hollow',
              'Cross', 'Roads', 'Ford', 'Plains', 'Prairie'}
PREPS = {'at', 'of', 'near', 'on', 'in', 'about', 'around', 'from', 'to', 'with', 'and', 'against', 'before', 'between', 'along'}
BAD_FIRST = {'Before', 'In', 'On', 'At', 'To', 'From', 'About', 'Around', 'Between', 'Toward', 'Towards', 'Via', 'Along', 'Across',
             'Beyond', 'Below', 'Above', 'Opposite', 'Union', 'Engaged', 'With', 'The', 'Unidentified', 'Unknown', 'General', 'Gen',
             'Gen.', 'Lost', 'Left', 'Reached', 'Arrived', 'Company', 'Companies', 'Detachment', 'Detachments', 'Regiment', 'Co.'}
LOWER_OK = {'of', 'the', 'and', 'de', 'la', 'le', 'du', 'des', 'near'}
IN_RE = re.compile(r'\b(County|Counties|Parish|Territory|Country|Region|District)$|^(Western|Eastern|Northern|Southern|Central)\b')
def tdisp(t): return t[:1].upper() + t[1:]
def placelike(x):
    if not x or not x[0].isupper() or len(x) > 70 or re.search(r'["\[\]{}?;:]|--', x): return False
    words = re.findall(r"[A-Za-z][A-Za-z'.]*", x)
    if not words or words[0] in BAD_FIRST: return False
    return all(w[0].isupper() or w in LOWER_OK or skey(w) in ST for w in words)
def norm_event_name(e):
    n, t = e['name'], (e['event_type'] or '').lower()
    m = re.match(r'^(Battles?) at (.+)$', n)
    if m and t in ('battle', 'battles'): return f'{m.group(1)} of {m.group(2)}', 'battle_at_to_of'
    m = re.match(r'^(Skirmish(?:es)?) of (.+)$', n)
    if m: return f'{m.group(1)} at {m.group(2)}', 'skirmish_of_to_at'
    m = re.match(r'^Near (.+)$', n)
    if m:
        if t in PREFIX_TYPES and placelike(m.group(1)) and not TYPE_ANY.search(m.group(1)): return f'{tdisp(t)} near {m.group(1)}', 'near_prefixed'
        return n, None
    m = re.match(r"^([A-Z][a-z]+)(,?)\s+(\S+)(.*)$", n)
    if m and m.group(1) in LEAD_WORDS:
        w, comma, nxt, rest = m.group(1), m.group(2), m.group(3), m.group(4)
        if nxt.lower() in PREPS:
            if comma and nxt.islower(): return f'{w} {nxt}{rest}', 'type_comma_dropped'
            return n, None
        if not nxt[:1].isupper() or (not comma and nxt.rstrip(',.') in PLACEWORDS): return n, None
        place = nxt + rest
        if not placelike(place) and not comma: return n, None
        prep = 'of' if LEAD_WORDS[w] in OF_TYPES else ('in' if IN_RE.search(suffixes(place)[0]) else 'at')
        return f'{w} {prep} {place}', 'type_place_prep_inserted'
    if t in PREFIX_TYPES and placelike(n) and not TYPE_ANY.search(n) and not re.match(r'Re(?:captur|occup)', n):   # round 6
        prep = 'of' if t in OF_TYPES else ('in' if IN_RE.search(suffixes(n)[0]) else 'at')
        return f'{tdisp(t)} {prep} {n}', 'type_word_prefixed'
    return n, None
for e in T['events']:
    if e['event_id'] in CURATED_NAME: continue
    new, why = norm_event_name(e)
    if why and new != e['name']:
        sample(f'D.event_name.{why}', [e['event_id'], e['event_type'], e['name'], new], 40)
        e['name_variants'] = ujoin(e['name_variants'], e['name']); e['name'] = new; log(f'D.event_name.{why}')
# ---- R6a (round 6) event-name repairs, after D1 and before the 'X Fort' inversion and the name+date duplicate merge. Old name -> name_variants. These also reach curated
# names (event_fixes name), whose wording is otherwise kept: the curated forms carry the same index artefacts (counted '.curated').
#  - two stacked type words: 'Capture at Recapture, Fort Pike, La.' / 'Occupation of Reoccupation of X' / 'Capture of Recapture X' ->
#    'Recapture of X'; 'Reoccupation at X' -> 'Reoccupation of X'.
#  - reversed 'Battles Seven days before Richmond' / 'Battles of the seven days before Richmond' -> 'Seven Days Battles before Richmond'.
#  - '<Type> <Place>' / '<Type>, <Place>' with no preposition, for the non-combat type words D1 does not handle (Scout(s), Operations,
#    Expedition(s), Reconnaissance(s), Raid(s), Demonstration(s), Recapture, Reoccupation) and for combat words whose next word is a
#    place word ('Skirmish Spring Creek'; D1 leaves those for 'Battle Creek'): 'at' ('in' for counties/regions; 'on' for a river,
#    railroad, road or pike after a non-combat word; 'of' for capture-like words). 'Battle(s)' + place word is a place name and is
#    left. A capitalised preposition after the type word is lowered ('Skirmish Near X', 'Expedition To X'). 'Pursuit X' is left
#    ('Pursuit Poindexter' names a person).
#  - date phrases in the name go to date_raw: a parenthetical date ('(July 4-28, 1862)', '(1863)') anywhere, and a trailing one
#    (', May 27, and duty there', ', 1864', ' June 22-28') unless it follows 'till', 'until', 'to', 'from' or 'and'.
R6_STACK = re.compile(r"^(?:Capture|Occupation|Action|Skirmish|Affair|Seizure)\s+(?:at|of)\s+(Recapture|Reoccupation|Re-occupation)"
                      r"(?:\s*,\s*|\s+(?:of|at)\s+|\s+)(.+)$")
R6_RE_AT = re.compile(r"^(Recapture|Reoccupation)\s+at\s+(.+)$")
R6_SEVEN = re.compile(r"^Battles,?\s+(?:of\s+the\s+)?Seven\s+[Dd]ays,?\s+(before|near|around)\s+Richmond\b(.*)$")
R6_LEAD = dict(LEAD_WORDS, **{'Scout': 'scout', 'Scouts': 'scouts', 'Operations': 'operations', 'Expedition': 'expedition',
                              'Expeditions': 'expeditions', 'Reconnaissance': 'reconnaissance', 'Reconnaissances': 'reconnaissances',
                              'Raid': 'raid', 'Raids': 'raids', 'Demonstration': 'demonstration', 'Demonstrations': 'demonstrations',
                              'Recapture': 'recapture', 'Reoccupation': 'reoccupation'})
R6_NONCOMBAT = {'scout', 'scouts', 'operations', 'expedition', 'expeditions', 'reconnaissance', 'reconnaissances', 'raid', 'raids',
                'demonstration', 'demonstrations'}
R6_OF = OF_TYPES | {'recapture', 'reoccupation'}
R6_ON = re.compile(r"\b(River|R\.\s*R\.?|Railroad|Road|Pike)$")
R6_REGION = re.compile(r"(?:South|North)(?:west|east)ern\b|[NSEW]\.\s+[A-Z]")   # 'Southwestern Miss. and ...', 'N. Ala. and E. Tenn.'
R6_PREP_CAP = {'Near', 'To', 'From', 'At', 'Of', 'In', 'On', 'About', 'Around', 'Against', 'Toward', 'Towards', 'Up', 'Down', 'Into'}
def r6_prep(n):
    m = re.match(r"^([A-Z][a-z]+)(,?)\s+(\S+)(.*)$", n)
    if not m or m.group(1) not in R6_LEAD: return None
    w, comma, nxt, rest = m.groups()
    lw = R6_LEAD[w]
    if not comma and nxt in R6_PREP_CAP and rest.strip(): return f'{w} {nxt.lower()}{rest}'
    if nxt.lower() in PREPS or not nxt[:1].isupper(): return None
    if lw not in R6_NONCOMBAT and lw not in ('recapture', 'reoccupation'):
        # D1 handled the combat words; only the place-word case it skips, and never 'Battle(s) <place word>' (Battle Creek)
        if comma or nxt.rstrip(',.') not in PLACEWORDS or w in ('Battle', 'Battles'): return None
        if not rest.strip() or not rest.lstrip()[:1].isupper() and not rest.startswith(','): return None
    place = nxt + rest
    stem = suffixes(place)[0]
    if not stem.strip() or skey(stem) in ST or not placelike(place) or TYPE_ANY.search(stem): return None
    if lw in R6_OF: prep = 'of'
    elif IN_RE.search(stem) or R6_REGION.match(stem): prep = 'in'
    elif lw in R6_NONCOMBAT and R6_ON.search(stem): prep = 'on'
    else: prep = 'at'
    return f'{w} {prep} {place}'
R6_MON = r"(?:Jan(?:uary|y)?|Feb(?:ruary|y)?|Mch|March|Mar|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sept?(?:ember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?"
R6_DP = r"(?:" + R6_MON + r"\s+\d{1,2}(?:\s*-\s*(?:" + R6_MON + r"\s+)?\d{1,2})?(?:,?\s+18[56]\d)?|" + R6_MON + r",?\s+18[56]\d|18[56]\d)"
R6_DR = R6_DP + r"(?:\s*-\s*" + R6_DP + r")?"
R6_PAREN = re.compile(r"\s*\(\s*(" + R6_DR + r")\s*\)")
R6_TRAIL = re.compile(r",?\s+(" + R6_DR + r")(?:,?\s+and\s+duty\s+there)?\s*$")
R6_NO_STRIP_BEFORE = {'till', 'until', 'to', 'from', 'and', 'since', 'during', 'by', 'before', 'after', 'about'}
def r6_dates(n):
    """(new name, [date phrases]) with date phrases moved out of the name"""
    stem, toks = suffixes(n)
    found = []
    def par(m): found.append(m.group(1)); return ''
    s = R6_PAREN.sub(par, stem)
    m = R6_TRAIL.search(s)
    if m and m.start() > 0:
        before = s[:m.start()].rstrip(' ,').split()
        if before and before[-1].lower() not in R6_NO_STRIP_BEFORE and len(' '.join(before)) >= 4:
            found.append(m.group(1)); s = s[:m.start()]
    if not found: return n, []
    s = s.rstrip(' ,')
    new = s + (', ' + ', '.join(toks) if toks else '')
    s2, t2 = suffixes(new)
    if len(t2) >= 2 and len({ST[skey(t)] for t in t2}) == 1: new = s2 + ', ' + STATE_SUFFIX.get(ST[skey(t2[0])], sdisplay(t2[0]))
    return new, found
def r6_rename(e, new, why):
    if not new or new == e['name']: return
    cur = '.curated' if e['event_id'] in CURATED_NAME else ''
    sample(f'R6.event_name.{why}', [e['event_id'], e['event_type'], e['name'], new], 60)
    # a curated name is set back to its curated value on every run (B3 then files the repaired name as a variant): file it now
    e['name_variants'] = ujoin(e['name_variants'], e['name'], new if cur else ''); e['name'] = new; log(f'R6.event_name.{why}{cur}')
for e in T['events']:
    m = R6_STACK.match(e['name'])
    if m:
        r6_rename(e, f"{m.group(1).replace('Re-occupation', 'Reoccupation')} of {m.group(2).lstrip(', ')}", 'stacked_type_words')
    m = R6_RE_AT.match(e['name'])
    if m: r6_rename(e, f'{m.group(1)} of {m.group(2)}', 'recapture_at_to_of')
    m = R6_SEVEN.match(e['name'])
    if m: r6_rename(e, f'Seven Days Battles {m.group(1)} Richmond{m.group(2)}', 'seven_days_reversed')
    r6_rename(e, r6_prep(e['name']), 'type_place_prep_inserted')
    if e['event_id'] in CURATED_NAME:     # D1 skips curated names: give them its preposition insertion only
        n1, w1 = norm_event_name(e)
        if w1 in ('type_place_prep_inserted', 'type_comma_dropped'): r6_rename(e, n1, 'type_place_prep_inserted')
    new, found = r6_dates(e['name'])
    if found:
        dr = e.get('date_raw') or ''
        for ph in found:
            if re.sub(r'[^a-z0-9]+', '', ph.lower()) not in re.sub(r'[^a-z0-9]+', '', dr.lower()): dr = (dr + '; ' if dr else '') + ph
        e['date_raw'] = dr
        r6_rename(e, new, 'date_phrase_moved_to_date_raw')

# round 4: 'of|at X Fort' -> 'of|at Fort X' (the DYER2 index inversion 'Taylor, Fort' undone wrongly); real names such as
# 'Spanish Fort', 'Cedar Fort', "Brent's Old Fort" and possessives are left. Archaic spellings modernised. Old name -> name_variants.
FORT_RE = re.compile(r"\b(of|at|near|to|on|from|against)\s+((?:St\.\s+)?[A-Z][a-z]+)\s+Fort\b(?=\s*(?:,|$|\)|and\b))")
FORT_KEEP = {'Old', 'Cedar', 'Spanish', 'Rocky', 'Cottonwood', 'Stone', 'Little', 'Big', 'New', 'Upper', 'Lower', 'Mud', 'Star', 'Sand'}
SPELL = [(re.compile(r'\bReconnoiss?ance'), 'Reconnaissance'), (re.compile(r'\breconnoiss?ance'), 'reconnaissance'),
         (re.compile(r'\bSumpter\b'), 'Sumter')]
for e in T['events']:
    if e['event_id'] in CURATED_NAME: continue
    n = e['name']
    m = FORT_RE.search(n)
    if m and m.group(2).split()[-1] not in FORT_KEEP:
        n = n[:m.start()] + f'{m.group(1)} Fort {m.group(2)}' + n[m.end():]; log('D.event_name.fort_inverted')
    for rx, w in SPELL:
        n2 = rx.sub(w, n)
        if n2 != n: n = n2; log('D.event_name.spelling_modernised')
    if n != e['name']:
        sample('D.event_name.fort_or_spelling', [e['event_id'], e['name'], n], 40)
        e['name_variants'] = ujoin(e['name_variants'], e['name']); e['name'] = n

# ---- date helpers ----
def drange(s):
    """(first day, last day) covered by an ISO date of any precision, or None"""
    s = (s or '').strip()
    try:
        if len(s) >= 10: d = datetime.date.fromisoformat(s[:10]); return d, d
        if len(s) == 7:
            y, m = int(s[:4]), int(s[5:7]); return datetime.date(y, m, 1), datetime.date(y, m, calendar.monthrange(y, m)[1])
        if len(s) == 4: y = int(s); return datetime.date(y, 1, 1), datetime.date(y, 12, 31)
    except Exception: return None
    return None
def interval(a, b):
    ra, rb = drange(a), drange(b)
    if not ra: return None
    return ra[0], (rb[1] if rb and rb[1] >= ra[0] else ra[1])
def nname(s): return re.sub(r'[^a-z0-9]+', '', (s or '').lower())

R5_TYPEW = (r"(?:Skirmish(?:es)?|Actions?|Affairs?|Engagements?|Battles?|Combats?|Attacks?|Assaults?|Sieges?|Captures?|Seizure|"
            r"Occupation|Evacuation|Bombardment|Surrender|Destruction|Expeditions?|Scouts?|Scouting|Reconnaissances?|Reconnoitering|"
            r"Operations|Pursuit|Raids?|Defen[cs]e|Demonstrations?|March|Movement|Advance|Retreat)")
R5_PFX = re.compile(r"^" + R5_TYPEW + r"(?:\s+(?:at|of|near|on|in|about|upon|against|to|from|into|toward|towards|around))?\s+(?:the\s+)?(.+)$")
R5_BARE = re.compile(r"^" + R5_TYPEW + r"\b")
R5_MULTI = re.compile(r"\band\b|&|\bto\b|\bthence\b|\bvia\b")
def r5_place(name):
    """(token, rest-after-prefix) for the first place in an event name; ('', '') when there is none"""
    stem = suffixes(name)[0]
    m = R5_PFX.match(stem)
    s = m.group(1) if m else stem
    if not m and R5_BARE.match(stem): return '', ''
    while m:                       # stacked prefixes: 'Skirmish at Defence of Springfield'
        m = R5_PFX.match(s)
        if m: s = m.group(1)
    first = re.split(r',|\band\b|&|;|\(', s)[0]
    return nname(first), s

# ---- R6b (round 6) stateless events: the state of same-place events nearby. An event with no state takes the one state of the events
# with the same place token (r5_place below: type prefix and state suffix removed, first place) whose dates are within 30 days of its
# own, when they all agree and the place name is never printed in another state (any date: 'Paris April 14' among Snicker's Ferry
# and Front Royal is Paris, Va., while the only Part II Paris near that date is Paris, Ky.). Only states printed with a name count (state_inferred '' or 'name'; fills never chain) and the place must
# be a proper name ('Attacks on the lines', 'Pursuit of Price', 'Operations against Forest' are left); the state must be in its campaign's states
# (when it has a campaign). state_inferred = 'context'; the canonical suffix is appended to a name that carries no state token
# (old name -> name_variants). Curated states are never touched. Before the D2 / R5b merges, so a second run sees the same names.
CAMP_ST = {c['campaign_id']: set(split((c.get('states') or '').replace(',', ';'))) for c in T['campaigns']}
r6_ix = collections.defaultdict(list)
for e in T['events']:
    if e['state'] and ';' not in e['state'] and (e.get('state_inferred') or '') in ('', 'name'):   # printed states only, never inferred ones
        t_ = r5_place(e['name'])[0]
        if len(t_) >= 4: r6_ix[t_].append((e['state'], interval(e['date_start'], e['date_end']), e['event_id']))
R6_PERSON_PFX = re.compile(r"^(?:Pursuit\s+of|Operations\s+against|Expedition\s+against|Attacks?\s+on\s+the)\b")
CUR_STATE_IDS = {eres(r.get('event_id', '').strip(), persist=False) for r in CR('event_fixes') or [] if (r.get('field') or '').strip() == 'state'}
for e in T['events']:
    if e['state'] or e['event_id'] in CUR_STATE_IDS: continue
    tok, rest_ = r5_place(e['name'])
    ia = interval(e['date_start'], e['date_end'])
    if len(tok) < 4 or not ia or not rest_[:1].isupper() or R6_PERSON_PFX.match(e['name']): continue   # a proper place, not a person
    sts = {}
    for st_, ib, qid in r6_ix.get(tok, ()):
        if not ib or qid == e['event_id']: continue
        if max(0, (ia[0] - ib[1]).days, (ib[0] - ia[1]).days) <= 30: sts.setdefault(st_, qid)
    if not sts: continue
    if len({x[0] for x in r6_ix.get(tok, ())}) > 1:   # the place name is printed in two states at some date (Paris, Ky. / Va.)
        log('R6.state_fill.skipped_place_name_in_several_states'); sample('R6.state_fill.place_in_several_states', [e['event_id'], e['name'], sorted({x[0] for x in r6_ix[tok]})], 40); continue
    if len(sts) > 1: log('R6.state_fill.skipped_several_states'); sample('R6.state_fill.several', [e['event_id'], e['name'], sorted(sts)], 40); continue
    st_ = next(iter(sts))
    cs = CAMP_ST.get(e.get('campaign_id') or '') or set()
    if cs and st_ not in cs: log('R6.state_fill.skipped_outside_campaign'); sample('R6.state_fill.outside_campaign', [e['event_id'], e['name'], st_, e['campaign_id']], 40); continue
    e['state'] = st_; e['state_inferred'] = 'context'; log('R6.state_fill.filled')
    new = e['name']
    if not suffixes(new)[1] and not ANYST.search(new) and st_ in STATE_SUFFIX: new = f"{new.rstrip(' ,')}, {STATE_SUFFIX[st_]}"
    sample('R6.state_fill.filled', [e['event_id'], e['name'], st_, sts[st_], new], 60)
    if new != e['name']: e['name_variants'] = ujoin(e['name_variants'], e['name']); e['name'] = new; log('R6.state_fill.suffix_appended')

# ---- D2 exact duplicate events: normalized name + identical (date_start, date_end); empty state is a wildcard ----
grp = collections.defaultdict(list)
for e in T['events']:
    if not e['date_start'] and not e['date_end'] and len(e['name']) < 25: continue   # short undated names are too generic
    grp[(nname(e['name']), e['date_start'], e['date_end'])].append(e)
d_surv = set()
def rank(e): return (bool(e['state']), int(e['n_records'] or 0), e['event_class'] == 'campaign' and bool(e.get('campaign_id')), e['event_id'])
for k, rows in grp.items():
    if len(rows) < 2 or not k[0]: continue
    sts = {e['state'] for e in rows if e['state']}
    subsets = [rows] if len(sts) <= 1 else [[e for e in rows if e['state'] == s] for s in sorted(sts)]
    if len(sts) > 1: log('D.event_dup.skipped_empty_state_ambiguous', sum(1 for e in rows if not e['state']))
    for sub in subsets:
        if len(sub) < 2: continue
        sub = sorted(sub, key=rank, reverse=True); B = sub[0]
        for A in sub[1:]:
            if A.get('campaign_id') and B.get('campaign_id') and A['campaign_id'] != B['campaign_id']:
                log('D.event_dup.skipped_campaign_conflict'); sample('D.event_dup.campaign_conflict', [A['event_id'], B['event_id'], A['name']]); continue
            merge_event(A, B); ev_remap[A['event_id']] = B['event_id']; del EV[A['event_id']]; d_surv.add(B['event_id'])
            log('D.event_dup.merged'); sample('D.event_dup.merged', [A['event_id'], B['event_id'], B['name'], B['date_start'], B['date_end']], 40)
if d_surv:
    for x, y in list(ev_remap.items()):     # keep earlier remaps pointing at a live survivor
        while y in ev_remap: y = ev_remap[y]
        ev_remap[x] = y
    T['events'] = [e for e in T['events'] if e['event_id'] in EV]
    remap_event_refs('D')
    ce = []
    for r in T['campaign_events']:   # a survivor keeps only its own campaign
        e = EV.get(r['event_id'])
        if e and r['event_id'] in d_surv and e.get('campaign_id') and r['campaign_id'] != e['campaign_id'] and r['role'] != 'campaign_record':
            log('D.event_dup.campaign_link_dropped'); continue
        ce.append(r)
    T['campaign_events'] = ce
for c in T['campaigns']:
    ids = [eres(x) or x for x in split(c.get('record_event_ids'))]
    c['record_event_ids'] = ';'.join(dict.fromkeys(ids))

# ---- R5b (round 5) Part III-only events that duplicate one Part II event ----
# Part III service items carry no state suffix and often no (or a default) type word, so resolve.py never matched them to the
# Part II chronology row. For each event with a DYER3 but no DYER2 record: its place token = the name with the type prefix
# ('Skirmish at', 'Battle of', ...) and state suffix removed, cut at the first comma / 'and' / '('. Candidates = Part II events with
# the same token, compatible states (equal, overlapping lists, or one empty) and overlapping dates. Merged into the candidate when
# there is exactly one compatible one:
#   - types compatible: the same event_type, or both combat class (siege/bombardment only with themselves); scouts and campaign
#     records are never merged (recurring / handled by campaign curation);
#   - the Part III name is a single place (no 'and', '&', ' to ', 'thence' after the prefix: multi-place lines are left for curation);
#   - the Part III range is not more than 7 days longer than the Part II one (a skirmish line spanning a whole siege is left);
#   - a month-only Part III date needs the same event_type and both states; an empty state needs day dates on both sides;
#   - two different campaign_ids block it.
# The Part II event survives (its name, type and class win); every reference is remapped. (r5_place and its patterns are defined
# above R6b, which uses them first.)
def r5_compat(a, b):
    if 'campaign' in (a['event_class'], b['event_class']) or 'scout' in (a['event_type'], b['event_type']): return False
    if a['event_type'] == b['event_type']: return True
    return a['event_class'] == 'combat' and b['event_class'] == 'combat' and not ({a['event_type'], b['event_type']} & {'siege', 'bombardment'})
def r5_states_ok(a, b):
    if not a['state'] or not b['state']: return True
    return bool(set(a['state'].split(';')) & set(b['state'].split(';')))
p2_ix = collections.defaultdict(list)
for e in T['events']:
    if 'DYER2' in parts_of(e['sources']) or 'DYER2' in split(e['parts']):
        t_ = r5_place(e['name'])[0]
        if len(t_) >= 4: p2_ix[t_].append(e)
r5_merged = []
for e in list(T['events']):
    if e['event_id'] not in EV: continue
    ps = set(split(e['parts'])) | parts_of(e['sources'])
    if 'DYER2' in ps or 'DYER3' not in ps: continue
    tok, rest = r5_place(e['name'])
    if len(tok) < 4: continue
    ia = interval(e['date_start'], e['date_end'])
    if not ia: continue
    cands = []
    for q in p2_ix.get(tok, ()):
        if q['event_id'] not in EV or q['event_id'] == e['event_id']: continue
        ib = interval(q['date_start'], q['date_end'])
        if not ib or ib[0] > ia[1] or ia[0] > ib[1] or not r5_states_ok(e, q) or not r5_compat(e, q): continue
        cands.append(q)
    if not cands: continue
    if len(cands) > 1:
        log('R5.p3_dup.skipped_several_candidates'); sample('R5.p3_dup.several', [e['event_id'], e['name'], [q['event_id'] for q in cands]], 60); continue
    q = cands[0]; ib = interval(q['date_start'], q['date_end'])
    why = None
    if R5_MULTI.search(rest): why = 'multi_place'
    elif (ia[1] - ia[0]).days > (ib[1] - ib[0]).days + 7: why = 'p3_range_longer'
    elif len(e['date_start']) < 10 and (e['event_type'] != q['event_type'] or not e['state'] or not q['state']): why = 'imprecise_date'
    elif (not e['state'] or not q['state']) and (len(e['date_start']) < 10 or len(q['date_start']) < 10): why = 'no_state_imprecise'
    elif e.get('campaign_id') and q.get('campaign_id') and e['campaign_id'] != q['campaign_id']: why = 'campaign_conflict'
    if why:
        log(f'R5.p3_dup.skipped_{why}')
        sample(f'R5.p3_dup.skipped_{why}', [e['event_id'], e['name'], e['date_start'], e['date_end'], q['event_id'], q['name'], q['date_start'], q['date_end']], 60)
        continue
    merge_event(e, q); ev_remap[e['event_id']] = q['event_id']; del EV[e['event_id']]; r5_merged.append(q['event_id'])
    log('R5.p3_dup.merged'); sample('R5.p3_dup.merged', [e['event_id'], e['name'], e['event_type'], e['date_start'], e['date_end'],
                                                          q['event_id'], q['name'], q['event_type'], q['date_start'], q['date_end']], 400)
if r5_merged:
    for x, y in list(ev_remap.items()):
        while y in ev_remap: y = ev_remap[y]
        ev_remap[x] = y
    T['events'] = [e for e in T['events'] if e['event_id'] in EV]
    remap_event_refs('R5')
    ce = []
    for r in T['campaign_events']:   # a survivor keeps only its own campaign
        e = EV.get(r['event_id'])
        if e and r['event_id'] in r5_merged and e.get('campaign_id') and r['campaign_id'] != e['campaign_id'] and r['role'] != 'campaign_record':
            log('R5.p3_dup.campaign_link_dropped'); continue
        ce.append(r)
    T['campaign_events'] = ce
    for c in T['campaigns']: c['record_event_ids'] = ';'.join(dict.fromkeys(eres(x) or x for x in split(c.get('record_event_ids'))))

# ---- R5f (round 5) events.state_inferred: '' = the state is printed with the name (or curated); 'name' = filled by rule from a state
# token in the name; 'location' = filled from linked locations (all stated ones in that state); 'context' = from the source records'
# surroundings or a merged record (Part III items and chronology headings give no state with the name). Fills made by the rules above
# are labelled where they happen; a state set earlier and not printed in the name is labelled here from the same evidence, so the
# column is the same whether clean.py runs once or again.
CURATED_STATE = {eres(r.get('event_id', '').strip(), persist=False) for r in CR('event_fixes') or [] if (r.get('field') or '').strip() == 'state'}
for e in T['events']:
    if not e['state']: e['state_inferred'] = ''; continue
    if e['event_id'] in CURATED_STATE: e['state_inferred'] = ''; continue
    if e.get('state_inferred'): continue
    toks = suffixes(e['name'])[1]
    codes = {ST[skey(t)] for t in toks} | {ST.get(skey(t)) for t in ANYST.findall(e['name'])}
    if e['state'] in codes: continue
    sts = {LOC[x]['state'] for x in split(e['locations']) if x in LOC and LOC[x]['state']}
    e['state_inferred'] = 'location' if sts == {e['state']} else 'context'
    log(f"R5.state_inferred.backfilled_{e['state_inferred']}")

# ---- R5c (round 5) default 'Skirmish at' labels on Part III-only events ----
# resolve.py named a bare Part III place 'Skirmish at <Place>' with event_type skirmish. When no source variant (name_variants other
# than the generated name and its suffix/spacing forms) has a type word, the event becomes event_type 'unspecified' named
# '<Place>, <St.>'. When a variant begins with a stronger type word (Battle(s), Siege, Assault(s), Engagement(s), Action(s) + at/of/on/
# near/in) the strongest is used ('Battle of <Place>'). A variant that says skirmish, or another type word, leaves the event as it is.
# event_class stays combat; curated names / types are not touched. Runs after R5b so merged events took the Part II type.
R5_STRONG = [('battle', 'Battle', 'of'), ('siege', 'Siege', 'of'), ('assault', 'Assault', 'at'), ('engagement', 'Engagement', 'at'),
             ('action', 'Action', 'at')]
R5_STRONG_RE = re.compile(r'^(Battles?|Sieges?|Assaults?|Engagements?|Actions?)\s+(?:of|at|on|near|in)\s', re.I)
R5_OTHER_TYPE = re.compile(r'\b(skirm\w*|affairs?|attack\w*|combats?|fight\w*|captur\w*|raids?|expedition\w*|scout\w*|reconn?[ao]i\w*|'
                           r'occup\w*|surrender\w*|ambush\w*|pursu\w*|demonstrat\w*|bombard\w*|sieges?|battles?|engagements?|actions?|'
                           r'assaults?|operations?|massacre)\b', re.I)
for e in T['events']:
    if e['event_id'] in CURATED_NAME or e['event_id'] in CURATED_TYPE: continue
    ps = set(split(e['parts'])) | parts_of(e['sources'])
    if 'DYER2' in ps or 'DYER3' not in ps or e['event_type'] != 'skirmish' or e['event_class'] != 'combat': continue
    if not e['name'].startswith('Skirmish at '): continue
    place = e['name'][len('Skirmish at '):].strip()
    gkey = nname('skirmishat' + suffixes(place)[0])
    src_vars = [v for v in split(e['name_variants']) if v != e['name'] and not nname(suffixes(v)[0]).startswith(gkey)]
    strong = {m.group(1).lower().rstrip('s') for v in src_vars for m in [R5_STRONG_RE.match(v)] if m}
    if strong:
        w = next(x for x in R5_STRONG if x[0] in strong)
        new, nt = f'{w[1]} {w[2]} {place}', w[0]; why = 'stronger_type_from_variant'
    elif any(R5_OTHER_TYPE.search(v) for v in src_vars):
        log('R5.skirmish_label.kept_variant_has_type_word'); continue
    else:
        new = place
        if not suffixes(place)[1] and e['state'] and ';' not in e['state'] and e['state'] in STATE_SUFFIX: new = f"{place}, {STATE_SUFFIX[e['state']]}"
        nt = 'unspecified'; why = 'unspecified'
    sample(f'R5.skirmish_label.{why}', [e['event_id'], e['name'], new, nt], 40)
    e['name_variants'] = ujoin(e['name_variants'], e['name']); e['name'] = new; e['event_type'] = nt
    log(f'R5.skirmish_label.{why}')

# ---- R6c (round 6) a Part III-only 'unspecified' event (a bare place name, R5c) that has exactly one Part II event at the same place
# token (r5_place), in the same state, with dates within 2 days of its own is merged into it. Both dates must be day-precise, the Part
# III name a single place, its range at most 7 days longer, the Part II event not a campaign record or scout (and, unless it is a
# combat event, at most 4 days long) and the campaign ids not different; two Part III items on different days that would both
# merge into one Part II event are left; so is a pair where one unit's Part III service record lists both items (two entries of its history:
# 'Opequan September 17 ... Battle of Winchester September 19'), a Part II battle/siege/assault on other days than the item, and a
# place name that events with a printed state put in two or more states (Paris, Ky. / Paris, Va.: the item's state is inferred).
# Candidates are counted within 2 days, but only items within 1 day merge: reading the pages, 2-day pairs are often distinct entries
# ('Hunterstown, Pa., June 30' beside Part II 'Hunterstown July 2'; 'Culpeper October 7' with Part II actions Oct. 1/9/11/20); those
# are logged (R6.unspecified_merge.skipped_two_days_apart) for curation. Candidates are counted over every Part II event whatever its type: two or more leave the event (logged for curation).
# The Part II event survives (name, type, class); every reference is remapped and remembered in clean_event_remap.csv.
p2_ix = collections.defaultdict(list)
for e in T['events']:
    if 'DYER2' in parts_of(e['sources']) or 'DYER2' in split(e['parts']):
        t_ = r5_place(e['name'])[0]
        if len(t_) >= 4: p2_ix[t_].append(e)
r6_merged = []; r6_prop = collections.defaultdict(list)
r6_tok_states = collections.defaultdict(set)   # a Part III item's state is inferred: a place name found in two states is left
for e in T['events']:
    if e['state'] and ';' not in e['state'] and (e.get('state_inferred') or '') in ('', 'name'):
        t_ = r5_place(e['name'])[0]
        if len(t_) >= 4: r6_tok_states[t_].add(e['state'])
r6_units = collections.defaultdict(set)     # a unit whose own record lists both items: two entries, not one
for r in T['unit_service']:
    if r['event_id'] and 'DYER3' in parts_of(r['sources']): r6_units[r['event_id']].add(r['unit_id'])   # Part III histories only
for e in list(T['events']):
    if e['event_id'] not in EV or e['event_type'] != 'unspecified' or not e['state'] or ';' in e['state']: continue
    ps = set(split(e['parts'])) | parts_of(e['sources'])
    if 'DYER2' in ps or 'DYER3' not in ps or len(e['date_start']) < 10: continue
    tok, rest = r5_place(e['name'])
    if len(tok) < 4: continue
    ia = interval(e['date_start'], e['date_end'])
    cands = []
    for q in p2_ix.get(tok, ()):
        if q['event_id'] not in EV or q['event_id'] == e['event_id'] or e['state'] not in split(q['state']): continue
        ib = interval(q['date_start'], q['date_end'])
        if not ib or max(0, (ia[0] - ib[1]).days, (ib[0] - ia[1]).days) > 2: continue
        cands.append(q)
    if not cands: continue
    if len(cands) > 1:
        log('R6.unspecified_merge.skipped_several_candidates'); sample('R6.unspecified_merge.several', [e['event_id'], e['name'], e['date_start'], [q['event_id'] for q in cands]], 60); continue
    q = cands[0]; ib = interval(q['date_start'], q['date_end'])
    why = None
    if R5_MULTI.search(rest): why = 'multi_place'
    elif len(q['date_start']) < 10: why = 'p2_date_imprecise'
    elif q['event_class'] == 'campaign' or q['event_type'] in ('campaign', 'scout'): why = 'p2_campaign_or_scout'
    elif q['event_class'] != 'combat' and (ib[1] - ib[0]).days > 3: why = 'p2_long_operation'
    elif (ia[1] - ia[0]).days > (ib[1] - ib[0]).days + 7: why = 'p3_range_longer'
    elif e.get('campaign_id') and q.get('campaign_id') and e['campaign_id'] != q['campaign_id']: why = 'campaign_conflict'
    elif (ia[0] > ib[1] or ib[0] > ia[1]) and q['event_type'] in ('battle', 'siege', 'assault', 'campaign'): why = 'p2_battle_other_days'
    elif r6_units[e['event_id']] & r6_units[q['event_id']]: why = 'same_unit_lists_both'
    elif len(r6_tok_states.get(tok, ())) > 1: why = 'place_name_in_several_states'
    elif max(0, (ia[0] - ib[1]).days, (ib[0] - ia[1]).days) > 1: why = 'two_days_apart'
    if why:
        log(f'R6.unspecified_merge.skipped_{why}')
        sample(f'R6.unspecified_merge.skipped_{why}', [e['event_id'], e['name'], e['date_start'], q['event_id'], q['name'], q['date_start'], q['date_end']], 60)
        continue
    r6_prop[q['event_id']].append(e)
for qid, es in r6_prop.items():
    q = EV[qid]
    if len({(e['date_start'], e['date_end']) for e in es}) > 1:   # two Part III items on different days both pointing here: left
        log('R6.unspecified_merge.skipped_target_shared', len(es))
        sample('R6.unspecified_merge.skipped_target_shared', [qid, q['name'], [(e['event_id'], e['date_start']) for e in es]], 40); continue
    for e in es:
        merge_event(e, q); ev_remap[e['event_id']] = qid; del EV[e['event_id']]; r6_merged.append(qid)
        log('R6.unspecified_merge.merged'); sample('R6.unspecified_merge.merged', [e['event_id'], e['name'], e['date_start'], e['date_end'],
                                                                                 qid, q['name'], q['event_type'], q['date_start'], q['date_end']], 400)
if r6_merged:
    for x, y in list(ev_remap.items()):
        while y in ev_remap: y = ev_remap[y]
        ev_remap[x] = y
    T['events'] = [e for e in T['events'] if e['event_id'] in EV]
    remap_event_refs('R6')
    ce = []
    for r in T['campaign_events']:   # a survivor keeps only its own campaign
        e = EV.get(r['event_id'])
        if e and r['event_id'] in r6_merged and e.get('campaign_id') and r['campaign_id'] != e['campaign_id'] and r['role'] != 'campaign_record':
            log('R6.unspecified_merge.campaign_link_dropped'); continue
        ce.append(r)
    T['campaign_events'] = ce
    for c in T['campaigns']: c['record_event_ids'] = ';'.join(dict.fromkeys(eres(x) or x for x in split(c.get('record_event_ids'))))

# ---- D3 unit_service ----
INDEX_RE = re.compile(r'From \d+\s*-\s*Brig|To \d+\s*-\s*Brig|No change to Muster Out', re.I)
for r in T['unit_service']:
    if 'DYER1' in parts_of(r['sources']) and INDEX_RE.search(r['text'] or '') and r['service_type'] != 'attachment_note':
        r['service_type'] = 'attachment_note'; log('D.unit_service.index_line_to_attachment_note')

# D3a DYER2-only rows fold into the DYER3 row for the same (unit, event), whatever the DYER2 date or detachment wording says
# (round 4: the DYER2 per-unit engagement lists say 'Detachment' or 'Cos. "A," "F"' where Part III says 'Co. "H"'); a DYER3 row with
# the same normalized detachment is preferred, then the nearest date. Part II troop-list text ('STATE--...') folds the same way.
TROOP_RE = re.compile(r'^[A-Z][A-Z .]+--')
byue = collections.defaultdict(list)
for r in T['unit_service']:
    if r['event_id']: byue[(r['unit_id'], r['event_id'])].append(r)
gone = set()
def dnum(s):
    r = drange(s); return r[0].toordinal() if r else None
for k, rows in byue.items():
    d3 = [r for r in rows if 'DYER3' in parts_of(r['sources'])]
    if not d3: continue
    for r in rows:
        if parts_of(r['sources']) != {'DYER2'}: continue
        c = d3
        a = dnum(r['date_start'])
        tgt = min(c, key=lambda q: (ntext(q['detachment']) != ntext(r['detachment']),
                                    abs(dnum(q['date_start']) - a) if a is not None and dnum(q['date_start']) is not None else 10**6))
        if TROOP_RE.match(r['text'] or ''): log('D.unit_service.troop_list_row_folded_into_dyer3')
        elif ntext(tgt['detachment']) != ntext(r['detachment']): log('D.unit_service.dyer2_folded_detachment_wording_differs')
        tgt['sources'] = srcjoin(tgt['sources'], r['sources']); tgt['location_ids'] = ujoin(tgt['location_ids'], r['location_ids'])
        for f in ['commander_mentioned', 'event_name']:
            if not tgt.get(f) and r.get(f): tgt[f] = r[f]
        gone.add(id(r)); log('D.unit_service.dyer2_folded_into_dyer3')
T['unit_service'] = [r for r in T['unit_service'] if id(r) not in gone]

# D3b rows dated >60 days outside their linked event: unlink; relink to the one same-name event containing the row date
names_ix = collections.defaultdict(set)
for e in T['events']: names_ix[nname(e['name'])].add(e['event_id'])
EVI = {eid: interval(e['date_start'], e['date_end']) for eid, e in EV.items()}
unlinked = collections.defaultdict(set)   # (unit, old event) -> parts of the unlinked rows
relinked = []
def svc_gap(r):
    ri, ei = interval(r['date_start'], r['date_end']), EVI.get(r['event_id'])
    if not ri or not ei: return None
    return max(0, (ri[0] - ei[1]).days, (ei[0] - ri[1]).days)
n_link, n_out = collections.Counter(), collections.Counter()
for r in T['unit_service']:
    if r['event_id'] in EV:
        n_link[r['event_id']] += 1
        g = svc_gap(r)
        if g is not None and g > 60: n_out[r['event_id']] += 1
suspect = {x for x, n in n_out.items() if n >= 2 and n > n_link[x] / 2}   # most linked rows disagree: the event's date is the suspect
for x in sorted(suspect):
    log('D.unit_service.event_date_suspect_rows_kept', n_out[x])
    sample('D.event_date_suspect', [x, EV[x]['name'][:60], EV[x]['date_start'], EV[x]['date_end'], n_out[x], n_link[x]], 60)
for r in T['unit_service']:
    eid = r['event_id']
    if not eid or eid not in EV or r.get('_cur') or eid in suspect: continue
    gap = svc_gap(r)
    if gap is None or gap <= 60: continue
    ri = interval(r['date_start'], r['date_end'])
    e = EV[eid]
    if len(e['date_start']) >= 10:   # the row text names the event's own date ('May 9 and August 10'): keep the link
        md = calendar.month_name[int(e['date_start'][5:7])] + ' ' + str(int(e['date_start'][8:10]))
        if re.search(r'\b' + md + r'\b', r['text'] or ''): log('D.unit_service.kept_text_names_event_date'); continue
    # a year-less date given the wrong year: same month(-day) exactly one year off the event
    def shifted_gap(dy):
        x = {f: (str(int(r[f][:4]) + dy) + r[f][4:]) if r[f] else '' for f in ('date_start', 'date_end')}
        si, ei = interval(x['date_start'], x['date_end']), EVI[eid]
        return max(0, (si[0] - ei[1]).days, (ei[0] - si[1]).days) if si else 10**6
    yoff = next((dy for dy in (1, -1) if shifted_gap(dy) <= 7), None)
    if yoff is not None:
        if len(r['date_start']) >= 7 and r['date_start'][4:] == e['date_start'][4:len(r['date_start'])] and 'DYER2' in parts_of(e['sources']):
            # same month(-day) one year off a Part II event: the chronology is authoritative, take its year
            dy = int(e['date_start'][:4]) - int(r['date_start'][:4])
            for f in ('date_start', 'date_end'):
                if r[f]: r[f] = str(int(r[f][:4]) + dy) + r[f][4:]
            log('D.unit_service.year_taken_from_event'); sample('D.unit_service.year_fixed', [r['row_id'], r['unit_id'], r['text'][:60], e['date_start']], 15)
        else:
            log('D.unit_service.year_conflict_left'); sample('D.unit_service.year_conflict_left', [r['row_id'], r['unit_id'], r['date_start'], r['text'][:60], eid, e['date_start']], 40)
        continue
    rd = ri[0]
    cands = set()
    for key in (nname(e['name']), nname(r.get('event_name'))):
        for x in names_ix.get(key, ()):
            iv = EVI.get(x)
            if x != eid and iv and iv[0] <= rd <= iv[1]: cands.add(x)
    unlinked[(r['unit_id'], eid)] |= parts_of(r['sources'])
    if len(cands) == 1:
        new = cands.pop(); r['event_id'] = new; relinked.append((r['unit_id'], new, r))
        log('D.unit_service.relinked'); sample('D.unit_service.relinked', [r['row_id'], r['unit_id'], r['date_start'], r['text'][:60], eid, new], 30)
    else:
        r['event_id'] = ''; log('D.unit_service.unlinked')
        sample('D.unit_service.unlinked', [r['row_id'], r['unit_id'], r['date_start'], r['text'][:60], eid, e['name'][:60], e['date_start'], len(cands)], 60)
# participants: drop a link whose only evidence came from the parts of the rows just unlinked; add links for relinks
still = {(r['unit_id'], r['event_id']) for r in T['unit_service'] if r['event_id']}
pk = {(p['event_id'], p['unit_id']): p for p in T['event_participants']}
drop_p = set()
for (u, eid), parts in unlinked.items():
    p = pk.get((eid, u))
    if not p or (u, eid) in still: continue
    toks = {b.split('_')[0] for b in split(p['basis'])}
    if toks <= parts: drop_p.add((eid, u)); log('D.event_participants.removed_with_unlinked_service')
    else: log('D.event_participants.kept_other_evidence')
T['event_participants'] = [p for p in T['event_participants'] if (p['event_id'], p['unit_id']) not in drop_p]
pk = {(p['event_id'], p['unit_id']): p for p in T['event_participants']}
for u, eid, r in relinked:
    if (eid, u) not in pk:
        p = {c: '' for c in HEAD['event_participants']}
        p.update(event_id=eid, unit_id=u, basis=';'.join(sorted(f'{x}_service' for x in parts_of(r['sources']))), sources=r['sources'])
        T['event_participants'].append(p); pk[(eid, u)] = p; log('D.event_participants.added_for_relink')
collapse_service('D')

# ---- R6d (round 6) DYER2 service rows whose text is only a fragment of a troops-engaged list (a bare ordinal or ordinal list '124th',
# '1st, 2d, 7th, 16th...', or a bare state header 'MICHIGAN--'), split off at a line or page break. Event-linked DYER2-only rows only:
# dropped when the same (unit, event) has another row; otherwise the text is emptied and the event link kept (the link is the
# information; the fragment is not). Curated rows are left.
R6_FRAG = re.compile(r"^\s*(?:[A-Z][A-Z .]{1,30}--\s*|(?:\d{1,3}(?:st|nd|rd|th|d)\.?(?:\s*,\s*|\s+and\s+|\s+)?)+(?:\.{2,})?)\s*$")
cnt_ue = collections.Counter((r['unit_id'], r['event_id']) for r in T['unit_service'] if r['event_id'])
gone = set()
for r in T['unit_service']:
    if not r['event_id'] or r.get('_cur') or parts_of(r['sources']) != {'DYER2'}: continue
    t_ = r['text'] or ''
    if t_ and not R6_FRAG.match(t_): continue
    if not t_ and cnt_ue[(r['unit_id'], r['event_id'])] < 2: continue
    if cnt_ue[(r['unit_id'], r['event_id'])] >= 2:
        gone.add(id(r)); cnt_ue[(r['unit_id'], r['event_id'])] -= 1; log('R6.unit_service.fragment_row_dropped')
        sample('R6.unit_service.fragment_dropped', [r['row_id'], r['unit_id'], r['event_id'], t_], 30)
    else:
        r['text'] = ''; log('R6.unit_service.fragment_text_emptied'); sample('R6.unit_service.fragment_emptied', [r['row_id'], r['unit_id'], r['event_id'], t_], 30)
T['unit_service'] = [r for r in T['unit_service'] if id(r) not in gone]

# D3c (round 4) service_type from the linked event: Part II troop-list rows with no Part III twin, and rows typed with the
# generic 'skirmish' whose text does not say skirmish ('Five Forks April 1' -> engagement)
SVC_FROM_EVENT = {'movement': 'moved'}
for r in T['unit_service']:
    e = EV.get(r['event_id'])
    if not e or not e['event_type'] or e['event_type'] in ('other', 'unspecified'): continue
    et = SVC_FROM_EVENT.get(e['event_type'], e['event_type'])
    if r['service_type'] == et: continue
    if parts_of(r['sources']) == {'DYER2'} and TROOP_RE.match(r['text'] or ''):
        r['service_type'] = et; log('D.unit_service.troop_list_service_type_from_event')
    elif r['service_type'] == 'skirmish' and not re.search(r'skirm', r['text'] or '', re.I):
        r['service_type'] = et; log(f'D.unit_service.skirmish_type_from_event.{et}')

# ---- D4 loss_records: Part II state-table row (no unit) == detail-list row with a unit -> keep the detail row ----
def pages(s): return [int(m) for m in re.findall(r'DYER2:p(\d+)', s or '')]
LF = ['killed', 'wounded', 'captured_missing', 'aggregate']
bye = collections.defaultdict(list)
for r in T['loss_records']:
    if r['record_kind'] == 'event_losses' and r['event_id'] and any(r[f] for f in LF): bye[r['event_id']].append(r)
gone = set()
for eid, rows in bye.items():
    summ = [r for r in rows if not r['unit_id'] and pages(r['sources']) and max(pages(r['sources'])) <= 60]
    det = [r for r in rows if r['unit_id']]
    for s_ in summ:
        m = [d for d in det if all(d[f] == s_[f] for f in LF)]
        if len(m) != 1: continue
        d = m[0]; d['sources'] = srcjoin(d['sources'], s_['sources'])
        for f in ['date_raw', 'location_raw', 'state']:
            if not d.get(f) and s_.get(f): d[f] = s_[f]
        gone.add(id(s_)); log('D.loss_records.summary_row_folded_into_detail')
T['loss_records'] = [r for r in T['loss_records'] if id(r) not in gone]
collapse_losses('D')

# ---- R6g (round 6) event loss sub-period rows. When an event has a main Part II row (no unit) and two or more other Part II rows
# with no unit whose figures add up to it field by field (Atlanta Campaign: May 9,299 + June 7,530 + July 9,719 + Aug. 3,237 +
# Sept. 1,902 = 31,687), the parts get flag 'sub_period' and the event totals come from the main row (D4b below skips them).
# The flag column is rebuilt every run (C7), so this is too.
bye = collections.defaultdict(list)
for r in T['loss_records']:
    if r['record_kind'] == 'event_losses' and r['event_id'] in EV and not r['unit_id'] and 'DYER2' in parts_of(r['sources']) \
            and ival(r['aggregate']) is not None: bye[r['event_id']].append(r)
SUBP = set()
for eid, rows in bye.items():
    if len(rows) < 3: continue
    main = max(rows, key=lambda r: (ival(r['aggregate']), r['row_id']))
    subs = [r for r in rows if r is not main and ival(r['aggregate']) < ival(main['aggregate'])]
    if len(subs) < 2 or len(subs) != len(rows) - 1: continue
    if all(sum(ival(r[f]) or 0 for r in subs) == (ival(main[f]) or 0) for f in LF):
        for r in subs:
            SUBP.add(id(r)); r['flag'] = ujoin(r.get('flag', ''), 'sub_period'); log('R6.loss_records.flag.sub_period')
        sample('R6.loss_records.sub_period', [eid, EV[eid]['name'][:50], main['row_id'], [r['row_id'] for r in subs]])

# D4b (round 4) events.union_killed/wounded/captured_missing/aggregate come from ONE event_losses record (never mixed field by
# field): the main event row (no unit) first, then a Part II source, then the most complete, then one whose parts add up.
LF_EV = {'killed': 'union_killed', 'wounded': 'union_wounded', 'captured_missing': 'union_captured_missing', 'aggregate': 'union_aggregate'}
bye = collections.defaultdict(list)
for r in T['loss_records']:
    if r['record_kind'] == 'event_losses' and r['event_id'] in EV and any(r[f] for f in LF) and id(r) not in SUBP: bye[r['event_id']].append(r)
for eid, rows in bye.items():
    e = EV[eid]; old = tuple(e[c] for c in LF_EV.values())
    tup = lambda r: tuple((r[f] or '').replace(',', '') for f in LF)
    if any(tup(r) == old for r in rows): continue        # already one record's tuple
    oc = [ival(x) for x in old[:3]]; oa = ival(old[3])
    if oa is not None and sum(x is not None for x in oc) >= 2 and sum(x or 0 for x in oc) == oa:
        log('D.event_losses.kept_consistent_tuple_not_in_records'); continue   # a coherent tuple from losses_raw: leave it
    best = max(rows, key=lambda r: (not r['unit_id'], 'DYER2' in parts_of(r['sources']), sum(1 for f in LF if r[f]),
                                    'sum_mismatch' not in (r.get('flag') or ''), ival(r['aggregate']) or 0, r['row_id']))
    for f, c in LF_EV.items(): e[c] = (best[f] or '').replace(',', '')
    if tuple(e[c] for c in LF_EV.values()) != old:
        log('D.event_losses.union_tuple_from_one_record'); sample('D.event_losses.union_tuple', [eid, e['name'][:50], old, best['row_id'], [best[f] for f in LF]], 30)

# round 5: events whose losses_raw carries one '[Actual total--Ed.] N' keep N as union_aggregate (after D4b, so it is final) when
# the event's own killed+wounded+captured_missing add up to N. Where they do not, the components came from the narrative line while
# the editor corrected the table line (Fort Blakely 116/655/4 vs table 685): left as they are and listed for curation.
for e in T['events']:
    n = actual_total(e.get('losses_raw'))
    if n is None or ival(e['union_aggregate']) == n: continue
    comps = [ival(e[c]) for c in ('union_killed', 'union_wounded', 'union_captured_missing')]
    if sum(c or 0 for c in comps) == n:
        sample('D.event_losses.actual_total', [e['event_id'], e['name'][:50], e['union_aggregate'], n]); e['union_aggregate'] = str(n)
        log('D.event_losses.union_aggregate_actual_total')
    else:
        log('D.event_losses.actual_total_conflicts_components')
        sample('D.event_losses.actual_total_conflict', [e['event_id'], e['name'][:50], comps, e['union_aggregate'], n], 40)

# ---- R6e (round 6) units.fate / mustered_out from a Part I 'No change to Muster Out <Month, Year>' transfer-table note. When the unit
# has a Part III statement (its last DYER3 unit_service row with service_type mustered_out whose text says 'Mustered out ...'), fate
# becomes that sentence and mustered_out its date (the Part III value wins, also over a different month); with no Part III statement
# the note is left. nicknames: one-character tokens (a string split into letters by an earlier set() union) are removed.
MO_RE = re.compile(r"\bMustered out\b.*?\b18[67]\d\b[^.;]*", re.I)
NOCH = re.compile(r"^\s*No change to muster out", re.I)
MO_MON = {'jan': 1, 'feb': 2, 'mch': 3, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6, 'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12}
def mo_date(t):
    m = re.search(r"\b(Jan|Feb|Mch|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?,?\s+(?:(\d{1,2}),?\s+)?(18[67]\d)\b", t)
    if not m: return ''
    mo = MO_MON[m.group(1).lower()]
    return f"{m.group(3)}-{mo:02d}" + (f"-{int(m.group(2)):02d}" if m.group(2) and 1 <= int(m.group(2)) <= 31 else '')
last_mo = {}
for r in T['unit_service']:
    if r['service_type'] == 'mustered_out' and 'DYER3' in parts_of(r['sources']) and r['date_start'] and MO_RE.search(r['text'] or ''):
        k = r['unit_id']; s_ = (int(r['seq']) if (r.get('seq') or '').isdigit() else 0, r['date_start'])
        if k not in last_mo or s_ >= last_mo[k][0]: last_mo[k] = (s_, r)
for u in T['units']:
    if not NOCH.match(u.get('fate') or ''): continue
    if u.get('_curf', set()) & {'fate', 'mustered_out'}: log('R6.units.curated_fate_kept'); continue
    hit = last_mo.get(u['unit_id'])
    if not hit: log('R6.units.no_change_note_kept_no_part3'); continue
    r = hit[1]
    fate = MO_RE.search(r['text']).group(0).strip().rstrip(',')
    fate = fate[:1].upper() + fate[1:] + ('' if fate.endswith('.') else '.')
    sample('R6.units.fate_from_part3', [u['unit_id'], u['fate'][:60], u['mustered_out'], fate, r['date_start']], 40)
    u['fate'] = fate; log('R6.units.fate_from_part3')
    md = mo_date(fate) or r['date_start']      # the date printed in the sentence (a split row can carry a later date of the line)
    if u['mustered_out'] != md:
        if u['mustered_out'] and not md.startswith(u['mustered_out']): log('R6.units.mustered_out_conflict_part3_used')
        u['mustered_out'] = md; log('R6.units.mustered_out_from_part3')
for u in T['units']:
    toks = split(u.get('nicknames'))
    keep = [x for x in toks if len(x.strip()) > 1]
    if len(keep) != len(toks):
        sample('R6.units.nicknames_cleaned', [u['unit_id'], u['nicknames'][:60], ';'.join(keep)]); u['nicknames'] = ';'.join(keep)
        log('R6.units.nicknames_cleaned')

# ---- D5 units.losses: all-null JSON -> empty ----
def allnull(v):
    if isinstance(v, dict): return all(allnull(x) for x in v.values())
    if isinstance(v, list): return all(allnull(x) for x in v)
    return v is None or v == ''
for u in T['units']:
    if u.get('losses'):
        try: j = json.loads(u['losses'])
        except Exception: continue
        if allnull(j): u['losses'] = ''; log('D.units.losses_null_json_emptied')
# round 4: units.losses built from the Part I 'regiments losing 50+ killed' table row (killed only, total = killed) is replaced by
# the unit's one Part III loss statement (loss_records unit_total_losses with an aggregate)
P1_TABLE = re.compile(r'\(killed and mortally wounded\)\s*$|^\s*\d+\w*\s+[A-Z][A-Za-z. ]+\s+\d+\s+\d+\s+\d+\s*$')
utl = collections.defaultdict(list)
for r in T['loss_records']:
    if r['record_kind'] == 'unit_total_losses' and r['unit_id'] and r['aggregate']: utl[r['unit_id']].append(r)
def disease_split(raw):
    m = re.search(r'(?:(\d+)\s+Officers?\s+and\s+)?(\d+)\s+Enlisted\s+men\s+by\s+disease', raw or '')
    return (int(m.group(1) or 0), int(m.group(2))) if m else (None, None)
for u in T['units']:
    if not u.get('losses') or len(utl.get(u['unit_id'], [])) != 1: continue
    try: j = json.loads(u['losses'])
    except Exception: continue
    if not isinstance(j, dict) or not P1_TABLE.search(str(j.get('raw') or '')): continue
    r = utl[u['unit_id']][0]
    od, ed = disease_split(r['raw'])
    nj = dict(j)
    nj.update(officers_killed=ival(r['officers_killed']), enlisted_killed=ival(r['enlisted_killed']), officers_disease=od, enlisted_disease=ed,
              total=ival(r['aggregate']), raw=r['raw'])
    u['losses'] = json.dumps(nj); log('D.units.losses_part3_statement_over_part1_table')
    sample('D.units.losses_part3', [u['unit_id'], j.get('total'), nj['total']], 20)

# ---- D6 statistics: one canonical table name per table; exact duplicate rows dropped ----
STAT_CANON = {'Regiments losing 50 or more killed (killed and mortally wounded)': 'Regiments that lost Fifty or More in Killed and Mortally Wounded'}
for r in T['statistics']:
    if r['table_name'] in STAT_CANON: r['table_name'] = STAT_CANON[r['table_name']]; log('D.statistics.table_name_canonicalized')
if HEAD.get('statistics'):
    st_cols = [c for c in HEAD['statistics'] if c not in ('sources', 'chunk')]
    n0 = len(T['statistics']); dedupe('statistics', st_cols, ('sources', 'chunk'))

# ---- D7 campaign-hint state gate (re-check after the state fixes above; mirrors classify.py) ----
BORDER = [{'VA', 'WV'}, {'MD', 'VA', 'PA'}]
def state_ok(est, cst):
    if not est or not cst: return True
    for s_ in est.split(';'):
        if s_ in cst or any(s_ in g and (g & cst) for g in BORDER): return True
    return False
CST = {c['campaign_id']: set(split(c['states'])) for c in T['campaigns']}
ce = []
for r in T['campaign_events']:
    e = EV.get(r['event_id'])
    if r['basis'] == 'hint' and e and not state_ok(e['state'], CST.get(r['campaign_id'], set())):
        log('D.campaign_hint.rejected_state'); sample('D.campaign_hint.rejected', [r['event_id'], e['name'][:60], e['state'], r['campaign_id']], 100)
        if e.get('campaign_id') == r['campaign_id']: e['campaign_id'] = ''
        continue
    ce.append(r)
T['campaign_events'] = ce

# ---- R5d (round 5) unit_service: a DYER1 regimental-index row that repeats a DYER3 row of the same unit (same date_start and the
# same normalized text: 'Mustered out June 30, 1865.') folds into it (sources and location_ids merged, blanks filled, DYER3 values kept).
# Needs one DYER3 row with that key, compatible date_end and event_id, and the same normalized detachment or none on the DYER1 row.
byk = collections.defaultdict(list)
for r in T['unit_service']:
    if r['date_start'] and ntext(r['text']): byk[(r['unit_id'], r['date_start'], ntext(r['text']))].append(r)
gone = set()
for k, rows in byk.items():
    d1 = [r for r in rows if parts_of(r['sources']) == {'DYER1'} and not r.get('_cur')]
    d3 = [r for r in rows if 'DYER3' in parts_of(r['sources'])]
    if not d1 or not d3: continue
    for r in d1:
        c = [q for q in d3 if (not r['date_end'] or not q['date_end'] or r['date_end'] == q['date_end'])
             and (not r['event_id'] or not q['event_id'] or r['event_id'] == q['event_id'])
             and (not r['detachment'] or ntext(r['detachment']) == ntext(q['detachment']))]
        if len(c) != 1: log('R5.unit_service.d1_d3_dup_ambiguous'); continue
        q = c[0]
        q['sources'] = srcjoin(q['sources'], r['sources']); q['location_ids'] = ujoin(q['location_ids'], r['location_ids'])
        for f in ['date_end', 'event_id', 'commander_mentioned', 'event_name']:
            if not q.get(f) and r.get(f): q[f] = r[f]
        gone.add(id(r)); log('R5.unit_service.d1_index_row_folded_into_d3')
T['unit_service'] = [r for r in T['unit_service'] if id(r) not in gone]

# ---- R8u (round 8u) unit_service: Part I / Part III twins of one organizing or muster-out statement. A Part I-only row
# ('Org. at Snow Hill, Md., Oct. 15, 1862.') whose unit has exactly one Part III row of the same service_type (organizing /
# organized / mustered_in / mustered_out / muster_out) with the same date_start ('Organized at Snow Hill October 15, 1862.'),
# or, when either date is missing, the same normalized text, folds into that Part III row: sources and location_ids merged,
# blanks filled, Part III text and values kept. date_end, event_id and detachment must not disagree; curated rows are left.
ORGMO = {'organizing', 'organized', 'mustered_in', 'mustered_out', 'muster_out'}
byu = collections.defaultdict(list)
for r in T['unit_service']:
    if r['service_type'] in ORGMO: byu[(r['unit_id'], r['service_type'])].append(r)
gone = set()
for k, rows in byu.items():
    d1 = [r for r in rows if parts_of(r['sources']) == {'DYER1'} and not r.get('_cur')]
    d3 = [r for r in rows if 'DYER3' in parts_of(r['sources'])]
    if not d1 or not d3: continue
    for r in d1:
        def same(q):
            if r['date_start'] and q['date_start']: return r['date_start'] == q['date_start']
            return bool(ntext(r['text'])) and ntext(r['text']) == ntext(q['text'])
        c = [q for q in d3 if same(q) and (not r['date_end'] or not q['date_end'] or r['date_end'] == q['date_end'])
             and (not r['event_id'] or not q['event_id'] or r['event_id'] == q['event_id'])
             and ntext(r['detachment']) == ntext(q['detachment'])]
        if len(c) != 1:
            if c: log('R8u.unit_service.org_mo_twin_ambiguous')
            continue
        q = c[0]
        sample('R8u.unit_service.org_mo_twin_folded', [r['unit_id'], r['service_type'], r['date_start'], r['text'][:50], q['text'][:50]])
        q['sources'] = srcjoin(q['sources'], r['sources']); q['location_ids'] = ujoin(q['location_ids'], r['location_ids'])
        if not q['date_start'] and r['date_start']: q['date_start'], q['date_precision'] = r['date_start'], r['date_precision']
        for f in ['date_end', 'event_id', 'commander_mentioned', 'event_name', 'date_raw']:
            if not q.get(f) and r.get(f): q[f] = r[f]
        gone.add(id(r)); log('R8u.unit_service.org_mo_twin_folded')
T['unit_service'] = [r for r in T['unit_service'] if id(r) not in gone]

# ---- R5e (round 5) movements ----
# DYER2 rows with no unit whose text is a Part II index line ('Aldie, Va. -- Exp. to June 11-13, 1863') or a loss-table line
# ('July 5-21 -- Exp. to Tupelo, Miss. 77 559 38 674') are not movements: dropped. Part I corps transfer-table lines
# ('24th Mich. Infy. Sept., 1864 From 3-Brig. 3-Div. 5-Corps Pot. To Springfield, Ill.') get purpose 'transfer_table', and a place link
# whose location name is a command name (Corps/Brigade/Division/Dept./Army) is cleared.
MV_LOSS = re.compile(r"--.*?(?:\s+(?:\d[\d,]*|\.{2,})){3,}\s*$")
MV_MON = r"(?:Jan|Feb|Mch|Mar|Apr|May|June|July|Aug|Sept|Oct|Nov|Dec)"
MV_INDEX = re.compile(r"^[A-Z][^-]{1,80}?\s--\s*[A-Z][a-z]{1,12}[.,]?(?:\s*[A-Za-z]{1,6}[.,]?)?\s*" + MV_MON + r"[a-z]*[.,]?\s*\d")
MV_TRANSFER = re.compile(r"\bFrom\b.{0,60}?\b\d+\s*-\s*(?:Brig|Div|Corps)\b|\bFrom\s+(?:Arty|Cav|Res)\.?.{0,30}?\d+\s*-\s*(?:Div|Corps)\b", re.I)
MV_CMD = re.compile(r"\b(?:Corps|Brig|Brigade|Div|Division|Dept|Department|Army)\b", re.I)
n0 = len(T['movements']); keep = []
for m in T['movements']:
    if parts_of(m['sources']) == {'DYER2'} and not m['unit_ids'] and (MV_LOSS.search(m['text'] or '') or MV_INDEX.search(m['text'] or '')):
        log('R5.movements.dyer2_index_or_loss_line_dropped'); continue
    keep.append(m)
T['movements'] = keep
for m in T['movements']:
    if 'DYER1' not in parts_of(m['sources']) or not MV_TRANSFER.search(m['text'] or ''): continue
    if m['purpose'] != 'transfer_table': m['purpose'] = 'transfer_table'; log('R5.movements.transfer_table_marked')
    for f in ('from_location_id', 'to_location_id'):
        if m[f] in LOC and MV_CMD.search(LOC[m[f]]['name']): m[f] = ''; log('R5.movements.command_name_place_cleared')
    v = [x for x in split(m['via_location_ids']) if not (x in LOC and MV_CMD.search(LOC[x]['name']))]
    if ';'.join(v) != m['via_location_ids']: m['via_location_ids'] = ';'.join(v); log('R5.movements.command_name_place_cleared')

# ---- D8 unit_service.seq renumbered per unit by (date_start, original order); undated rows keep their place ----
byu = collections.defaultdict(list)
for i, r in enumerate(T['unit_service']): byu[r['unit_id']].append((int(r['seq']) if (r.get('seq') or '').isdigit() else 10**6, i, r))
nchg = 0
for u, rows in byu.items():
    rows.sort(key=lambda x: (x[0], x[1])); eff = ''; keyed = []
    for o, i, r in rows:
        if r['date_start']: eff = r['date_start']
        keyed.append(((r['date_start'] or eff), o, i, r))
    keyed.sort(key=lambda x: (x[0], x[1], x[2]))
    for n, (_, _, _, r) in enumerate(keyed, 1):
        if r['seq'] != str(n): r['seq'] = str(n); nchg += 1
log('D.unit_service.seq_renumbered', nchg)

# ---- C9 campaign tables ----
seen = set(); ce = []
for r in T['campaign_events']:
    k = (r['campaign_id'], r['event_id'])
    if k in seen: log('C.dedupe.campaign_events'); continue
    seen.add(k); ce.append(r)
T['campaign_events'] = ce
cnt = collections.Counter(); cmb = collections.Counter()
for r in ce:
    if r['role'] != 'campaign_record':
        cnt[r['campaign_id']] += 1
        if r['role'] == 'combat': cmb[r['campaign_id']] += 1
for c in T['campaigns']:
    c['n_events'] = str(cnt[c['campaign_id']]); c['n_combat'] = str(cmb[c['campaign_id']])
# round 4: campaign_units = (rows already there: service-text campaign phrases, classify.py members) + participants of every event now
# linked to the campaign (record event included), so campaigns linked after classify.py (curated campaign_id) get their units;
# n_units recomputed from it
pu = collections.defaultdict(set)
for p_ in T['event_participants']: pu[p_['event_id']].add(p_['unit_id'])
cu = collections.defaultdict(set)
for r in T['campaign_units']:
    if r.get('campaign_id') and r.get('unit_id'): cu[r['campaign_id']].add(r['unit_id'])
n0 = sum(len(v) for v in cu.values())
for r in ce: cu[r['campaign_id']] |= pu.get(r['event_id'], set())
for c in T['campaigns']:
    for eid in split(c.get('record_event_ids')): cu[c['campaign_id']] |= pu.get(eid, set())
log('C.campaign_units.added_from_member_participants', sum(len(v) for v in cu.values()) - n0)
T['campaign_units'] = [dict(campaign_id=k, unit_id=u) for k in sorted(cu) for u in sorted(cu[k])]
if HEAD.get('campaign_units') is None or len(HEAD['campaign_units']) < 2: HEAD['campaign_units'] = ['campaign_id', 'unit_id']
for c in T['campaigns']: c['n_units'] = str(len(cu.get(c['campaign_id'], ())))

# =====================================================================================
# final event-ref pass (merges above may have created new duplicates) + FK integrity
# =====================================================================================
remap_event_refs('Z')
if HEAD.get('unit_service') is not None:   # round 6: row_id stays unique whatever happened above
    unique_row_ids('unit_service', 'Z')
    LOG['Z.unit_service.row_id_duplicates'] = len(T['unit_service']) - len({r['row_id'] for r in T['unit_service']})
for eid, ls in CUR_LOCS.items():   # curated location lists win over anything a later merge unioned in
    if eid in EV and EV[eid]['locations'] != ls: EV[eid]['locations'] = ls
for r in T['unit_service']:        # round 5: curated service location lists likewise
    if r.get('_curloc') is not None and r['location_ids'] != r['_curloc']: r['location_ids'] = r['_curloc']
dedupe('event_participants', ['event_id', 'unit_id'], ('basis', 'sources'))
# round 5: campaign_events deduplicated and campaigns.n_events / n_combat recomputed once more, after every event change above
seen = set(); ce = []
for r in T['campaign_events']:
    k = (r['campaign_id'], r['event_id'])
    if k in seen or r['event_id'] not in EV: log('Z.campaign_events.dropped_dup_or_dead'); continue
    seen.add(k); ce.append(r)
T['campaign_events'] = ce
cnt = collections.Counter(); cmb = collections.Counter()
for r in ce:
    if r['role'] != 'campaign_record':
        cnt[r['campaign_id']] += 1
        if EV[r['event_id']].get('event_class') == 'combat': cmb[r['campaign_id']] += 1
for c in T['campaigns']:
    c['n_events'] = str(cnt[c['campaign_id']]); c['n_combat'] = str(cmb[c['campaign_id']])

# ---- R8 (round 8) row-level curation of links with no row id, applied last so every merge/dedupe has happened ----
# participant_fixes.csv  event_id,unit_id,field,value,reason   field: drop (=1, removes the link) or event_id (moves it; a link that
#   already exists at the target just absorbs basis/sources). Event ids are followed through merges, unit ids through unit merges.
# attachment_fixes.csv   unit_id,command_path_raw,date_from,date_to,field,value,reason   key = the row's final values;
#   field: drop (=1) or any unit_attachments column but unit_id/sources/chunk. A fix whose row already carries the value
#   (a re-run on cleaned output, where the key column itself was changed) is logged as already applied.
for fx in CR('participant_fixes') or []:
    eid, uid_ = eres((fx.get('event_id') or '').strip(), persist=False), umap.get((fx.get('unit_id') or '').strip(), (fx.get('unit_id') or '').strip())
    f, v = (fx.get('field') or '').strip(), (fx.get('value') or '').strip()
    rs = [p for p in T['event_participants'] if p['event_id'] == eid and p['unit_id'] == uid_]
    if f not in ('drop', 'event_id'): log('R8.participant_fix.bad_field'); continue
    if not rs:
        log('R8.participant_fix.already_applied_or_missing'); sample('R8.participant_fix.missing', [eid, uid_]); continue
    if f == 'drop':
        if v in ('1', 'true', 'True', 'yes'):
            T['event_participants'] = [p for p in T['event_participants'] if not (p['event_id'] == eid and p['unit_id'] == uid_)]
            log('R8.participant_fix.drop')
        continue
    y = eres(v, persist=False)
    if y not in EV: log('R8.participant_fix.bad_value'); sample('R8.participant_fix.bad_value', [eid, uid_, v]); continue
    tgt = [p for p in T['event_participants'] if p['event_id'] == y and p['unit_id'] == uid_]
    if tgt:
        for p in rs: tgt[0]['basis'] = ujoin(tgt[0]['basis'], p['basis']); tgt[0]['sources'] = srcjoin(tgt[0]['sources'], p['sources'])
        T['event_participants'] = [p for p in T['event_participants'] if not (p['event_id'] == eid and p['unit_id'] == uid_)]
    else:
        for p in rs: p['event_id'] = y
    log('R8.participant_fix.event_id')
# participant_adds.csv  event_id,unit_id,role,reason   (round 12) adds an (event, unit) link the Part II troop list
#   (events.union_units_raw) names but no unit_service row backs. Applied after every merge and after participant_fixes; ids are
#   followed through event merges / unit merges. role = the detachment text ('' = whole unit). basis 'curated_add', side from the
#   unit, sources = the event's DYER2 pages. Idempotent: an existing link is left alone (logged as already present).
UID_LIVE = {u['unit_id']: u for u in T['units']}
PXA = {(p['event_id'], p['unit_id']) for p in T['event_participants']}
for fx in CR('participant_adds') or []:
    eid = eres((fx.get('event_id') or '').strip(), persist=False)
    u0 = (fx.get('unit_id') or '').strip(); uid_ = umap.get(u0, u0)
    if eid not in EV or uid_ not in UID_LIVE:
        log('R12.participant_add.bad_id'); sample('R12.participant_add.bad_id', [fx.get('event_id'), u0]); continue
    if (eid, uid_) in PXA: log('R12.participant_add.already_present'); continue
    p = {c: '' for c in HEAD['event_participants']}
    p.update(event_id=eid, unit_id=uid_, side=UID_LIVE[uid_].get('side', ''), detachment=(fx.get('role') or '').strip(),
             basis='curated_add', sources=';'.join(s for s in split(EV[eid].get('sources')) if s.startswith('DYER2')))
    T['event_participants'].append(p); PXA.add((eid, uid_)); log('R12.participant_add.added')
UA_FIX_COLS = [c for c in (HEAD.get('unit_attachments') or []) if c not in ('unit_id', 'sources', 'chunk')]
for fx in CR('attachment_fixes') or []:
    k = {c: (fx.get(c) or '').strip() for c in ('unit_id', 'command_path_raw', 'date_from', 'date_to')}
    k['unit_id'] = umap.get(k['unit_id'], k['unit_id'])
    f, v = (fx.get('field') or '').strip(), (fx.get('value') or '').strip()
    if f != 'drop' and f not in UA_FIX_COLS: log('R8.attachment_fix.bad_field'); continue
    rs = [r for r in T['unit_attachments'] if all(r.get(c, '') == x for c, x in k.items())]
    if not rs:
        k2 = dict(k, **({f: v} if f in k else {}))
        done = f != 'drop' and any(all(r.get(c, '') == x for c, x in k2.items()) and r.get(f, '') == v for r in T['unit_attachments'])
        log('R8.attachment_fix.already_applied' if done else 'R8.attachment_fix.skipped_missing')
        if not done: sample('R8.attachment_fix.missing', list(k.values()))
        continue
    if f == 'drop':
        if v in ('1', 'true', 'True', 'yes'):
            gone_ = {id(r) for r in rs}; T['unit_attachments'] = [r for r in T['unit_attachments'] if id(r) not in gone_]
            log('R8.attachment_fix.drop', len(rs))
        continue
    for r in rs:
        if r.get(f, '') != v: r[f] = v; log(f'R8.attachment_fix.{f}')

# ---- R9 (round 9), applied last ----
# event_fixes union_* (kept through D4b): the event id followed through every later merge.
for (eid, f), v in EV_LOSS_CUR.items():
    y = eres(eid, persist=False)
    if y in EV and EV[y].get(f, '') != v: EV[y][f] = v; log(f'R9.event_fix.{f}')
# location_fixes coords / regeocode: 'coords' with 'lat;lon' writes a geocode row (method curated, confidence high); with an empty
# value it writes an empty row (method curated_none) that geocode.py keeps, so the place stays unmapped instead of being re-guessed
# (a plain re-geocode would repeat the same query and hit). After the C4 state-change removal, so it survives it.
if LCOORDS:
    GEO = {g['location_id']: g for g in T['geocodes']}
    GH = HEAD.get('geocodes') or ['location_id', 'lat', 'lon', 'method', 'query', 'osm_display', 'confidence']
    for a, (act, v) in LCOORDS.items():
        a = lres(a)
        if a not in LOC: log(f'R9.location_{act}.skipped_missing'); continue
        lat, lon = v.split(';') if v else ('', '')
        g = {c: '' for c in GH}; g.update(location_id=a, lat=lat, lon=lon, method='curated' if v else 'curated_none', confidence='high' if v else '')
        if a in GEO:
            if all(GEO[a].get(c, '') == g[c] for c in ('lat', 'lon', 'method')): continue
            GEO[a].clear(); GEO[a].update(g)
        else: T['geocodes'].append(g); GEO[a] = g
        log('R9.location_coords_set' if v else 'R9.location_coords_cleared')

ids = {'event': set(EV), 'dropped': set(DROP), 'unit': {u['unit_id'] for u in T['units']}, 'location': {l['location_id'] for l in T['locations']},
       'person': {p['person_id'] for p in T['persons']}, 'command': {c['command_id'] for c in T['commands']},
       'campaign': {c['campaign_id'] for c in T['campaigns']}}
FK = [('unit_service', 'event_id', 'event', 0), ('event_participants', 'event_id', 'event', 0), ('loss_records', 'event_id', 'event', 0),
      ('naval_events', 'event_id', 'event', 0), ('campaign_events', 'event_id', 'event', 0), ('opposing_forces', 'event_ids', 'event', 1),
      ('campaign_events', 'campaign_id', 'campaign', 0), ('unit_service', 'unit_id', 'unit', 0), ('event_participants', 'unit_id', 'unit', 0),
      ('unit_attachments', 'unit_id', 'unit', 0), ('command_troops', 'unit_id', 'unit', 0), ('loss_records', 'unit_id', 'unit', 0),
      ('campaign_units', 'unit_id', 'unit', 0), ('movements', 'unit_ids', 'unit', 1), ('command_troops', 'command_id', 'command', 0),
      ('command_commanders', 'command_id', 'command', 0), ('command_commanders', 'person_id', 'person', 0),
      ('events', 'locations', 'location', 1), ('unit_service', 'location_ids', 'location', 1), ('naval_events', 'location_ids', 'location', 1),
      ('movements', 'from_location_id', 'location', 0), ('movements', 'to_location_id', 'location', 0),
      ('movements', 'via_location_ids', 'location', 1), ('geocodes', 'location_id', 'location', 0)]
# curated command ids for commander rows with an empty command_id (curation/cc_fixes.csv: person_id,date_from,date_to,raw_command,command_id)
ccf = {(r['person_id'], r['date_from'], r['date_to'], r['raw_command']): cmap.get(r['command_id'], r['command_id']) for r in CR('cc_fixes')}
n_cc = 0
for r in T['command_commanders']:
    if not r.get('command_id'):
        k = (r.get('person_id', ''), r.get('date_from', ''), r.get('date_to', ''), r.get('command_raw', ''))
        if k in ccf and ccf[k] in ids['command']: r['command_id'] = ccf[k]; n_cc += 1
LOG['cc_fixes_applied'] = n_cc
# round 9: commander_fixes.csv  person_id,command_id,date_from,date_to,field,value,reason
#   key = the row's values after every merge/split above (person and command ids followed through merges; command_id '' for an
#   unlinked row); field: drop (=1) | command_id (re-target; '' unlinks) | person_id (re-target to an existing person) |
#   date_from | date_to (ISO 18xx or ''). All fixes sharing one key are applied together to every row carrying it, so a row can
#   get new dates and a command in one step. Afterwards rows that became identical (command, person, dates, and command_raw when
#   unlinked) merge, sources/chunk joined. Idempotent: on a re-run the original key no longer matches; if a row carries the fixed
#   values the group is logged as already applied.
CCF = collections.OrderedDict()
for fx in CR('commander_fixes') or []:
    k = tuple((fx.get(c) or '').strip() for c in ('person_id', 'command_id', 'date_from', 'date_to'))
    k = (pmap.get(k[0], k[0]), cmap.get(k[1], k[1]), k[2], k[3])
    f, v = (fx.get('field') or '').strip(), (fx.get('value') or '').strip()
    if f not in ('drop', 'command_id', 'person_id', 'date_from', 'date_to'): log('R9.commander_fix.bad_field'); continue
    if f == 'command_id': v = cmap.get(v, v)
    if f == 'person_id': v = pmap.get(v, v)
    if (f == 'command_id' and v and v not in ids['command']) or (f == 'person_id' and v not in ids['person']) \
            or (f in ('date_from', 'date_to') and v and not re.fullmatch(r'18\d\d(-(0[1-9]|1[0-2])(-(0[1-9]|[12]\d|3[01]))?)?', v)):
        log('R9.commander_fix.bad_value'); sample('R9.commander_fix.bad_value', [list(k), f, v]); continue
    CCF.setdefault(k, {})[f] = v
cc_touched = []
for k, ch in CCF.items():
    rs = [r for r in T['command_commanders'] if (r['person_id'], r['command_id'], r['date_from'], r['date_to']) == k]
    if not rs:
        if ch.get('drop') in ('1', 'true', 'True', 'yes'): log('R9.commander_fix.already_applied_or_missing'); continue
        k2 = (ch.get('person_id', k[0]), ch.get('command_id', k[1]), ch.get('date_from', k[2]), ch.get('date_to', k[3]))
        done = k2 != k and any((r['person_id'], r['command_id'], r['date_from'], r['date_to']) == k2 for r in T['command_commanders'])
        log('R9.commander_fix.already_applied' if done else 'R9.commander_fix.skipped_missing')
        if not done: sample('R9.commander_fix.missing', list(k))
        continue
    if ch.get('drop') in ('1', 'true', 'True', 'yes'):
        gone_ = {id(r) for r in rs}; T['command_commanders'] = [r for r in T['command_commanders'] if id(r) not in gone_]
        log('R9.commander_fix.drop', len(rs)); continue
    for r in rs:
        for f, v in ch.items():
            if f != 'drop' and r[f] != v: r[f] = v; log(f'R9.commander_fix.{f}')
        cc_touched.append(r)
if cc_touched:
    def _cck(r): return (r['command_id'], r['person_id'], r['date_from'], r['date_to'], '' if r['command_id'] else ckey(r['command_raw']))
    hot = {_cck(r) for r in cc_touched}; seen_ = {}; dead_ = set()
    for r in T['command_commanders']:
        kk = _cck(r)
        if kk not in hot: continue
        q = seen_.get(kk)
        if q is None: seen_[kk] = r; continue
        q['sources'] = srcjoin(q['sources'], r['sources']); q['chunk'] = srcjoin(q['chunk'], r['chunk'])
        for c in ('rank', 'command_raw', 'name_raw'):
            if not q.get(c) and r.get(c): q[c] = r[c]
        dead_.add(id(r)); log('R9.commander_fix.identical_rows_merged')
    T['command_commanders'] = [r for r in T['command_commanders'] if id(r) not in dead_]
fkr = {}
for t, c, p, multi in FK:
    vals = [x for r in T[t] for x in (split(r.get(c)) if multi else [r.get(c, '')]) if x]
    fkr[f'{t}.{c}'] = sum(1 for v in vals if v not in ids[p])
xw = collections.Counter()
for r in T['crosswalk']:
    t = r['table']; pool = ids.get(t, None)
    if pool is None: continue
    if r['canonical_id'] not in pool and not (t == 'event' and r['canonical_id'] in DROP): xw[t] += 1
for t, n in xw.items(): fkr[f'crosswalk.canonical_id[{t}]'] = n
LOG['fk_missing'] = fkr


# =====================================================================================
# round 19 (P): text polish. (1) A unit_service sentence that carries several dated clauses and was copied onto one row per
# date ("Mustered out at Pine Bluff, Ark., October 1, 1865, and discharged at Fort Leavenworth, Kansas, October 30, 1865." on
# both the Oct 1 and Oct 30 rows) is split so each row keeps only the clause holding its own date_raw ("Mustered out at Pine
# Bluff, Ark., October 1, 1865." / "Discharged at Fort Leavenworth, Kansas, October 30, 1865."). Conservative: every row of the
# (unit_id, text) group must have a distinct date_raw found exactly once in the text and inside exactly one clause; clause cuts
# are '. ' (not after an abbreviation), '; ', ', [and] <verb>' and ' and mustered out/discharged/thence', never inside
# parentheses. An undated clause stays with the nearest preceding dated clause (leading ones with the first). The original
# sentence is kept in unit_service.text_raw, and row_id is still computed from it. (2) Whitespace and stray-punctuation cleanup
# of display text fields: runs of spaces collapsed, ' ,' / ' ;' -> ',' / ';', a trailing ',' or ', and' on unit_service.text
# becomes '.'. Raw tabular fields (losses_raw, loss_records.raw, JSON columns, index lines in events.summary) are not touched.
# top-level clause boundaries: sentence end, semicolon, ", and <verb>", ", thence", " and <verb>"
VERB = r'(?:mustered|discharged|disbanded|consolidated|transferred|moved|marched|march|duty|thence|left|arrived|reached|embarked|ordered|garrison|reorganized|returned|relieved|stationed|sailed)\b'
VERB2 = r'(?:mustered out|discharged|thence)\b'
BND = re.compile(r'\.\s+(?=[A-Z(])|;\s+|,\s+(?:and\s+)?(?=' + VERB + r')|\s+and\s+(?=' + VERB2 + r')')
ABBR = re.compile(r'(?:\b[A-Z]|\b(?:Co|Cos|Ft|Mt|St|Gen|Col|Capt|Lieut|Lt|Maj|Brig|Va|Md|Ky|Ga|Ala|Ark|Tenn|Miss|Mo|Kan|Ind|Ill|Pa|Del|Fla|La|Tex|Ter|Hts|Jct|Sta|No|Vols|Inf|Cav|Arty|Regt|Bn|Sergt|Corp|Pvt|Mass|Conn|Mich|Wis|Minn|Neb|Ia|Cal|Ore|Colo|Dak|Ariz|N\.?\s?[CYJHM]|S\.?\s?C|W\.?\s?Va|D\.?\s?C|Jan|Feb|Aug|Sept|Oct|Nov|Dec|Ft|Dept|Div|Dist|Mil|Pt|Is|Isl|Bks|Ry|Brig|R\.\s?R|Ry|vs|viz|etc))$')
STNEXT = re.compile(r'(?:Ala|Ark|Cal|Colo|Conn|Del|Fla|Ga|Ill|Ills|Ind|Ia|Kan|Kans|Ky|La|Md|Mass|Me|Mich|Minn|Miss|Mo|Neb|Nev|Ohio|Ore|Pa|Tenn|Tex|Va|Vt|Wis|Ter|Dak|Ariz|N\.\s?[CYJHM]|S\.\s?C|W\.\s?Va|D\.\s?C|R\.\s?I)\b\.?|[a-z]')   # round 22: an OCR '.' after a place ('Jacksonville. Fla.') is no sentence end
def _spans(text):
    """yield (start,end) of clauses at top paren level"""
    cuts = []; depth = 0
    for m in BND.finditer(text):
        pre = text[:m.start()]
        if pre.count('(') != pre.count(')'): continue
        if text[m.start()] == '.' and ABBR.search(pre): continue
        if text[m.start()] == '.' and STNEXT.match(text[m.end():]): continue
        cuts.append(m)
    out = []; s = 0
    for m in cuts:
        out.append((s, m.start() + (1 if text[m.start()] == '.' else 0))); s = m.end()
    out.append((s, len(text)))
    return [(a, b) for a, b in out if text[a:b].strip()]
LEAD = re.compile(r'^(?:and|then)\s+', re.I)
def tidy(c):
    c = LEAD.sub('', c.strip()).strip(' ,;')
    c = c.rstrip('.').rstrip()
    if c.count('(') > c.count(')') and c.startswith('('): c = c[1:]
    if c.count(')') > c.count('(') and c.endswith(')'): c = c[:-1]
    c = c.strip(' ,;')
    return (c[:1].upper() + c[1:] + '.') if c else c
# round 20: garbled date_raw anchors. When a date_raw is not found exactly once as written, it is cleaned (leading 'and'/'till',
# trailing '.', ', and' cut) and, failing that, reduced to the one date expression inside it that agrees with the row's
# date_start (month, and day when given). A day-only reference ('22' or 'July 19' where the text reads 'May 19 and 22' /
# 'July 10 and 19') is matched as a bare number whose nearest preceding month name in the text is the row's month. Each anchor
# must still be found exactly once; anything else leaves the group alone.
_MON = {'jan': 1, 'feb': 2, 'mar': 3, 'mch': 3, 'apr': 4, 'may': 5, 'jun': 6, 'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12}
_MONRE = r'(?:Jan(?:uary|y)?|Feb(?:ruary|y)?|Mar(?:ch)?|Mch|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sept?(?:ember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?'
_DEXP = re.compile(r'\b(' + _MONRE + r')(?:\s+(\d{1,2})(?:-(?:' + _MONRE + r'\s+)?\d{1,2})?)?(?:,?\s+18\d\d)?(?!\w)')
_MONTOK = re.compile(r'\b' + _MONRE + r'(?=[\s,])')
def _mnum(tok): return _MON.get(tok.lower()[:3]) if tok else None
def _anchor(text, d, ds):
    """yield candidate (pos, len), how for a date_raw, best first; each candidate occurs exactly once in text"""
    def once(sub):
        h = [m.start() for m in re.finditer(re.escape(sub), text)] if sub else []
        return (h[0], len(sub)) if len(h) == 1 else None
    r = once(d)
    if r: yield r, 'exact'
    c = re.sub(r'^(?:and|till|until)\s+', '', d.strip()); c = re.sub(r'(?:[,\s]+and)?[\s.,]+$', '', c)
    r = once(c) if c != d else None
    if r: yield r, 'cleaned'
    dm = int(ds[5:7]) if len(ds) >= 7 else None; dd = int(ds[8:10]) if len(ds) >= 10 else None
    if dm is None: return
    ex = [m for m in _DEXP.finditer(c) if _mnum(m.group(1)) == dm and (not m.group(2) or dd is None or int(m.group(2)) == dd)]
    if len(ex) == 1:
        r = once(ex[0].group(0).rstrip(' .,'))
        if r: yield r, 'date_expr'
    m = re.fullmatch(r'(?:(' + _MONRE + r')\s+)?(\d{1,2})(?:-\d{1,2})?', c)
    if m and (not m.group(1) or _mnum(m.group(1)) == dm) and dd == int(m.group(2)):
        h = []
        for x in re.finditer(r'(?<![\d-])' + re.escape(m.group(2)) + r'(?![\d])', text):
            mons = list(_MONTOK.finditer(text[:x.start()]))
            if mons and _mnum(mons[-1].group(0)) == dm and not re.search(r'18\d\d$', text[:x.end()]): h.append(x.start())
        if len(h) == 1: yield (h[0], len(m.group(2))), 'day_only'
ANCHOR_HOW = collections.Counter(); LEFT_WHY = collections.Counter()
def split_group(text, date_raws, date_starts=None):
    """return list of new texts aligned to date_raws, or None (leave unchanged)"""
    if len(set(date_raws)) < 2 or any(not d for d in date_raws): LEFT_WHY['blank_date_raw'] += 1; return None
    sp = _spans(text)
    if len(sp) < 2: LEFT_WHY['one_clause'] += 1; return None
    idx = []; how = []
    for d, ds in zip(date_raws, date_starts or [''] * len(date_raws)):
        got = None; anyc = False
        for (p, n), hw in _anchor(text, d, ds or ''):
            anyc = True
            k = [i for i, (a, b) in enumerate(sp) if a <= p and p + n <= b]
            if len(k) == 1: got = (k[0], hw); break
        if not got: LEFT_WHY['date_spans_clauses' if anyc else 'date_not_found_once'] += 1; return None
        idx.append(got[0]); how.append(got[1])
    if len(set(idx)) != len(set(date_raws)): LEFT_WHY['dates_share_clause'] += 1; return None
    # undated clauses attach to the nearest preceding dated clause (leading ones to the first)
    owners = sorted(set(idx)); seg = {}
    for i in range(len(sp)):
        prev = [o for o in owners if o <= i]; o = prev[-1] if prev else owners[0]
        seg.setdefault(o, []).append(i)
    res = []
    for k in idx:
        # round 20: a row's clauses are contiguous, so they are cut from the sentence as one piece (', thence to X' keeps its
        # comma and lower case instead of becoming a new sentence 'Thence to X.')
        res.append(tidy(text[sp[seg[k][0]][0]:sp[seg[k][-1]][1]]))
    ANCHOR_HOW.update(how)
    return res

_svc_groups = collections.defaultdict(list)
for r in T['unit_service']: _svc_groups[(r['unit_id'], r['text'])].append(r)
for (u_, txt_), rows_ in _svc_groups.items():
    if len(rows_) < 2 or len({x['date_raw'] for x in rows_}) < 2: continue
    new_ = split_group(txt_, [x['date_raw'] for x in rows_], [x['date_start'] for x in rows_])
    if not new_: log('P.unit_service.multi_clause_left'); continue
    pat_ = 'mustered_out+discharged' if re.search(r'mustered out', txt_, re.I) and re.search(r'discharged', txt_, re.I) else \
        'thence' if re.search(r'\bthence\b', txt_) else 'duty_till' if re.search(r'\bduty\b.*\btill\b', txt_) else \
        'semicolon_list' if ';' in txt_ else 'sentences' if re.search(r'\.\s+[A-Z]', txt_) else 'other'
    log('P.unit_service.multi_clause_groups_split'); log('P.unit_service.multi_clause_split_by_pattern.' + pat_)
    for x, t_ in zip(rows_, new_):
        if t_ and t_ != txt_:
            x['text_raw'] = x.get('text_raw') or txt_; x['text'] = t_
            log('P.unit_service.rows_text_split'); sample('P.unit_service.rows_text_split', [x['row_id'], x['date_raw'], txt_, t_])
for k_, v_ in ANCHOR_HOW.items(): LOG['P.unit_service.split_anchor.' + k_] = v_
for k_, v_ in LEFT_WHY.items(): LOG['P.unit_service.multi_clause_left_reason.' + k_] = v_

# round 20 (2): a split row left with a dangling 'there' ("Duty there till April, 1863.") gets the place back ("Duty at Helena,
# Ark., till April, 1863.") when the row has exactly one location id, that location's name is plain (letters, spaces, '.', "'"),
# the original sentence (text_raw) names it exactly once and the split text does not; 'there' must occur once. The place is
# copied as written in the sentence, with a following state abbreviation when present. Otherwise the text is left.
_LOCN = {l['location_id']: l['name'] for l in T.get('locations', [])}
for x in T['unit_service']:
    raw_ = x.get('text_raw') or ''
    if not raw_ or raw_ == x['text'] or len(re.findall(r'\bthere\b', x['text'])) != 1: continue
    ids_ = [i for i in (x['location_ids'] or '').split(';') if i]
    nm_ = _LOCN.get(ids_[0], '') if len(ids_) == 1 else ''
    if not nm_ or len(nm_) < 3 or not re.fullmatch(r"[A-Z][A-Za-z.' ]+", nm_) or nm_ in x['text']:
        log('P.unit_service.there_left'); continue
    ms_ = list(re.finditer(r'(?<![\w])' + re.escape(nm_) + r"(?:,\s+[A-Z][a-z]{0,5}\.(?:\s?[A-Z][a-z]{0,4}\.)?)?(?![\w'])", raw_))
    if len(ms_) != 1: log('P.unit_service.there_left'); continue
    pl_ = ms_[0].group(0)
    t_ = re.sub(r'(?:,\s*|\s)\bthere\b', lambda m: ' at ' + pl_, x['text'], count=1)
    t_ = re.sub(re.escape('at ' + pl_) + r'(?=\s+(?:till|until|to|from|and)\b)', lambda m: m.group(0) + (',' if pl_.endswith('.') and ',' in pl_ else ''), t_)
    log('P.unit_service.there_replaced'); sample('P.unit_service.there_replaced', [x['row_id'], x['text'], t_], 40)
    x['text'] = t_

# round 21 (1): Part II troop lists copied into display text. A DYER2 state-table line ("Nov. 27-Dec. 6 March to relief of
# Knoxville ILLINOIS--... INDIANA--...") gives every listed unit a service row whose text is the whole line. The text is cut
# before the first 'STATE--' marker: one or more all-capital words of 2+ letters (or 'U. S.') followed by '--' (a space before
# the dashes allowed), preceded by at least 4 characters of description holding a lower-case word. A ' --' left dangling is
# dropped. Applied to unit_service.text and movements.text (original kept in text_raw) and to each ';' piece of events.summary
# (original in summary_raw). events.union_units_raw is a troop list by design and is not touched; 'Index entry: X, N. C. --
# Skir ...' pieces have no capital-word marker and are left.
TROOP_MARK = re.compile(r'\s+(?:[A-Z]{2,}[A-Z\']*|U\.\s?S\.)(?:\s+(?:[A-Z]{2,}[A-Z\']*|U\.\s?S\.))*\s?-{2,}')
def cut_troops(v):
    m = TROOP_MARK.search(v or '')
    if not m or m.start() < 4: return None
    head = re.sub(r'[\s,;:]*-*\s*$', '', v[:m.start()]).rstrip()
    if len(head) < 4 or not re.search(r'\b[a-z]{2,}', head) and not re.search(r'[A-Z][a-z]+', head): return None
    return head
for t_ in ('unit_service', 'movements'):
    for x in T.get(t_, []):
        h_ = cut_troops(x.get('text'))
        if h_ and h_ != x['text']:
            x['text_raw'] = x.get('text_raw') or x['text']
            sample(f'R21.{t_}.troop_list_cut', [x.get('row_id') or x.get('movement_id'), x['text'][:200], h_])
            x['text'] = h_; log(f'R21.{t_}.troop_list_cut')
for e in T['events']:
    v = e.get('summary') or ''
    if not TROOP_MARK.search(v): continue
    out = []
    for pc in v.split(';'):
        h_ = cut_troops(pc)
        if h_ and h_ != pc: log('R21.events.summary.troop_list_piece_cut'); out.append(h_)
        else: out.append(pc)
    nv = ';'.join(out)
    if nv != v:
        e['summary_raw'] = e.get('summary_raw') or v; e['summary'] = nv; log('R21.events.summary.rows_cut')
        sample('R21.events.summary.rows_cut', [e['event_id'], v[:300], nv[:300]])
LOG['R21.left_with_marker.unit_service'] = sum(1 for x in T['unit_service'] if TROOP_MARK.search(x['text'] or ''))
LOG['R21.left_with_marker.events.summary'] = sum(1 for e in T['events'] if TROOP_MARK.search(e.get('summary') or ''))

# round 21 (2): service_type 'surrender' for rows that record the surrender of an enemy army or force the unit took part in
# ("Surrender of Lee and his army", "Surrender of Johnston", "Surrender of Vicksburg July 4", "Received surrender of ...").
# Only rows typed capture or other are retyped (a battle/siege/pursuit row that ends in a surrender keeps its type). Rows
# where the unit itself surrendered ("Regiment surrendered", "Surrendered to Price", "Surrender of Lexington", Harper's Ferry,
# Plymouth, Dalton, Part II 'Surrender, Russellville' lines) stay capture.
SURR = re.compile(r"^\W*(?:[A-Z][\w'.]*(?:\s+[A-Z][\w'.]*)*\s+[A-Z][a-z]*\.?\s+\d{1,2},?\s+)?\(?(?:Surrender\)?\s+of\s+(?:Gen(?:eral|\.)?\s+)?"
                  r"(?:Lee|Johnston|Johnson|Dick\s+Taylor|Kirby\s+Smith|Vicksburg|Port\s+Hudson|Fort\s+St\.?\s+Phill?ip|Fort\s+Gaines|Fort\s+Morgan|Morgan\s+near)\b"
                  r"|Received\s+(?:the\s+)?surrender\s+of\b)", re.I)
for x in T['unit_service']:
    t_ = x['text'] or ''
    if x['service_type'] in ('capture', 'other') and SURR.search(t_) and not re.search(r'\bsurrendered\b', t_, re.I):
        log(f"R21.unit_service.service_type_surrender.from_{x['service_type']}"); x['service_type'] = 'surrender'
        sample('R21.unit_service.service_type_surrender', [x['row_id'], t_[:150]])

# round 20 (3): service_type 'discharged' for rows whose text starts with 'Discharged' (typed mustered_out before; the site's
# prep_detail.py already shows them as DISCHARGED).
for x in T['unit_service']:
    if x['service_type'] == 'mustered_out' and re.match(r'\s*Discharged\b', x['text'] or ''):
        x['service_type'] = 'discharged'; log('P.unit_service.service_type_discharged')

# round 20 (4): events.name_variants / union_units_raw / summary: ';' pieces repeated by earlier event merges are dropped,
# compared case-, whitespace- and punctuation-blind (first spelling kept). In union_units_raw that also holds a Part II
# state-block troop list ('IOWA--3d and 4th Cavalry; ...'), a repeated piece is only dropped when it names a state itself
# and has no '--', so block pieces ('93d Infantry.') are never dropped. In summary, a sentence repeated inside the field is
# dropped too. Originals kept in name_variants_raw / union_units_raw_orig / summary_raw (only when changed).
_STATES = r'(?:Alabama|Arkansas|California|Colorado|Connecticut|Dakota|Delaware|Florida|Georgia|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|Ohio|Oregon|Pennsylvania|Rhode Island|South Carolina|Tennessee|Texas|Vermont|Virginia|West Virginia|Washington|Wisconsin|U\.\s?S\.|United States|Colored|Veteran Reserve)'
def _nk(v): return re.sub(r'\s+', ' ', re.sub(r'[^\w\s]', ' ', v.lower())).strip()
for e in T['events']:
    for f_, rf_ in (('name_variants', 'name_variants_raw'), ('union_units_raw', 'union_units_raw_orig'), ('summary', 'summary_raw')):
        v = e.get(f_) or ''
        if ';' not in v and f_ != 'summary': continue
        blk = f_ == 'union_units_raw' and '--' in v
        seen = set(); out = []
        for pc in v.split(';'):
            k = _nk(pc)
            if k and k in seen and (not blk or ('--' not in pc and re.search(_STATES, pc))):
                log(f'P.events.{f_}.dup_piece_dropped'); continue
            if k: seen.add(k)
            out.append(pc.strip() if f_ != 'union_units_raw' or not blk else pc)
        if f_ == 'summary':
            ss = set(); o2 = []
            for pc in out:
                sents = re.split(r'(?<=[a-z0-9)]{3}\.)\s+(?=[A-Z])', pc); keep = []
                for st in sents:
                    k = _nk(st)
                    if len(k) > 20 and k in ss: log('P.events.summary.dup_sentence_dropped'); continue
                    ss.add(k); keep.append(st)
                if keep: o2.append(' '.join(keep))
            out = o2
        nv = ';'.join(out)
        if nv != v and _nk(nv.replace(';', ' ')) != _nk(v.replace(';', ' ')):
            e[rf_] = e.get(rf_) or v; e[f_] = nv; log(f'P.events.{f_}.rows_deduped')
            sample(f'P.events.{f_}.rows_deduped', [e['event_id'], v[:300], nv[:300]], 15)

# round 22 (S): one unit_service row whose text holds several dated events ("Moved to Savannah, Ga., June 1, thence to
# Georgetown, S.C., June 15.") becomes one row per event. Conservative rules:
#  - a cut is made only right after a date expression (month + day / month + year, optional range and year) at top paren level,
#    and only before: ', thence' / '; thence', '; ', '. <Capital>', ', [and] <event verb>' (moved, march, duty, mustered out,
#    discharged, embarked, ...) or ', [and] to <Place>' (a move chain). Never before a month name (date ranges and 'May 19 and
#    22' stay one event), and never before 'Co.'/'Company'/'"A"' (company lists are left to companies.py).
#  - both sides must keep a content word (a DYER2 'Dec. 26-Jan. 2, '64. Scout ...' line is not cut) and every part must carry its
#    own date, or a 'till'/'until' date (a 'duty there till X' part starts where the previous part ends).
#  - skipped: rows whose text starts with a date, '(' or a company word, rows whose text another row of the unit shares (step P
#    owns those), and rows whose parsed dates do not reproduce the row's own date_start.
# The first part keeps row_id; part k>1 gets row_id + '-s<k>'. Years run forward/backward from the part matching the row's
# date_start (rollover when the month goes back). text_raw keeps the whole original sentence. service_type comes from the
# part's leading verb (the original's when none is recognised; 'thence'/'to' parts take the previous part's move type).
# location_ids: an original id is kept on the parts that name it; places named after to/at/near/from/via that no original id
# covers are looked up by name (+ state when written) and added only when exactly one location matches. event_id/event_name
# stay on the part that names the event (first part when none does). A 'there' in a later part becomes the previous part's place.
_SMON = r'(?:Jan(?:uary|y)?|Feb(?:ruary|y)?|Mar(?:ch)?|Mch|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sept?(?:ember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)'
_SYR = r"(?:18\d\d|'\d\d)"
_SDATE = re.compile(r'\b(' + _SMON + r')\.?(?:\s+(\d{1,2})(?:st|d|nd|rd|th)?)?(?:\s*-\s*(?:(' + _SMON + r')\.?\s+)?(\d{1,2}))?(?:,?\s+(' + _SYR + r'))?(?![\w-])')
_SVERB = (r"(?i:moved|move|movement|return|returned|marched|march|duty|(?:there\s+)?mustered|reenlisted|re-enlisted|discharged|embarked|sailed|ordered|returned|arrived|reached|left|"
          r"garrison|consolidated|transferred|reorganized|relieved|stationed|veteranized|re-enlisted|on\s+veteran\s+furlough|then|"
          r"(?:provost|garrison|guard|picket|post|outpost|patrol|railroad|fatigue|scout|escort)(?:\s+(?:and\s+)?[a-z]+)?\s+duty)\b")
_SBND = re.compile(r'(?:,?\s+(?=thence\b)|;\s+(?=thence\b))|;\s+|\.\s+(?=[A-Z])|,\s+(?:and\s+)?(?=' + _SVERB + r')|\s+and\s+(?=' + _SVERB + r')|,\s+(?:and\s+)?(?=to\s+[A-Z])|\s+and\s+(?=to\s+[A-Z])|,?\s+and\s+(?=at\s+[A-Z])|,\s+(?=At\s+[A-Z])')
_SDEND = re.compile(r'(?:\b' + _SMON + r'\.?(?:(?:\s+\d{1,2})(?:\s*-\s*(?:' + _SMON + r'\.?\s+)?\d{1,2})?(?:,?\s+' + _SYR + r')?|,?\s+' + _SYR + r'))\.?$')   # a day or a year: a bare month does not end a clause
_SCO = re.compile(r'''^\W*(?:Co\.|Cos\.|Co's|Company|Companies|"[A-M]"|Detachment|Battery|Batteries|Section)''')
_SCONT = re.compile(r'\b[a-z]{3,}\b|\b[A-Z][a-z]{2,}\b')
_ST = {'ala': 'AL', 'ark': 'AR', 'cal': 'CA', 'colo': 'CO', 'conn': 'CT', 'del': 'DE', 'dc': 'DC', 'fla': 'FL', 'ga': 'GA', 'ill': 'IL', 'ind': 'IN',
       'ia': 'IA', 'iowa': 'IA', 'kan': 'KS', 'kans': 'KS', 'ky': 'KY', 'la': 'LA', 'me': 'ME', 'md': 'MD', 'mass': 'MA', 'mich': 'MI', 'minn': 'MN',
       'miss': 'MS', 'mo': 'MO', 'neb': 'NE', 'nc': 'NC', 'nh': 'NH', 'nj': 'NJ', 'ny': 'NY', 'ohio': 'OH', 'pa': 'PA', 'ri': 'RI', 'sc': 'SC',
       'tenn': 'TN', 'tex': 'TX', 'vt': 'VT', 'va': 'VA', 'wva': 'WV', 'wis': 'WI', 'dak': 'DT', 'ore': 'OR', 'nm': 'NM', 'ter': ''}
_STYPE = [(r'moved|move|movement|return(?:ed)?|embarked|sailed|ordered|returned|arrived|reached|left|then', 'moved'), (r'marched|march', 'march'),
          (r'(?:provost|guard|picket|post|outpost|patrol|railroad|fatigue|scout|escort)(?:\s+(?:and\s+)?[a-z]+)?\s+duty', 'duty'), (r'duty|stationed', 'duty'), (r'mustered\s+out', 'mustered_out'), (r'discharged', 'discharged'), (r'mustered\s+in|organized', 'mustered'),
          (r'garrison', 'garrison'), (r'(?:regiment\s+)?re-?enlisted', 'veteranized'), (r'assigned|attached', 'attachment_note'), (r'consolidated', 'consolidated'), (r'veteranized|re-enlisted', 'veteranized'), (r'on\s+veteran\s+furlough|furlough', 'furlough'),
          (r'expedition', 'expedition'), (r'battles?', 'battle'), (r'skirmish(?:es)?', 'skirmish'), (r'actions?', 'action'), (r'engagements?', 'engagement'),
          (r'siege', 'siege'), (r'assaults?', 'assault'), (r'operations', 'operations'), (r'campaign', 'campaign'), (r'pursuit', 'pursuit'),
          (r'reconnaissance', 'reconnaissance'), (r'scout', 'scout'), (r'raid', 'raid'), (r'occupation', 'occupation'), (r'demonstrations?', 'demonstration'),
          (r'capture', 'capture'), (r'surrender', 'surrender'), (r'affair', 'affair'), (r'guard', 'guard'), (r'picket', 'picket'), (r'review', 'review')]
_LOCBY = collections.defaultdict(list); _LOCNM = collections.defaultdict(list)
for l in T.get('locations', []):
    _LOCNM[l['name'].lower()].append(l)
    for v in {l['name']} | {re.sub(r',.*', '', x).strip() for x in split(l.get('variants'))}:
        if v and re.fullmatch(r"[A-Z][\w'. ]+", v) and not re.match(r'(?:Duty|At|Advance|Moved|Reorganized)\b', v): _LOCBY[v.lower()].append(l)
_LBYID = {l['location_id']: l for l in T.get('locations', [])}
def _syr(y): return int(y) if y and y[0] == '1' else (1800 + int(y[1:])) if y else None
def _sdates(c):
    """date expressions in clause c outside a leading 'till': list of (match, kind) kind in start/till"""
    out = []
    for m in _SDATE.finditer(c):
        till = re.search(r'\b(?:till|until|to)\s*$', c[:m.start()])   # 'to <date>' is an end date (after a start it closes the range)
        if not m.group(2) and not m.group(5) and not re.search(r'\b(?:till|until)\s*$', c[:m.start()]): continue   # a bare month name ('May') is a date only after till/until
        if m.group(1) == 'May' and not m.group(2) and not m.group(5) and not till: continue
        out.append((m, 'till' if till else 'start'))
    return out
def _scuts(text):
    cuts = []
    for m in _SBND.finditer(text):
        pre = text[:m.start()]
        if pre.count('(') != pre.count(')') or pre.count('"') % 2: continue
        if text[m.start()] == '.' and STNEXT.match(text[m.end():]): continue
        if not _SDEND.search(pre.rstrip(',')): continue
        if re.match(r'\s*(?:(?:to|till|until|and)\s+)?' + _SMON + r'\b', text[m.end():]): continue
        if _SCO.match(text[m.end():]) or re.match(r'(?:Att|Attached|Art|Assigned|Assd)\b', text[m.end():]): continue
        cuts.append(m)
    sp = []; s = 0
    for m in cuts: sp.append((s, m.start() + (1 if text[m.start()] == '.' else 0))); s = m.end()
    sp.append((s, len(text)))
    return sp
def _stype(c, prev, orig):
    w = re.sub(r'^\W+', '', c)
    w = re.sub(r'^thence\s+(?!to\b)', '', w, flags=re.I)
    if re.match(r'to\b', w, re.I) and prev and prev not in ('mustered_out', 'discharged', 'mustered', 'organizing', 'duty', 'garrison', 'consolidated', 'attachment_note'): return prev   # '..., and to X' goes on with the same action
    if re.match(r'(?:thence|to)\b', w, re.I): return prev if prev in ('moved', 'march') else 'moved'
    if re.match(r'(?i:at)\s+[A-Z]', w) and prev: return prev if prev in ('duty', 'garrison', 'guard') else 'duty'
    for p, t in _STYPE:
        if re.match(r'(?:(?:Regiment|Battalion|Battery|Veterans|again|and|there)\s+)?' + p + r'\b', w, re.I): return t
    return orig
def _splace(c):
    """places named after to/at/near/from/via in clause c: list of (name, state or '')"""
    out = []
    for m in re.finditer(r"\b(?i:to|at|near|from|via)\s+((?:[A-Z][\w']*\.?)(?:\s+(?!" + _SMON + r"\b)(?:[A-Z][\w']*\.?))*)(?:,\s+([A-Z][a-z]{0,4}\.(?:\s?[A-Z][a-z]{0,3}\.)?|Ohio|Iowa))?", c):
        nm = re.sub(r'\.$', '', m.group(1)).strip()
        if re.match(_SMON + r'\b', nm) or re.fullmatch(r'(?:Fort|Camp|Station|Point|Landing|Headquarters|Island|River|Creek|Gen|General|Col|Army|Department|Dept|District|Dist|The|State|Regiment|Division|Corps|Brigade|Hospital|Post|Harbor|Bay|City|Mouth)', nm): continue
        st = _ST.get(re.sub(r'[^a-z]', '', (m.group(2) or '').lower()), '') if m.group(2) else ''
        out.append((nm, st))
    return out
SPLIT_WHY = collections.Counter(); SPLIT_PAT = collections.Counter()
# round 22 (S0): an extraction line break after a place ('Moved to Jacksonville.' / 'Fla., February 6-8, and duty there till
# March.') left a row that starts with a state abbreviation. When the unit's previous row (seq - 1, same chunk) is undated and ends
# in a capitalised word + '.', the two are joined ('Moved to Jacksonville, Fla., February 6-8, and duty there till March.') on the
# dated row and the undated piece is folded into it. When a neighbouring row already ends with the fragment, the fragment is dropped.
_FRAG = re.compile(r'^(?:Ala|Ark|Fla|Ga|Ill|Ills|Ind|Ky|La|Md|Miss|Mo|Tenn|Tex|Va|Kan|Ohio|Pa|N\.\s?C|S\.\s?C|W\.\s?Va|D\.\s?C)\.?,\s')
_byseq = {(x['unit_id'], x['chunk'], x['seq']): x for x in T['unit_service']}
_gone = set()
for x in T['unit_service']:
    if not _FRAG.match(x['text'] or '') or id(x) in _gone: continue
    try: sq_ = int(x['seq'])
    except ValueError: continue
    pv_ = _byseq.get((x['unit_id'], x['chunk'], str(sq_ - 1))); nx_ = _byseq.get((x['unit_id'], x['chunk'], str(sq_ + 1)))
    if any(q is not None and q['date_start'] == x['date_start'] and ntext(q['text']).endswith(ntext(x['text'])) for q in (pv_, nx_)):
        _gone.add(id(x)); log('S0.unit_service.fragment_dropped_dup'); continue
    if pv_ is not None and not pv_['date_start'] and re.search(r"[A-Z][\w']*\.$", pv_['text'] or '') and id(pv_) not in _gone:
        x['text_raw'] = x.get('text_raw') or x['text']
        x['text'] = pv_['text'][:-1] + ', ' + x['text']
        x['sources'] = srcjoin(x['sources'], pv_['sources']); x['location_ids'] = ujoin(pv_['location_ids'], x['location_ids'])
        if not x['event_id'] and pv_['event_id']: x['event_id'], x['event_name'] = pv_['event_id'], pv_['event_name']
        x['service_type'] = _stype(x['text'], None, pv_['service_type'] or x['service_type'])
        _gone.add(id(pv_)); log('S0.unit_service.fragment_joined'); sample('S0.unit_service.fragment_joined', [x['row_id'], x['text']])
    else: log('S0.unit_service.fragment_left')
T['unit_service'] = [x for x in T['unit_service'] if id(x) not in _gone]
def _split_row(x, oids_=None):
        t_ = x['text'] or ''
        if t_.count(' ') < 4 or len(_SDATE.findall(t_)) < 2: return None
        if re.match(r'\W*' + _SMON + r'\b', t_) or t_.lstrip().startswith('(') or _SCO.match(t_): SPLIT_WHY['skip_lead'] += 1; return None
        if re.search(r'''\b(?:Co\.|Cos\.|Co's|Company|Companies|Sections?)(?!\w)|as follows''', t_): SPLIT_WHY['skip_company_text'] += 1; return None
        sp = _scuts(t_)
        if len(sp) < 2: return None
        # merge clauses lacking content or a date into the previous one (cut back out of the sentence, separator kept)
        psp = []
        for a, b in sp:
            c = t_[a:b]; ds = _sdates(c)
            body = _SDATE.sub('', c)
            if psp and (not ds or not _SCONT.search(re.sub(r'\b(?:and|thence|till|until|to)\b', '', body))): psp[-1] = (psp[-1][0], b); continue
            psp.append((a, b))
        parts = [t_[a:b] for a, b in psp]
        if len(parts) < 2: SPLIT_WHY['merged_back_to_one'] += 1; return None
        if not _SCONT.search(_SDATE.sub('', parts[0])): SPLIT_WHY['first_no_content'] += 1; return None
        # dates: (month, day|None, explicit year|None) for start and end of each part
        info = []
        for c in parts:
            ds = _sdates(c); st = [m for m, k in ds if k == 'start']; tl = [m for m, k in ds if k == 'till']
            s = st[0] if st else None
            e = tl[-1] if tl else (st[-1] if len(st) > 1 else None)
            def tup(m, endpart=False):
                if m is None: return None
                if endpart and m.group(4): return (_mnum(m.group(3) or m.group(1)), int(m.group(4)), _syr(m.group(5)))
                return (_mnum(m.group(1)), int(m.group(2)) if m.group(2) else None, _syr(m.group(5)) if not m.group(4) or m.group(3) is None else None)
            S = tup(s); E = tup(e, True) if e is not None else (tup(s, True) if s is not None and s.group(4) else None)
            if s is not None and s.group(4) and not s.group(5) is None and e is None: S = (S[0], S[1], _syr(s.group(5)))
            info.append([S, E, s, (tl or [None])[-1]])
        if info[0][0] is None: SPLIT_WHY['first_part_undated'] += 1; return None
        ods = x['date_start'] or ''
        if len(ods) < 7 and info[0][0][2]: ods = f'{info[0][0][2]:04d}-{info[0][0][0]:02d}'   # undated row: the first part's own year
        if len(ods) < 7: SPLIT_WHY['row_undated'] += 1; return None
        oy, om = int(ods[:4]), int(ods[5:7]); od = int(ods[8:10]) if len(ods) >= 10 else None
        anc = next((i for i, (S, E, s, tl) in enumerate(info) if S and S[0] == om and (S[1] is None or od is None or S[1] == od)), None)
        if anc is None: SPLIT_WHY['date_start_not_reproduced'] += 1; return None
        # assign years
        seq_ = []   # flattened (part, slot) month/day/year
        for i, (S, E, s, tl) in enumerate(info):
            seq_.append([i, 0, S]); seq_.append([i, 1, E])
        yrs = {}
        ai = 2 * anc
        def setyr(k, y): yrs[k] = y
        setyr(ai, info[anc][0][2] or oy)
        if info[anc][0][2] and info[anc][0][2] != oy: SPLIT_WHY['date_start_year_conflict'] += 1; return None
        # start years run from part to part (rollover when the month goes back; a battle list's overlapping ranges do not roll
        # over); a part's end year runs from its own start; a 'till'-only part carries the chain on from its end
        def _ey(E, rm, ry): return E[2] or (ry + (1 if E[0] < rm else 0))
        lm, ly = info[anc][0][0], yrs[ai]
        if info[anc][1] is not None: yrs[ai + 1] = _ey(info[anc][1], lm, ly)
        for i in range(anc + 1, len(info)):
            S, E = info[i][0], info[i][1]
            if S is not None:
                y = S[2] or (ly + (1 if S[0] < lm else 0)); yrs[2 * i] = y; lm, ly = S[0], y
                if E is not None: yrs[2 * i + 1] = _ey(E, S[0], y)
            elif E is not None:
                yrs[2 * i + 1] = _ey(E, lm, ly); lm, ly = E[0], yrs[2 * i + 1]
        nm2, ny2 = info[anc][0][0], yrs[ai]
        for i in range(anc - 1, -1, -1):
            S, E = info[i][0], info[i][1]
            if S is None:
                if E is not None: yrs[2 * i + 1] = E[2] or (ny2 - (1 if E[0] > nm2 else 0)); nm2, ny2 = E[0], yrs[2 * i + 1]
                continue
            y = S[2] or (ny2 - (1 if S[0] > nm2 else 0)); yrs[2 * i] = y; nm2, ny2 = S[0], y
            if E is not None: yrs[2 * i + 1] = _ey(E, S[0], y)
        def ds_(k):
            v = seq_[k][2]
            if v is None or k not in yrs: return '', ''
            return (f'{yrs[k]:04d}-{v[0]:02d}-{v[1]:02d}', 'day') if v[1] else (f'{yrs[k]:04d}-{v[0]:02d}', 'month')
        dated = []
        ok = True
        for i in range(len(parts)):
            s0, p0 = ds_(2 * i); e0, _ = ds_(2 * i + 1)
            if not s0:   # 'duty there till X': starts where the previous part ends
                pe = dated[-1][1] or dated[-1][0]; s0, p0 = pe, 'day' if len(pe) == 10 else 'month'
            if e0 and e0 < s0: e0 = ''
            if dated and s0 < dated[-1][0]: ok = False
            dated.append((s0, e0 if e0 != s0 else '', p0))
        for i in range(1, len(parts)):   # an explicit year in a later part may not fall before the previous part's start
            if any(_syr(m.group(5)) < int((dated[i - 1][1] or dated[i - 1][0])[:4]) for m in _SDATE.finditer(parts[i]) if m.group(5)): ok = False
        if not ok: SPLIT_WHY['dates_go_backwards'] += 1; return None
        if any(not re.fullmatch(r'18[56]\d-\d\d(?:-\d\d)?', d[0]) for d in dated): SPLIT_WHY['bad_date'] += 1; return None
        # texts
        texts = []; prevplace = None
        for i, c in enumerate(parts):
            c2 = c
            own = re.search(r"\b(?i:to|at)\s+[A-Z]", c2[:c2.find('there')]) if 'there' in c2 else None
            if i and prevplace and not own and len(re.findall(r'\bthere\b', c2)) == 1:
                c2 = re.sub(r'(?:,\s*|\s)\bthere\b', lambda m: ' at ' + prevplace, c2, count=1)
                if prevplace.endswith('.') and ',' in prevplace: c2 = re.sub(re.escape('at ' + prevplace) + r'(?=\s+(?:till|until|to|from|and)\b)', lambda m: m.group(0) + ',', c2)
                log('S.unit_service.split_there_replaced')
            pl = list(re.finditer(r"\b(?i:to|at|of)\s+((?:[A-Z][\w']*\.?)(?:\s+(?!" + _SMON + r"\b)[A-Z][\w']*\.?)*(?:,\s+[A-Z][a-z]{0,4}\.(?:\s?[A-Z][a-z]{0,3}\.)?)?)(?=,?\s+(?:" + _SMON + r'|till|until|and|$))', c2))
            prevplace = pl[-1].group(1).rstrip(',') if pl else None
            if prevplace and re.sub(r',.*', '', prevplace).rstrip('.').lower() not in _LOCBY: prevplace = None
            texts.append(re.sub(r'\.\.$', '.', tidy(c2)))
        pat = 'thence' if re.search(r'\bthence\b', t_) else 'mustered_out+discharged' if re.search(r'mustered out', t_, re.I) and re.search(r'discharged', t_, re.I) else \
              'and_duty_till' if re.search(r'\bduty\b', t_) and re.search(r'\b(?:till|until)\b', t_) else 'semicolon' if ';' in t_ else \
              'sentences' if re.search(r'\.\s+[A-Z]', t_) else 'and_to_chain' if re.search(r',\s+(?:and\s+)?to\s+[A-Z]', t_) else 'and_verb'
        # locations / events / types
        oids = oids_ if oids_ is not None else split(x['location_ids']); new_rows = []; prev_t = None
        for i, (c, tx, (s0, e0, p0)) in enumerate(zip(parts, texts, dated)):
            y = dict(x)
            if i: y['row_id'] = x['row_id'] + f'-s{i + 1}'
            pl_ = _splace(tx)
            # a trailing state covers every place of a list ('to Covington, Durhamsville and Fort Randolph, Tenn.')
            for lm_ in re.finditer(r"\b(?i:to|at|near|from|via)\s+((?:[A-Z][\w'.]*\s?)+(?:(?:,\s+|,?\s+and\s+)(?:[A-Z][\w'.]*\s?)+)+),\s+([A-Z][a-z]{0,4}\.?(?:\s?[A-Z][a-z]{0,3}\.)?)(?=[\s,.;]|$)", tx):
                st_ = _ST.get(re.sub(r'[^a-z]', '', lm_.group(2).lower()), '')
                if not st_: continue
                for nm_ in re.split(r',\s+|,?\s+and\s+', lm_.group(1)):
                    nm_ = nm_.strip().rstrip('.')
                    if nm_ and not re.match(_SMON + r'\b', nm_): pl_ = [q for q in pl_ if q[0] != nm_] + [(nm_, st_)]
            ids = []; stated_ = {nm.lower(): st for nm, st in pl_ if st}
            # state context for unstated names: states written in this part, else in the whole sentence, else the row's own places
            ctx_ = [set(stated_.values()), {st for _, st in _splace(t_) if st}, {_LBYID[q]['state'] for q in oids if q in _LBYID and _LBYID[q]['state']}]
            for lid in oids:
                l = _LBYID.get(lid)
                if l and l['state'] and stated_.get(l['name'].lower(), l['state']) != l['state']: log('S.unit_service.split_location_state_mismatch_dropped'); continue
                if l and any(re.search(r'(?<!\w)' + re.escape(v) + r'(?!\w)', tx) for v in {l['name']} | {re.sub(r',.*', '', z).strip() for z in split(l.get('variants'))} if len(v) > 2):
                    ids.append(lid)
            for nm, st in pl_:
                if any(nm.lower() in (_LBYID[q]['name'].lower(),) for q in ids if q in _LBYID): continue
                cand = []
                for pool_ in (_LOCNM, _LOCBY):   # the exact name first, a variant spelling only when no name matches
                    cand = pool_.get(nm.lower(), [])
                    if st: cand = [l for l in cand if l['state'] == st]
                    elif len({l['state'] for l in cand if l['state']}) == 1: cand = [l for l in cand if l['state']]   # 'X' + 'X, ST' copies
                    elif len({l['state'] for l in cand}) > 1:
                        for cs_ in ctx_:
                            c2_ = [l for l in cand if l['state'] in cs_]
                            if c2_: cand = c2_; log('S.unit_service.split_location_state_from_context'); break
                    if cand: break
                cand = list({l['location_id']: l for l in cand}.values())
                if len(cand) == 1: ids.append(cand[0]['location_id']); log('S.unit_service.split_location_looked_up')
            if not ids and i:   # a list item named only by place ('Malvern Hill July 1.'): look the whole name up
                head = re.sub(r'^(?:Battles?|Actions?|Engagements?|Skirmish(?:es)?|Affairs?)\s+(?:of|at|on|near)\s+', '', _SDATE.split(tx)[0]).strip(' ,.')
                ost = {_LBYID[q]['state'] for q in oids if q in _LBYID and _LBYID[q]['state']}
                for pc in re.split(r',\s+|\s+and\s+', head):
                    cand = [l for l in _LOCNM.get(pc.lower(), []) if l['state'] and (not ost or l['state'] in ost)]
                    if len(cand) == 1: ids.append(cand[0]['location_id']); log('S.unit_service.split_location_looked_up_by_name')
            y['location_ids'] = ';'.join(dict.fromkeys(ids))
            y['service_type'] = _stype(tx, prev_t, x['service_type']); prev_t = y['service_type']
            y['date_start'], y['date_end'], y['date_precision'] = s0, e0, p0
            sm = info[i][2] or info[i][3]
            y['date_raw'] = sm.group(0) if sm is not None else ''
            y['text'] = tx; y['text_raw'] = x.get('text_raw') or t_
            new_rows.append(y)
        ev, en = x['event_id'], x['event_name']
        hold = 0
        if ev or en:
            key = [w for w in re.findall(r"[A-Z][\w']{3,}", en or '') if w not in ('Battle', 'Battles', 'Siege', 'Expedition', 'Campaign', 'Operations')]
            hits = [i for i, y in enumerate(new_rows) if (en and en in y['text']) or (key and all(w in y['text'] for w in key))]
            hold = hits[0] if len(hits) == 1 else 0
            if len(hits) != 1: log('S.unit_service.split_event_kept_on_first_unclear')
        for i, y in enumerate(new_rows):
            if i != hold: y['event_id'] = ''; y['event_name'] = ''
            else: y['event_id'], y['event_name'] = ev, en
        return new_rows, pat
def _emit_sample(rows, pat, raw):
    log('S.unit_service.rows_split'); SPLIT_PAT[pat] += 1
    sample('S.unit_service.rows_split.' + pat, [raw, [(y['row_id'], y['date_start'], y['date_end'], y['service_type'], y['text'], y['location_ids']) for y in rows]], 15)
_sgrp = collections.defaultdict(list)
for x in T['unit_service']: _sgrp[(x['unit_id'], x['text'])].append(x)
_sgof = {id(x): _sgrp[(x['unit_id'], x['text'])] for x in T['unit_service']}
_svc_out = []
for x in T['unit_service']:
    _svc_out.append(x)
    g_ = _sgof[id(x)]
    if len(g_) == 1:
        res_ = _split_row(x)
        if not res_: continue
        rows_, pat_ = res_
        x.update(rows_[0]); _svc_out.extend(rows_[1:])
        log('S.unit_service.parts_added', len(rows_) - 1); _emit_sample(rows_, pat_, x['text_raw'])
        continue
    if x is not g_[0]: continue
    # a sentence step P left on several rows of the unit: each row takes the part that starts on its own date_start (each a
    # different part); parts no row takes are added as new rows of the first one. Rows keep their own row_id and event link.
    res_ = _split_row(x, ujoin(*[r['location_ids'] for r in g_]).split(';') if any(r['location_ids'] for r in g_) else [])
    if not res_: log('S.unit_service.shared_group_left'); continue
    rows_, pat_ = res_
    used_ = {}; ok_ = True
    for r in g_:
        k_ = next((i for i, p in enumerate(rows_) if i not in used_.values() and p['date_start'] == r['date_start']), None)
        if k_ is None:   # a row dated by a 'till' date takes the part that ends on it
            k_ = next((i for i, p in enumerate(rows_) if i not in used_.values() and p['date_end'] and p['date_end'] == r['date_start']), None)
        if k_ is None: ok_ = False; break
        used_[id(r)] = k_
    if not ok_: SPLIT_WHY['shared_group_dates_not_matched'] += 1; continue
    for r in g_:
        p = rows_[used_[id(r)]]
        for f_ in ('date_start', 'date_end', 'date_precision', 'date_raw', 'service_type', 'text', 'location_ids'): r[f_] = p[f_]
        r['text_raw'] = r.get('text_raw') or p['text_raw']
    taken_ = set(used_.values()); add_ = []
    for i, p in enumerate(rows_):
        if i in taken_: continue
        p['row_id'] = x['row_id'] + f'-s{i + 1}'; p['event_id'] = ''; p['event_name'] = ''; add_.append(p)
    _svc_out.extend(add_); log('S.unit_service.shared_groups_split'); log('S.unit_service.shared_group_rows_retexted', len(g_))
    log('S.unit_service.parts_added', len(add_)); _emit_sample(rows_, 'shared.' + pat_, x['text_raw'])
# a new part that repeats a row the unit already has (same date_start and text, e.g. 'Mustered out July 24, 1865.' carried both
# in the sentence and on its own row) is not added
# A first part that now reads the same as another row of the unit from the same chunk (the line was extracted twice, once with
# and once without a final period) is folded into the earlier row: sources and location ids merged, a missing event link filled.
_have = collections.Counter((x['unit_id'], x['date_start'], ntext(x['text'])) for x in _svc_out if '-s' not in x['row_id'])
_first = {}
for x in _svc_out:
    if '-s' not in x['row_id']: _first.setdefault((x['unit_id'], x['date_start'], ntext(x['text']), x['chunk']), x)
_svc2 = []
for x in _svc_out:
    k_ = (x['unit_id'], x['date_start'], ntext(x['text']))
    if '-s' in x['row_id']:
        if _have[k_]: log('S.unit_service.part_dropped_repeats_existing_row'); continue
        _have[k_] += 1
    else:
        q_ = _first.get(k_ + (x['chunk'],))
        if q_ is not None and q_ is not x and x.get('text_raw') and x['text_raw'] != x['text']:
            q_['sources'] = srcjoin(q_['sources'], x['sources']); q_['location_ids'] = ujoin(q_['location_ids'], x['location_ids'])
            if not q_['event_id'] and x['event_id']: q_['event_id'], q_['event_name'] = x['event_id'], x['event_name']
            log('S.unit_service.split_row_folded_into_same_chunk_twin'); continue
    _svc2.append(x)
_svc_out = _svc2
T['unit_service'] = _svc_out
# a trailing state covers every place of a list ('Exp. from Columbus to Covington, Durhamsville and Fort Randolph, Tenn'): a linked
# id whose name is in such a list but in another state is swapped for the one same-name location in the stated state, if any
_LST = re.compile(r"\b(?i:to|at|near|from|via|of)\s+((?:[A-Z][\w'.]*\s?)+(?:(?:,\s+|,?\s+and\s+)(?:[A-Z][\w'.]*\s?)+)+),\s+([A-Z][a-z]{0,4}\.?(?:\s?[A-Z][a-z]{0,3}\.)?)(?=[\s,.;]|$)")
for x in T['unit_service']:
    if not x['location_ids'] or ' and ' not in (x['text'] or ''): continue
    ids_ = split(x['location_ids']); ch_ = False
    for lm_ in _LST.finditer(x['text']):
        st_ = _ST.get(re.sub(r'[^a-z]', '', lm_.group(2).lower()), '')
        if not st_: continue
        nms_ = {n.strip().rstrip('.').lower() for n in re.split(r',\s+|,?\s+and\s+', lm_.group(1))}
        for k_, lid in enumerate(ids_):
            l = _LBYID.get(lid)
            if l and l['state'] and l['state'] != st_ and l['name'].lower() in nms_:
                c_ = [q for q in _LOCNM.get(l['name'].lower(), []) if q['state'] == st_]
                if len(c_) == 1: ids_[k_] = c_[0]['location_id']; ch_ = True; log('S.unit_service.list_state_location_swapped')
    if ch_: x['location_ids'] = ';'.join(dict.fromkeys(ids_))
# rows step P cut out of a longer sentence (text_raw) get the same polish: an original location id whose name the sentence holds
# but the row's own clause does not is dropped, and a row whose clause starts with duty / mustered out / discharged / moved /
# march while it is typed as another of those five is retyped.
def _named(l, tx): return any(re.search(r'(?<!\w)' + re.escape(v) + r'(?!\w)', tx) for v in {l['name']} | {re.sub(r',.*', '', z).strip() for z in split(l.get('variants'))} if len(v) > 2)
_MOVE5 = {'duty', 'mustered_out', 'discharged', 'moved', 'march'}
for x in T['unit_service']:
    raw_ = x.get('text_raw') or ''
    if not raw_ or raw_ == x['text'] or '-s' in x['row_id']: continue
    ids_ = split(x['location_ids'])
    keep_ = [i for i in ids_ if not (i in _LBYID and _named(_LBYID[i], raw_) and not _named(_LBYID[i], x['text']))]
    if keep_ != ids_ and len(_SDATE.findall(raw_)) > len(_SDATE.findall(x['text'])):
        x['location_ids'] = ';'.join(keep_); log('S.unit_service.cut_row_location_dropped', len(ids_) - len(keep_))
    if len(re.findall(r'\bthere\b', x['text'])) == 1 and len(re.findall(r'\bthere\b', raw_)) == 1 and not re.search(r"\b(?i:to|at)\s+[A-Z]", x['text'][:x['text'].find('there')]):
        pos_ = raw_.find('there')
        pl_ = list(re.finditer(r"\b(?i:to|at|of)\s+((?:[A-Z][\w']*\.?)(?:\s+(?!" + _SMON + r"\b)[A-Z][\w']*\.?)*(?:,\s+[A-Z][a-z]{0,4}\.(?:\s?[A-Z][a-z]{0,3}\.)?)?)(?=,?\s+(?:" + _SMON + r'|till|until|and|$))', raw_[:pos_]))
        pp_ = pl_[-1].group(1).rstrip(',') if pl_ else ''
        nm_ = re.sub(r',.*', '', pp_).rstrip('.').strip()
        if pp_ and nm_.lower() in _LOCBY:
            t2_ = re.sub(r'(?:,\s*|\s)\bthere\b', lambda m: ' at ' + pp_, x['text'], count=1)
            if pp_.endswith('.') and ',' in pp_: t2_ = re.sub(re.escape('at ' + pp_) + r'(?=\s+(?:till|until|to|from|and)\b)', lambda m: m.group(0) + ',', t2_)
            x['text'] = t2_; log('S.unit_service.cut_row_there_replaced')
            st_ = _ST.get(re.sub(r'[^a-z]', '', pp_[len(nm_):].lower()), '')
            cand_ = [l for l in _LOCNM.get(nm_.lower(), []) if not st_ or l['state'] == st_]
            if len({l['state'] for l in cand_ if l['state']}) == 1: cand_ = [l for l in cand_ if l['state']]
            if len(cand_) == 1 and cand_[0]['location_id'] not in split(x['location_ids']):
                x['location_ids'] = ujoin(x['location_ids'], cand_[0]['location_id']); log('S.unit_service.cut_row_there_location_added')
    if x['date_end'] and x['date_start'] and x['date_end'] != x['date_start'] and not re.match(r'\W*' + _SMON + r'\b', x['text']) and len(_SDATE.findall(raw_)) > len(_SDATE.findall(x['text'])):
        ds_ = [(m, k) for m, k in _sdates(x['text'])]
        if len(ds_) == 1 and ds_[0][1] == 'start':   # one date in the row's own clause: its range end, or no end at all
            m_ = ds_[0][0]; ne_ = ''
            if m_.group(4):
                em_ = _mnum(m_.group(3) or m_.group(1)); sm_ = int(x['date_start'][5:7]); sy_ = int(x['date_start'][:4])
                ne_ = f'{_syr(m_.group(5)) or (sy_ + (1 if em_ < sm_ else 0)):04d}-{em_:02d}-{int(m_.group(4)):02d}'
            if ne_ != x['date_end'] and (not ne_ or ne_ >= x['date_start']):
                log('S.unit_service.cut_row_date_end_fixed'); sample('S.unit_service.cut_row_date_end_fixed', [x['row_id'], x['text'], x['date_end'], ne_], 20)
                x['date_end'] = ne_
    if not x['location_ids'] and len(_SDATE.findall(raw_)) > len(_SDATE.findall(x['text'])):   # a cut row left with no place
        sts_ = {st for _, st in _splace(raw_) if st}; got_ = []
        for nm, st in _splace(x['text']):
            cand = [l for l in _LOCNM.get(nm.lower(), []) if (l['state'] == st if st else l['state'] in sts_)]
            if len(cand) == 1: got_.append(cand[0]['location_id'])
        if got_: x['location_ids'] = ';'.join(dict.fromkeys(got_)); log('S.unit_service.cut_row_location_looked_up', len(got_))
    nt_ = _stype(x['text'], None, x['service_type'])
    if nt_ != x['service_type'] and nt_ in _MOVE5 and x['service_type'] in _MOVE5 - {'discharged'}:
        log(f"S.unit_service.cut_row_retyped.{x['service_type']}->{nt_}"); x['service_type'] = nt_
for k_, v_ in SPLIT_PAT.items(): LOG['S.unit_service.split_by_pattern.' + k_] = v_
for k_, v_ in SPLIT_WHY.items(): LOG['S.unit_service.left_reason.' + k_] = v_

# ---- U (round 28) undated unit_service rows. Runs after the clause split (S) and the whitespace pass. Every row with no
# date_start is taken in turn (unit rows in seq order):
#  U1 junk: no 3-letter word, '[text lost]' alone, or a bare place/connective fragment -> dropped.
#  U2 duplicate: the same text (punctuation/case ignored, Org./Organized folded) as a dated row of the unit, or the whole of a
#     dated row's original sentence (text_raw: the row was split into dated parts), or a >=20-char piece of one dated row's text,
#     with a source on the same or the next page of the same Part -> the undated row is dropped and its sources are added to the
#     dated row(s). Org./mustered twins (one sentence typed twice, Organizing + Mustered) keep the dated (Mustered) row.
#  U3 missed date: a month + day (or month + year) in the text outside 'till/until/to' -> date_start (date_end from a 'May 20-22'
#     range); a 'till <date>' -> date_end when empty. A year left out is taken from the unit's neighbouring dated rows (previous
#     dated row's year, +1 when the month/day falls 60+ days before it; must not pass the next dated row by more than 45 days, else
#     left for curation). precision day / month. A row dated here that now repeats a dated row (same text, same date) folds as U2.
#  U4 inferred: a row still undated between two dated rows of the unit in the same Part (seq order) gets the previous row's
#     date_end (else date_start) when that is not after the next dated row (nor after the row's own date_end), the two neighbours
#     are at most 400 days apart, and the row is not an attachment line; date_precision 'inferred'.
#  Rows a curation service_fixes date_start reached (row '_cur') keep it; their empty precision becomes day/month by length.
#  Remaining rows stay undated. seq is renumbered afterwards as in D8.
_UNDT_ORG = re.compile(r'^(?:org|orgs|organized)\b', re.I)
def _un_key(s):
    s = re.sub(r'^\W*(?:\d+(?:st|nd|rd|th|d)\.?\s+)?(?:Or[gs]\.|Organized)\s', 'organized ', s or '', flags=re.I)
    return ntext(s)
def _un_pages(s):
    out = set()
    for x in split(s):
        m = re.match(r'(DYER\d):p(\d+)', x)
        if m: out.add((m.group(1), int(m.group(2))))
    return out
def _un_near(a, b):
    pa, pb = _un_pages(a), _un_pages(b)
    return any(x[0] == y[0] and abs(x[1] - y[1]) <= 1 for x in pa for y in pb)
def _un_part(r): return (r.get('sources') or '')[:5]
def _un_d(s):
    """ISO prefix -> datetime.date (month -> 1st)"""
    try:
        if len(s) >= 10: return datetime.date(int(s[:4]), int(s[5:7]), int(s[8:10]))
        if len(s) == 7: return datetime.date(int(s[:4]), int(s[5:7]), 1)
        if len(s) == 4: return datetime.date(int(s), 1, 1)
    except ValueError: return None
    return None
def _un_iso(y, m, d):
    if d:
        try: datetime.date(y, m, d)
        except ValueError: return None
        return f'{y:04d}-{m:02d}-{d:02d}'
    return f'{y:04d}-{m:02d}'
_UN_JUNK = re.compile(r'^\W*(?:\[text lost\]|and|then|thence|there|etc|ditto|do|same|\d+)\W*$', re.I)
_UN_NOTE = re.compile(r'\bsee\b|\bhistory\b|never served|composed of|composition|which see|consisted of|designation', re.I)
_UN_ATT = re.compile(r'^\W*(?:Attached|Att\.|Assigned|Assd\.|Unattached|Unassigned|From\b|No change|Attd)', re.I)
UN_STAT = collections.Counter(); UN_DEC = {}
_UN_FIXED = [(r'surrender of lee', '1865-04-09', ''), (r'surrender of johnston', '1865-04-26', ''), (r'mine explosion', '1864-07-30', ''),
             (r"grant's central mississippi campaign", '1862-11-02', '1863-01-10'), (r'pursuit (?:of lee )?to appomattox', '1865-04-03', '1865-04-09'),
             (r'griswoldsville', '1864-11-22', ''), (r'campaign from the rapidan|rapidan campaign', '1864-05-03', '1864-06-15'),
             (r'red river campaign', '1864-03-10', '1864-05-22'), (r'gettysburg campaign', '1863-06-11', '1863-07-24'), (r'maryland campaign', '1862-09-06', '1862-09-22'),
             (r'^battle of resaca', '1864-05-14', '1864-05-15'), (r"mud march|burnside's second campaign", '1863-01-20', '1863-01-24'), (r'^battle of antietam', '1862-09-16', '1862-09-17'),
             (r'^battle of cedar creek', '1864-10-19', ''), (r'grand review', '1865-05-23', '1865-05-24')]
_UN_XREF = re.compile(r'^\W*\(?\s*(?:See|For (?:further )?(?:service|history),? see)\b[^.;]{0,80}\.?\s*\)?\.?\s*$', re.I)
_UN_NOINF = re.compile(r'^\W*(?:Org\.|Orgs\.|Organized|Originally|The nucleus|Formerly|Failed|Not organized|Called into|Sometimes designated)', re.I)
_UN_POSTMO = re.compile(r'\b(?:transferred to|transf?\.? to|consolidated with|recruits transferred)\b', re.I)
_UN_CONT = {'moved', 'march', 'duty', 'garrison', 'guard', 'picket', 'operations', 'expedition', 'surrender', 'campaign', 'pursuit', 'occupation', 'scout'}
def _un_curprec(r):
    if r.get('_cur') and r['date_start'] and not r['date_precision']:
        r['date_precision'] = 'day' if len(r['date_start']) >= 10 else 'month' if len(r['date_start']) == 7 else 'year'
        log('U.unit_service.curated_date_precision_set')
for r in T['unit_service']: _un_curprec(r)
LOG['U.unit_service.undated_before'] = sum(1 for r in T['unit_service'] if not r['date_start'])
_unbyu = collections.defaultdict(list)
for i_, r in enumerate(T['unit_service']): r['_i'] = i_; _unbyu[r['unit_id']].append(r)
_ungone = set(); _untouched = set()
def _un_fold(r, tgts, why):
    for q in tgts:
        q['sources'] = srcjoin(q['sources'], r['sources'])
        if not q.get('location_ids') and r.get('location_ids'): q['location_ids'] = r['location_ids']
        if not q.get('event_id') and r.get('event_id'): q['event_id'], q['event_name'] = r['event_id'], r['event_name']
    UN_DEC[r['row_id']] = 'merged:' + why + '->' + tgts[0]['row_id']
    _ungone.add(r['_i']); log('U.unit_service.merged.' + why); UN_STAT['merged'] += 1
    sample('U.unit_service.merged.' + why, [r['row_id'], r['unit_id'], r['text'][:70], tgts[0]['row_id'], tgts[0]['date_start']], 20)
def _un_dup(r, rows):
    k = _un_key(r['text'])
    if not k: return None
    dated = [q for q in rows if q['date_start'] and q['_i'] not in _ungone and q is not r]
    hit = [q for q in dated if _un_key(q['text']) == k and _un_near(q['sources'], r['sources'])]
    if r['date_start']: hit = [q for q in hit if q['date_start'][:7] == r['date_start'][:7]]
    if hit: return hit, 'same_text'
    if r['date_start']: return None
    j_ = rows.index(r)
    adj = [q for q in rows[max(0, j_ - 1):j_ + 2] if q in dated]
    if len(k) >= 8:
        hit = [q for q in adj if _un_key(q['text']).startswith(k) or (len(k) >= 14 and k in _un_key(q['text']))]
        if hit: return hit[:1], 'adjacent_fragment'
    hit = [q for q in dated if q.get('text_raw') and _un_key(q['text_raw']) == k and _un_near(q['sources'], r['sources'])]
    if hit: return hit, 'split_sentence'
    if len(k) >= 20:
        p_, n_ = _un_ctx(rows, r)
        lo_, hi_ = (p_['date_start'][:7] if p_ else ''), (n_['date_start'][:7] if n_ else '9999')
        dated = [q for q in dated if lo_ <= q['date_start'][:7] <= hi_]   # a same-worded move elsewhere in the history is another event
        hit = [q for q in dated if k in _un_key(q['text']) and _un_near(q['sources'], r['sources'])]
        if len(hit) == 1: return hit, 'contained'
        hit = [q for q in dated if q.get('text_raw') and k in _un_key(q['text_raw']) and _un_near(q['sources'], r['sources'])]
        if hit and len({q['text_raw'] for q in hit}) == 1:
            # the piece must be covered by one of the parts (else it is a part the split did not date: leave it to U3/U4)
            cov = [q for q in hit if k in _un_key(q['text']) or _un_key(q['text']) in k]
            if cov: return cov[:1], 'contained'
    return None
def _un_ctx(rows, r):
    """(previous dated row, next dated row) by seq among the unit's rows"""
    j = rows.index(r); p = n = None; pt = _un_part(r)
    rows = [q for q in rows[:j] if _un_part(q) == pt] + [r] + [q for q in rows[j + 1:] if _un_part(q) == pt]; j = rows.index(r)
    for q in reversed(rows[:j]):
        if q['date_start'] and q['_i'] not in _ungone and q['date_precision'] != 'inferred': p = q; break
    for q in rows[j + 1:]:
        if q['date_start'] and q['_i'] not in _ungone and q['date_precision'] != 'inferred': n = q; break
    return p, n
def _un_parse(r, rows):
    """U3: (date_start, date_end, precision, note) or None"""
    txt = r['text'] or ''
    ms = _sdates(txt)
    if not ms: return None
    st_ = [m for m, k in ms if k == 'start']; tl_ = [m for m, k in ms if k == 'till']
    p, n = _un_ctx(rows, r)
    def year_for(mo, dy, ycol):
        if ycol: return _syr(ycol), 'written'
        ref = p and _un_d(p['date_end'] or p['date_start'])
        if not ref: ref = n and _un_d(n['date_start'])
        if not ref: return None, 'no_ref'
        y = ref.year
        try: c = datetime.date(y, mo, dy or 1)
        except ValueError: c = datetime.date(y, mo, 28)
        if p and (c - ref).days < -60: y += 1
        elif not p and (c - ref).days > 45: y -= 1
        try: c = datetime.date(y, mo, dy or 1)
        except ValueError: c = datetime.date(y, mo, 28)
        if n and p:
            nd = _un_d(n['date_start'])
            if nd and (c - nd).days > 45: return None, 'conflict'
        return y, 'context'
    ds = de = ''; prec = ''
    if st_:
        m = st_[0]; mo = _mnum(m.group(1)); dy = int(m.group(2)) if m.group(2) else None
        y, how = year_for(mo, dy, m.group(5))
        if not y: return ('', '', '', how)
        ds = _un_iso(y, mo, dy); prec = 'day' if dy else 'month'
        if m.group(4) and dy:
            em = _mnum(m.group(3)) if m.group(3) else mo
            ey = y + (1 if em < mo else 0)
            de = _un_iso(ey, em, int(m.group(4))) or ''
        if not ds: return ('', '', '', 'bad_day')
        later = [x for x in tl_ if x.start() > m.start()]
        if later and not de:
            x = later[0]; emo = _mnum(x.group(1)); edy = int(x.group(2)) if x.group(2) else None
            ey = _syr(x.group(5)) or (y + (1 if (emo, edy or 1) < (mo, dy or 1) else 0))
            de = _un_iso(ey, emo, edy) or ''
        return (ds, de, prec, how)
    x = tl_[0]; emo = _mnum(x.group(1)); edy = int(x.group(2)) if x.group(2) else None
    y, how = year_for(emo, edy, x.group(5))
    if not y: return None
    return ('', _un_iso(y, emo, edy) or '', '', 'till_' + how)
for u_, rows in _unbyu.items():
    rows.sort(key=lambda q: (int(q['seq']) if (q.get('seq') or '').isdigit() else 10**6, q['_i']))
    for r in rows:
        if r['date_start'] or r['_i'] in _ungone: continue
        if r.get('_cur'): log('U.unit_service.left_undated.curated'); r['_ucur'] = 1; continue
        t_ = (r['text'] or '').strip()
        if not re.search(r'[A-Za-z]{3}', t_) or _UN_JUNK.match(t_) or _UN_XREF.match(t_) or re.fullmatch(r'\W*(?:Moved(?: to)?|Action at|Mustered out:?|Organized and mustered in:?|\[(?:gap|text \w+)\][\s\d,-]*)\W*', t_, re.I):
            _ungone.add(r['_i']); UN_DEC[r['row_id']] = 'dropped:junk'; log('U.unit_service.dropped_junk'); UN_STAT['dropped'] += 1
            sample('U.unit_service.dropped_junk', [r['row_id'], r['unit_id'], t_], 30); continue
        d_ = _un_dup(r, rows)
        if d_: _un_fold(r, *d_); continue
        fx_ = next(((a, b) for pat, a, b in _UN_FIXED if re.search(pat, t_, re.I) and len(t_) < 90), None)
        pr = (fx_[0], fx_[1], 'day', 'known_event') if fx_ else _un_parse(r, rows)
        if pr and pr[0]:
            r['date_start'] = pr[0]
            if pr[1] and (not r['date_end'] or r['date_end'] < pr[0]): r['date_end'] = pr[1]
            if r['date_end'] and r['date_end'] < r['date_start']: r['date_end'] = ''
            r['date_precision'] = pr[2]; r['_und'] = 1; log('U.unit_service.dated.' + pr[3]); UN_STAT['dated'] += 1
            sample('U.unit_service.dated.' + pr[3], [r['row_id'], r['unit_id'], r['text'][:90], r['date_start'], r['date_end']], 25)
            d_ = _un_dup(r, rows)
            if d_: _un_fold(r, *d_)
            continue
        if pr and not pr[0] and pr[1] and not r['date_end']:
            r['date_end'] = pr[1]; log('U.unit_service.till_date_end_set')
        elif pr and not pr[0] and pr[3] in ('conflict', 'no_ref', 'bad_day'):
            log('U.unit_service.date_unresolved.' + pr[3]); sample('U.unit_service.date_unresolved', [r['row_id'], r['unit_id'], r['text'][:90]], 40)
    # U4 inference (second pass so U3 dates are available as neighbours)
    for r in rows:
        if r['date_start'] or r['_i'] in _ungone or r.get('_ucur'): continue
        if _UN_NOINF.match(r['text'] or ''): log('U.unit_service.left_undated.background'); continue
        if _UN_ATT.match(r['text'] or '') or _UN_NOTE.search(r['text'] or '') or r['service_type'] == 'attachment_note': log('U.unit_service.left_undated.attachment'); continue
        p, n = _un_ctx(rows, r)
        if r['date_end'] and (not p or not n or (p['date_end'] or p['date_start'])[:len(r['date_end'])] > r['date_end']):
            # U4b a 'till <date>' row with no usable neighbour pair: the unit's latest dated row (any Part) not after its end
            ed = _un_d(r['date_end']); best = None
            for q in rows:
                if not q['date_start'] or q['_i'] in _ungone or q['date_precision'] == 'inferred' or q is r: continue
                for c in (q['date_end'], q['date_start']):
                    cd = c and _un_d(c)
                    if cd and ed and cd < ed and (ed - cd).days <= 400 and c[:len(r['date_end'])] < r['date_end'] and (not p or cd >= (_un_d(p['date_start']) or cd)) and (best is None or cd > best[0]): best = (cd, c)
            if best:
                r['date_start'] = best[1]; r['date_precision'] = 'inferred'; r['_und'] = 1; log('U.unit_service.inferred_before_till'); UN_STAT['inferred'] += 1
                sample('U.unit_service.inferred_before_till', [r['row_id'], r['unit_id'], r['text'][:80], best[1], r['date_end']], 25)
            else: log('U.unit_service.left_undated.till_no_start')
            continue
        if p and not n and r['date_end'] and (p['date_end'] or p['date_start'])[:len(r['date_end'])] >= r['date_end']: log('U.unit_service.left_undated.after_own_end'); continue
        j_ = rows.index(r); _ok = lambda q: q['date_start'] and q['_i'] not in _ungone and q['date_precision'] != 'inferred' and q['service_type'] != 'attachment_note'
        _mo = lambda q: _ok(q) and q['service_type'] in ('mustered_out', 'discharged')
        b_ = [q for q in rows[:j_] if _mo(q)]; bs_ = [q for q in b_ if _un_part(q) == _un_part(r)]; a_ = [q for q in rows[j_ + 1:] if _mo(q)]
        mo_ = bs_[-1] if bs_ else b_[-1] if b_ else a_[0] if a_ else None   # the muster-out just before (same Part first), else the next one
        if mo_ and not any(_ok(q) and q['service_type'] not in ('mustered_out', 'discharged') and _un_part(q) == _un_part(r) for q in rows[j_ + 1:]) \
                and all(q['date_start'][:7] <= mo_['date_start'][:7] for q in rows[:j_] if _ok(q) and _un_part(q) == _un_part(r)) \
                and _UN_POSTMO.search(r['text'] or '') and not re.search(r'\bsee\b|\bhistory\b|formerly|originally|failed|\(', r['text'] or '', re.I):
            # U5 veterans/recruits transferred (or consolidated) after the unit's muster-out row (any Part): the muster-out date, inferred
            p = mo_
            r['date_start'] = p['date_start']; r['date_precision'] = 'inferred'; r['_und'] = 1
            log('U.unit_service.inferred_post_muster_out'); UN_STAT['inferred_post_muster_out'] += 1
            sample('U.unit_service.inferred_post_muster_out', [r['row_id'], r['unit_id'], r['text'][:80], r['date_start'], p['text'][:40]], 40); continue
        if p and not n and p['service_type'] not in ('mustered_out', 'discharged', 'consolidated') and r['service_type'] in _UN_CONT and not re.search(r'\(|\bsee\b|transferred|designation|text (?:lost|missing)', r['text'] or '', re.I) and _un_part(p) == _un_part(r):
            r['date_start'] = p['date_end'] or p['date_start']; r['date_precision'] = 'inferred'; r['_und'] = 1
            log('U.unit_service.inferred_after_last'); UN_STAT['inferred'] += 1
            sample('U.unit_service.inferred_after_last', [r['row_id'], r['unit_id'], r['text'][:80], r['date_start'], p['text'][:40]], 25); continue
        if not p or not n: log('U.unit_service.left_undated.no_neighbours'); continue
        if _un_part(p) != _un_part(r) or _un_part(n) != _un_part(r): log('U.unit_service.left_undated.other_part'); continue
        if p['service_type'] in ('mustered_out', 'discharged'): log('U.unit_service.left_undated.after_muster_out'); continue
        j_ = rows.index(r)   # the latest date among all earlier rows of the Part, not only the nearest dated one
        c = max(((q['date_end'] or q['date_start']) for q in rows[:j_] if q['date_start'] and q['_i'] not in _ungone and _un_part(q) == _un_part(r) and q['date_precision'] != 'inferred'), default=p['date_end'] or p['date_start'])
        cd, pd, nd = _un_d(c), _un_d(p['date_start']), _un_d(n['date_start'])
        if not (cd and pd and nd) or (nd - pd).days > 400: log('U.unit_service.left_undated.wide_gap'); continue
        if c[:len(n['date_start'])] > n['date_start'] or cd > nd: log('U.unit_service.left_undated.order'); continue
        if r['date_end'] and c[:len(r['date_end'])] >= r['date_end']: log('U.unit_service.left_undated.after_own_end'); continue
        r['date_start'] = c; r['date_precision'] = 'inferred'; r['_und'] = 1; log('U.unit_service.inferred'); UN_STAT['inferred'] += 1
        sample('U.unit_service.inferred', [r['row_id'], r['unit_id'], r['text'][:80], c, p['text'][:40], n['date_start']], 25)
_untouched |= {r['unit_id'] for r in T['unit_service'] if r['_i'] in _ungone or r.get('_und')}
T['unit_service'] = [r for r in T['unit_service'] if r['_i'] not in _ungone]
for r in T['unit_service']: r.pop('_i', None); r.pop('_und', None); r.pop('_ucur', None)
LOG['U.unit_service.undated_after'] = sum(1 for r in T['unit_service'] if not r['date_start'])
for k_, v_ in UN_STAT.items(): LOG['U.unit_service.total.' + k_] = v_
_unb = collections.defaultdict(list)
for i_, r in enumerate(T['unit_service']): _unb[r['unit_id']].append((int(r['seq']) if (r.get('seq') or '').isdigit() else 10**6, i_, r))
for u_, rows in _unb.items():
    if u_ not in _untouched: continue
    rows.sort(key=lambda x: (x[0], x[1])); eff = ''; keyed = []
    for o, i_, r in rows:
        if r['date_start']: eff = r['date_start']
        keyed.append(((r['date_start'] or eff), o, i_, r))
    keyed.sort(key=lambda x: (x[0], x[1], x[2]))
    for n_, (_, _, _, r) in enumerate(keyed, 1):
        if r['seq'] != str(n_): r['seq'] = str(n_); log('U.unit_service.seq_renumbered')

def _ws(v):
    if not v: return v
    o = re.sub(r'[ \t]{2,}', ' ', v.strip())
    o = re.sub(r'(?<=\w) +([,;])', r'\1', o)
    return o
for t_, cols_ in [('unit_service', ('text', 'event_name', 'detachment', 'date_raw')), ('units', ('fate',)),
                  ('unit_attachments', ('command_path_raw', 'district_or_post', 'other_command', 'division', 'army', 'corps')),
                  ('persons', ('fate',)), ('command_commanders', ('name_raw', 'rank', 'command_raw')), ('commands', ('notes',)),
                  ('movements', ('purpose', 'detachment')), ('naval_events', ('summary',))]:
    for r in T.get(t_, []):
        for c_ in cols_:
            v = r.get(c_)
            if not v: continue
            o = _ws(v)
            if t_ == 'unit_service' and c_ == 'text':
                o2 = re.sub(r'(?:,|,? and)$', '.', o)
                if o2 != o: log('P.unit_service.text.trailing_comma_fixed'); o = o2
            if t_ == 'command_commanders' and c_ == 'name_raw': o = re.sub(r'\.(?:\s*\.)+$', '.', o)
            if o != v:
                if t_ == 'unit_service' and c_ == 'text' and not r.get('text_raw'): r['text_raw'] = v
                r[c_] = o; log(f'P.ws.{t_}.{c_}')
# =====================================================================================
for n, rows in T.items():
    for r in rows: r.pop('_i', None)
    if n == 'dropped_events' and HEAD.get(n) is not None and len(HEAD[n]) < 3 and T['events']:
        HEAD[n] = list(HEAD['events'])
    W(n, rows, ('flag',) if n == 'loss_records' else ('text_raw',) if n in ('unit_service', 'movements') else ('name_variants_raw', 'union_units_raw_orig', 'summary_raw') if n == 'events' else ())
    LOG[f'rows_out.{n}'] = len(rows)
# round 5: remember every merge made here (see PERSIST above), followed to the final survivor
rm = dict(PERSIST); rm.update(ev_remap)
def _fin(x):
    seen = set()
    while x in rm and x not in seen: seen.add(x); x = rm[x]
    return x
rows_rm = sorted((a, _fin(a)) for a in rm if a not in EV and _fin(a) in EV or (a not in EV and _fin(a) in DROP))
_tmp = _pp + '.tmp'
with open(_tmp, 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['event_id', 'into_event_id']); w.writerows(rows_rm)
os.replace(_tmp, _pp)
LOG['event_remap_remembered'] = len(rows_rm)
LOG['samples'] = SAMPLES
with open(os.path.join(RES, 'clean_log.json'), 'w') as f: json.dump(LOG, f, indent=1)
print(json.dumps({k: v for k, v in LOG.items() if k != 'samples'}, indent=1))
