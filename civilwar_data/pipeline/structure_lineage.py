#!/usr/bin/env python3
"""P2 lineage (STRUCTURE_DESIGN.md sections 1.3.3, 6.2.4, 6.3, V8).

Re-extracts the Part I troop-line "From X / To Y" columns and the "(Formerly X)"
header qualifiers from the DYER1 chunks, resolves them to legacy command ids and
org_node ids (structure_common.node_id_for_command), and derives org_lineage.

Usage: python3 -I structure_lineage.py [W]     (W defaults to ~/Downloads/DYER/work)
Reads  <W>/../master/csv/{commands,command_troops,units}.csv and <W>/chunks/DYER1_*.txt
Writes <W>/structure/lineage_troop_lines.csv, org_lineage.csv, lineage_formerly.csv,
       org_node_name_formerly.csv, lineage_conflicts.csv, lineage_validation.txt
       <W>/curation/structure/lineage_override.csv (seed, only if absent)
Curation: <W>/curation/structure/lineage_override.csv rows (line_id, field from|to,
       command_id, action, reason, source_page) are applied after automatic resolution:
       action 'set' resolves that From/To to command_id (basis 'curated'); action 'clear'
       marks it not-a-command (status 'curated_none'). Either removes the line's conflict.
       Rows naming an unknown line_id or command_id are ignored (idempotent, re-runnable).
Deterministic: no randomness, all outputs sorted.
"""
import csv, os, re, sys, glob, collections, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from structure_common import node_id_for_command, node_id_for_unit  # noqa: E402

W = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(HERE)
MASTER = os.path.join(os.path.dirname(W), 'master', 'csv')
CHUNKS = os.path.join(W, 'chunks')
OUT = os.path.join(W, 'structure')
CUR = os.path.join(W, 'curation', 'structure')
os.makedirs(OUT, exist_ok=True)
os.makedirs(CUR, exist_ok=True)

