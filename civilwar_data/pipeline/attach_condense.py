"""Condense a unit's 'Attachments as printed' rows (unit_attachments.csv) into one entry per distinct assignment.

One assignment is often printed three or more times: DYER1 regimental index (abbreviated), DYER1 organization tables
(one row per table, often a month off and with a shorter or longer chain of parent commands) and the DYER3 regiment
history (full words). condense(rows) clusters the rows of one unit into groups; prep_detail.py prints one entry per group
(fullest chain, widest dates, all citations).

Each row is parsed into levels from its cleaned fields: brigade, division, corps, theater (army / department), place
(district, post, defences, other named command) and kind (division artillery / cavalry). Two rows can name the same
assignment only if no level present in both conflicts:
  - numbered levels: numbers equal (roman = arabic, '1 Brig.' = 'First Brigade'), qualifiers (cavalry, separate,
    provisional, colored, reserve...) not contradictory; unnumbered: a shared commander's name or a shared word;
  - theater: the armies / departments overlap (aliases: Middle Military Division = Shenandoah, ...);
  - place: the names share a word once generic words ('District of', 'Post of', 'U.S. Forces', state names) are dropped;
  - kind: both or neither are the artillery / cavalry of the command.
Rows join a group (every member must agree: complete linkage) when, in addition:
  - same leaf level (the lowest level printed) and the leaf is identified (number or name) in both: dates overlap or
    touch (gap <= 1 month);
  - different leaf level ('1st Brigade, District of Columbus' vs 'District of Columbus'): both ends within a month; the
    deeper chain is shown;
  - detachment: same canonical detachment, or a bare size word ('Det.', 'Sqdn.') against none on the same dates.
A last pass joins consecutive groups of the very same chain separated by <= 2 months with nothing else in between.
"""
import re
from site_norm import fix_brackets, _AT_ABBR

MON = lambda s: int(s[:4]) * 12 + int(s[5:7]) if s and len(s) >= 7 and s[:4].isdigit() and s[5:7].isdigit() else (int(s[:4]) * 12 + 6 if s and s[:4].isdigit() else None)
ROM = {'i': 1, 'ii': 2, 'iii': 3, 'iv': 4, 'v': 5, 'vi': 6, 'vii': 7, 'viii': 8, 'ix': 9, 'x': 10, 'xi': 11, 'xii': 12, 'xiii': 13, 'xiv': 14,
       'xv': 15, 'xvi': 16, 'xvii': 17, 'xviii': 18, 'xix': 19, 'xx': 20, 'xxi': 21, 'xxii': 22, 'xxiii': 23, 'xxiv': 24, 'xxv': 25}
ORDW = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10,
        'eleventh': 11, 'twelfth': 12, 'thirteenth': 13, 'fourteenth': 14, 'fifteenth': 15, 'sixteenth': 16, 'seventeenth': 17,
        'eighteenth': 18, 'nineteenth': 19, 'twentieth': 20}
ABBR = [(r"\bDist\b\.?", 'District'), (r"\bDept\b\.?", 'Department'), (r"\bDefs?\b\.?", 'Defences'), (r"\bDefenses\b", 'Defences'),
        (r"\bBrig\b\.?", 'Brigade'), (r"\bDiv\b\.?", 'Division'), (r"\bCav\b\.?", 'Cavalry'), (r"\bArty\b\.?", 'Artillery'),
        (r"\bArt\b\.?", 'Artillery'), (r"\bInfy\b\.?", 'Infantry'), (r"\bProv(?:'l|l|isional)?\b\.?", 'Provisional'), (r"\bRes\b\.?", 'Reserve'),
        (r"\bMil\b\.?", 'Military'), (r"\bIndpt\b\.?|\bIndependent\b|\bSep\b\.?", 'Separate'), (r"\bUnatt\b\.?", 'Unattached'), (r"\bUnass(?:igne)?d\b\.?|\bUnassigned\b", 'Unattached'),
        (r"\bVol\b\.?", 'Volunteer'), (r"\bCol'?d\b\.?", 'Colored'), (r"\bCumb'?d\b\.?", 'Cumberland'), (r"\bPot\b\.?", 'Potomac'),
        (r"\bHdqrs?\b\.?|\bHeadqrs\b\.?|\bHeadquarters\b", 'Headquarters'), (r"\bR\. ?R\b\.?", 'Railroad'), (r"\bM\. ?D\b\.?", 'Military Division'), (r"\bExp\b\.?|\bExped\b\.?", 'Expeditionary'), (r"\bEngrs?\b\.?", 'Engineer'), (r"\bBalto\b\.?", 'Baltimore'),
        (r"\bS\. ?E\b\.?", 'Southeast'), (r"\bS\. ?W\b\.?", 'Southwest'), (r"\bNewberne\b", 'New Berne'), (r"\bFla\b\.?", 'Florida'), (r"(?<=\d)(?=Brig|Div)", ' ')]
