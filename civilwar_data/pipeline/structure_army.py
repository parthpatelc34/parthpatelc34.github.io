#!/usr/bin/env python3
"""structure_army.py -- STRUCTURE_DESIGN P1: command hierarchy.

Reads  master/csv/{commands,command_troops,command_commanders}.csv  (read-only)
Writes work/structure/army_org_node.csv, army_org_node_name.csv, army_org_edge.csv,
       army_conflicts.csv, army_validation.json
       work/curation/structure/org_node_merge.csv (seed: duplicate command rows)
       work/curation/structure/org_edge_override.csv (empty template, if absent; rows are
       applied as curated edges: action add/drop/clip, basis curated_override)

Design notes
- node_id = legacy id (command_id 'C…' / unit_id 'U…'); one versioned org_node per
  command row.  Command rows whose parsed echelon signature is identical are
  duplicates of one formation: edges point at a deterministic representative and the
  others go to org_node_merge.csv for review (never merged here).
- parent_raw is parsed with an echelon grammar into a bottom-up path of typed
  segments; the parent is the node whose own segment equals the lowest segment and
  whose ancestry is compatible with the rest.  The name tail is a fallback.
  Ambiguous / unresolved -> army_conflicts.csv.
- command_troops rows become unit->command edges (basis part1_troop_line).
- valid_to is inclusive at the stated precision (a month value means through that month).
Deterministic, idempotent.  Run: python3 -I structure_army.py
"""
import csv, json, os, re, sys, collections

ROOT = '/Users/parthp/Downloads/DYER'
MASTER = os.path.join(ROOT, 'master/csv')
OUT = os.path.join(ROOT, 'work/structure')
CUR = os.path.join(ROOT, 'work/curation/structure')