def rd(name):
    with open(os.path.join(MASTER, name), newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def wr(path, cols, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore', lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow(r)

# ---------------------------------------------------------------- dates
MON = {'jan': 1, 'feb': 2, 'mch': 3, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6, 'jul': 7,
       'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12}
MON_RE = r'(?:Jan|Feb|Mch|Mar|Apr|May|June?|July?|Aug|Sept?|Oct|Nov|Dec)'
DATE_RE = MON_RE + r'\.?,?\s*[1l]8[5-9][0-9lI]\b'
DATE_C = re.compile(r'(' + MON_RE + r')\.?,?\s*([1l]8[5-9][0-9lI])\b')

def norm_date(s):
    m = DATE_C.search(s or '')
    if not m:
        return ''
    y = m.group(2).replace('l', '1').replace('I', '1')
    if not '1860' <= y <= '1866':
        return ''  # OCR-damaged year (e.g. 1883): keep the line, leave the date blank
    return '%s-%02d' % (y, MON[m.group(1)[:3].lower()])

def mi(d):
    if not d or not re.match(r'^\d{4}-\d{2}', d):
        return None
    return int(d[:4]) * 12 + int(d[5:7]) - 1

# ---------------------------------------------------------------- signatures
ORD = {'first': 1, 'second': 2, 'third': 3, 'fourth': 4, 'fifth': 5, 'sixth': 6, 'seventh': 7,
       'eighth': 8, 'ninth': 9, 'tenth': 10, 'eleventh': 11, 'twelfth': 12, 'thirteenth': 13,
       'fourteenth': 14, 'fifteenth': 15, 'sixteenth': 16, 'seventeenth': 17, 'eighteenth': 18,
       'nineteenth': 19, 'twentieth': 20, 'thirtieth': 30, 'fortieth': 40}
TENS = {'twenty': 20, 'thirty': 30, 'forty': 40}
ROMAN = {'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5, 'VI': 6, 'VII': 7, 'VIII': 8, 'IX': 9, 'X': 10,
         'XI': 11, 'XII': 12, 'XIII': 13, 'XIV': 14, 'XV': 15, 'XVI': 16, 'XVII': 17, 'XVIII': 18,
         'XIX': 19, 'XX': 20, 'XXI': 21, 'XXII': 22, 'XXIII': 23, 'XXIV': 24, 'XXV': 25}
ECH_ORDER = ['brigade', 'division', 'corps']

def word_num(s):
    s = s.strip().lower().replace('-', ' ')
    m = re.match(r'^[l1]?\d+', s.replace('l', '1', 1) if s[:1] == 'l' else s)
    if m:
        return int(m.group(0).replace('l', '1'))
    parts = s.split()
    if not parts:
        return None
    if parts[0] in ORD:
        return ORD[parts[0]]
    if parts[0] in TENS:
        return TENS[parts[0]] + (ORD.get(parts[1], 0) if len(parts) > 1 else 0)
    return None

ABBR = re.compile(r"\b([lI]?\d+|[lI](?=-))(?:st|d|nd|rd|th)?\s*[-.]?\s*"
                  r"(Brig|Brigade|Br|B(?=\.)|Div|Division|D(?=\.)|Corps|C'ps|C\.(?=\s|$)|C(?=\s|$)|Army Corps)", re.I)
LONG = re.compile(r"\b(first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth|eleventh|"
                  r"twelfth|thirteenth|fourteenth|fifteenth|sixteenth|seventeenth|eighteenth|"
                  r"nineteenth|twentieth|twenty[- ]\w+|thirtieth|thirty[- ]\w+|fortieth)\s+"
                  r"(brigade|division|army corps|corps)", re.I)
ROMC = re.compile(r"\b([IVX]{1,6})\s+(?:Army\s+)?Corps\b")

def ech_of(tok):
    t = tok.lower()
    if t.startswith('b'):
        return 'brigade'
    if t.startswith('d'):
        return 'division'
    return 'corps'

FLAGS = [('arty', r"\b(Arty|Artillery|Art'y)\b"), ('cav', r"\bCav(alry)?\b"),
         ('wing', r"\b(Wing|Centre|Center)\b"), ('unatt', r"\b(Unatt|Unattached)"),
         ('reserve', r"\bRes(erve)?\b\.?"), ('prov', r"\bProv")]
REGION_WORDS = ['potomac', 'ohio', 'cumb', 'tenn', 'james', 'shen', 'virg', 'gulf', 'missouri',
                'miss', 'kent', 'wash', 'arkansas', 'louis', 'west', 'south', 'north', 'carolina',
                'frontier', 'texas', 'kansas', 'susq', 'middle', 'east', 'mountain']

def abbr_sig(text):
    """Signature of a Part I abbreviated path ('30-Brig. 9-Div. 3-Corps Ohio')."""
    t = text or ''
    sig = {}
    for m in ABBR.finditer(t):
        n = m.group(1).replace('l', '1').replace('I', '1')
        e = ech_of(m.group(2))
        if n.isdigit() and e not in sig:
            sig[e] = int(n)
    for m in LONG.finditer(t):
        e = ech_of(m.group(2))
        if e not in sig:
            sig[e] = word_num(m.group(1))
    for m in ROMC.finditer(t):
        if 'corps' not in sig and m.group(1) in ROMAN:
            sig['corps'] = ROMAN[m.group(1)]
    flags = {k for k, rx in FLAGS if re.search(rx, t)}
    return sig, flags

def lead_echelon(text):
    t = (text or '').strip()
    m = re.match(r"([l1I]?\d+)\s*[-.]?\s*(Brig|Div|Corps|C'ps|C\.)", t, re.I)
    if m:
        return ech_of(m.group(2))
    if re.match(r"(Arty|Artillery)\b", t, re.I):
        return 'arty'
    return ''

def command_sig(c):
    """Signature of a commands.csv row from name (+ parent_raw for bare ordinals)."""
    name = c['name']
    parts = [p.strip() for p in name.split(',') if p.strip()]
    sig = {}
    prev = None
    ctype = c['command_type']
    for i, p in enumerate(parts):
        s, _ = abbr_sig(p)
        if s:
            for e, n in s.items():
                sig.setdefault(e, n)
            prev = max(s, key=ECH_ORDER.index)
            continue
        n = word_num(p) if re.match(r'^\s*(\w+(?:[- ]\w+)?)\s*$', p) else None
        if n is None:
            m = re.match(r'^\s*([l1]?\d+)(?:st|d|nd|rd|th)\b', p)
            if m and len(p.split()) == 1:
                n = int(m.group(1).replace('l', '1'))
        if n is None:
            if i == 0:
                prev = ctype if ctype in ECH_ORDER else prev
            continue
        if i == 0 and ctype in ECH_ORDER:
            e = ctype
        elif prev in ECH_ORDER and ECH_ORDER.index(prev) < 2:
            e = ECH_ORDER[ECH_ORDER.index(prev) + 1]
        else:
            continue
        sig.setdefault(e, n)
        prev = e
    flags = {k for k, rx in FLAGS if re.search(rx, name)}
    return sig, flags

def compatible(raw, c, csig):
    """Raw from/to text vs candidate command. Returns (ok, n_matched, reason)."""
    rsig, rflags = abbr_sig(raw)
    sig, cflags = csig
    matched = 0
    for e, n in rsig.items():
        if e in sig:
            if sig[e] != n:
                return False, 0, 'number_mismatch:%s %s!=%s' % (e, n, sig[e])
            matched += 1
    lead = lead_echelon(raw)
    ct = c['command_type']
    if lead in ECH_ORDER and ct in ECH_ORDER and lead != ct:
        return False, 0, 'echelon_mismatch:%s!=%s' % (lead, ct)
    if lead == 'arty' and 'arty' not in cflags:
        return False, 0, 'arty_mismatch'
    if lead in ECH_ORDER and 'arty' in cflags and 'arty' not in rflags:
        return False, 0, 'arty_mismatch'
    if lead in ECH_ORDER and lead not in sig and ct not in ECH_ORDER:
        return False, 0, 'echelon_mismatch:%s!=%s' % (lead, ct)
    if rsig and matched == 0:
        return False, 0, 'no_shared_echelon'
    if not rsig:
        # named target: require a shared significant word (>=4 letters)
        matched = shared_words(raw, c['name'])
        if not matched:
            return False, 0, 'no_shared_word'
    return True, matched, ''

ABBREV = {'md': 'maryland', 'ark': 'arkansas', 'res': 'reserve', 'arty': 'artillery',
          'cav': 'cavalry', 'def': 'defen', 'unatt': 'unattached', 'prov': 'provisional',
          'kana': 'kanawha', 'indpt': 'independent', 'sep': 'separate', 'mo': 'missouri',
          'ky': 'kentucky', 'tenn': 'tennessee', 'va': 'virginia', 'pot': 'potomac',
          'cumb': 'cumberland', 'miss': 'mississippi', 'la': 'louisiana', 'ala': 'alabama',
          'ga': 'georgia', 'fla': 'florida', 'nc': 'north', 'sc': 'south', 'w': 'west',
          'wash': 'washington', 'shen': 'shenandoah', 'hdqrs': 'headquarters', 'hd': 'headquarters'}
GENERIC = {'army', 'dept', 'department', 'dist', 'district', 'corps', 'division', 'div', 'brigade',
           'brig', 'br', 'from', 'organization', 'the', 'of', 'and', 'with', 'new', 'at', 'to',
           'artillery', 'arty', 'cavalry', 'cav', 'unattached', 'unatt', 'virginia', 'va', 'w',
           'west', 'north', 'south', 'n', 's', 'c', 'mil', 'military', 'reserve', 'res', 'forces',
           'troops', 'post', 'defen', 'def', 'separate', 'sep', 'provisional', 'prov'}

def _toks(s):
    return [t for t in re.findall(r"[a-z]+", (s or '').lower().replace("'", ''))]

def shared_words(raw, name):
    # count distinctive raw tokens that prefix-match a word of the candidate name
    nw = _toks(name)
    n = 0
    for t in _toks(raw):
        if t in GENERIC or len(t) < 2:
            continue
        full = ABBREV.get(t, t)
        if full in GENERIC:
            continue
        if any(w.startswith(full) or (len(t) >= 3 and w.startswith(t)) for w in nw):
            n += 1
    return n

STOP = {'army', 'dept', 'depar', 'distr', 'dist', 'corps', 'divis', 'briga', 'from', 'organ',
        'the', 'with', 'unatt', "c'ps"}

# ---------------------------------------------------------------- chunk parsing
START = re.compile(r'^(?P<unit>\S.{1,70}?)\s+(?P<din>' + DATE_RE + r')(?P<rest>.*)$')
PAGE = re.compile(r'^===== DYER1 PDF PAGE (\d+) =====')
HEAD = re.compile(r"(COMMANDER|BRIGADE|DIVISION|CORPS|ARTILLERY|CAVALRY|ESCORT|UNATTACHED|"
                  r"\.-\s*$|--\s*$|^[A-Z][A-Z' .,&-]{6,}$)")
TO_SPLIT = re.compile(r'(?:(?<=\s)|(?<=[a-z.]))To\s')
SPECIAL_TO = re.compile(r'(No change|No Change|Consol\.|Broken [Uu]p|Attached to|Consolidated|Discontinued|'
                        r'Muster(?:ed)? [Oo]ut|Captured|Designation|Transferred|Merged|Disbanded|'
                        r'Relieved|Detached)')

def classify_to(t):
    s = t.strip().lower()
    if not s:
        return 'missing'
    if 'no change' in s or s.startswith('muster') or 'muster out' in s or 'mustered out' in s:
        return 'muster_out'
    if 'broken' in s or 'disband' in s:
        return 'broken_up'
    if 'consolidat' in s or 'merged' in s:
        return 'consolidated'
    if s.startswith('attached'):
        return 'attached_to_unit'
    if 'discontinu' in s:
        return 'discontinued'
    if 'designation' in s or 'designated' in s:
        return 'designation_changed'
    if 'captured' in s or 'prisoner' in s:
        return 'captured'
    if s.startswith('transferred') or s.startswith('relieved') or s.startswith('detached'):
        return 'other'
    return 'command'

def classify_from(f):
    s = f.strip().lower()
    if not s:
        return 'missing'
    if 'new org' in s or s.startswith('organiz') or s.startswith('recruit') or 'new regiment' in s:
        return 'new_organization'
    return 'command'

def clean_raw(s):
    s = re.sub(r'\s+', ' ', s or '').strip(' .,;')
    return s

def parse_chunk(path):
    chunk = os.path.basename(path)[:-4]
    lines = open(path, encoding='utf-8', errors='replace').read().split('\n')
    page = None
    recs, formerly = [], []
    i = 0
    cur = None

    def flush():
        nonlocal cur
        if cur:
            recs.append(cur)
        cur = None

    for ln in lines:
        m = PAGE.match(ln)
        if m:
            page = int(m.group(1))
            continue
        s = ln.strip()
        if not s:
            continue
        fm = re.search(r'\(Formerly\s+([^)]+)\)', s)
        if fm:
            flush()
            formerly.append({'chunk': chunk, 'page': page, 'header': clean_raw(s),
                             'formerly_raw': clean_raw(fm.group(1)), 'order': len(recs)})
            continue
        sm = START.match(s)
        if sm and cur and cur['nlines'] < 3 and not sm.group('rest').strip(' .,'):
            sm = None  # wrapped tail "Corps Cumb'd   Jan., 1863" of the open record
        if sm and not re.match(r'^(To|From|Fr\.)\s', s):
            flush()
            cur = {'chunk': chunk, 'page': page, 'unit_raw': clean_raw(sm.group('unit')),
                   'din_raw': sm.group('din'), 'body': sm.group('rest'), 'nlines': 1,
                   'line_text': s}
            continue
        if cur and cur['nlines'] < 3 and not HEAD.search(s):
            cur['body'] += ' ' + s
            cur['line_text'] += ' / ' + s
            cur['nlines'] += 1
            continue
        flush()
    flush()
    out = []
    for r in recs:
        body = r['body'].strip()
        dates = list(DATE_C.finditer(body))
        dout = ''
        if dates and body[dates[-1].end():].strip(' .,') == '':
            dout = norm_date(dates[-1].group(0))
            body = body[:dates[-1].start()]
        body = body.strip()
        m = TO_SPLIT.search(body)
        if m:
            fr, to = body[:m.start()], body[m.end():]
        else:
            m2 = SPECIAL_TO.search(body)
            fr, to = (body[:m2.start()], body[m2.start():]) if m2 else (body, '')
        fr = re.sub(r'^(From|Fr\.|Ft\.|Fr)\s*', '', fr.strip())
        r.update(date_in=norm_date(r['din_raw']), date_out=dout,
                 from_raw=clean_raw(fr), to_raw=clean_raw(to))
        r['from_kind'] = classify_from(r['from_raw'])
        r['to_kind'] = classify_to(r['to_raw'])
        has_fromto = bool(re.search(r'\b(From|Fr\.)\s', r['body'])) or bool(m)
        r['has_fromto'] = has_fromto
        out.append(r)
    return out, formerly

def unorm(s):
    s = (s or '').lower().replace('l', '1') if False else (s or '').lower()
    return re.sub(r'[^a-z0-9]', '', s)

# ---------------------------------------------------------------- main
def main():
    commands = {c['command_id']: c for c in rd('commands.csv')}
    csig = {cid: command_sig(c) for cid, c in commands.items()}
    ct = rd('command_troops.csv')
    units = {u['unit_id']: u for u in rd('units.csv')}
    for i, r in enumerate(ct):
        r['_i'] = i
        m = re.search(r'p(\d+)', r['sources'])
        r['_page'] = int(m.group(1)) if m else None
    by_unit = collections.defaultdict(list)
    for r in ct:
        by_unit[r['unit_id']].append(r)
    by_chunk_din = collections.defaultdict(list)
    for r in ct:
        by_chunk_din[(r['chunk'], r['date_in'])].append(r)

    # 1. parse chunks
    recs, formerly = [], []
    for p in sorted(glob.glob(os.path.join(CHUNKS, 'DYER1_*.txt'))):
        a, b = parse_chunk(p)
        recs += a
        formerly += b

    # 2. match parsed lines to command_troops rows (chunk, date_in, unit prefix, page +-1)
    used = set()
    matched = []
    for r in recs:
        cands = [x for x in by_chunk_din.get((r['chunk'], r['date_in']), [])
                 if x['_i'] not in used and (x['_page'] is None or r['page'] is None
                                             or abs(x['_page'] - r['page']) <= 1)]
        ur = unorm(r['unit_raw'])
        best = None
        for x in cands:
            xr = unorm(x['unit_raw'])
            if xr and (xr == ur or (len(xr) >= 6 and (ur.endswith(xr) or xr.endswith(ur) and len(ur) >= 6))):
                if x['date_out'] and r['date_out'] and x['date_out'] != r['date_out']:
                    continue
                if best is None or (x['_page'] == r['page']) > (best['_page'] == r['page']):
                    best = x
        if best is None:
            if not r['has_fromto']:
                continue  # commander line or noise, not a troop line
            r['ct'] = None
        else:
            used.add(best['_i'])
            r['ct'] = best
        matched.append(r)

    # 3. resolve from/to
    def resolve(r, which):
        x = r['ct']
        raw = r[which + '_raw']
        kind = r[which + '_kind']
        if kind != 'command' or x is None:
            return '', '', '' if kind != 'command' else 'no_ct_row', []
        home = x['command_id']
        uid = x['unit_id']
        if which == 'to':
            anchor = mi(x['date_out'] or r['date_out'])
            key = 'date_in'
        else:
            anchor = mi(x['date_in'] or r['date_in'])
            key = 'date_out'
        cands = []
        if anchor is not None and uid:
            for y in by_unit[uid]:
                if y['command_id'] == home or mi(y[key]) is None:
                    continue
                d = abs(mi(y[key]) - anchor)
                if d <= 1:
                    cands.append((d, y))
        cands.sort(key=lambda t: (t[0], t[1]['command_id']))
        ok = []
        rej = []
        for d, y in cands:
            c = commands.get(y['command_id'])
            if not c:
                continue
            good, n, why = compatible(raw, c, csig[y['command_id']])
            (ok if good else rej).append((d, n, y, why))
        okc = sorted({y['command_id'] for d, n, y, why in ok})
        if len(okc) == 1:
            cid = okc[0]
            exact = any(d == 0 for d, n, y, why in ok)
            return cid, 'unit_chain' if exact else 'unit_chain_pm1', '', [cid]
        if len(okc) > 1:
            exact = sorted({y['command_id'] for d, n, y, why in ok if d == 0})
            if len(exact) == 1:
                return exact[0], 'unit_chain', '', okc
            # tie-break: candidates whose numbered echelons equal the raw text's exactly
            rsig0 = abbr_sig(raw)[0]
            eq = sorted({y['command_id'] for d, n, y, why in ok if rsig0 and csig[y['command_id']][0] == rsig0})
            if len(eq) == 1:
                return eq[0], 'unit_chain_tiebreak', '', okc
            return '', '', 'ambiguous_unit_chain', okc
        # fallback: unique signature match among all commands
        rsig, rflags = abbr_sig(raw)
        if len(rsig) >= 2:
            hits = []
            for cid, c in commands.items():
                s, f = csig[cid]
                if s == rsig and (('arty' in f) == ('arty' in rflags)) and (('cav' in f) == ('cav' in rflags)):
                    good, n, why = compatible(raw, c, csig[cid])
                    if good:
                        hits.append(cid)
            # narrow by region words
            if len(hits) > 1:
                rw = {w for w in REGION_WORDS if w in raw.lower().replace("'", '')}
                if rw:
                    h2 = [h for h in hits if any(w in commands[h]['name'].lower() for w in rw)]
                    if h2:
                        hits = h2
            if len(hits) == 1:
                return hits[0], 'signature', '', hits
            if len(hits) > 1:
                return '', '', 'ambiguous_signature', sorted(hits)
        why = 'no_candidate' if not cands else 'incompatible_candidates:' + ';'.join(
            sorted({w for d, n, y, w in rej}))
        return '', '', why, [y['command_id'] for d, n, y, w in rej]

    # LINEAGE_OVERRIDE: curated From/To targets (see docstring)
    ov = {}
    ovp = os.path.join(CUR, 'lineage_override.csv')
    if os.path.exists(ovp):
        with open(ovp, newline='', encoding='utf-8') as f:
            for o in csv.DictReader(f):
                a = (o.get('action') or 'set').strip()
                if o.get('field') in ('from', 'to') and o.get('line_id') and (
                        a == 'clear' or (a == 'set' and o.get('command_id') in commands)):
                    ov[(o['line_id'], o['field'])] = (a, o.get('command_id', ''))
    n_ov = 0

    rows, conflicts = [], []
    for r in matched:
        x = r['ct']
        page = r['page']
        lid = 'TL' + hashlib.sha1(('%s|%s|%s|%s|%s' % (r['chunk'], page, r['unit_raw'], r['date_in'],
                                                       r['line_text'])).encode()).hexdigest()[:10]
        row = {'line_id': lid, 'chunk': r['chunk'], 'page': page,
               'sources': 'DYER1:p%s' % page, 'unit_raw': r['unit_raw'],
               'date_in': r['date_in'], 'date_out': r['date_out'],
               'from_raw': r['from_raw'], 'to_raw': r['to_raw'],
               'from_kind': r['from_kind'], 'to_kind': r['to_kind'],
               'line_text': r['line_text'], 'n_text_lines': r['nlines']}
        if x:
            row.update(command_id=x['command_id'], node_id=node_id_for_command(x['command_id']),
                       unit_id=x['unit_id'], unit_node_id=node_id_for_unit(x['unit_id']),
                       ct_to_outcome=x['to_outcome'], detachment=x['detachment'])
        else:
            row.update(command_id='', node_id='', unit_id='', unit_node_id='')
            conflicts.append({'line_id': lid, 'kind': 'unmatched_troop_line', 'field': '',
                              'raw': r['line_text'], 'candidates': '', 'sources': row['sources']})
        for which in ('from', 'to'):
            cid, basis, why, cands = resolve(r, which)
            if (lid, which) in ov:
                a, ocid = ov[(lid, which)]
                cid, basis, why = (ocid, 'curated', '') if a == 'set' else ('', '', 'curated_none')
                n_ov += 1
            row[which + '_command_id'] = cid
            row[which + '_node_id'] = node_id_for_command(cid)
            row[which + '_basis'] = basis
            row[which + '_status'] = 'resolved' if cid else (why or 'not_a_command')
            if not cid and why and why not in ('no_ct_row', 'curated_none'):
                conflicts.append({'line_id': lid, 'kind': why.split(':')[0], 'field': which,
                                  'raw': r[which + '_raw'], 'candidates': ';'.join(cands),
                                  'detail': why, 'sources': row['sources'],
                                  'command_id': row['command_id'], 'unit_id': row['unit_id']})
        rows.append(row)

    # reciprocity: A's to-target B has a line for the same unit whose from resolves to A
    idx = {(r['command_id'], r['unit_id'], r['date_in']): r for r in rows if r['command_id']}
    by_cu = collections.defaultdict(list)
    for r in rows:
        if r['command_id']:
            by_cu[(r['command_id'], r['unit_id'])].append(r)
    for r in rows:
        rec = ''
        if r['to_command_id']:
            for y in by_cu.get((r['to_command_id'], r['unit_id']), []):
                if y['from_command_id'] == r['command_id']:
                    rec = 'yes'
                    break
            else:
                rec = 'no'
        r['to_reciprocal'] = rec
    rows.sort(key=lambda r: (r['chunk'], r['page'] or 0, r['line_id']))

    cols = ['line_id', 'command_id', 'node_id', 'unit_id', 'unit_node_id', 'unit_raw', 'date_in',
            'date_out', 'from_raw', 'from_kind', 'from_command_id', 'from_node_id', 'from_basis',
            'from_status', 'to_raw', 'to_kind', 'to_command_id', 'to_node_id', 'to_basis',
            'to_status', 'to_reciprocal', 'ct_to_outcome', 'detachment', 'n_text_lines',
            'line_text', 'sources', 'chunk', 'page']
    wr(os.path.join(OUT, 'lineage_troop_lines.csv'), cols, rows)

    # 4. Formerly headers -> the command whose lines follow; formerly target via from-chain
    form_rows = []
    by_chunk_rows = collections.defaultdict(list)
    for r in matched:
        by_chunk_rows[r['chunk']].append(r)
    rowmap = {}
    for r, row in zip(matched, [None] * len(matched)):
        pass
    lid_of = {}
    for row in rows:
        lid_of[(row['chunk'], row['page'], row['unit_raw'], row['date_in'], row['line_text'])] = row
    chunk_recs = collections.defaultdict(list)
    for r in recs:
        chunk_recs[r['chunk']].append(r)
    for f in formerly:
        seq = chunk_recs[f['chunk']][f['order']:f['order'] + 8]
        follow = []
        for r in seq:
            row = lid_of.get((r['chunk'], r['page'], r['unit_raw'], r['date_in'], r['line_text']))
            if row and row['command_id']:
                follow.append(row)
        # stop at first change of command (lines of the formation right below the header)
        tgt = follow[0]['command_id'] if follow else ''
        group = [x for x in follow if x['command_id'] == tgt]
        fsig = abbr_sig(f['formerly_raw'])[0]
        fromc = collections.Counter(x['from_command_id'] for x in group
                                    if x['from_command_id'] and abbr_sig(x['from_raw'])[0] == fsig)
        status, src = '', ''
        # header must be a brigade/division header for the target command type
        hm = re.match(r"\s*(\S+)\s+(BRIGADE|DIVISION)", f['header'])
        if not tgt:
            status = 'no_following_lines'
        elif hm and commands[tgt]['command_type'] in ECH_ORDER and \
                commands[tgt]['command_type'] != hm.group(2).lower():
            # e.g. division header whose first lines belong to its 1st brigade
            status = 'header_is_parent_of_following_lines'
        elif len(fromc) == 1:
            src = next(iter(fromc))
            status = 'resolved'
        elif len(fromc) > 1:
            status = 'ambiguous_from_lines'
        else:
            status = 'no_matching_from_lines'
        if status == 'header_is_parent_of_following_lines' and hm:
            # take the parent division via the troop lines' from targets' parent? leave to curation
            pass
        form_rows.append({'chunk': f['chunk'], 'page': f['page'], 'header': f['header'],
                          'formerly_raw': f['formerly_raw'],
                          'command_id': tgt if status == 'resolved' else '',
                          'node_id': node_id_for_command(tgt) if status == 'resolved' else '',
                          'formerly_command_id': src, 'formerly_node_id': node_id_for_command(src),
                          'status': status, 'n_lines': len(group),
                          'candidate_command_id': tgt,
                          'sources': 'DYER1:p%s' % f['page']})
        if status != 'resolved':
            conflicts.append({'line_id': '', 'kind': 'formerly_' + status, 'field': 'formerly',
                              'raw': f['header'], 'candidates': tgt, 'sources': 'DYER1:p%s' % f['page']})
    wr(os.path.join(OUT, 'lineage_formerly.csv'),
       ['chunk', 'page', 'header', 'formerly_raw', 'command_id', 'node_id', 'formerly_command_id',
        'formerly_node_id', 'status', 'n_lines', 'candidate_command_id', 'sources'], form_rows)
    names = [{'node_id': f['node_id'], 'name': f['formerly_raw'], 'name_kind': 'Formerly',
              'valid_from': '', 'valid_to': '', 'sources': f['sources']}
             for f in form_rows if f['status'] == 'resolved']
    wr(os.path.join(OUT, 'org_node_name_formerly.csv'),
       ['node_id', 'name', 'name_kind', 'valid_from', 'valid_to', 'sources'], names)

    # 5. org_lineage: intact-transfer rule (>=60% of A's units active in month M go to B, >=2 units)
    leaving = collections.defaultdict(list)   # (A, month) -> lines with a 'command' to-target or transfer
    for r in rows:
        if r['command_id'] and r['date_out'] and r['to_kind'] == 'command':
            leaving[(r['command_id'], r['date_out'])].append(r)
    lin = []
    ct_by_cmd = collections.defaultdict(list)
    for y in ct:
        ct_by_cmd[y['command_id']].append(y)
    for (a, m), ls in sorted(leaving.items()):
        units_all = {x['unit_id'] for x in ls}
        tgt = collections.defaultdict(set)
        tsrc = collections.defaultdict(set)
        traw = collections.defaultdict(collections.Counter)
        for x in ls:
            if x['to_command_id'] and x['to_command_id'] != a:
                tgt[x['to_command_id']].add(x['unit_id'])
                tsrc[x['to_command_id']].add(x['sources'])
                traw[x['to_command_id']][x['to_raw']] += 1
        mm = mi(m)
        active = {y['unit_id'] for y in ct_by_cmd.get(a, [])
                  if mi(y['date_in']) is not None and mi(y['date_out']) is not None
                  and mi(y['date_in']) <= mm <= mi(y['date_out'])} | units_all
        for b, us in sorted(tgt.items()):
            share = len(us) / len(active)
            if share >= 0.6 and len(us) >= 2:
                lt = 'redesignated'
            else:
                lt = 'dispersed'
            lin.append({'from_node': node_id_for_command(a), 'to_node': node_id_for_command(b),
                        'date': m, 'lineage_type': lt, 'raw': traw[b].most_common(1)[0][0],
                        'sources': ';'.join(sorted(tsrc[b])), 'from_command_id': a,
                        'to_command_id': b, 'basis': 'part1_troop_line_to',
                        'n_units': len(us), 'n_units_leaving': len(units_all),
                        'n_units_active': len(active),
                        'share': '%.2f' % share})
    for f in form_rows:
        if f['status'] == 'resolved' and f['formerly_command_id'] and f['formerly_command_id'] != f['command_id']:
            lin.append({'from_node': f['formerly_node_id'], 'to_node': f['node_id'], 'date': '',
                        'lineage_type': 'redesignated', 'raw': 'Formerly ' + f['formerly_raw'],
                        'sources': f['sources'], 'from_command_id': f['formerly_command_id'],
                        'to_command_id': f['command_id'], 'basis': 'part1_formerly',
                        'n_units': f['n_lines'], 'n_units_leaving': '', 'share': ''})
    # fill Formerly dates from the troop-line edge between the same pair, if any
    pair_date = {}
    for l in lin:
        if l['date']:
            k = (l['from_command_id'], l['to_command_id'])
            pair_date[k] = min(pair_date.get(k, l['date']), l['date'])
    for l in lin:
        if not l['date']:
            l['date'] = pair_date.get((l['from_command_id'], l['to_command_id']), '')
    lin.sort(key=lambda l: (l['from_command_id'], l['date'], l['to_command_id'], l['basis']))
    wr(os.path.join(OUT, 'org_lineage.csv'),
       ['from_node', 'to_node', 'date', 'lineage_type', 'raw', 'sources', 'from_command_id',
        'to_command_id', 'basis', 'n_units', 'n_units_leaving', 'n_units_active', 'share'], lin)

    conflicts.sort(key=lambda c: (c['sources'], c['kind'], c['line_id'], c['field']))
    wr(os.path.join(OUT, 'lineage_conflicts.csv'),
       ['line_id', 'kind', 'field', 'detail', 'raw', 'candidates', 'command_id', 'unit_id', 'sources'],
       conflicts)

    seed = os.path.join(CUR, 'lineage_override.csv')
    if not os.path.exists(seed):
        wr(seed, ['line_id', 'field', 'command_id', 'action', 'reason', 'source_page'], [])

    # 6. validation
    span = {}
    for r in ct:
        for d in (r['date_in'], r['date_out']):
            if d:
                lo, hi = span.get(r['command_id'], (d, d))
                span[r['command_id']] = (min(lo, d), max(hi, d))
    rep = []
    rep.append('lineage_override rows applied: %d of %d' % (n_ov, len(ov)))
    n = len(rows)
    nct = sum(1 for r in rows if r['command_id'])
    rep.append('troop lines parsed: %d; matched to command_troops: %d of %d ct rows (%.1f%%)'
               % (n, nct, len(ct), 100 * nct / len(ct)))
    for which in ('from', 'to'):
        k = collections.Counter(r[which + '_kind'] for r in rows if r['command_id'])
        res = sum(1 for r in rows if r[which + '_command_id'])
        cmdk = k['command']
        rep.append('%s: kinds %s; resolved %d of %d command-kind (%.1f%%); basis %s' % (
            which, dict(k.most_common()), res, cmdk, 100 * res / max(cmdk, 1),
            dict(collections.Counter(r[which + '_basis'] for r in rows if r[which + '_basis']))))
    recs_ = collections.Counter(r['to_reciprocal'] for r in rows if r['to_reciprocal'])
    rep.append('to-edge reciprocity (B line from-resolves to A): %s' % dict(recs_))
    # V8: lineage targets begin within 1 month of the source's end
    v8 = collections.Counter()
    bad = []
    for l in lin:
        if not l['date']:
            v8['no_date'] += 1
            continue
        b0 = span.get(l['to_command_id'], ('', ''))[0]
        a1 = span.get(l['from_command_id'], ('', ''))[1]
        if not b0:
            v8['target_no_span'] += 1
            continue
        if mi(b0) is None or mi(l['date']) is None:
            v8['undated'] += 1
            continue
        if l['lineage_type'] == 'redesignated' and (mi(b0) - mi(l['date']) > 1):
            v8['fail'] += 1
            bad.append(l)
        else:
            v8['pass'] += 1
    rep.append('V8 (redesignated targets begin <= 1 month after lineage date; dispersed checked by '
               'edge existence): %s' % dict(v8))
    for l in bad[:10]:
        rep.append('  V8 fail: %s -> %s %s (%s)' % (l['from_command_id'], l['to_command_id'], l['date'], l['raw']))
    selfloops = sum(1 for l in lin if l['from_command_id'] == l['to_command_id'])
    rep.append('self-loop lineage rows: %d' % selfloops)
    # agreement with command_troops to_outcome
    agree = collections.Counter()
    for r in rows:
        if r['command_id']:
            o = r['ct_to_outcome']
            k = r['to_kind']
            m = {'transfer': 'command', 'no_change_to_muster_out': 'muster_out',
                 'consolidated': 'consolidated', 'broken_up': 'broken_up'}.get(o)
            if m:
                agree['agree' if m == k else 'disagree'] += 1
    rep.append('to_kind vs command_troops.to_outcome: %s' % dict(agree))
    rep.append('org_lineage rows: %d %s' % (len(lin), dict(collections.Counter(
        (l['basis'], l['lineage_type']) for l in lin))))
    rep.append('formerly headers: %d %s' % (len(form_rows), dict(collections.Counter(
        f['status'] for f in form_rows))))
    rep.append('conflicts: %d %s' % (len(conflicts), dict(collections.Counter(
        c['kind'] for c in conflicts))))
    open(os.path.join(OUT, 'lineage_validation.txt'), 'w').write('\n'.join(rep) + '\n')
    print('\n'.join(rep))

if __name__ == '__main__':
    main()