STATES = {'tennessee', 'tenn', 'kentucky', 'ky', 'virginia', 'va', 'west', 'w', 'missouri', 'mo', 'mississippi', 'miss', 'louisiana', 'la',
          'arkansas', 'ark', 'alabama', 'ala', 'georgia', 'ga', 'texas', 'tex', 'florida', 'fla', 'maryland', 'md', 'carolina', 'south',
          'north', 's', 'n', 'c', 'sc', 'nc', 'dc', 'd', 'ohio', 'kansas', 'kans', 'illinois', 'ill', 'indiana', 'ind', 'pennsylvania', 'pa',
          'columbia', 'east', 'e', 'eastern', 'western', 'northern', 'southern', 'central', 'middle'}
GEN = set('brigade division corps army department district defences military command post artillery cavalry infantry reserve '
          'unattached forces united states us u and of the at in to on with near troops garrison detachment headquarters attached '
          'expedition expeditionary forces force separate provisional volunteer colored wing unassigned unassd unatt island islands point station fort forts camp landing ferry bridge creek river mountain mountains hill city county court house harbor bay sound gap springs junction mills roads cross head heads post posts line lines defense defenses'.split())
# theater words: an army or a department reduced to its name; aliases for commands that span several
THEATER_ALIAS = {'middle military division': {'shenandoah', 'middle military division'}, 'shenandoah': {'shenandoah', 'middle military division'},
                 'military division mississippi': {'cumberland', 'tennessee', 'ohio', 'georgia', 'military division mississippi'},
                 'military division west mississippi': {'gulf', 'military division west mississippi'}, 'gulf': {'gulf', 'military division west mississippi'},
                 'virginia north carolina': {'james', 'virginia north carolina', 'virginia', 'north carolina'}, 'james': {'james', 'virginia north carolina'},
                 'potomac': {'potomac'}, 'washington': {'washington', 'xxii'}, 'west tennessee': {'tennessee', 'west tennessee'},
                 'tennessee': {'tennessee', 'west tennessee'}}


def expand(s):
    s = re.sub(r'\[(?:\.\.\.|gap|sic|\?)\]', ' ', fix_brackets(s or ''))
    s = re.sub(r'\[([^\]]*)\]', r'\1', s)
    for a, b in ABBR: s = re.sub(a, b, s, flags=re.I)
    for a, b in _AT_ABBR: s = re.sub(a, b, s)
    return s


def words(s):
    t = expand(s).lower().replace("'", '')
    out = []
    for w in re.findall(r'[a-z]+|\d+', t):
        if w in ('st', 'nd', 'rd', 'th', 'd'): continue
        out.append(SPELL.get(w, w))
    return out


def num(s):
    t = expand(s).lower()
    m = re.search(r'\b(\d+)(?:st|nd|rd|th|d)?\b', t)
    if m: return int(m.group(1))
    for w in re.findall(r'[a-z]+', t):
        if w in ORDW: return ORDW[w]
    m = re.search(r'\b([ivx]+)\b(?=\.?\s*(?:army\s+|infantry\s+|cavalry\s+)?(?:corps|division|brigade)|$)', t)
    if m and m.group(1) in ROM: return ROM[m.group(1)]
    return None


def names(s):
    t = re.sub(r'(?<=[a-z])-\s*(?=[a-z])', '', fix_brackets(s or ''))
    t = re.sub(r"\b(De|La|Van|Mc) (?=[A-Z])", r'\1', t)   # 'De Russy's' = 'DeRussy's'   # 'War-ing's' (line-break hyphen)
    return {SPELL.get(x, x) for x in _names_raw(t)}


# round 29: commander spelling variants printed both ways in Dyer (Pleasanton/Pleasonton, ...)
SPELL = {'pleasanton': 'pleasonton', 'stephenson': 'stevenson', 'averill': 'averell'}


def surname(s):
    """'Martindale, J.H.' / 'J. H. Martindale' -> 'martindale' (normalized like names())."""
    s = (s or '').strip()
    w = s.split(',')[0] if ',' in s else (s.split() or [''])[-1]
    w = re.sub(r"[^A-Za-z]", '', re.sub(r"\b(De|La|Van|Mc) (?=[A-Z])", r'\1', w)).lower()
    w = re.sub(r's$', '', w)
    return SPELL.get(w, w)


