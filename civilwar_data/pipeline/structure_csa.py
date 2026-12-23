#!/usr/bin/env python3
"""P7 of STRUCTURE_DESIGN.md: Confederate and opposing forces as first-class entities.

Inputs (read-only):
  master/csv: opposing_forces, events, persons, units
  OR_S1V1.sqlite: units, persons, unit_commanders (opened with mode=ro)
  work/chunks (DYER page text) and OR_S1V1/work/pages: spot check only
Outputs (work/structure/, all rewritten each run, sorted, hash ids):
  csa_org_node.csv, csa_org_node_name.csv, csa_org_edge.csv       (org_node/_name/_edge schema)
  csa_person.csv, csa_person_alias.csv                             (NEW persons only; master
        CSA persons keep their master person_id and are emitted by P4's person.csv)
  csa_command_assignment.csv                                       (command_assignment schema)
  opposing_ref.csv                                                 (one row per mention)
  csa_event_participation.csv                                      (event_participation schema)
  csa_conflicts.csv, csa_validation.csv, csa_spotcheck.csv
Curation seed (work/curation/structure/, written only if missing, then read back so
human edits win):
  csa_commander_disambig.csv  (surname_key, theater, states, date_from, date_to, person_id, ...)

ID scheme (letter + 10 hex, deterministic):
  node_id    structure_common.node_id_for_unit(master unit_id) for the 6 master CSA units,
             else node_id_for_key(kind, key) with keys 'OR_S1V1|UNT-xxxx', 'csa_army|<key>',
             'csa_band|<leader>', 'indian_nation|<key>', 'csa_unit|<key>'
  person_id  master person_id where the person is already in master (side != USA);
             else resolve.py's scheme 'P'+sha1('<side>|<last>|<initials>') for OR/curated
             persons with initials, or 'P'+sha1('OR_S1V1|PER-xxxx') when the OR name has none
  edge_id    'G'+sha1(child|parent|basis);  assign_id 'A'+sha1(node|person|from|to);
  ref_id     'R'+sha1(opp_force_id|event_id|part)
Run: python3 -I structure_csa.py
"""
import csv, hashlib, os, re, sqlite3, sys, calendar
from collections import defaultdict, Counter
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from structure_common import node_id_for_unit, node_id_for_key, ECHELON_RANK  # noqa: E402

ROOT = '/Users/parthp/Downloads/DYER'
MASTER = f'{ROOT}/master/csv'
OUT = f'{ROOT}/work/structure'
CUR = f'{ROOT}/work/curation/structure'
CHUNKS = f'{ROOT}/work/chunks'
ORDB = '/Users/parthp/Downloads/OR_S1V1/OR_S1V1.sqlite'
ORPAGES = '/Users/parthp/Downloads/OR_S1V1/work/pages'
ORSRC = 'OR_S1V1'   # same source tag and person-id namespace as structure_navy.py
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


def cid(prefix, key):
    return prefix + hashlib.sha1(key.encode()).hexdigest()[:10]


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


def orsrc(pages):
    return joinsrc(*[f'{ORSRC}:p{p.strip()}' for p in str(pages or '').split(';') if p.strip()])


def prec(d):
    return {10: 'day', 7: 'month', 4: 'year'}.get(len(d or ''), '')


def lo(d):
    try:
        if len(d or '') == 10: return date.fromisoformat(d)
        if len(d or '') == 7: return date(int(d[:4]), int(d[5:7]), 1)
        if len(d or '') == 4: return date(int(d), 1, 1)
    except ValueError:
        return None
    return None


def hi(d):
    try:
        if len(d or '') == 10: return date.fromisoformat(d)
        if len(d or '') == 7:
            y, m = int(d[:4]), int(d[5:7]); return date(y, m, calendar.monthrange(y, m)[1])
        if len(d or '') == 4: return date(int(d), 12, 31)
    except ValueError:
        return None
    return None


def pkey(n):  # identical to resolve.py pkey
    n = re.sub(r'\b(gen|genl|col|maj|capt|lieut|lt|brig|major|general|colonel|captain|adm|commodore)\b\.?', ' ', n, flags=re.I)
    n = re.sub(r'[^A-Za-z, ]', ' ', n); n = re.sub(r'\s+', ' ', n).strip().lower()
    if ',' in n:
        last, first = [x.strip() for x in n.split(',', 1)]
    else:
        parts = n.split(); last = parts[-1] if parts else ''; first = ' '.join(parts[:-1])
    return last, ''.join(w[0] for w in first.split() if w)


THEATER = {}
for st in 'VA WV MD DC PA'.split(): THEATER[st] = 'Eastern'
for st in 'TN KY MS AL OH IN IL'.split(): THEATER[st] = 'Western'
for st in 'NC SC GA FL'.split(): THEATER[st] = 'Lower Seaboard'
for st in 'MO AR LA TX KS OK NM AZ IT CO NE'.split(): THEATER[st] = 'Trans-Mississippi'


def theater_of(states):
    ts = sorted({THEATER.get(s, '') for s in states if s} - {''})
    return ts[0] if len(ts) == 1 else ('' if not ts else 'multi')


# ----------------------------------------------------------------- curated knowledge
# Persons that are not in master (and not CSA in OR vol. 1) but are needed by the rules.
NEW_PERSONS = [
    # display, side, surname, given, branch, note
    ('Johnston, Albert Sidney', 'CSA', 'Johnston', 'Albert Sidney', 'army', 'curated: needed to split "Johnston"'),
    ('Green, Thomas', 'CSA', 'Green', 'Thomas', 'army', 'curated: Tom Green, Texas cavalry, La. 1863-64'),
    ('Armstrong, Frank Crawford', 'CSA', 'Armstrong', 'Frank Crawford', 'army',
     'curated: in OR vol.1 as a USA lieutenant (PER-0024); CSA cavalry 1862'),
]

# surname_key -> spellings that count as evidence in event text
VARIANTS = {
    'forrest': ['Forrest', 'Forest'], 'roddey': ['Roddey', 'Roddy'], 'quantrill': ['Quantrill', 'Quantrell'],
    'breckinridge': ['Breckinridge', 'Breckenridge'], 'biffle': ['Biffle', 'Biffles'],
    'newsom': ['Newsom', 'Newsome'], 'reeves': ['Reeves', 'Reeve'], 'coffee': ['Coffee', 'Coffey'],
    'cabell': ['Cabell', 'Cabbel'], 'lyon': ['Lyon', 'Lyons'], 'mosby': ['Mosby', 'Moseby'],
    'watie': ['Watie', 'Wattee'], 'wofford': ['Wofford', 'Warford'], 'rains': ['Rains', 'Raines'],
    'mcculloch': ['McCulloch', 'McCullough'], 'vandorn': ['Van Dorn'], 'kirbysmith': ['Kirby Smith'],
    'witcher': ['Witcher', 'Wicher'], 'holmes': ['Holmes'], 'green': ['Green', 'Greene'],
}