def rd(name):
    with open(os.path.join(MASTER, name), newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def wr(path, header, rows):
    rows = sorted(rows, key=lambda r: tuple(str(r.get(h, '')) for h in header))
    tmp = path + '.tmp'
    with open(tmp, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=header, lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({h: r.get(h, '') for h in header})
    os.replace(tmp, path)
    return len(rows)

# ---------------------------------------------------------------- grammar
ORD_WORDS = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6,
             'seventh': 7, 'eighth': 8, 'ninth': 9, 'tenth': 10, 'eleventh': 11,
             'twelfth': 12, 'thirteenth': 13, 'fourteenth': 14, 'fifteenth': 15,
             'sixteenth': 16, 'sixteeenth': 16, 'seventeenth': 17, 'eighteenth': 18,
             'nineteenth': 19, 'twentieth': 20}
TENS = {'twenty': 20, 'thirty': 30, 'forty': 40, 'fifty': 50}
ROMAN = {'i': 1, 'v': 5, 'x': 10, 'l': 50}

def roman(s):
    s = s.lower()
    if not s or any(c not in ROMAN for c in s):
        return None
    tot = 0
    for i, c in enumerate(s):
        v = ROMAN[c]
        tot += -v if i + 1 < len(s) and ROMAN[s[i + 1]] > v else v
    return tot

ORD_RE = r"(\d+(?:st|nd|rd|th|d)?|(?:twenty|thirty|forty|fifty)-?(?:first|second|third|fourth|fifth|sixth|seventh|eighth|ninth)?|first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|twelfth|thirteenth|fourteenth|fifteenth|sixteenth|sixteeenth|seventeenth|eighteenth|nineteenth|twentieth|[xvil]+)"

def ord_val(t):
    t = t.lower().strip('.')
    m = re.fullmatch(r'(\d+)(?:st|nd|rd|th|d)?', t)
    if m:
        return int(m.group(1))
    if t in ORD_WORDS:
        return ORD_WORDS[t]
    m = re.fullmatch(r'(twenty|thirty|forty|fifty)-?(\w+)?', t)
    if m:
        base = TENS[m.group(1)]
        if not m.group(2):
            return base if t.endswith('ieth') else None
        u = ORD_WORDS.get(m.group(2))
        return base + u if u and u < 10 else None
    if t.endswith('tieth') and t[:-5] + 'ty' in TENS:
        return TENS[t[:-5] + 'ty']
    return roman(t)

STATE_ABBR = {'d.c', 'dc', 'n.c', 'n. c', 's.c', 's. c', 'va', 'w. va', 'w.va', 'la', 'ky', 'tenn',
              'md', 'ga', 'fla', 'miss', 'ala', 'ark', 'mo', 'tex', 'kan', 'ind. t', 'n. mex',
              'colo', 'ill', 'ind', 'pa', 'del'}

ABBR = [  # applied to lowercased, punctuation-spaced text, word-level
    ('tenn', 'tennessee'), ('miss', 'mississippi'), ('cumb', 'cumberland'), ("cumb'd", 'cumberland'),
    ('cumbd', 'cumberland'), ('shen', 'shenandoah'), ('mo', 'missouri'), ('va', 'virginia'),
    ('ky', 'kentucky'), ('ark', 'arkansas'), ('exp', 'expedition'), ('wash', 'washington'),
    ('dist', 'district'), ('mil', 'military'), ('div', 'division'), ('dept', 'department'),
    ('ga', 'georgia'), ('fla', 'florida'), ('la', 'louisiana'), ('tex', 'texas'), ('ala', 'alabama'),
    ('kan', 'kansas'), ('w', 'west'), ('e', 'east'), ('n', 'north'), ('s', 'south'),
    ('def', 'defenses'), ('rr', 'railroad'), ('r', 'r'), ('defences', 'defenses'), ('brig', 'brigade'), ('prov', 'provisional'),
    ("prov'l", 'provisional'), ('provl', 'provisional'), ('det', 'detachment'),
    ("det'mt", 'detachment'), ('detmt', 'detachment'), ('centre', 'center'), ('infy', 'infantry'),
    ('nash', 'nashville'), ('chatta', 'chattanooga'), ('newberne', 'new berne'),
]
ABBR_D = dict(ABBR)
COMPOUND = [('north east', 'northeastern'), ('northeast', 'northeastern'),
            ('south west', 'southwest'), ('south east', 'southeast'), ('north carolina', 'north_carolina'),
            ('south carolina', 'south_carolina'), ('west virginia', 'west_virginia'),
            ('district of columbia', ''), ('d c', ''), ('r r', 'railroad')]
STOP = {'of', 'the', 'and', 'at', 'in', 'on', 'army', 'department', 'forces', 'u', 'us', 'troops'}

def words(s):
    s = s.lower().replace('&', ' and ').replace('/', ' ')
    s = re.sub(r"[^a-z0-9' -]", ' ', s)
    out = []
    for w in s.split():
        w = w.strip("'-")
        if not w:
            continue
        out.append(ABBR_D.get(w, w))
    t = ' '.join(out)
    for a, b in COMPOUND:
        t = re.sub(r'\b%s\b' % a, b, t)
    return t.split()

def norm_name(s, drop=STOP):
    return ' '.join(w for w in words(s) if w not in drop)

def split_paren(s):
    """split on commas at paren depth 0; merge state-abbreviation segments into the previous."""
    segs, depth, cur = [], 0, ''
    for ch in s:
        if ch in '([':
            depth += 1
        elif ch in ')]':
            depth = max(0, depth - 1)
        if ch == ',' and depth == 0:
            segs.append(cur)
            cur = ''
        else:
            cur += ch
    segs.append(cur)
    segs = [x.strip().strip('.').strip() for x in segs]
    segs = [x for x in segs if x]
    out = []
    for x in segs:
        if out and x.lower().rstrip('.') in STATE_ABBR:
            continue  # state suffix of the previous place segment: not part of the key
        else:
            out.append(x)
    return out

RANK = {'brigade': 1, 'division': 2, 'wing': 2.5, 'corps': 3, 'army': 4, 'top': 4.5,
        'department': 5, 'military_division': 6}
ARMY_DEPT_SAME = {'ohio', 'cumberland', 'tennessee', 'potomac', 'gulf', 'south', 'missouri',
                  'arkansas', 'north_carolina'}

def qual_of(s):
    q = ' '.join(re.findall(r'\(([^)]*)\)?', s))
    base = re.sub(r'\([^)]*\)?', ' ', s)
    q = norm_name(q, drop={'the', 'of'})
    return base, q

def seg_parse(raw):
    """-> dict(ech, key, qual, kind, raw); ech None for bare ordinal (filled by position)."""
    base, qual = qual_of(raw)
    b = base.strip()
    lw = b.lower()
    W = words(b)
    seg = {'raw': raw, 'qual': qual, 'kind': ''}
    # abbreviated form 2-Div. 16-Corps
    m = re.fullmatch(r'(\d+)-\s*(brig|div|corps|co)\.?\s*(.*)', lw)
    if m:
        e = {'brig': 'brigade', 'div': 'division', 'corps': 'corps', 'co': 'company'}[m.group(2)]
        seg.update(ech=e, key=str(int(m.group(1))))
        if m.group(3) and e != 'corps':
            seg['qual'] = (qual + ' ' + norm_name(m.group(3))).strip()
        return seg
    # bare ordinal
    if re.fullmatch(ORD_RE + r'\.?', lw) and ord_val(lw) and lw not in ('i', 'l', 'v', 'x') or \
            (re.fullmatch(r'\d+(st|nd|rd|th|d)?', lw)):
        seg.update(ech=None, key=str(ord_val(lw)))
        return seg
    if lw in ('i', 'v', 'x'):
        seg.update(ech=None, key=str(roman(lw)))
        return seg
    # bare possessive commander name ("Casey's", "Landers'"): echelon by position
    if re.fullmatch(r"[a-z .]+('s|s')", lw):
        seg.update(ech=None, key='n:' + norm_name(b))
        return seg
    # military division
    if re.search(r'\bmil(itary)?\.?\s*div', lw):
        seg.update(ech='military_division', key='md:' + norm_name(re.sub(r'(?i)mil(itary)?\.?\s*div(ision)?\.?', ' ', b)))
        return seg
    if re.search(r'\bsub-?\s*district\b', lw):
        seg.update(ech='district', key='sub:' + norm_name(re.sub(r'(?i)sub-?\s*district', ' ', b)))
        return seg
    if re.search(r'\b(district|dist\.?)\b', lw) and not re.search(r'\bdivision\b', lw):
        seg.update(ech='district', key=norm_name(b, STOP | {'district', 'military'}))
        return seg
    if re.match(r'(post|fort)\b', lw):
        seg.update(ech='post', key=norm_name(b, STOP | {'post'}))
        return seg
    if re.search(r'\b(def\.|defences|defenses)\b', lw):
        seg.update(ech='defenses', key=norm_name(b, STOP | {'defenses', 'artillery'}) + ('|art' if 'artill' in lw else ''))
        return seg
    if re.fullmatch(r'(left|right)\s+wing.*|cent(re|er)', lw):
        k = 'left' if lw.startswith('left') else 'right' if lw.startswith('right') else 'center'
        rest = norm_name(re.sub(r'(?i)(left|right)\s+wing', ' ', b))
        seg.update(ech='wing', key=k + ((':' + rest) if rest else ''))
        return seg
    # numbered echelons: "<ord> [Army] Corps", "<ord> [Cavalry] Division", "<ord> Brigade"
    m = re.fullmatch(ORD_RE + r'\.?\s+(.*)', lw)
    if m and ord_val(m.group(1)):
        n = ord_val(m.group(1))
        rest = m.group(2)
        mods = norm_name(re.sub(r'\b(army\s+)?(corps|division|brigade|div|brig)\b\.?', ' ', rest),
                         STOP | {'separate'})
        sep = 'separate' in rest or 'independent' in rest
        if re.search(r'\bcorps\b', rest):
            seg.update(ech='corps', key=str(n))
            if mods:
                seg['qual'] = (seg['qual'] + ' ' + mods).strip()
            return seg
        if re.search(r'\b(division|div)\b', rest):
            seg.update(ech='division', key=(mods + ':' if mods else '') + str(n))
            return seg
        if re.search(r'\b(brigade|brig)\b', rest):
            seg.update(ech='brigade', key=('sep:' if sep else '') + (mods + ':' if mods else '') + str(n))
            return seg
        if rest in ('separate', 'cavalry', 'infantry', 'provisional', 'separate division'):
            seg.update(ech=None, key=str(n), qual=(qual + ' ' + rest).strip())
            return seg
    if re.search(r'\bcorps\b', lw) or re.fullmatch(r'(cavalry|cavalry command|cavalry forces)', lw):
        k = norm_name(re.sub(r'(?i)\b(army\s+)?corps\b', ' ', b))
        if k in ('cavalry command', 'cavalry forces'):
            k = 'cavalry'
        seg.update(ech='corps', key='n:' + (k or 'corps'))
        return seg
    if re.search(r'\b(division|div)\b', lw) and not re.search(r'\bdiv\.?\s+(potomac)', lw):
        seg.update(ech='division', key='n:' + norm_name(re.sub(r'(?i)\b(division|div)\b\.?', ' ', b)))
        return seg
    if re.search(r'\bbrigade\b', lw):
        seg.update(ech='brigade', key='n:' + norm_name(re.sub(r'(?i)\bbrigade\b', ' ', b)))
        return seg
    if re.search(r'\b(dept\.?|department)\b', lw) or re.search(r'\barmy\b|\barmies\b', lw) \
            or 'expedition' in lw or ' exp' in lw or lw.startswith('div. potomac') or True:
        # top-level (army / department / named HQ)
        kind = ''
        if re.search(r'\b(dept\.?|department)\b', lw) and re.search(r'\barmy\b', lw):
            kind = 'army+dept'
        elif re.search(r'\b(dept\.?|department)\b', lw):
            kind = 'department'
        elif re.search(r'\barmy\b', lw):
            kind = 'army'
        if lw.startswith('div. potomac') or lw.startswith('division of the potomac'):
            kind, k = 'army', 'division potomac'
        else:
            k = norm_name(b, STOP | {'detachment'} if False else STOP)
        if 'detachment' in W and kind:
            k = 'detachment ' + k.replace('detachment ', '')
        seg.update(ech='top', key=k, kind=kind)
        return seg

def parse_path(raw, child_ech):
    """parent path bottom-up as list of segments, bare ordinals given echelons by position."""
    segs = [seg_parse(s) for s in split_paren(raw or '')]
    i = 0
    while i + 2 < len(segs):
        a, b, c = segs[i], segs[i + 1], segs[i + 2]
        if a['ech'] is None and not a['key'].startswith('n:') and b['raw'].strip().lower() == 'cavalry' \
                and c['ech'] in (None, 'corps') and child_ech in ('brigade', 'separate_brigade', 'artillery_reserve'):
            segs[i] = dict(a, ech='division', key='cavalry:' + a['key'])
            del segs[i + 1]
        i += 1
    prev = child_ech
    out = []
    for s in segs:
        if s['ech'] is None:
            pr = RANK.get(prev, 0)
            if s['key'].startswith('n:'):
                s['ech'] = 'division' if prev in ('brigade', 'separate_brigade', 'artillery_reserve') else 'named'
            elif prev in ('brigade', 'separate_brigade', 'artillery_reserve'):
                s['ech'] = 'division' if not s['qual'] else ('division' if 'division' in s['qual'] else 'division')
                if s['qual']:
                    s['key'] = s['qual'].replace(' division', '').replace('separate', 'separate').strip() + ':' + s['key'] \
                        if s['qual'] not in ('division',) else s['key']
                    s['qual'] = ''
            elif prev in ('division', 'wing'):
                s['ech'] = 'corps'
            else:
                s['ech'] = 'ord'  # ambiguous
        out.append(s)
        prev = s['ech']
    return out

def ech_of_type(t):
    return {'separate_brigade': 'brigade', 'artillery_reserve': 'brigade', 'cavalry_corps': 'corps',
            'sub_district': 'district'}.get(t, t)

# ---------------------------------------------------------------- matching
def seg_eq(a, b, strict=False):
    """does query segment a match node segment b?  returns 0 no, 1 compatible, 2 exact."""
    ea, eb = a['ech'], b['ech']
    if ea == 'ord':
        if eb not in ('division', 'corps') or a['key'] != b['key']:
            return 0
        return 1
    if ea != eb:
        tops = {'top', 'army', 'department', 'military_division'}
        if not (ea in tops and eb in tops):
            return 0
    if ea in ('top', 'army', 'department', 'military_division') or eb in ('top', 'army', 'department', 'military_division'):
        if a['key'] != b['key']:
            return 0
        ka, kb = a.get('kind', ''), b.get('kind', '')
        if ka and kb and ka != kb and 'army+dept' not in (ka, kb) and a['key'] not in ARMY_DEPT_SAME:
            return 0
        # a bare theater name (Dyer's long form) denotes the department, not a separate army
        if a['key'] not in ARMY_DEPT_SAME and ((not ka and kb == 'army') or (not kb and ka == 'army')):
            return 0
    elif a['key'] != b['key']:
        return 0
    qa, qb = a['qual'], b['qual']
    if qa and qb and qa != qb:
        return 0
    if qa == qb and (a.get('kind', '') == b.get('kind', '') or not a.get('kind') or not b.get('kind')):
        return 2
    return 0 if strict else 1

def path_compat(q, p):
    """q: query ancestors (bottom-up), p: node ancestors.  Every q segment must match a p
    segment in order; any echelon present in both must agree.  -> 0/1/2"""
    if not q:
        return 2 if not p else 1
    j, score = 0, 2
    for s in q:
        while j < len(p) and not seg_eq(s, p[j]):
            # skipping a node segment at the same echelon as s means disagreement
            if p[j]['ech'] == s['ech'] and s['ech'] not in ('top',):
                return 0
            if p[j]['ech'] in ('brigade', 'division'):
                return 0  # the query would skip an intermediate formation
            j += 1
        if j == len(p):
            return 0
        score = min(score, seg_eq(s, p[j]))
        j += 1
    if len(q) != len(p):
        score = 1
    return score

# ---------------------------------------------------------------- main
def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(CUR, exist_ok=True)
    cmds = rd('commands.csv')
    troops = rd('command_troops.csv')
    ccs = rd('command_commanders.csv')
    byid = {c['command_id']: c for c in cmds}

    ntroops = collections.Counter(t['command_id'] for t in troops)
    # dates for derived validity
    dmin, dmax = {}, {}
    def upd(cid, a, b):
        for d in (a, b):
            if not d:
                continue
            if cid not in dmin or d < dmin[cid]:
                dmin[cid] = d
            if cid not in dmax or d > dmax[cid]:
                dmax[cid] = d
    for t in troops:
        upd(t['command_id'], t['date_in'], t['date_out'])
    for c in ccs:
        if c['command_id']:
            upd(c['command_id'], c['date_from'], c['date_to'])

    def lifecycle_dates(c):
        a, b = c['created'], c['discontinued']
        try:
            lc = json.loads(c['lifecycle'] or '[]')
        except Exception:
            lc = []
        for e in lc:
            if e.get('action') == 'created' and not a:
                a = e.get('date', '')
            if e.get('action') in ('discontinued', 'merged') and not b:
                b = e.get('date', '')
        return a, b
    v0 = {}
    for c in cmds:
        cid = c['command_id']
        a, b = lifecycle_dates(c)
        basis = 'lifecycle' if (a or b) else ''
        if not a and dmin.get(cid):
            a, basis = dmin[cid], basis or 'derived'
        if not b and dmax.get(cid):
            b, basis = dmax[cid], basis or 'derived'
        v0[cid] = (a, b, basis)

    # node paths
    info = {}
    for c in cmds:
        cid = c['command_id']
        ech = ech_of_type(c['command_type'])
        nsegs = split_paren(c['name'])
        own = seg_parse(nsegs[0]) if nsegs else {'ech': 'other', 'key': '', 'qual': '', 'kind': '', 'raw': ''}
        if own['ech'] is None:
            own['ech'] = 'ord'
        anc_p = parse_path(c['parent_raw'], own['ech'] if own['ech'] != 'ord' else ech)
        anc_n = parse_path(', '.join(nsegs[1:]), own['ech'] if own['ech'] != 'ord' else ech)
        # node's full ancestry: the longer of parent_raw / name-tail when compatible
        anc = anc_p
        if len(anc_n) > len(anc_p) and path_compat(anc_p, anc_n):
            anc = anc_n
        info[cid] = dict(own=own, anc=anc, anc_p=anc_p, anc_n=anc_n, ech=ech)

    def sig(cid):
        i = info[cid]
        def k(s):
            if s['ech'] not in tops:
                return ''
            return 'a' if s['kind'] == 'army' and s['key'] not in ARMY_DEPT_SAME else 'd'
        return tuple((s['ech'] if s['ech'] not in tops else 'top', s['key'], s['qual'], k(s))
                     for s in [i['own']] + i['anc'])

    def score_rep(cid):
        c = byid[cid]
        return (-ntroops[cid],
                -len(c['sources'].split(';')), -len(c['name']), cid)

    tops = {'top', 'army', 'department', 'military_division'}
    groups = collections.defaultdict(list)
    for cid in byid:
        groups[sig(cid)].append(cid)
    rep = {}
    merges = []
    for g in groups.values():
        g.sort(key=score_rep)
        # several lifecycle-dated formations share the signature (e.g. Dept. of the Cumberland
        # 1861 vs 1862-65): identity is not decidable from the name -> no grouping
        if len({byid[c]['created'] for c in g if byid[c]['created']}) > 1:
            for cid in g:
                rep[cid] = cid
            continue
        # a lifecycle-dated incarnation stays apart from undated generic rows of the same name
        dated = [c for c in g if byid[c]['created'] or byid[c]['discontinued']]
        if dated and len(dated) < len(g):
            for cid in dated:
                rep[cid] = cid
            g = [c for c in g if c not in dated]
        for cid in g:
            rep[cid] = g[0]
        for cid in g[1:]:
            a, b = byid[cid], byid[g[0]]
            if a['created'] and b['created'] and a['created'] != b['created']:
                rep[cid] = cid
                continue
            merges.append(dict(node_a=cid, node_b=g[0], reason='identical echelon signature: %r vs %r'
                               % (a['name'], b['name'])))

    # index by own segment (ech,key)
    by_own = collections.defaultdict(list)
    for cid, i in info.items():
        by_own[(i['own']['ech'], i['own']['key'])].append(cid)
    tops = {'top', 'army', 'department', 'military_division'}

    def candidates(path):
        if not path:
            return [], 0
        q0, rest = path[0], path[1:]
        if q0['ech'] == 'ord':
            pool = by_own.get(('division', q0['key']), []) + by_own.get(('corps', q0['key']), [])
        elif q0['ech'] in tops:
            pool = [c for (e, k), l in by_own.items() if e in tops and k == q0['key'] for c in l]
        else:
            pool = by_own.get((q0['ech'], q0['key']), [])
        res = []
        for cid in pool:
            s0 = seg_eq(q0, info[cid]['own'])
            if not s0:
                continue
            s1 = path_compat(rest, info[cid]['anc'])
            if not s1:
                continue
            res.append(((s0, s1), cid))
        return res, len(pool)

    def full(cid):
        return [info[cid]['own']] + info[cid]['anc']

    def overlaps(a, b):
        (a0, a1), (b0, b1) = v0[a][:2], v0[b][:2]
        if not (a0 or a1) or not (b0 or b1):
            return None
        a0, a1 = (a0 or a1)[:7], (a1 or a0)[:7]
        b0, b1 = (b0 or b1)[:7], (b1 or b0)[:7]
        return a0 <= b1 and b0 <= a1

    def resolve(path, child=None):
        res, npool = candidates(path)
        if not res:
            return None, 'no_candidate', []
        best = max(s for s, _ in res)
        top = sorted({rep[c] for s, c in res if s == best})
        allc = sorted({rep[c] for s, c in res})
        how = 'exact' if best == (2, 2) else 'compatible'
        if child and len(top) > 1:
            keep = [c for c in top if overlaps(child, c) is not False]
            if keep and len(keep) < len(top):
                top, how = keep, how + '+datefilter'
        if len(top) == 1:
            return top[0], how, allc
        if len({byid[c]['created'] for c in top if byid[c]['created']}) > 1:
            return None, 'ambiguous', top
        # same formation written with more / less ancestry: every candidate's path is
        # compatible with the most specific one -> take the most specific
        spec = sorted(top, key=lambda c: (-len(info[c]['anc']), score_rep(c)))
        m = spec[0]
        if all(seg_eq(info[c]['own'], info[m]['own'], strict=True) and path_compat(info[c]['anc'], info[m]['anc'])
               and path_compat(info[m]['anc'], info[c]['anc']) for c in spec[1:]):
            return sorted(top, key=score_rep)[0], how + '+duplicate', top
        if len(info[m]['anc']) > max(len(info[c]['anc']) for c in spec[1:]) and all(
                seg_eq(info[c]['own'], info[m]['own'], strict=True) and path_compat(info[c]['anc'], info[m]['anc'])
                for c in spec[1:]):
            return m, how + '+specific', top
        # dates: exactly one candidate whose validity overlaps the child's
        if child:
            ov = [c for c in top if overlaps(child, c)]
            if len(ov) == 1 and all(overlaps(child, c) is False for c in top if c != ov[0]):
                return ov[0], how + '+date', top
        return None, 'ambiguous', top

    edges, conflicts, edge_of = [], [], {}
    stats = collections.Counter()
    for c in cmds:
        cid = c['command_id']
        i = info[cid]
        if not c['parent_raw'].strip() and not i['anc_n']:
            stats['no_parent_text'] += 1
            continue
        tried = []
        out = None
        order = [('parent_raw', i['anc_p']), ('name_tail', i['anc_n'])]
        if i['anc_p'] and len(i['anc_n']) >= len(i['anc_p']) and path_compat(i['anc_p'], i['anc_n']):
            order = [('parent_raw+name', i['anc_n']), ('parent_raw', i['anc_p'])]
        for basis_txt, path in order:
            if not path:
                continue
            p, how, cands = resolve(path, cid)
            if os.environ.get('DEBUG_CID') == cid:
                print('DEBUG', basis_txt, [(x['ech'], x['key'], x['qual'], x['kind']) for x in path], p, how,
                      [(sc, c, byid[c]['name']) for sc, c in candidates(path)[0]], file=sys.stderr)
            tried.append((basis_txt, how, cands))
            if p:
                out = (basis_txt, p, how, cands)
                break
            if how == 'ambiguous':
                break  # do not fall back past an ambiguity
        if out:
            basis_txt, p, how, cands = out
            # cross-check: if the other text resolves to a different node -> conflict
            other = i['anc_n'] if basis_txt == 'parent_raw' else []
            if other:
                p2, how2, _ = resolve(other, cid)
                if p2 and p2 != p and rep.get(p2) != rep.get(p):
                    conflicts.append(dict(child_id=cid, child_name=c['name'], parent_raw=c['parent_raw'],
                                          reason='parent_raw_vs_name_disagree',
                                          candidate_parents=json.dumps(sorted([p, p2])),
                                          candidate_names=json.dumps([byid[x]['name'] for x in sorted([p, p2])]),
                                          sources=c['sources']))
                    stats['disagree'] += 1
                    continue
            if p == rep[cid] or p == cid:
                conflicts.append(dict(child_id=cid, child_name=c['name'], parent_raw=c['parent_raw'],
                                      reason='self_parent', candidate_parents=json.dumps([p]),
                                      candidate_names=json.dumps([byid[p]['name']]), sources=c['sources']))
                stats['self'] += 1
                continue
            how = how.replace('+datefilter', '+date')
            base = {'parent_raw+name': 0.95, 'parent_raw': 0.95, 'name_tail': 0.85}[basis_txt]
            conf = base - (0.0 if how.startswith('exact') else 0.1) - (0.1 if '+' in how else 0.0)
            conf = round(conf, 2)
            edge_of[cid] = p
            stats['resolved_' + basis_txt + '_' + how] += 1
            edges.append(dict(child_id=cid, parent_id=p, basis='part1_header', confidence=conf,
                              match=basis_txt + ':' + how, parent_raw=c['parent_raw'], sources=c['sources']))
        else:
            how = tried[0][1] if tried else 'unparsed'
            cands = tried[0][2] if tried else []
            stats['unresolved_' + how] += 1
            conflicts.append(dict(child_id=cid, child_name=c['name'], parent_raw=c['parent_raw'],
                                  reason=how, candidate_parents=json.dumps(cands),
                                  candidate_names=json.dumps([byid[x]['name'] for x in cands]),
                                  sources=c['sources']))

    # ---------------- V2 gate: child echelon must be below parent echelon
    rk = {'brigade': 1, 'separate_brigade': 1, 'artillery_reserve': 1, 'division': 2, 'wing': 2.5,
          'corps': 3, 'cavalry_corps': 3, 'army': 4, 'department': 5, 'military_division': 6}
    def eff(cid):
        t = byid[cid]['command_type']
        o = info[cid]['own']['ech']
        if o in rk and o != t and t in rk:
            return None  # name and command_type disagree: unranked
        return t if t in rk else None
    kept = []
    for e in edges:
        a, b = eff(e['child_id']), eff(e['parent_id'])
        if a and b and not rk[a] < rk[b] and not (a == 'army' and b == 'department'):
            c = byid[e['child_id']]
            conflicts.append(dict(child_id=e['child_id'], child_name=c['name'], parent_raw=c['parent_raw'],
                                  reason='echelon_order(%s under %s)' % (a, b),
                                  candidate_parents=json.dumps([e['parent_id']]),
                                  candidate_names=json.dumps([byid[e['parent_id']]['name']]), sources=c['sources']))
            stats['dropped_echelon_order'] += 1
            continue
        kept.append(e)
    edges = kept

    # missing-parent seed: well-formed parent paths with no candidate, grouped
    miss = collections.Counter()
    for cf in conflicts:
        if cf['reason'] == 'no_candidate':
            miss[cf['parent_raw'].strip().rstrip('.')] += 1

    # ---------------- validity
    valid = {cid: list(v) for cid, v in v0.items()}
    # roll derived validity up from children (bottom-up, a few passes)
    children = collections.defaultdict(list)
    for e in edges:
        children[e['parent_id']].append(e['child_id'])
    for _ in range(6):
        for p, ch in children.items():
            v = valid[p]
            if v[2] == 'lifecycle':
                continue
            for k in ch:
                ka, kb, _ = valid[k]
                if ka and (not v[0] or ka < v[0]):
                    v[0] = ka
                    v[2] = 'derived'
                if kb and (not v[1] or kb > v[1]):
                    v[1] = kb
                    v[2] = 'derived'

    def prec(d):
        return {4: 'year', 7: 'month', 10: 'day'}.get(len(d or ''), '')

    # ---------------- org_node
    nodes, names = [], []
    for c in cmds:
        cid = c['command_id']
        i = info[cid]
        a, b, vb = valid[cid]
        theater = ''
        for s in [i['own']] + i['anc']:
            if s['ech'] in tops:
                theater = s['key']
        nm = re.match(r'\s*' + ORD_RE, c['name'], re.I)
        nodes.append(dict(node_id=cid, kind='command', echelon=c['command_type'], side=c['side'],
                          number=c['number'] if c['number'].isdigit() else (
                              str(ord_val(c['number'])) if c['number'] and ord_val(c['number']) else ''),
                          canonical_name=c['name'], short_name=split_paren(c['name'])[0] if c['name'] else '',
                          valid_from=a, valid_to=b, date_precision=prec(a) or prec(b), validity_basis=vb,
                          legacy_command_id=cid, legacy_unit_id='', theater=theater,
                          rep_node_id=rep[cid], signature=json.dumps(sig(cid)), sources=c['sources']))
        names.append(dict(node_id=cid, name=c['name'], name_kind='official', valid_from='', valid_to='',
                          sources=c['sources']))
        for m in re.finditer(r'\(\s*formerly\s+([^)]*)\)', c['name'] + ' ' + c['notes'], re.I):
            names.append(dict(node_id=cid, name=m.group(1).strip(), name_kind='Formerly', valid_from='',
                              valid_to='', sources=c['sources']))
    # unit nodes (only units referenced by command_troops)
    units = {u['unit_id']: u for u in rd('units.csv')}
    used = sorted({t['unit_id'] for t in troops if t['unit_id']})
    for uid in used:
        u = units.get(uid)
        if not u:
            continue
        nodes.append(dict(node_id=uid, kind='unit', echelon=u['echelon'] or 'regiment', side=u['side'],
                          number=u['number'], canonical_name=u['designation'], short_name=u['designation'],
                          valid_from=u['mustered_in'] or u['organized_date'], valid_to=u['mustered_out'],
                          date_precision=prec(u['mustered_in'] or u['organized_date']),
                          validity_basis='unit_muster', legacy_command_id='', legacy_unit_id=uid,
                          theater='', rep_node_id=uid, signature='', sources=''))

    # ---------------- org_edge
    edge_rows = []
    import hashlib
    def eid(*parts):
        return 'G' + hashlib.sha1('|'.join(parts).encode()).hexdigest()[:10]
    for e in edges:
        a, b, vb = valid[e['child_id']]
        edge_rows.append(dict(edge_id=eid('cmd', e['child_id'], e['parent_id']), child_id=e['child_id'],
                              parent_id=e['parent_id'], valid_from=a, valid_to=b,
                              precision=prec(a) or prec(b), basis=e['basis'], confidence=e['confidence'],
                              detachment='', match=e['match'], raw=e['parent_raw'], sources=e['sources'],
                              superseded_by=''))
    seen = collections.Counter()
    for t in troops:
        if not t['unit_id'] or t['unit_id'] not in units:
            stats['troop_rows_no_unit'] += 1
            continue
        k = (t['unit_id'], t['command_id'], t['date_in'], t['date_out'], t['detachment'])
        seen[k] += 1
        if seen[k] > 1:
            continue
        edge_rows.append(dict(edge_id=eid('troop', *k), child_id=t['unit_id'], parent_id=t['command_id'],
                              valid_from=t['date_in'], valid_to=t['date_out'],
                              precision=prec(t['date_in']) or prec(t['date_out']), basis='part1_troop_line',
                              confidence=0.9, detachment=t['detachment'], match='command_troops',
                              raw=t['unit_raw'], sources=t['sources'], superseded_by=''))

    # ---------------- curated new nodes (curation/structure/org_node_add.csv)
    # node_id,name,command_type,side,parent_id,valid_from,valid_to,sources,note: formations Dyer names
    # but commands.csv has no row for. Each becomes a command org_node plus a curated parent edge
    # spanning the node's validity; later override rows can clip/add further parents.
    nap = os.path.join(CUR, 'org_node_add.csv')
    n_add = collections.Counter()
    if os.path.exists(nap):
        for r in rd(nap):
            nid = (r.get('node_id') or '').strip()
            if not nid or nid in byid:
                n_add['skipped_existing' if nid else 'skipped_blank'] += 1
                continue
            a, b = r.get('valid_from', '').strip(), r.get('valid_to', '').strip()
            byid[nid] = dict(command_id=nid, name=r['name'], command_type=r['command_type'], side=r['side'],
                             number='', parent_raw='', created=a, discontinued=b, notes=r.get('note', ''),
                             sources=r.get('sources', ''))
            nodes.append(dict(node_id=nid, kind='command', echelon=r['command_type'], side=r['side'], number='',
                              canonical_name=r['name'], short_name=split_paren(r['name'])[0],
                              valid_from=a, valid_to=b, date_precision=prec(a) or prec(b),
                              validity_basis='curated', legacy_command_id=nid, legacy_unit_id='', theater='',
                              rep_node_id=nid, signature='', sources=r.get('sources', '')))
            names.append(dict(node_id=nid, name=r['name'], name_kind='official', valid_from='', valid_to='',
                              sources=r.get('sources', '')))
            n_add['nodes'] += 1
            p = (r.get('parent_id') or '').strip()
            if p and p in byid and p != nid:
                edge_rows.append(dict(edge_id=eid('node_add', nid, p), child_id=nid, parent_id=p,
                                      valid_from=a, valid_to=b, precision=prec(a) or prec(b),
                                      basis='curated_override', confidence=0.95, detachment='',
                                      match='org_node_add', raw='', sources=r.get('sources', ''),
                                      superseded_by=''))
                n_add['parent_edges'] += 1
            elif p:
                n_add['parent_unknown'] += 1

    # ---------------- curated overrides (curation/structure/org_edge_override.csv)
    # action add: new command edge (basis curated_override); drop: remove every edge child->parent;
    # clip: set valid_from/valid_to of existing child->parent edges.  Idempotent; unknown ids skipped.
    ovp = os.path.join(CUR, 'org_edge_override.csv')
    n_ov = collections.Counter()
    if os.path.exists(ovp):
        for o in rd(ovp):
            c, p, act = o.get('child', '').strip(), o.get('parent', '').strip(), (o.get('action') or 'add').strip()
            mf = (o.get('match_from') or '').strip()   # round 23: optional valid_from selector
            if not c or not p:
                continue
            hit = lambda e: e['child_id'] == c and e['parent_id'] == p and (not mf or (e['valid_from'] or '') == mf)
            if act == 'drop':
                before = len(edge_rows)
                edge_rows[:] = [e for e in edge_rows if not hit(e)]
                n_ov['drop'] += before - len(edge_rows)
            elif act == 'clip':
                for e in edge_rows:
                    if hit(e):
                        e['valid_from'], e['valid_to'] = o.get('from', ''), o.get('to', '')
                        n_ov['clip'] += 1
            elif act == 'add':
                if c not in byid or p not in byid or c == p:
                    n_ov['add_skipped'] += 1
                    continue
                if any(e['child_id'] == c and e['parent_id'] == p for e in edge_rows):
                    n_ov['add_dup'] += 1
                    continue
                f, t = o.get('from', ''), o.get('to', '')
                edge_rows.append(dict(edge_id=eid('override', c, p, f, t), child_id=c, parent_id=p,
                                      valid_from=f, valid_to=t, precision=prec(f) or prec(t),
                                      basis='curated_override', confidence=0.95, detachment='',
                                      match='org_edge_override', raw='', sources=o.get('source_page', ''),
                                      superseded_by=''))
                n_ov['add'] += 1

    # ---------------- validation
    val = {}
    val['edge_overrides'] = dict(sorted(n_ov.items()))
    val['node_add'] = dict(sorted(n_add.items()))
    cmd_edges = [e for e in edge_rows if e['basis'] == 'part1_header']
    par = {e['child_id']: e['parent_id'] for e in cmd_edges}
    cyc = 0
    for s in par:
        seen_s, x = set(), s
        while x in par:
            if x in seen_s:
                cyc += 1
                break
            seen_s.add(x)
            x = par[x]
    val['V1_cycles_command_edges'] = cyc
    rk = {'brigade': 1, 'separate_brigade': 1, 'artillery_reserve': 1, 'division': 2, 'wing': 2.5,
          'corps': 3, 'cavalry_corps': 3, 'army': 4, 'department': 5, 'military_division': 6}
    bad2, unranked = [], 0
    for e in cmd_edges:
        ct, pt = byid[e['child_id']]['command_type'], byid[e['parent_id']]['command_type']
        if ct not in rk or pt not in rk:
            unranked += 1
            continue
        if not rk[ct] < rk[pt] and not (ct == 'army' and pt == 'department'):
            bad2.append((e['child_id'], ct, e['parent_id'], pt))
    val['V2_echelon_violations_by_command_type'] = len(bad2)
    val['V2_examples'] = [[byid[a]['name'], b, byid[c]['name'], d] for a, b, c, d in bad2[:15]]
    val['V2_unranked_edges(district/post/other)'] = unranked
    def mon(d):
        return d[:7] if d else ''
    v3 = 0
    for e in cmd_edges:
        pa, pb, _ = valid[e['parent_id']]
        if e['valid_from'] and pa and mon(e['valid_from']) < mon(pa) or e['valid_to'] and pb and mon(e['valid_to']) > mon(pb):
            v3 += 1
    val['V3_edge_outside_parent_validity'] = v3
    val['V3_command_edges_checked'] = len(cmd_edges)
    # V4: one parent per non-detachment child per month (troop edges)
    def months(a, b):
        if not a or not b:
            return []
        y, m = int(a[:4]), int(a[5:7] or 1)
        y2, m2 = int(b[:4]), int(b[5:7] or 12)
        out = []
        while (y, m) <= (y2, m2) and len(out) < 120:
            out.append('%04d-%02d' % (y, m))
            m += 1
            if m > 12:
                y, m = y + 1, 1
        return out
    occ = collections.defaultdict(set)
    for e in edge_rows:
        if e['basis'] != 'part1_troop_line' or e['detachment']:
            continue
        ms = months(e['valid_from'], e['valid_to'])
        # transfer-boundary months are not conflicts
        for mth in ms[1:-1] if len(ms) > 2 else []:
            occ[(e['child_id'], mth)].add(rep.get(e['parent_id'], e['parent_id']))
    multi = {k: v for k, v in occ.items() if len(v) > 1}
    # parent and child both listing the unit (brigade + its division) is containment, not conflict
    def anc_set(n):
        s, x = set(), n
        while x in par and x not in s:
            s.add(x)
            x = rep.get(par[x], par[x])
        return s
    real = 0
    for k, v in multi.items():
        v = sorted(v)
        if any(a != b and (b in anc_set(a) or a in anc_set(b)) for a in v for b in v) and len(v) == 2:
            continue
        real += 1
    val['V4_unit_months_multi_parent'] = real
    val['V4_child_unit_months_checked'] = len(occ)
    n_with_parent = sum(1 for c in cmds if c['parent_raw'].strip())
    res_pr = sum(1 for e in edges if byid[e['child_id']]['parent_raw'].strip())
    val['parent_raw_rows'] = n_with_parent
    val['parent_raw_resolved'] = res_pr
    val['parent_raw_resolution_rate'] = round(res_pr / n_with_parent, 4)
    val['stats'] = dict(sorted(stats.items()))

    # ---------------- write
    n1 = wr(os.path.join(OUT, 'army_org_node.csv'),
            ['node_id', 'kind', 'echelon', 'side', 'number', 'canonical_name', 'short_name', 'valid_from',
             'valid_to', 'date_precision', 'validity_basis', 'legacy_command_id', 'legacy_unit_id', 'theater',
             'rep_node_id', 'signature', 'sources'], nodes)
    n2 = wr(os.path.join(OUT, 'army_org_node_name.csv'),
            ['node_id', 'name', 'name_kind', 'valid_from', 'valid_to', 'sources'], names)
    n3 = wr(os.path.join(OUT, 'army_org_edge.csv'),
            ['edge_id', 'child_id', 'parent_id', 'valid_from', 'valid_to', 'precision', 'basis', 'confidence',
             'detachment', 'match', 'raw', 'sources', 'superseded_by'], edge_rows)
    for i, cf in enumerate(sorted(conflicts, key=lambda r: r['child_id'])):
        cf['conflict_id'] = 'army-%04d' % (i + 1)
    n4 = wr(os.path.join(OUT, 'army_conflicts.csv'),
            ['conflict_id', 'child_id', 'child_name', 'parent_raw', 'reason', 'candidate_parents',
             'candidate_names', 'chosen_parent', 'curator_note', 'sources'], conflicts)
    n5 = wr(os.path.join(CUR, 'org_node_merge.csv'), ['node_a', 'node_b', 'reason'], merges)
    wr(os.path.join(CUR, 'org_node_missing_parent.csv'), ['parent_raw', 'n_children', 'action', 'note'],
       [dict(parent_raw=k, n_children=v, action='', note='') for k, v in miss.items()])
    ov = os.path.join(CUR, 'org_edge_override.csv')
    if not os.path.exists(ov):
        wr(ov, ['child', 'parent', 'from', 'to', 'action', 'source_page', 'match_from'], [])
    val['rows'] = dict(army_org_node=n1, army_org_node_name=n2, army_org_edge=n3, army_conflicts=n4,
                       org_node_merge_seed=n5,
                       command_edges=len(cmd_edges), troop_edges=n3 - len(cmd_edges))
    with open(os.path.join(OUT, 'army_validation.json'), 'w') as f:
        json.dump(val, f, indent=1, sort_keys=True)
    json.dump({k: v for k, v in val.items() if k != 'V2_examples'}, sys.stdout, indent=1, sort_keys=True)
    print()

if __name__ == '__main__':
    main()