def _names_raw(t):
    return {re.sub(r's$', '', re.sub(r'^(de|la|van|mc)', r'\1', m.lower())) for m in re.findall(r"\b([A-Z][A-Za-z]{2,})(?:'s?|s'|\b(?=\s+(?:Brigade|Brig|Division|Div|Command)\b))", t)} - {'army', 'corps', 'division', 'brigade', 'cavalry', 'separate', 'independent', 'provisional', 'reserve', 'artillery', 'light', 'colored', 'volunteer', 'first', 'second', 'third'}


QUALS = ('cavalry', 'artillery', 'separate', 'provisional', 'colored', 'reserve', 'engineer', 'railroad', 'light', 'horse', 'infantry', 'volunteer', 'mounted')


def level(s, kind_hint=''):
    """A numbered / named level: (num, quals, names, words)."""
    if not s: return None
    w = words(s)
    q = {x for x in QUALS if x in w}
    if 'heavy' in w: q.add('heavy')
    return (num(s), frozenset(q), frozenset(names(s)), frozenset(x for x in w if x not in GEN and not x.isdigit() and x not in ORDW and x not in ROM))


def lv_eq(a, b, strict_q=True):
    """True: same, False: conflict, None: cannot tell (one side bare)."""
    if a is None or b is None: return None
    (na, qa, ma, wa), (nb, qb, mb, wb) = a, b
    if na is not None and nb is not None:
        if na != nb: return False
        # qualifiers: cavalry / colored / separate / provisional / engineer division vs plain numbered one
        for x in ('cavalry', 'colored', 'provisional', 'engineer', 'railroad', 'horse', 'heavy', 'separate'):
            if strict_q and (x in qa) != (x in qb) and (qa - {'volunteer', 'infantry'}) and (qb - {'volunteer', 'infantry'}): return False
        if ma and mb and not (ma & mb): return False
        return True
    if ma and mb: return bool(ma & mb)
    if na is None and nb is None:
        if qa != qb and (qa or qb) and not (wa or wb): return qa == qb
        if wa and wb: return bool(wa & wb)
        return qa == qb or None
    # one numbered, the other a name only ("Kilpatrick's Division" vs "3rd Cavalry Division")
    return None


def corps_key(s):
    if not s: return None
    t = expand(s).lower()
    m = re.search(r'\b(\d+|[ivx]+|' + '|'.join(ORDW) + r')(?:st|nd|rd|th|d)?\s+(?:army\s+)?corps', t)
    n = None
    if m: g_ = m.group(1); n = int(g_) if g_.isdigit() else ROM.get(g_) or ORDW.get(g_)
    if n is None and not re.search(r'cavalry|reserve|artillery|engineer|signal', t):
        n = num(t)
        if n is None:
            m = re.search(r'\b([ivx]+)\b', t)
            n = ROM.get(m.group(1)) if m else None
    if n is not None: return ('n', n, 'old' if '(old)' in t else 'new' if '(new)' in t else '')
    for k in ('cavalry', 'reserve', 'artillery', 'engineer', 'signal'):
        if k in t: return ('w', k, '')
    w = frozenset(x for x in words(t) if x not in GEN and x not in STATES)
    return ('x', w, '') if w else None


def corps_eq(a, b):
    if a is None or b is None: return None
    if a[0] != b[0]: return False if {'n', 'w'} == {a[0], b[0]} else None
    if a[0] == 'x': return bool(a[1] & b[1])
    if a[1] != b[1]: return False
    if a[2] and b[2] and a[2] != b[2]: return False
    return True


ARMIES = [('potomac', r'potomac'), ('cumberland', r'cumberland|cumbd'), ('tennessee', r'(army|department|district)\b.*\btenn(essee)?\b|^tenn(essee)?$'), ('ohio', r'\bohio\b'),
          ('james', r'\bjames\b'), ('gulf', r'\bgulf\b'), ('shenandoah', r'shenandoah'), ('middle military division', r'middle military division'),
          ('middle', r'^middle$|middle department'), ('west virginia', r'west virginia|\bw\.? ?va\b|\bwest va\b|western virginia'), ('virginia north carolina', r'virginia (and )?north carolina'),
          ('virginia', r'army (of )?virginia|^virginia$|department (of )?virginia$'), ('north carolina', r'^north carolina$|department (of )?north carolina$'),
          ('south', r'^south$|department (of )?(the )?south\b'), ('frontier', r'frontier'), ('mississippi', r'army (of )?(the )?mississippi'),
          ('military division mississippi', r'military division (of )?(the )?mississippi'), ('military division west mississippi', r'military division (of )?west mississippi|west mississippi'),
          ('southwest missouri', r'south ?west missouri|s\.? ?w\.? missouri'), ('southeast missouri', r'south ?east missouri'),
          ('missouri', r'^missouri$|department (of )?(the )?missouri'), ('kansas', r'kansas'), ('kentucky', r'army (of )?kentucky'),
          ('washington', r'washington'), ('susquehanna', r'susquehanna'), ('pennsylvania', r'pennsylvania'), ('northwest', r'northwest'),
          ('new mexico', r'new mexico'), ('pacific', r'pacific'), ('arkansas', r'department (of )?(the )?arkansas|^arkansas$'),
          ('northeast virginia', r'northeast(ern)? virginia'), ('mountain', r'mountain'), ('annapolis', r'annapolis'), ('east', r'department (of )?(the )?east'),
          ('west tennessee', r'west tennessee'), ('georgia', r'army (of )?(the )?georgia'), ('texas', r'texas'), ('florida', r'department (of )?(the )?florida|^florida$'),
          ('mississippi dept', r'department (of )?(the )?mississippi'), ('southwest missouri', r'army (of )?(the )?south ?west\b')]