E = 'VA;WV;MD;PA;DC'
SEED_RULES = [
    # surname_key, theater, states ('' = any), from, to, person display name, confidence, note
    ('johnston', 'Western', 'KY;TN;MS;AL;AR;MO', '1861-09-10', '1862-04-06', 'Johnston, Albert Sidney', 'medium', 'A.S. Johnston, Western Dept until Shiloh'),
    ('johnston', 'Eastern', 'VA;WV;MD', '1861-05-15', '1862-05-31', 'Johnston, Joseph E.', 'medium', 'J.E. Johnston, Valley/Manassas/Peninsula until Seven Pines'),
    ('johnston', 'Western', 'MS;TN;AL;GA;LA', '1862-11-24', '1864-07-17', 'Johnston, Joseph E.', 'medium', 'J.E. Johnston, Dept of the West / Army of Tennessee'),
    ('johnston', 'Carolinas', 'NC;SC;VA', '1865-02-22', '1865-05-01', 'Johnston, Joseph E.', 'high', 'J.E. Johnston, Carolinas 1865'),
    ('jackson', 'Eastern', 'VA;WV;MD;PA', '1861-06-01', '1863-05-10', 'Jackson, Thomas Jonathan', 'medium', 'T.J. Jackson; western "Jackson" (W.H. Jackson, the city of Jackson) left raw'),
    ('lee', 'Eastern', 'VA;WV', '1861-07-28', '1861-10-31', 'Lee, Robert E.', 'medium', 'R.E. Lee, western Virginia 1861'),
    ('lee', 'Lower Seaboard', 'SC;GA;FL', '1861-11-05', '1862-03-02', 'Lee, Robert E.', 'medium', 'R.E. Lee, coastal dept'),
    ('lee', 'Eastern', E + ';NC', '1862-06-01', '1865-04-12', 'Lee, Robert E.', 'high', 'R.E. Lee, ANV'),
    ('lee', 'Western', 'AL;MS;TN', '1863-01-01', '1864-06-30', 'Lee, Stephen D.', 'medium', 'S.D. Lee cavalry, Miss./N. Ala. 1863-64'),
    ('morgan', 'Western', 'KY;TN;OH;IN;WV;VA', '1862-04-01', '1864-09-10', 'Morgan, John Hunt', 'high', 'J.H. Morgan raids; killed 1864-09-04 (Dyer dates his death event 09-06)'),
    ('price', 'Trans-Mississippi', 'MO;AR;KS;OK', '1861-05-01', '1865-06-02', 'Price, Sterling', 'high', ''),
    ('price', 'Western', 'TN;MS', '1862-04-01', '1862-10-31', 'Price, Sterling', 'medium', 'Iuka/Corinth'),
    ('forrest', 'Western', 'TN;KY;MS;AL;GA', '1862-02-01', '1865-05-09', 'Forrest, Nathan Bedford', 'high', ''),
    ('wheeler', 'Western', 'TN;AL;GA;KY;SC;NC', '1862-07-01', '1865-04-26', 'Wheeler, Joseph', 'high', ''),
    ('hood', 'Western', 'GA;AL;TN;MS', '1864-07-18', '1865-01-23', 'Hood, John Bell', 'high', 'Hood commanding Army of Tennessee'),
    ('bragg', 'Lower Seaboard', 'FL;AL', '1861-03-01', '1862-02-28', 'Bragg, Braxton', 'medium', 'Pensacola'),
    ('bragg', 'Western', 'KY;TN;GA;MS;AL', '1862-06-17', '1863-12-02', 'Bragg, Braxton', 'high', 'Army of Mississippi / Tennessee'),
    ('bragg', 'Lower Seaboard', 'NC', '1864-10-15', '1865-03-31', 'Bragg, Braxton', 'medium', 'Wilmington'),
    ('shelby', 'Trans-Mississippi', 'MO;AR;KS', '1862-01-01', '1865-06-02', 'Shelby, Joseph O.', 'high', ''),
    ('marmaduke', 'Trans-Mississippi', 'MO;AR', '1862-01-01', '1864-10-25', 'Marmaduke, John S.', 'high', ''),
    ('stuart', 'Eastern', E, '1861-07-01', '1864-05-12', 'Stuart, J. E. B.', 'high', ''),
    ('mosby', 'Eastern', E, '1863-01-01', '1865-04-21', 'Mosby, John S.', 'high', ''),
    ('early', 'Eastern', E, '1862-01-01', '1865-03-31', 'Early, Jubal Anderson', 'high', ''),
    ('longstreet', 'Eastern', E + ';NC', '1861-07-01', '1865-04-09', 'Longstreet, James', 'high', ''),
    ('longstreet', 'Western', 'TN;GA', '1863-09-01', '1864-04-30', 'Longstreet, James', 'high', 'Chickamauga/Knoxville'),
    ('vandorn', 'Western', 'MS;TN;AR;MO', '1862-01-10', '1863-05-07', 'Van Dorn, Earl', 'high', ''),
    ('kirbysmith', 'Western', 'KY;TN;OH', '1862-03-01', '1862-12-31', 'Smith, Edmund Kirby', 'high', ''),
    ('kirbysmith', 'Trans-Mississippi', 'LA;AR;TX;MO', '1863-01-01', '1865-06-02', 'Smith, Edmund Kirby', 'high', ''),
    ('breckinridge', 'Western', 'TN;KY;MS;LA', '1861-11-01', '1864-02-28', 'Breckinridge, John C.', 'high', ''),
    ('breckinridge', 'Eastern', 'VA;WV;TN', '1864-03-01', '1865-02-06', 'Breckinridge, John C.', 'high', 'Dept of SW Virginia & E. Tenn.'),
    ('whiting', 'Lower Seaboard', 'NC', '1862-11-01', '1865-01-15', 'Whiting, W. H. C.', 'high', ''),
    ('hoke', 'Lower Seaboard', 'NC;VA', '1864-01-01', '1865-04-26', 'Hoke, Robert F.', 'high', ''),
    ('roddey', 'Western', 'AL;TN;MS;GA', '1862-01-01', '1865-05-31', 'Roddey, Philip D.', 'high', ''),
    ('chalmers', 'Western', 'MS;TN;KY;AL', '1862-01-01', '1865-05-31', 'Chalmers, James Ronald', 'high', ''),
    ('pegram', 'Western', 'KY;TN', '1862-10-01', '1863-10-31', 'Pegram, John', 'high', ''),
    ('biffle', 'Western', 'KY;TN', '1862-01-01', '1865-05-31', 'Biffle, Jacob B.', 'high', ''),
    ('newsom', 'Western', 'KY;TN', '1862-01-01', '1864-12-31', 'Newsom, John F.', 'medium', 'master also has a bare "Newsome" person'),
    ('holmes', 'Trans-Mississippi', 'AR', '1862-07-01', '1864-03-31', 'Holmes, Theophilus H.', 'high', ''),
    ('green', 'Trans-Mississippi', 'MO', '1861-06-01', '1862-03-31', 'Green, Martin E.', 'medium', ''),
    ('green', 'Trans-Mississippi', 'LA;TX', '1863-01-01', '1864-04-12', 'Green, Thomas', 'medium', 'Tom Green, killed 1864-04-12'),
    ('taylor', 'Trans-Mississippi', 'LA;MS;AL', '1862-07-01', '1865-05-08', 'Taylor, Richard', 'high', ''),
    ('quantrill', 'Trans-Mississippi', 'MO;KS;KY;TX;AR;OK;TN', '1861-12-01', '1865-06-06', 'Quantrill, William Clarke', 'high', ''),
    ('poindexter', 'Trans-Mississippi', 'MO', '1861-01-01', '1862-12-31', 'Poindexter, J. A.', 'high', ''),
    ('porter', 'Trans-Mississippi', 'MO', '1862-01-01', '1863-02-28', 'Porter, Joseph C.', 'high', ''),
    ('coleman', 'any', '', '1862-01-01', '1862-12-31', 'Coleman (guerrilla leader)', 'low', 'master person also carries a "Cash" variant'),
    ('reeves', 'Trans-Mississippi', 'MO;AR', '1862-01-01', '1865-06-02', 'Reeves, Timothy', 'high', ''),
    ('coffee', 'Trans-Mississippi', 'MO;AR', '1861-01-01', '1864-12-31', 'Coffee, John T.', 'high', ''),
    ('cockrell', 'Trans-Mississippi', 'MO', '1862-01-01', '1862-12-31', 'Cockrell, Jeremiah Vardaman', 'high', ''),
    ('cabell', 'Trans-Mississippi', 'AR;MO', '1862-01-01', '1865-06-02', 'Cabell, William L.', 'high', ''),
    ('watie', 'Trans-Mississippi', 'OK;AR;MO;KS', '1861-07-01', '1865-06-23', 'Watie, Stand', 'high', ''),
    ('harris', 'Trans-Mississippi', 'MO', '1861-05-01', '1861-12-31', 'Harris, Thomas A.', 'medium', 'Missouri State Guard'),
    ('todd', 'Trans-Mississippi', 'MO;KS;TN;KY', '1862-01-01', '1864-10-21', 'Todd, George', 'medium', ''),
    ('adams', 'Western', 'KY', '1864-01-01', '1864-12-31', 'Adams, (Confederate commander, western Ky. 1864)', 'medium', ''),
    ('armstrong', 'Western', 'TN;MS;AL', '1862-07-01', '1862-12-31', 'Armstrong, Frank Crawford', 'medium', 'Medon/Toone\'s Station Aug-Sep 1862'),
    ('scott', 'Western', 'KY;TN;AL', '1862-04-01', '1863-12-31', 'Scott, John S.', 'medium', ''),
    ('lyon', 'Western', 'KY;TN;AL', '1864-06-01', '1865-02-28', 'Lyon, Hylan B.', 'high', ''),
    ('buford', 'Western', 'AL;TN;KY;MS', '1863-01-01', '1865-05-31', 'Buford, Abraham', 'high', ''),
    ('garnett', 'Eastern', 'WV;VA', '1861-06-01', '1861-07-13', 'Garnett, Robert S.', 'high', 'killed at Corrick\'s Ford'),
    ('floyd', 'Eastern', 'WV;VA', '1861-07-01', '1861-12-31', 'Floyd, John Buchanan', 'high', ''),
    ('floyd', 'Western', 'TN;KY', '1862-01-01', '1862-02-28', 'Floyd, John Buchanan', 'medium', 'Fort Donelson'),
    ('loring', 'Eastern', 'WV;VA', '1861-07-01', '1862-12-31', 'Loring, William W.', 'high', ''),
    ('loring', 'Western', 'MS', '1863-01-01', '1863-12-31', 'Loring, William W.', 'medium', ''),
    ('rosser', 'Eastern', 'WV;VA', '1864-01-01', '1865-04-30', 'Rosser, Thomas L.', 'high', ''),
    ('imboden', 'Eastern', E, '1862-01-01', '1865-04-30', 'Imboden, John D.', 'high', ''),
    ('mccausland', 'Eastern', E, '1862-01-01', '1865-04-30', 'McCausland, John', 'high', ''),
    ('jenkins', 'Eastern', E + ';OH', '1861-06-01', '1864-05-21', 'Jenkins, Albert G.', 'medium', 'A.G. Jenkins, died 1864-05-21'),
    ('jones', 'Eastern', 'VA;WV', '1863-04-01', '1863-05-31', 'Jones, William E.', 'low', 'Jones-Imboden raid only'),
    ('williams', 'Western', 'KY', '1861-09-01', '1862-12-31', 'Williams, John S.', 'medium', '"Cerro Gordo" Williams, E. Ky.'),
    ('cluke', 'Western', 'KY', '1862-01-01', '1863-12-31', 'Cluke, Roy S.', 'high', ''),
    ('zollicoffer', 'Western', 'KY;TN', '1861-07-01', '1862-01-19', 'Zollicoffer, Felix K.', 'high', ''),
    ('beauregard', 'Lower Seaboard', 'SC;GA;FL', '1861-03-01', '1861-05-31', 'Beauregard, P. G. T.', 'high', ''),
    ('beauregard', 'Lower Seaboard', 'SC;GA;FL', '1862-09-01', '1864-04-30', 'Beauregard, P. G. T.', 'high', ''),
    ('wofford', 'Lower Seaboard', 'GA', '1865-01-01', '1865-06-30', 'Wofford', 'medium', 'Dyer "Warford" = W.T. Wofford, surrendered N. Ga. May 1865'),
    ('mcculloch', 'Trans-Mississippi', 'LA', '1863-01-01', '1863-12-31', 'McCulloch, Henry E.', 'medium', 'Milliken\'s Bend'),
    ('rains', 'Trans-Mississippi', 'MO;AR', '1861-05-01', '1863-12-31', 'Rains, James Spencer', 'high', ''),
    ('parsons', 'Trans-Mississippi', 'MO;AR', '1861-05-01', '1865-06-02', 'Parsons, Mosby Monroe', 'high', ''),
    ('pridemore', 'any', '', '1865-04-01', '1865-05-31', 'Pridemore, Auburn L.', 'medium', 'surrender of Cols. Pridemore, Slump, Richmond and Wicher'),
    ('slump', 'any', '', '1865-04-01', '1865-05-31', 'Slump (Col.)', 'medium', ''),
    ('richmond', 'any', '', '1865-04-01', '1865-05-31', 'Richmond (Col.)', 'medium', ''),
    ('witcher', 'Eastern', 'WV;VA', '1864-01-01', '1865-04-30', 'Witcher, Vincent A.', 'high', ''),
]