def theater(*vals):
    out = set()
    for v in vals:
        if not v: continue
        t = re.sub(r'\s+', ' ', re.sub(r'[^a-z ]', ' ', expand(v).lower())).strip()
        t = re.sub(r'\b(the|of|and)\b', ' ', t); t = re.sub(r'\s+', ' ', t).strip()
        for n, rx in ARMIES:
            if re.search(rx, t):
                if n == 'west tennessee' and 'district' not in t and 'army' not in t: continue
                out |= THEATER_ALIAS.get(n, {n})
    if 'virginia north carolina' in out: out -= {'virginia'}
    return frozenset(out)


STATE_MAP = {'tenn': 'tennessee', 'ky': 'kentucky', 'mo': 'missouri', 'ark': 'arkansas', 'va': 'virginia', 'w': 'west', 'e': 'east', 'n': 'north',
             's': 'south', 'la': 'louisiana', 'miss': 'mississippi', 'ala': 'alabama', 'ga': 'georgia', 'fla': 'florida', 'tex': 'texas', 'md': 'maryland',
             'c': 'carolina', 'western': 'west', 'eastern': 'east', 'northern': 'north', 'southern': 'south', 'kans': 'kansas', 'ill': 'illinois', 'ind': 'indiana'}


def place_words(*vals):
    """Place key: the distinctive words of a district / post / named command. A name made only of state and direction
    words ('District of Eastern Arkansas', 'Dist. North Central Ky.') becomes one token, so it matches only itself."""
    core, full = set(), set()
    for v in vals:
        if not v: continue
        for w in words(v):
            if w.isdigit() or w in ORDW: core.add('#%s' % (w if w.isdigit() else ORDW[w])); continue   # '1st Sub-District' is not the 2nd
            if w in GEN or w in ROM: continue
            w = STATE_MAP.get(w, w)
            if w in STATES or w in ('carolina', 'louisiana', 'mississippi', 'alabama', 'georgia', 'florida', 'texas', 'maryland', 'kansas', 'illinois',
                                    'indiana', 'arkansas', 'kentucky', 'missouri', 'tennessee', 'virginia', 'ohio'):
                full.add(w); continue
            if len(w) < 3: continue
            core.add(w)
    if core: return frozenset(core)
    return frozenset({'~' + '_'.join(sorted(full))}) if full else frozenset()


KIND_RX = re.compile(r'^\s*(arty|artillery|cav|cavalry)\b\.?(?!\s*(brig|reserve|res\b|camp|corps|div))', re.I)


def parse(a):
    """Levels of one unit_attachments row (cleaned fields; command_path_raw as fallback)."""
    g = lambda f: (a.get(f) or '').strip()
    br, dv, co, ar, de, di, ot = (g(f) for f in ('brigade', 'division', 'corps', 'army', 'department', 'district_or_post', 'other_command'))
    raw = a.get('command_path_raw') or ''
    if not any((br, dv, co, ar, de, di, ot)): ot = raw
    kind = ''
    m = KIND_RX.match(re.sub(r'\[[^\]]*\]', '', raw)) or (KIND_RX.match(ot) if ot and not br else None) or (KIND_RX.match(br) if br and not re.search(r'brig', br, re.I) else None)
    if m: kind = 'arty' if m.group(1).lower().startswith('art') else 'cav'
    if br and re.fullmatch(r'(?i)(arty|artillery|cav|cavalry)\.?', br): br = ''   # 'Arty.' stored as brigade = division artillery
    # other_command: drop the generic kind words and bare state names; keep named commands ('Unattached', "Willcox's Left Wing")
    ot_ = '' if re.fullmatch(r"(?i)\s*(arty|artillery|cav|cavalry)\.?\s*", ot or '') or (ot and not theater(ot) and all(w in STATES for w in words(ot))) else ot
    th = theater(ar, de, ot_, di if re.search(r'(?i)army|department|dept', di or '') else '')
    unatt = bool(re.search(r"(?i)\bunatt|\bunass", ' '.join((br, dv, co, di, ot, raw))))
    divkind = 'cavalry' if (co and re.search(r'(?i)cav', co)) else ''
    if not dv:
        m2 = re.search(r'\((\d+(?:st|nd|rd|th|d)\s+(?:Cav\.?|Cavalry)\s+Div(?:\.|ision))\)', di + ' ' + ot)
        if m2: dv = m2.group(1); di = di.replace(m2.group(0), ''); ot = ot.replace(m2.group(0), '')
    B, D = level(br), level(dv)
    if D and divkind and 'cavalry' not in D[1]: D = (D[0], D[1] | {'cavalry'}, D[2], D[3])
    if B and divkind and 'cavalry' not in B[1] and (D is None or 'cavalry' in D[1]): B = (B[0], B[1] | {'cavalry'}, B[2], B[3])
    C = corps_key(co)
    P = place_words(di, ot_ if not th or not theater(ot_) else '')
    if re.search(r'(?i)art(?:y|illery)\.?\s+res|res(?:erve)?\.?\s+art', raw + ' ' + ot + ' ' + br): P = P | {'artyreserve'}
    depth = 3 if B else 2 if D else 1 if (C or P or unatt) else 0
    return dict(B=B, D=D, C=C, T=th, P=P, K=kind, U=unatt, depth=depth,
                nlev=sum(1 for x in (br, dv, co, ar or de, di) if x) + (1 if ot_ else 0))


def compat(x, y, close=True):
    """None if the two printings cannot be told apart, False on any conflict, else the number of agreeing levels."""
    # the leaf's commander named on both sides ('Averill's 4th Separate Brigade', "Lander's Division") outweighs a
    # theater or place printed differently (Middle Department vs Department of West Virginia, the same month)
    lf = 'B' if x['B'] and y['B'] else 'D' if x['D'] and y['D'] and not (x['B'] or y['B']) else None
    named = bool(lf and x[lf][2] & y[lf][2]) and close
    if x['U'] != y['U']: return False
    agree = 0
    for k in ('B', 'D'):
        e = lv_eq(x[k], y[k])
        if e is False: return False
        if e: agree += 1
    e = corps_eq(x['C'], y['C'])
    if e is False: return False
    if e: agree += 1
    if x['T'] and y['T']:
        if not (x['T'] & y['T']) and not named: return False
        agree += 1
    if x['P'] and y['P']:
        if not pmatch(x['P'], y['P']) and not named: return False
        agree += 1
    return agree


def leaf_known(p):
    lv = p['B'] if p['depth'] == 3 else p['D'] if p['depth'] == 2 else None
    if lv is None: return bool(p['C'] or p['P'] or p['U'])
    return lv[0] is not None or bool(lv[2]) or bool(lv[3]) or bool(lv[1])


def pmatch(a, b):
    """Place names agree: one word set inside the other, or most words shared ('Nashville & Chattanooga R.R.' is not
    'Nashville & Louisville R.R.')."""
    if not a or not b: return False
    return a <= b or b <= a or len(a & b) / len(a | b) >= 0.6


def leaf_eq(x, y):
    d = x['depth']
    if d == 3: return lv_eq(x['B'], y['B']) is True
    if d == 2: return lv_eq(x['D'], y['D']) is True
    if x['P'] or y['P']: return pmatch(x['P'], y['P'])
    if x['C'] or y['C']: return corps_eq(x['C'], y['C']) is True
    return bool(x['T'] and y['T'] and x['T'] & y['T'])   # an army or department only, or Unattached in one


GENERIC_DK = re.compile(r'bn|sqdn|squadron|det|detachment|detachments|cos?|section|battalion|(?:two|three|four|five|six|seven|eight|nine|ten)companies')


def detkey(s):
    if re.fullmatch(r"(?i)\s*(regt\.?|regiment|original battery.*|new battery.*|battery)\s*", s or ''): return ''
    t = re.sub(r"\bco\.?'?s\.?|\bcos\.?", 'cos ', re.sub(r'[()]', ' ', (s or '').lower().replace('"', ''))).replace("'", ' ')
    m = re.search(r'\b(\d)(?:st|nd|rd|d|th)?\s*(?:battalion|battn|batt|bn|b\'n)\b', t) or re.search(r'\b(?:battalion|battn|bn)\.?\s*(\d)\b', t)
    if m: return 'bn' + m.group(1)
    t2 = re.sub(r"\b(co'?s?\.?|cos\.?|companies|company|and)\b", ' ', t)
    if re.fullmatch(r'[\s,.]*([a-m](?![a-z])[\s,.]*)+', t2): return 'co' + ''.join(sorted(set(re.findall(r'\b[a-m]\b', t2))))
    return re.sub(r"co'?s\b|cos\b|companies|company", 'co', re.sub(r'[^a-z0-9\']+', '', t)).replace("'", '')