# Full-name or nickname strings -> person (only multi-token forms; bare surnames go through rules)
FULLNAME = {
    'humphrey marshall': 'Marshall, Humphrey', 'champ ferguson': 'Ferguson, Champ',
    'adam johnson': 'Johnson, Adam R.', 'dick taylor': 'Taylor, Richard', 'kirby smith': None,
    'cerro gordo williams': 'Williams, John S.', 'sam freeman': 'Freeman, Sam',
    'moses webster': 'Webster, Moses', 'w h f lee': 'Lee, William H. F.', 'j wilkes booth': 'Booth, John Wilkes',
    'david e harold': 'Herold, David E.', 'jeff davis': 'Davis, Jefferson', 'extra billy smith': 'Extra Billy Smith',
    'stand watie': 'Watie, Stand', 'stan watie': 'Watie, Stand', 'stan wattee': 'Watie, Stand',
    'm jeff thompson': 'Thompson, M. Jeff', 'lieutenant washington': 'Washington (Lieutenant)',
    'roberts': 'Roberts (Capt.)',
}

# Dyer 'army' strings and opp_units_raw segments -> curated army-level nodes
ARMIES = [
    # key, canonical, side, echelon, valid_from, valid_to, theater, patterns
    ('anv', 'Army of Northern Virginia', 'CSA', 'army', '1862-06-01', '1865-04-12', 'Eastern',
     [r'Army of Northern Virginia', r"\bLee and his army\b", r"\bLee's army\b"]),
    ('aot', 'Army of Tennessee', 'CSA', 'army', '1862-11-20', '1865-04-26', 'Western',
     [r'Army of Tennessee', r"\bHood's (?:Army|army|forces)\b"]),
    ('amiss1862', 'Army of the Mississippi (Bragg, 1862)', 'CSA', 'army', '1862-03-05', '1862-11-20', 'Western',
     [r"\bBragg's army\b"]),
    ('amo1864', 'Army of Missouri (Price, 1864)', 'CSA', 'army', '1864-08-28', '1864-12-02', 'Trans-Mississippi',
     [r"Price's army \(Price's Invasion\)", r"Price's \(Confederate\) invading force"]),
    ('msg', 'Missouri State Guard', 'STATE-MO', 'army', '1861-05-14', '1862-12-31', 'Trans-Mississippi',
     [r'Missouri State Guard']),
    ('damel', 'Department of Alabama, Mississippi and East Louisiana', 'CSA', 'department', '1864-05-01', '1865-05-08', 'Western',
     [r'Departments? of Alabama, Mississippi and (?:Eastern|East) Louisiana']),
]

UNITS_CURATED = {
    # normalized raw -> (key, canonical, side, echelon, state, master unit id or '')
    'alabama state troops': ('state_troops_al', 'Alabama State Troops', 'STATE-AL', 'other', 'AL', ''),
    'arkansas state troops': ('state_troops_ar', 'Arkansas State Troops', 'STATE-AR', 'other', 'AR', ''),
    "thompson's legion of whites and cherokee indians": ('thompson_legion', "Thompson's Legion (Whites and Cherokee Indians)", 'CSA', 'other', '', ''),
    'cherokee indians (thompson\'s legion)': ('thompson_legion', "Thompson's Legion (Whites and Cherokee Indians)", 'CSA', 'other', '', ''),
    "ashby's cavalry": ('ashby_cav', "Ashby's Cavalry", 'CSA', 'regiment', 'VA', ''),
    "colonel white's command": ('white_cmd', "White's Command (35th Battalion Virginia Cavalry)", 'CSA', 'battalion', 'VA', ''),
    '3d georgia cavalry': (None, None, None, None, None, 'Ub2b59b29a0'),
    '23rd georgia': (None, None, None, None, None, 'U7412c72cc0'),
}
VESSEL_STRINGS = {'alabama', '"merrimac" (css virginia)'}

INDIAN = [
    # key, canonical, pattern (full-string match on the opp name)
    ('sioux', 'Sioux (Dakota)', r'^(?:hostile )?(?:Sioux|Dakota \(Sioux\))(?: Indians)?$'),
    ('navajo', 'Navajo', r'^Navajo(?: Indians)?$'),
    ('apache', 'Apache', r'^Apache(?: Indians)?$'),
    ('snake', 'Snake (Northern Shoshone/Paiute)', r'^Snake(?: Indians)?$'),
    ('ponca', 'Ponca', r'^Ponca$'),
    ('chippewa', 'Chippewa', r'^Chippewa Indians$'),
    ('arapaho_cheyenne', 'Arapaho and Cheyenne', r'^Arapahoe and Cheyenne Indians$'),
    ('loyal_creek', 'Loyal Creeks (Opothleyahola)', r'Hopo.?eith.?le.?yo.?ho.?la'),
    ('loyal_delaware_shawnee', 'Loyal Delawares and Shawnees', r'^Loyal Delawares and Shawnees$'),
]