def span(a):
    f, t = (a.get('date_from') or '')[:7], (a.get('date_to') or '')[:7]
    m0, m1 = MON(f), MON(t)
    return (m0 if m0 is not None else m1), (m1 if m1 is not None else m0), f, t


# round 29: a named brigade / division ("Martindale's Brigade") and a numbered one ("1st Brigade, 1st Division, III Corps")
# are the same assignment only when the commander tables say that this commander led that numbered command in that period.
# load_commanders(<master csv dir>) reads commands.csv + command_commanders.csv; without it nothing is resolved.
CMDR = {}


def load_commanders(csv_dir):
    import csv, os
    CMDR.clear()
    P = {}
    with open(os.path.join(csv_dir, 'persons.csv'), encoding='utf-8') as f:
        for r in csv.DictReader(f): P[r['person_id']] = r['name']
    C = {}
    with open(os.path.join(csv_dir, 'commands.csv'), encoding='utf-8') as f:
        for r in csv.DictReader(f): C[r['command_id']] = r
    with open(os.path.join(csv_dir, 'command_commanders.csv'), encoding='utf-8') as f:
        for r in csv.DictReader(f):
            c = C.get(r['command_id'])
            if not c or c['command_type'] not in ('brigade', 'division'): continue
            m0, m1 = MON((r['date_from'] or '')[:7]), MON((r['date_to'] or '')[:7])
            if m0 is None or m1 is None or len(r['date_from']) < 7 or len(r['date_to']) < 7: continue   # needs a dated period
            parts = [x.strip() for x in (c['name'] or '').split(',')]
            br = next((x for x in parts if re.search(r'(?i)\bbrig', x)), '')
            dv = next((x for x in parts if re.search(r'(?i)\bdiv', x)), '')
            co = next((x for x in parts if re.search(r'(?i)\bcorps\b', x)), '')
            B, D = level(br), level(dv)
            kind = 'B' if c['command_type'] == 'brigade' else 'D'
            lv = B if kind == 'B' else D
            if lv is None or lv[0] is None: continue   # only numbered commands confirm a number
            sn = surname(P.get(r['person_id']) or r['name_raw'])
            if not sn: continue
            CMDR.setdefault((kind, sn), []).append(dict(n=lv[0], q=lv[1], D=D if kind == 'B' else None, C=corps_key(co), m0=m0, m1=m1))


def _cmd_ok(it, o, kind):
    """it (named-only leaf) and o (numbered leaf) name the same command: a dated command_commanders record of a commander
    named in it's leaf led o's numbered brigade / division (same division and corps where printed) over it's whole period."""
    p, q = it['p'], o['p']; lv = p[kind]
    if lv is None or lv[0] is not None or not lv[2] or q[kind] is None or q[kind][0] is None: return False
    for sn in lv[2]:
        for r in CMDR.get((kind, sn), []):
            if r['n'] != q[kind][0] or not (r['m0'] - 1 <= it['m0'] and it['m1'] <= r['m1'] + 1): continue
            if kind == 'B' and r['D'] is not None and q['D'] is not None and lv_eq(r['D'], q['D']) is False: continue
            if kind == 'B' and r['D'] is not None and p['D'] is not None and lv_eq(r['D'], p['D']) is False: continue
            if r['C'] is not None and q['C'] is not None and corps_eq(r['C'], q['C']) is False: continue
            if r['C'] is not None and p['C'] is not None and corps_eq(r['C'], p['C']) is False: continue
            return True
    return False


def _cmd_join(out):
    """Join whole groups: one printed with a commander's name, one numbered, same dates (both ends within a month), confirmed
    by the commander tables, and no cross pair of rows in conflict on any other level."""
    if not CMDR: return out
    def gsp(g):
        d = [i for i in g if i['m0'] is not None and i['f'] and i['t']]
        return (min(i['m0'] for i in d), max(i['m1'] for i in d)) if d else None
    changed = True
    while changed:
        changed = False
        for g in out:
            sg = gsp(g)
            if not sg: continue
            for h in out:
                if h is g or h[0]['dk'] != g[0]['dk']: continue
                sh = gsp(h)
                if not sh or abs(sg[0] - sh[0]) > 1 or abs(sg[1] - sh[1]) > 1: continue
                kind = next((k for k in ('B', 'D') if any(_cmd_ok(i, o, k) for i in g for o in h)), None)
                if not kind: continue
                # every named-only leaf of g must be confirmed against h; no other level may conflict
                if not all(i['p'][kind] is None or i['p'][kind][0] is not None or any(_cmd_ok(i, o, kind) for o in h) for i in g): continue
                if any(compat(i['p'], o['p']) is False and not (i['p'][kind] and i['p'][kind][0] is None) for i in g for o in h): continue
                ok = True
                for i in g:
                    for o in h:
                        x, y = dict(i['p']), o['p']
                        if x[kind] is not None and x[kind][0] is None and y[kind] is not None: x[kind] = (y[kind][0], x[kind][1], frozenset(), x[kind][3])
                        if compat(x, y) is False: ok = False; break
                    if not ok: break
                if not ok: continue
                g += h; out.remove(h); changed = True; break
            if changed: break
    return out