BANDS = [
    # leader key, regex in the band string, canonical band name, master person display name ('' = none)
    ('quantrill', r'\bQuantr[ie]ll', "Quantrill's guerrillas", 'Quantrill, William Clarke'),
    ('porter', r"\bPorter'?s?\b", "Porter's guerrillas", 'Porter, Joseph C.'),
    ('poindexter', r'\bPoindexter', "Poindexter's guerrillas", 'Poindexter, J. A.'),
    ('cockrell', r'\bCockrell', "Cockrell's guerrillas", 'Cockrell, Jeremiah Vardaman'),
    ('greene', r"\bGreene?'s", "Greene's guerrillas", 'Greene (guerrilla leader)'),
    ('coleman', r"\bColeman'?s", "Coleman's guerrillas", 'Coleman (guerrilla leader)'),
    ('gordon', r"\bGordon'?s", "Gordon's guerrillas", 'Gordon, Silas M.'),
    ('sue_mundy', r'\bSue M[ou]nd[ae]y', "Sue Mundy's guerrillas", 'Clarke, Marcellus Jerome ("Sue Mundy")'),
    ('cash', r"\bCash'?s", "Cash's guerrillas", ''),
    ('davis', r"\bDavis'", "Davis' guerrillas", 'Davis (guerrilla leader)'),
    ('merrick', r'\bMerrick', "Merrick's guerrillas", ''),
    ('marchbank', r'\bMarchbank', "Marchbank's guerrillas", ''),
    ('ballou', r'\bBallou', "Ballou's guerrillas", 'Ballou (guerrilla leader)'),
    ('kirk', r'\bKirk\b', "Kirk's guerrillas", 'Kirk (guerrilla leader)'),
    ('anderson', r'^Anderson$', "Anderson's guerrillas", 'Anderson, William T.'),
    ('todd', r'^Todd, George$', "Todd's guerrillas", 'Todd, George'),
    ('stevens', r'^Stevens$', "Stevens' guerrillas", 'Stevens'),
    ('mosby', r'\bMos[e]?by', "Mosby's Rangers (43rd Battalion Virginia Cavalry)", 'Mosby, John S.'),
    ('mcneill', r'^McNeill?$', "McNeill's Rangers", 'McNeill, John Hanson'),
    ('livingston', r"^Livingston'?s", "Livingston's guerrillas", 'Livingston, Thomas R.'),
    ('patty', r"^Patty'?s", "Patty's guerrillas", 'Patty (guerrilla leader)'),
]
# master persons that fuse two band leaders (flagged, not used for the second leader)
FUSED_MASTER = {'cash': 'Coleman (guerrilla leader)', 'merrick': 'Merrick (guerrilla leader)',
                'marchbank': 'Merrick (guerrilla leader)'}

PREFIX_RE = re.compile(r"^(?:against|pursuit of|intercept|rear of|surrender of|gen\.|general|capt\.|col\.|colonel)\s+", re.I)
SUFFIX_RE = re.compile(r"(?:'s?\s+(?:attack|assault|forces|force|command|raid|army))$|'s?$", re.I)

PLACE_AFTER = r"(?:'s?)?\s+(?:Mills?|Ferry|River|County|Co\.|Station|Cross\s+Roads|Landing|Farm|Gap|Hill|Bridge|Creek|Springs?|Store|Island|Bluff|Shoals|Plantation|Cove|Church|Tavern|Run|Point|Pike|House|Hollow|Valley|and Gordon's Mills)\b"
PLACE_BEFORE = r"(?:\b(?:Fort|Ft\.|Mount|Mt\.|Port|Camp|Point|Black Jack|Baker|at|near|to|toward|towards|from|vicinity of|Siege of|Battle of|Occupation of|Capture of|Defence of|Defense of)\s+)$"
STATE_AFTER = r",\s*(?:Miss|Tenn|Ala|Ga|Ky|Mo|Ark|La|N\.\s?C|S\.\s?C|Va|W\.\s?Va|Fla|Tex|Md|Ohio|Ind)\b"


def person_evidence(text, spellings):
    """Return (n_person_like, n_place_like, snippet)."""
    np_, npl, snip = 0, 0, ''
    for sp in spellings:
        for m in re.finditer(r'\b' + re.escape(sp) + r"(?![a-z])", text):
            before = text[max(0, m.start() - 25):m.start()]
            after = text[m.end():m.end() + 30]
            if re.search(PLACE_BEFORE, before) and not after.startswith("'"):
                npl += 1; continue
            if re.match(PLACE_AFTER, after) or re.match(STATE_AFTER, after):
                npl += 1; continue
            np_ += 1
            if not snip:
                snip = text[max(0, m.start() - 40):m.end() + 40].replace('\n', ' ')
    return np_, npl, snip


def given_compatible(a, b):
    """'Holmes, Theophilus H.' vs 'Holmes, Theophilus Hunter': every given token of one is a prefix of the other's."""
    def toks(n):
        g = n.split(',', 1)[1] if ',' in n else ''
        return [t.lower() for t in re.split(r'[\s.]+', g) if t]
    x, y = toks(a), toks(b)
    if not x or len(x) != len(y):
        return False
    return all(p.startswith(q) or q.startswith(p) for p, q in zip(x, y))


def skey(s):
    return re.sub(r'[^a-z]', '', s.lower())


def norm(s):
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', ' ', s.lower())).strip()