def condense(rows):
    """rows: unit_attachments dicts of one unit. Returns a list of groups (lists of rows), chronological."""
    items = []
    for a in rows:
        m0, m1, f, t = span(a)
        items.append(dict(a=a, p=parse(a), m0=m0, m1=m1, f=f, t=t, dk=detkey(a.get('detachment'))))
    items.sort(key=lambda i: (i['m0'] if i['m0'] is not None else 10 ** 6, i['m1'] if i['m1'] is not None else 10 ** 6,
                              -i['p']['depth'], 0 if 'DYER3' in (i['a'].get('part') or '') else 1))

    def pair_ok(i, j):
        if i['m0'] is None or j['m0'] is None: return False
        if i['dk'] != j['dk']:
            gen = lambda k: not k or GENERIC_DK.fullmatch(k)
            if not (gen(i['dk']) and gen(j['dk'])): return False
            if not (abs(i['m0'] - j['m0']) <= 1 and abs(i['m1'] - j['m1']) <= 1): return False
        x, y = i['p'], j['p']
        e0 = abs(i['m0'] - j['m0']) <= 1 or not (i['f'] and j['f'])   # 'to April, 1862' printed without a start
        e1 = abs(i['m1'] - j['m1']) <= 1 or not (i['t'] and j['t'])
        close = e0 and e1 and (abs(i['m0'] - j['m0']) <= 1 or abs(i['m1'] - j['m1']) <= 1)
        c = compat(x, y, close)
        if c is False: return False
        a0 = i['m0'] if i['f'] else min(i['m0'], j['m0']); b0 = j['m0'] if j['f'] else min(i['m0'], j['m0'])
        a1 = i['m1'] if i['t'] else max(i['m1'], j['m1']); b1 = j['m1'] if j['t'] else max(i['m1'], j['m1'])
        gap = max(a0, b0) - min(a1, b1)   # <0 overlap, 0 shared month, 1 adjacent months
        if x['depth'] != y['depth']:
            # a shorter printing of the same assignment: same dates, and the shallow one names something the deep one has
            if not close: return False
            sh, dp = (x, y) if x['depth'] < y['depth'] else (y, x)
            if sh['depth'] == 2 and lv_eq(sh['D'], dp['D']) is not True: return False
            if sh['depth'] <= 1 and not (pmatch(sh['P'], dp['P']) or (sh['C'] and corps_eq(sh['C'], dp['C'])) or
                                         (sh['T'] and dp['T'] and sh['T'] & dp['T'] and not sh['P'] and not sh['C'])):
                return False
            return True
        if not leaf_eq(x, y): return False
        if gap > 0: return False   # disjoint periods join only in the last pass (nothing else in between)
        if not close and any(x[k] and y[k] and lv_eq(x[k], y[k]) is None for k in ('B', 'D')) or \
                not close and x['C'] and y['C'] and corps_eq(x['C'], y['C']) is None:
            return False   # a level printed on both sides that cannot be compared ('2nd Division' vs 'Cavalry Division')
        if gap > 0 or not close:
            # different dates: needs a second agreeing level or a shared commander's name
            if c < 2 and not (x['B'] and y['B'] and x['B'][2] & y['B'][2]) and not (x['D'] and y['D'] and x['D'][2] & y['D'][2]) and x['depth'] >= 2: return False
        return True

    SPLIT = set()
    for n_, it in enumerate(items): it['n'] = n_
    OK = [[pair_ok(a, b) if a is not b else True for b in items] for a in items]
    # round 29: two printings of one command for consecutive periods never join when a different command of the same
    # detachment lies between them (47th USCT: District of Vicksburg, XVI Corps, District of Vicksburg again)
    for a in items:
        for b in items:
            if a is b or a['m0'] is None or b['m0'] is None or a['m1'] >= b['m0'] or not a['t'] or not b['f']: continue
            if any(k is not a and k is not b and k['m0'] is not None and k['f'] and k['t'] and k['dk'] == a['dk'] and a['m1'] - 1 <= k['m0'] and k['m1'] <= b['m0'] + 1
                   and k['m0'] >= a['m0'] and k['m1'] <= b['m1'] and not OK[a['n']][k['n']] and not OK[b['n']][k['n']] for k in items):
                OK[a['n']][b['n']] = OK[b['n']][a['n']] = False; SPLIT.add((a['n'], b['n'])); SPLIT.add((b['n'], a['n']))
    pair_ok = lambda a, b: OK[a['n']][b['n']]
    groups = []
    for it in items:
        best = None
        for g in groups:
            if all(pair_ok(it, o) for o in g): best = g
        if best is not None: best.append(it)
        else: groups.append([it])
    # order independence: join two groups whose every cross pair agrees
    i = 0
    while i < len(groups):
        j = i + 1
        while j < len(groups):
            if all(pair_ok(a, b) for a in groups[i] for b in groups[j]): groups[i] += groups.pop(j)
            else: j += 1
        i += 1

    def gspan(g):
        return min(i['m0'] for i in g if i['m0'] is not None) if any(i['m0'] is not None for i in g) else 10 ** 6, \
               max(i['m1'] for i in g if i['m1'] is not None) if any(i['m1'] is not None for i in g) else 10 ** 6
    groups.sort(key=gspan)
    # the very same chain printed for overlapping or consecutive periods (gap <= 2 months) whose rows did not all agree
    # pairwise (an index line and a table a month apart): joined when nothing else of that detachment starts in between
    def same(a, b):
        if (a['n'], b['n']) in SPLIT: return False
        x, y = a['p'], b['p']
        c = compat(x, y)
        if c is False or c is None or x['depth'] != y['depth'] or not leaf_eq(x, y) or c < min(2, x['depth']): return False
        if any(bool(x[k]) != bool(y[k]) for k in ('B', 'D', 'C', 'P')): return False
        if any(x[k] and y[k] and lv_eq(x[k], y[k]) is None for k in ('B', 'D')) or (x['C'] and y['C'] and corps_eq(x['C'], y['C']) is None): return False
        return True
    out = []
    for g in groups:
        s0, s1 = gspan(g)
        for prev in reversed(out):
            if prev[0]['dk'] != g[0]['dk']: continue
            p0, p1 = gspan(prev)
            if s0 - p1 > 2: continue
            between = [h for h in out if h is not prev and h[0]['dk'] == g[0]['dk'] and (
                (gspan(h)[0] < s0 and gspan(h)[1] > p1) if s0 > p1 else (p0 < gspan(h)[0] <= s0 and gspan(h)[1] >= p1))]
            if not between and all(same(a, b) for a in prev for b in g):
                prev += g; break
        else:
            out.append(g)
    out = _cmd_join(out)
    out.sort(key=gspan)
    # undated printings join the one dated group naming the very same assignment (left alone when several could)
    for g in [g for g in out if all(i['m0'] is None for i in g)]:
        cand = [h for h in out if h is not g and any(i['m0'] is not None for i in h) and all(h[0]['dk'] == i['dk'] for i in g) and all(same(a, b) for a in h for b in g)]
        if len(cand) == 1: cand[0].extend(g); out.remove(g)
    # round 29: a row whose dates run across another group's whole period (a Part I table row 'Mch. 1864 to Feb. 1865' over a
    # XVI Corps stint) is marked _wide, so the shown dates of its group come from the other rows (prep_detail.py)
    if SPLIT:
        for g in out:
            for i in g:
                i['a'].pop('_wide', None)
                if len(g) > 1 and i['m0'] is not None and any(h is not g and h[0]['dk'] == i['dk'] and any(k['m0'] is not None and i['m0'] < k['m0'] and k['m1'] < i['m1'] and not OK[i['n']][k['n']] for k in h) for h in out) \
                        and any(j is not i and j['m0'] is not None for j in g):
                    i['a']['_wide'] = 1
    return [[i['a'] for i in g] for g in out]


def best_row(g):
    """The printing shown for a group: the fullest chain, then the Part III wording, then no editorial gloss, then length."""
    def rank(a):
        p = parse(a); raw = a.get('command_path_raw') or ''
        return (-p['depth'], -p['nlev'], 0 if 'DYER3' in (a.get('part') or '') else 1,
                1 if '[' in raw else 0, 1 if re.search(r'\b(Brig|Div|Dept|Dist)\.', raw) else 0, -len(raw))
    return min(g, key=rank)