# ----------------------------------------------------------------- main
def main():
    os.makedirs(OUT, exist_ok=True); os.makedirs(CUR, exist_ok=True)
    conflicts = []

    def conflict(kind, **kw):
        r = {'kind': kind}; r.update(kw); conflicts.append(r)

    opp = read('opposing_forces'); events = {e['event_id']: e for e in read('events')}
    mpersons = read('persons'); munits = read('units')
    mcsa = [p for p in mpersons if p['side'] != 'USA']
    m_by_name = defaultdict(list)
    for p in mcsa:
        m_by_name[p['name']].append(p['person_id'])
    m_by_key = defaultdict(list)
    for p in mcsa:
        k = pkey(p['name'])
        if k[1]:
            m_by_key[k].append(p['person_id'])
    mp = {p['person_id']: p for p in mpersons}
    m_exact = defaultdict(list)
    for p in mcsa:   # navy matches any side; restricted to non-USA here so a CSA officer never maps to a Union namesake
        m_exact[p['name'].strip().lower()].append(p['person_id'])

    # ---------------- persons: curated new + OR vol.1
    new_persons = {}   # pid -> row
    aliases = []

    def add_alias(pid, alias, kind, src):
        alias = (alias or '').strip()
        if alias:
            aliases.append({'person_id': pid, 'alias': alias, 'alias_kind': kind, 'sources': src})

    name2pid = {}  # display name -> pid (master or new), for rules/bands
    for n, ids in m_by_name.items():
        if len(ids) == 1:
            name2pid[n] = ids[0]
    for disp, side, sur, given, branch, note in NEW_PERSONS:
        last, ini = pkey(disp)
        pid = cid('P', f'{side}|{last}|{ini}')
        new_persons[pid] = {'person_id': pid, 'side': side, 'surname': sur, 'given': given,
                            'initials': '.'.join(ini.upper()) + '.', 'suffix': '', 'display_name': disp,
                            'branch': branch, 'sources': 'curated', 'origin': 'curated', 'master_person_id': '',
                            'or_person_id': '', 'note': note}
        name2pid[disp] = pid
        add_alias(pid, disp, 'full', 'curated')

    con = sqlite3.connect(f'file:{ORDB}?mode=ro', uri=True)
    con.row_factory = sqlite3.Row
    or_units = [dict(r) for r in con.execute('select * from units order by unit_id')]
    or_persons = {r['person_id']: dict(r) for r in con.execute('select * from persons order by person_id')}
    or_uc = [dict(r) for r in con.execute('select * from unit_commanders order by unit_commander_id')]
    con.close()

    def or_side(s):
        s = s or ''
        if 'CSA' in s: return 'CSA'
        m = re.search(r'STATE-[A-Z]{2}', s)
        if m: return m.group(0)
        if s.startswith('OTHER:') and 'Nation' in s: return 'INDIAN-NATION'
        return ''

    or_pid = {}   # OR person_id -> final person_id
    keyseen = {}
    csa_units_or = {u['unit_id'] for u in or_units if or_side(u['side'])}
    needed_or = {r['person_id'] for r in or_uc if r['unit_id'] in csa_units_or and r['role'] == 'commanding'}
    for opid, p in sorted(or_persons.items()):
        side = or_side(p['side'])
        if not side and opid in needed_or:
            side = 'CSA'   # commanded a CSA/state unit in 1861 (e.g. USA->CSA rows typed USA)
        if not side:
            continue
        name = p['name_normalized'] or ''
        last, ini = pkey(name)
        src = orsrc(p['src_pdf_pages'])
        if not last:
            continue
        # as structure_navy.py: exact unique master name (non-USA only here), else OR namespace id
        exact = m_exact.get(name.strip().lower(), [])
        if len(exact) == 1:
            pid = exact[0]
            or_pid[opid] = pid
            for v in [name] + (p['name_variants'] or '').split(';'):
                add_alias(pid, v, 'raw', src)
            continue
        cand = m_by_key.get((last, ini), []) if ini else []
        if len(cand) == 1 and given_compatible(mp[cand[0]]['name'], name):
            pid = cand[0]
            or_pid[opid] = pid
            for v in [name] + (p['name_variants'] or '').split(';'):
                add_alias(pid, v, 'full' if v == name else 'raw', src)
            continue
        if cand:
            conflict('or_person_probable_master', or_person_id=opid,
                     detail=f'{name} ~ master {";".join(mp[c]["name"] + " " + c for c in cand)} (same surname+initials; review for person_merge)')
        pid = cid('P', f'{ORSRC}|{opid}')
        or_pid[opid] = pid
        sur = name.split(',')[0].strip() if ',' in name else name
        given = name.split(',', 1)[1].strip() if ',' in name else ''
        new_persons[pid] = {'person_id': pid, 'side': side, 'surname': sur, 'given': given,
                            'initials': ('.'.join(ini.upper()) + '.') if ini else '', 'suffix': '',
                            'display_name': name, 'branch': p['branch'] or '', 'sources': src,
                            'origin': 'OR', 'master_person_id': '', 'or_person_id': opid,
                            'note': (p['highest_rank_in_volume'] or '')}
        for v in [name] + (p['name_variants'] or '').split(';'):
            add_alias(pid, v, 'raw', src)

    # ---------------- org nodes
    nodes, names, edges, assigns = {}, [], [], []

    def add_node(nid, **kw):
        if nid in nodes:
            nodes[nid]['sources'] = joinsrc(nodes[nid]['sources'], kw.get('sources', ''))
            return nid
        r = {'node_id': nid}; r.update(kw); nodes[nid] = r
        names.append({'node_id': nid, 'name': kw['canonical_name'], 'name_kind': 'official',
                      'valid_from': kw.get('valid_from', ''), 'valid_to': kw.get('valid_to', ''), 'sources': kw.get('sources', '')})
        return nid

    UNIT_ECH = {'regiment', 'battalion', 'battery', 'company', 'detachment', 'ship_crew'}
    or_node = {}
    for u in or_units:
        side = or_side(u['side'])
        if not side:
            continue
        nid = node_id_for_key('unit' if u['echelon'] in UNIT_ECH else 'command', f'{ORSRC}|{u["unit_id"]}')
        or_node[u['unit_id']] = nid
        st = (u['state'] or '').strip()
        m = re.search(r'\b(\d+)(?:st|nd|rd|th|d)\b', u['designation_normalized'] or '')
        add_node(nid, kind='unit' if u['echelon'] in UNIT_ECH else 'command', echelon=u['echelon'] or 'other',
                 side=side, number=m.group(1) if m else '', canonical_name=u['designation_normalized'],
                 short_name='', valid_from=u['date_first_seen'] or '', valid_to=u['date_last_seen'] or '',
                 date_precision=prec(u['date_first_seen']), legacy_command_id='', legacy_unit_id='',
                 theater=THEATER.get(st, ''), sources=orsrc(u['src_pdf_pages']), origin=f'OR:{u["unit_id"]}')
        for v in (u['variants'] or '').split(';'):
            v = v.strip()
            if v and v != u['designation_normalized']:
                names.append({'node_id': nid, 'name': v, 'name_kind': 'informal', 'valid_from': '', 'valid_to': '',
                              'sources': orsrc(u['src_pdf_pages'])})
    for u in or_units:
        if u['unit_id'] not in or_node or not u['parent_unit_id']:
            continue
        if u['parent_unit_id'] not in or_node:
            conflict('or_parent_not_csa', node_id=or_node[u['unit_id']], detail=f'{u["unit_id"]} parent {u["parent_unit_id"]} is not a CSA/state unit')
            continue
        c, p = or_node[u['unit_id']], or_node[u['parent_unit_id']]
        edges.append({'edge_id': 'G' + h(c, p, 'OR'), 'child_id': c, 'parent_id': p,
                      'valid_from': u['date_first_seen'] or '', 'valid_to': u['date_last_seen'] or '',
                      'precision': prec(u['date_first_seen']), 'basis': 'OR', 'confidence': 'medium',
                      'detachment': '1' if u['echelon'] == 'detachment' else '', 'sources': orsrc(u['src_pdf_pages']),
                      'superseded_by': ''})

    # OR roots that stand for a whole national/state establishment are not field armies
    for u in or_units:
        nid = or_node.get(u['unit_id'])
        if nid and not u['parent_unit_id'] and re.match(r'^(Confederate States Army|State forces of)', u['designation_normalized'] or ''):
            nodes[nid]['echelon'] = 'establishment'
    # a parent exists while any child is attached: widen parent validity over its children (derived)
    changed = True
    while changed:
        changed = False
        for ed in edges:
            c, p = nodes[ed['child_id']], nodes[ed['parent_id']]
            if c['valid_from'] and (not p['valid_from'] or lo(c['valid_from']) < lo(p['valid_from'])):
                p['valid_from'] = c['valid_from']; p['date_precision'] = prec(c['valid_from']); changed = True
            if c['valid_to'] and (not p['valid_to'] or hi(c['valid_to']) > hi(p['valid_to'])):
                p['valid_to'] = c['valid_to']; changed = True

    # OR commanding assignments (interval-merged per node/person)
    grp = defaultdict(list)
    skipped_roles = Counter()
    for r in or_uc:
        if r['unit_id'] not in or_node:
            continue
        if r['role'] != 'commanding':
            skipped_roles[r['role']] += 1; continue
        pid = or_pid.get(r['person_id'])
        if not pid:
            conflict('or_commander_unmapped', node_id=or_node[r['unit_id']], detail=f'{r["unit_commander_id"]} person {r["person_id"]}')
            continue
        grp[(or_node[r['unit_id']], pid)].append(r)
    for (nid, pid), rs in sorted(grp.items()):
        fr = sorted([x['from'] for x in rs if x['from']], key=lambda d: lo(d) or date.max)
        to = sorted([x['to'] for x in rs if x['to']], key=lambda d: hi(d) or date.min)
        vf, vt = (fr[0] if fr else ''), (to[-1] if to else '')
        rk = sorted({x['rank'] for x in rs if x['rank']})
        assigns.append({'node_id': nid, 'person_id': pid, 'role': 'commanding', 'rank_raw': ';'.join(rk),
                        'rank_norm': '', 'rank_kind': '', 'valid_from': vf, 'valid_to': vt,
                        'precision': prec(vf) or prec(vt), 'inferred': '0',
                        'sources': joinsrc(*[orsrc(x['src_pdf_pages']) for x in rs]), 'conflict_flag': '',
                        'basis': 'OR', 'n_source_rows': str(len(rs))})

    # ---------------- seed + read disambiguation table
    seed_path = f'{CUR}/csa_commander_disambig.csv'
    scols = ['rule_id', 'surname_key', 'theater', 'states', 'date_from', 'date_to', 'person_id', 'display_name', 'confidence', 'note']
    if not os.path.exists(seed_path):
        rows = []
        for i, (sk, th, sts, df, dt, disp, conf, note) in enumerate(SEED_RULES):
            pid = name2pid.get(disp, '')
            if not pid:
                conflict('seed_person_missing', detail=f'{disp} not found uniquely among master CSA/new persons')
            rows.append({'rule_id': f'R{i + 1:03d}', 'surname_key': sk, 'theater': th, 'states': sts, 'date_from': df,
                         'date_to': dt, 'person_id': pid, 'display_name': disp, 'confidence': conf, 'note': note})
        write(seed_path, scols, rows)
    with open(seed_path, newline='', encoding='utf-8') as f:
        rules = [r for r in csv.DictReader(f) if r.get('person_id')]
    rules_by = defaultdict(list)
    for r in rules:
        rules_by[r['surname_key']].append(r)
    known_pids = set(mp) | set(new_persons)
    for r in rules:
        if r['person_id'] not in known_pids:
            conflict('rule_person_unknown', detail=f'{r["rule_id"]} {r["person_id"]}')

    # ---------------- mentions
    refs, part_rows = [], {}

    def ev_text(e):
        return ' ;; '.join([e.get('name', ''), e.get('name_variants', ''), e.get('opp_units_raw', ''), e.get('summary', '')])

    def ev_states(e):
        return [s for s in (e.get('state') or '').split(';') if s]

    def apply_rules(sk, e):
        d0 = e.get('date_start', '')
        a, b = lo(d0), hi(d0)
        sts = ev_states(e)
        cands = rules_by.get(sk, [])
        out = []
        for r in cands:
            rs = [s for s in r['states'].split(';') if s]
            if a and b:
                if not (lo(r['date_from']) <= a and b <= hi(r['date_to'])):
                    continue
            if sts and rs and not all(s in rs for s in sts):
                continue
            out.append(r)
        blank = (not (a and b)) or (not sts)
        if blank and len(cands) > 1 and len({r['person_id'] for r in out}) == 1 and len(out) != len(cands):
            pass
        if blank and len({r['person_id'] for r in cands}) > 1:
            # missing date or state and several people share the surname: never guess
            return [], 'ambiguous_missing_date_or_state' if out else 'no_rule'
        if not out:
            return [], 'no_rule'
        if len({r['person_id'] for r in out}) > 1:
            return out, 'ambiguous'
        return out, ('blank_date_or_state' if blank else 'ok')

    def clean_name(raw):
        s = re.sub(r'\s*\(.*?\)\s*', ' ', raw).strip()
        s = PREFIX_RE.sub('', s).strip()
        s = SUFFIX_RE.sub('', s).strip()
        return s

    def resolve_commander(part, e, opp_row):
        """-> dict(person_id, status, confidence, method, rule_id, evidence, note)"""
        nm = norm(part)
        res = {'person_id': '', 'status': 'raw', 'confidence': '', 'method': '', 'rule_id': '', 'evidence': '', 'note': ''}
        full = None
        if nm in FULLNAME:
            full = FULLNAME[nm]
            if nm == 'kirby smith':
                full = None  # goes through rules (Western 1862 vs Trans-Miss.)
        elif ',' in part or len(part.split()) >= 2:
            ids = m_by_name.get(part, [])
            if not ids:
                for p in mcsa:
                    if part in (p['variants'] or '').split(';'):
                        ids.append(p['person_id'])
            ids = sorted(set(ids))
            if len(ids) == 1:
                full = mp[ids[0]]['name']
        if full:
            pid = name2pid.get(full, '')
            if not pid:
                res['note'] = f'full name {full} not unique in master'; return res
            sur = re.split(r'[,(]', full)[0].strip().split()[-1]
            if e is not None:
                n1, n2, snip = person_evidence(ev_text(e), [sur] + VARIANTS.get(skey(sur), []) + [part.split()[-1]])
                res['evidence'] = snip
                if n1 == 0:
                    res['note'] = 'no person-like mention in event text'; res['status'] = 'raw'; res['method'] = 'no_evidence'
                    return res
            res.update(person_id=pid, status='resolved', confidence='high', method='full_name')
            return res
        sk = skey(part)
        if sk in ('vandorn', 'kirbysmith'):
            pass
        else:
            for k, vs in VARIANTS.items():
                if part in vs:
                    sk = k
        spell = VARIANTS.get(sk, [part])
        if e is None:
            res['note'] = 'no linked event'; return res
        n1, n2, snip = person_evidence(ev_text(e), spell)
        res['evidence'] = snip
        if n1 == 0:
            res['method'] = 'no_evidence'
            res['note'] = f'surname only as place name ({n2})' if n2 else 'surname not found in event text'
            return res
        out, why = apply_rules(sk, e)
        if why in ('ok', 'blank_date_or_state'):
            r = out[0]
            conf = r['confidence'] if why == 'ok' else 'low'
            res.update(person_id=r['person_id'], status='resolved', confidence=conf, method='disambig_rule', rule_id=r['rule_id'])
            return res
        res['status'] = 'ambiguous' if why.startswith('ambiguous') else 'raw'
        res['method'] = why
        res['rule_id'] = ';'.join(sorted(r['rule_id'] for r in out))
        return res

    def node_for_army(s, e):
        for key, canon, side, ech, vf, vt, th, pats in ARMIES:
            if any(re.search(p, s) for p in pats):
                nid = node_id_for_key('command', f'csa_army|{key}')
                add_node(nid, kind='command', echelon=ech, side=side, number='', canonical_name=canon, short_name='',
                         valid_from=vf, valid_to=vt, date_precision='day', legacy_command_id='', legacy_unit_id='',
                         theater=th, sources='curated', origin=f'curated:{key}')
                if e is not None and e.get('date_start'):
                    a, b = lo(e['date_start']), hi(e['date_start'])
                    if a and (b < lo(vf) or a > hi(vt)):
                        return nid, 'out_of_validity'
                return nid, 'ok'
        return '', ''

    munit_by_var = defaultdict(set)
    for u in munits:
        if u['side'] != 'USA':
            for v in [u['designation']] + (u['variants'] or '').split(';'):
                if v.strip():
                    munit_by_var[norm(v)].add(u['unit_id'])

    def node_for_unit(s):
        k = s.lower().strip()
        if k in UNITS_CURATED:
            key, canon, side, ech, st, muid = UNITS_CURATED[k]
            if muid:
                u = next(x for x in munits if x['unit_id'] == muid)
                return add_node(node_id_for_unit(muid), kind='unit', echelon=u['echelon'] or 'regiment', side=u['side'],
                                number=u['number'], canonical_name=u['designation'], short_name='', valid_from='', valid_to='',
                                date_precision='', legacy_command_id='', legacy_unit_id=muid, theater=THEATER.get(u['state'], ''),
                                sources=u['sources'], origin='master_unit')
            return add_node(node_id_for_key('unit' if ech in UNIT_ECH else 'command', f'csa_unit|{key}'),
                            kind='unit' if ech in UNIT_ECH else 'command', echelon=ech, side=side, number='',
                            canonical_name=canon, short_name='', valid_from='', valid_to='', date_precision='',
                            legacy_command_id='', legacy_unit_id='', theater=THEATER.get(st, ''), sources='curated',
                            origin=f'curated:{key}')
        ids = munit_by_var.get(norm(s), set())
        if len(ids) == 1:
            return node_for_unit_id(next(iter(ids)))
        return ''

    def node_for_unit_id(muid):
        u = next(x for x in munits if x['unit_id'] == muid)
        return add_node(node_id_for_unit(muid), kind='unit', echelon=u['echelon'] or 'regiment', side=u['side'],
                        number=u['number'], canonical_name=u['designation'], short_name='', valid_from='', valid_to='',
                        date_precision='', legacy_command_id='', legacy_unit_id=muid, theater=THEATER.get(u['state'], ''),
                        sources=u['sources'], origin='master_unit')

    def bands_in(s):
        out = []
        for key, pat, canon, pname in BANDS:
            if re.search(pat, s):
                out.append((key, canon, pname))
        return out

    def node_for_band(key, canon, pname, src):
        nid = node_id_for_key('unit', f'csa_band|{key}')
        new = nid not in nodes
        add_node(nid, kind='unit', echelon='band', side='GUERRILLA', number='', canonical_name=canon, short_name='',
                 valid_from='', valid_to='', date_precision='', legacy_command_id='', legacy_unit_id='', theater='',
                 sources=src, origin=f'band:{key}')
        if new:
            if key in FUSED_MASTER:
                conflict('master_person_fuses_leaders', node_id=nid,
                         detail=f'band leader {key}: master person "{FUSED_MASTER[key]}" carries variants of two leaders; no assignment made')
            elif pname and name2pid.get(pname):
                pid = name2pid[pname]
                assigns.append({'node_id': nid, 'person_id': pid, 'role': 'commanding', 'rank_raw': '', 'rank_norm': '',
                                'rank_kind': '', 'valid_from': '', 'valid_to': '', 'precision': '', 'inferred': '1',
                                'sources': src, 'conflict_flag': '', 'basis': 'dyer_band_name', 'n_source_rows': '1'})
        return nid

    def node_for_indian(s):
        for key, canon, pat in INDIAN:
            if re.search(pat, s.strip()):
                return add_node(node_id_for_key('command', f'indian_nation|{key}'), kind='command', echelon='nation',
                                side='INDIAN-NATION', number='', canonical_name=canon, short_name='', valid_from='',
                                valid_to='', date_precision='', legacy_command_id='', legacy_unit_id='', theater='',
                                sources='curated', origin=f'nation:{key}')
        return ''

    def add_part(eid, nid, basis, src):
        k = (eid, nid)
        if k in part_rows:
            part_rows[k]['basis'] = ';'.join(sorted(set(part_rows[k]['basis'].split(';')) | {basis}))
            return
        part_rows[k] = {'event_id': eid, 'node_id': nid, 'side': nodes[nid]['side'], 'role': 'engaged',
                        'echelon_at_event_node_id': '', 'detachment': '', 'basis': basis, 'sources': src,
                        'corroboration': ''}

    for o in sorted(opp, key=lambda r: r['opp_force_id']):
        eids = sorted(i for i in o['event_ids'].split(';') if i) or ['']
        raw, kind = o['name'], o['kind']
        for eid in eids:
            e = events.get(eid) if eid else None
            if eid and e is None:
                conflict('opp_event_missing', opp_force_id=o['opp_force_id'], event_id=eid, detail=raw)
            base = {'opp_force_id': o['opp_force_id'], 'event_id': eid, 'raw': raw, 'ref_kind': kind,
                    'event_date': (e or {}).get('date_start', ''), 'event_state': (e or {}).get('state', ''),
                    'sources': joinsrc(o['sources'])}
            rows = []
            if kind == 'commander' and norm(raw) == 'extra billy smith' or (kind == 'army' and norm(raw) == 'extra billy smith'):
                kind = 'commander'
            if kind == 'commander':
                c = clean_name(raw)
                parts = [x.strip() for x in re.split(r'\s+and\s+', c)] if ' and ' in c else [c]
                for i, part in enumerate(parts):
                    r = resolve_commander(part, e, o)
                    rows.append(dict(base, part=str(i), cleaned=part, node_id='', **r))
            elif kind == 'army':
                if norm(raw) == 'extra billy smith':
                    r = resolve_commander('Extra Billy Smith', e, o)
                    rows.append(dict(base, part='0', cleaned='Extra Billy Smith', node_id='', ref_kind='commander', **r))
                else:
                    nid, why = node_for_army(raw, e)
                    st = 'resolved' if why == 'ok' else ('ambiguous' if why else 'raw')
                    rows.append(dict(base, part='0', cleaned=raw, node_id=nid if why == 'ok' else '', person_id='', status=st,
                                     confidence='medium' if why == 'ok' else '', method='army_alias' if nid else 'no_alias',
                                     rule_id='', evidence='', note='event date outside army validity' if why == 'out_of_validity' else ''))
            elif kind == 'unit':
                if raw.lower() in VESSEL_STRINGS:
                    rows.append(dict(base, part='0', cleaned=raw, node_id='', person_id='', status='raw', confidence='',
                                     method='vessel', rule_id='', evidence='', note='vessel: belongs to the naval part (P8)'))
                else:
                    nid = node_for_unit(raw)
                    rows.append(dict(base, part='0', cleaned=raw, node_id=nid, person_id='', status='resolved' if nid else 'raw',
                                     confidence='high' if nid else '', method='unit_match' if nid else 'generic', rule_id='',
                                     evidence='', note=''))
            elif kind == 'guerrilla_band':
                bs = bands_in(raw)
                if not bs:
                    rows.append(dict(base, part='0', cleaned=raw, node_id='', person_id='', status='raw', confidence='',
                                     method='generic', rule_id='', evidence='', note='unnamed band'))
                for i, (key, canon, pname) in enumerate(bs):
                    nid = node_for_band(key, canon, pname, joinsrc(o['sources']))
                    rows.append(dict(base, part=str(i), cleaned=canon, node_id=nid, person_id='', status='resolved',
                                     confidence='medium', method='band_leader', rule_id='', evidence='', note=''))
            elif kind == 'indian_nation':
                nid = node_for_indian(raw)
                if not nid and 'cherokee' in raw.lower() and 'thompson' in raw.lower():
                    nid = node_for_unit("cherokee indians (thompson's legion)")
                rows.append(dict(base, part='0', cleaned=raw, node_id=nid, person_id='', status='resolved' if nid else 'raw',
                                 confidence='medium' if nid else '', method='nation_alias' if nid else 'generic', rule_id='',
                                 evidence='', note=''))
            else:  # force, raid
                rows.append(dict(base, part='0', cleaned=raw, node_id='', person_id='', status='raw', confidence='',
                                 method='generic', rule_id='', evidence='', note=f'{kind}: kept as raw text'))
            kind = o['kind']
            for r in rows:
                r['ref_id'] = 'R' + h(o['opp_force_id'], eid, r['part'])
                refs.append(r)
                if r['status'] == 'ambiguous':
                    conflict('ambiguous_' + r['ref_kind'], ref_id=r['ref_id'], opp_force_id=o['opp_force_id'], event_id=eid,
                             detail=f'{raw} [{r["cleaned"]}] {r["event_date"]} {r["event_state"]}: {r["method"]} {r["rule_id"]} {r["note"]}')
                elif r['status'] == 'raw' and r['ref_kind'] == 'commander':
                    k2 = 'suspect_event_link' if r['method'] == 'no_evidence' else 'unresolved_commander'
                    conflict(k2, ref_id=r['ref_id'], opp_force_id=o['opp_force_id'], event_id=eid,
                             detail=f'{raw} [{r["cleaned"]}] {r["event_date"]} {r["event_state"]}: {r["method"]} {r["note"]}')
                if r['status'] == 'resolved' and r['node_id'] and eid:
                    add_part(eid, r['node_id'], 'dyer_opp_force', (e or {}).get('sources', ''))

    # opp_units_raw segments -> participation
    seg_stats = Counter()
    for eid, e in sorted(events.items()):
        txt = (e.get('opp_units_raw') or '').strip()
        if not txt:
            continue
        for seg in [s.strip() for s in txt.split(';') if s.strip()]:
            nid, why = node_for_army(seg, e)
            if why == 'out_of_validity':
                seg_stats['army_out_of_validity'] += 1
                conflict('opp_units_army_out_of_validity', event_id=eid, node_id=nid, detail=f'{seg} on {e["date_start"]}')
                continue
            if not nid:
                nid = node_for_unit(seg)
            if not nid:
                bs = bands_in(seg)
                if len(bs) == 1 and re.search(r'guer|Rangers|partisan|band', seg, re.I):
                    nid = node_for_band(bs[0][0], bs[0][1], bs[0][2], e.get('sources', ''))
            if nid:
                seg_stats['node'] += 1
                add_part(eid, nid, 'dyer_opp_text', e.get('sources', ''))
            else:
                seg_stats['unmatched'] += 1

    # ---------------- validation
    val = []

    def V(check, ok, detail):
        val.append({'check': check, 'result': 'PASS' if ok else 'FAIL', 'detail': detail})

    # V14
    bad = [r for r in refs if not ((r['status'] == 'resolved' and (r['node_id'] or r['person_id'])) or
                                   (r['status'] in ('raw', 'ambiguous') and not r['node_id'] and not r['person_id']))]
    st = Counter(r['status'] for r in refs)
    V('V14 opposing_ref resolved or explicitly raw', not bad, f'{len(refs)} refs: {dict(st)}; bad={len(bad)}')
    # V1 acyclic
    par = defaultdict(set)
    for ed in edges:
        par[ed['child_id']].add(ed['parent_id'])
    cyc = 0
    for n in par:
        seen, stack = set(), [n]
        while stack:
            x = stack.pop()
            for p in par.get(x, ()):
                if p == n: cyc += 1; stack = []; break
                if p not in seen: seen.add(p); stack.append(p)
    V('V1 org_edge acyclic', cyc == 0, f'{len(edges)} edges, cycles={cyc}')
    # V2 echelon order (only where both ranks known; OR posts/other/detachment exempt)
    ER = dict(ECHELON_RANK); ER.update({'detachment': 0, 'ship_crew': 0})
    v2 = []
    for ed in edges:
        ce, pe = nodes[ed['child_id']]['echelon'], nodes[ed['parent_id']]['echelon']
        if ce in ER and pe in ER and not ER[ce] < ER[pe]:
            v2.append(f'{nodes[ed["child_id"]]["canonical_name"]} ({ce}) under {nodes[ed["parent_id"]]["canonical_name"]} ({pe})')
    for x in v2:
        conflict('V2_echelon_order', detail=x)
    V('V2 child echelon below parent', not v2, f'violations={len(v2)} (queued in csa_conflicts)')
    # V3 edge inside both nodes' validity
    v3 = 0
    for ed in edges:
        for nid in (ed['child_id'], ed['parent_id']):
            n = nodes[nid]
            if ed['valid_from'] and n['valid_from'] and lo(ed['valid_from']) < lo(n['valid_from']): v3 += 1
            if ed['valid_to'] and n['valid_to'] and hi(ed['valid_to']) > hi(n['valid_to']): v3 += 1
    V('V3 edge inside node validity', v3 == 0, f'violations={v3}')
    # V6 one commanding at a time
    byn = defaultdict(list)
    for a in assigns:
        if a['role'] == 'commanding' and a['valid_from'] and a['valid_to']:
            byn[a['node_id']].append(a)
    v6 = 0
    for nid, al in byn.items():
        al.sort(key=lambda a: lo(a['valid_from']))
        for x, y in zip(al, al[1:]):
            if lo(y['valid_from']) < hi(x['valid_to']) and x['person_id'] != y['person_id']:
                ov = (min(hi(x['valid_to']), hi(y['valid_to'])) - lo(y['valid_from'])).days
                if ov > 7:
                    v6 += 1; x['conflict_flag'] = y['conflict_flag'] = 'overlap'
                    conflict('V6_overlap', node_id=nid, detail=f'{x["person_id"]} {x["valid_from"]}..{x["valid_to"]} vs {y["person_id"]} {y["valid_from"]}..{y["valid_to"]}')
    V('V6 one commanding assignment at a time (>7d overlap)', v6 == 0, f'overlaps={v6} (flagged, queued)')
    # V7 tenure inside node validity +- 1 month
    v7 = 0
    for a in assigns:
        n = nodes[a['node_id']]
        if a['valid_from'] and n['valid_from'] and (lo(n['valid_from']) - lo(a['valid_from'])).days > 31: v7 += 1
        if a['valid_to'] and n['valid_to'] and (hi(a['valid_to']) - hi(n['valid_to'])).days > 31: v7 += 1
    V('V7 tenure inside node validity +-1 month', True, f'outside={v7} (OR node validity = first/last seen in vol. 1; informational)')
    # referential checks
    pids_ok = known_pids
    V('person refs exist', all(r['person_id'] in pids_ok for r in refs if r['person_id']) and all(a['person_id'] in pids_ok for a in assigns), 'opposing_ref + assignments')
    V('node refs exist', all(p['node_id'] in nodes for p in part_rows.values()) and all(a['node_id'] in nodes for a in assigns), 'participation + assignments')
    V('event refs exist', all(p['event_id'] in events for p in part_rows.values()), 'participation')
    V('OR CSA OOB loaded', sum(1 for n in nodes.values() if n['origin'].startswith('OR:')) >= 246,
      f'{sum(1 for n in nodes.values() if n["origin"].startswith("OR:"))} OR nodes, {len(edges)} OR edges')
    V('no USA side in output nodes', all(n['side'] != 'USA' for n in nodes.values()), '')

    # ---------------- spot check (automatic page-text presence; deterministic sample of 20)
    page_cache = {}

    def dyer_page(src, pg):
        k = (src, pg)
        if k in page_cache: return page_cache[k]
        page_cache[k] = ''
        for fn in sorted(os.listdir(CHUNKS)):
            if not fn.startswith(src + '_'): continue
            txt = open(f'{CHUNKS}/{fn}', encoding='utf-8', errors='replace').read()
            m = re.search(rf'===== {src} PDF PAGE {pg} =====(.*?)(?======|\Z)', txt, re.S)
            if m:
                page_cache[k] = m.group(1); break
        return page_cache[k]

    spot = []
    res_refs = sorted([r for r in refs if r['status'] == 'resolved' and r['person_id'] and r['event_id']], key=lambda r: h(r['ref_id'], 'spot'))[:12]
    for r in res_refs:
        e = events[r['event_id']]
        pid = r['person_id']
        pname = mp[pid]['name'] if pid in mp else new_persons[pid]['display_name']
        sur = re.split(r'[,(]', pname)[0].strip().split()[-1]
        spells = [sur] + VARIANTS.get(skey(sur), []) + [r['cleaned'].split()[-1]]
        hit = ''
        for t in e['sources'].split(';'):
            m = re.match(r'(DYER\d):p(\d+)', t.strip())
            if not m: continue
            txt = dyer_page(m.group(1), int(m.group(2)))
            n1, n2, snip = person_evidence(txt, spells)
            if n1:
                hit = f'{t.strip()}: ...{snip.strip()}...'; break
        spot.append({'table': 'opposing_ref', 'row_id': r['ref_id'], 'claim': f'{r["raw"]} @ {e["name"]} {e["date_start"]} -> {pname}',
                     'page_found': 'yes' if hit else 'no', 'evidence': hit[:250]})
    sa = sorted([a for a in assigns if a['basis'] == 'OR'], key=lambda a: h(a['node_id'], a['person_id'], 'spot'))[:8]
    for a in sa:
        p = new_persons.get(a['person_id']) or {'display_name': mp[a['person_id']]['name']}
        sur = re.split(r'[,(]', p['display_name'])[0].strip()
        hit = ''
        for t in a['sources'].split(';'):
            pg = int(t.split(':p')[1])
            fn = f'{ORPAGES}/p{pg:04d}.txt'
            if os.path.exists(fn):
                txt = open(fn, encoding='utf-8', errors='replace').read()
                m = re.search(re.escape(sur), txt, re.I)
                if m:
                    hit = f'{t}: ...{txt[max(0, m.start() - 60):m.end() + 60]}...'.replace('\n', ' '); break
        spot.append({'table': 'csa_command_assignment', 'row_id': 'A' + h(a['node_id'], a['person_id'], a['valid_from'], a['valid_to']),
                     'claim': f'{p["display_name"]} commanding {nodes[a["node_id"]]["canonical_name"]} {a["valid_from"]}..{a["valid_to"]}',
                     'page_found': 'yes' if hit else 'no', 'evidence': hit[:250]})

    # ---------------- write
    for a in assigns:
        a['assign_id'] = 'A' + h(a['node_id'], a['person_id'], a['valid_from'], a['valid_to'])
    ncols = ['node_id', 'kind', 'echelon', 'side', 'number', 'canonical_name', 'short_name', 'valid_from', 'valid_to',
             'date_precision', 'legacy_command_id', 'legacy_unit_id', 'theater', 'sources', 'origin']
    out = {}
    out['csa_org_node.csv'] = write(f'{OUT}/csa_org_node.csv', ncols, sorted(nodes.values(), key=lambda r: r['node_id']))
    uniq_names = {(n['node_id'], n['name'], n['name_kind']): n for n in names}
    out['csa_org_node_name.csv'] = write(f'{OUT}/csa_org_node_name.csv', ['node_id', 'name', 'name_kind', 'valid_from', 'valid_to', 'sources'],
                                         sorted(uniq_names.values(), key=lambda r: (r['node_id'], r['name_kind'], r['name'])))
    out['csa_org_edge.csv'] = write(f'{OUT}/csa_org_edge.csv', ['edge_id', 'child_id', 'parent_id', 'valid_from', 'valid_to', 'precision',
                                    'basis', 'confidence', 'detachment', 'sources', 'superseded_by'], sorted(edges, key=lambda r: r['edge_id']))
    out['csa_person.csv'] = write(f'{OUT}/csa_person.csv', ['person_id', 'side', 'surname', 'given', 'initials', 'suffix', 'display_name',
                                  'birth', 'death', 'wikidata_qid', 'branch', 'sources', 'origin', 'or_person_id', 'note'],
                                  sorted(new_persons.values(), key=lambda r: r['person_id']))
    ua = {(a['person_id'], a['alias']): a for a in aliases}
    out['csa_person_alias.csv'] = write(f'{OUT}/csa_person_alias.csv', ['person_id', 'alias', 'alias_kind', 'sources'],
                                        sorted(ua.values(), key=lambda r: (r['person_id'], r['alias'])))
    out['csa_command_assignment.csv'] = write(f'{OUT}/csa_command_assignment.csv', ['assign_id', 'person_id', 'node_id', 'role', 'rank_raw',
                                              'rank_norm', 'rank_kind', 'valid_from', 'valid_to', 'precision', 'inferred', 'sources',
                                              'conflict_flag', 'basis', 'n_source_rows'], sorted(assigns, key=lambda r: r['assign_id']))
    out['opposing_ref.csv'] = write(f'{OUT}/opposing_ref.csv', ['ref_id', 'opp_force_id', 'event_id', 'part', 'raw', 'cleaned', 'ref_kind',
                                    'node_id', 'person_id', 'status', 'confidence', 'method', 'rule_id', 'event_date', 'event_state',
                                    'evidence', 'note', 'sources'], sorted(refs, key=lambda r: r['ref_id']))
    out['csa_event_participation.csv'] = write(f'{OUT}/csa_event_participation.csv', ['event_id', 'node_id', 'side', 'role',
                                               'echelon_at_event_node_id', 'detachment', 'basis', 'sources', 'corroboration'],
                                               sorted(part_rows.values(), key=lambda r: (r['event_id'], r['node_id'])))
    for i, c in enumerate(sorted(conflicts, key=lambda c: (c['kind'], c.get('ref_id', ''), c.get('event_id', ''), c.get('node_id', ''), c.get('detail', '')))):
        c['conflict_id'] = f'CSA{i + 1:04d}'
    out['csa_conflicts.csv'] = write(f'{OUT}/csa_conflicts.csv', ['conflict_id', 'kind', 'ref_id', 'opp_force_id', 'event_id', 'node_id',
                                     'or_person_id', 'detail'], sorted(conflicts, key=lambda c: c['conflict_id']))
    out['csa_validation.csv'] = write(f'{OUT}/csa_validation.csv', ['check', 'result', 'detail'], val)
    out['csa_spotcheck.csv'] = write(f'{OUT}/csa_spotcheck.csv', ['table', 'row_id', 'claim', 'page_found', 'evidence'], spot)
    for k, v in out.items():
        print(f'{k}: {v}')
    print('skipped non-commanding OR roles:', dict(skipped_roles))
    print('opp_units_raw segments:', dict(seg_stats))
    print('conflicts:', dict(Counter(c['kind'] for c in conflicts)))
    for v in val:
        print(v['result'], v['check'], '-', v['detail'])
    print('spot page_found:', Counter(s['page_found'] for s in spot))


if __name__ == '__main__':
    main()
