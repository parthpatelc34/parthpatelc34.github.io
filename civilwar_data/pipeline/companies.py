#!/usr/bin/env python3
"""companies.py: company-level facts per unit -> <master csv>/unit_companies.csv.

Usage: python3 -I pipeline/companies.py <master_csv_dir>   (run after build_master.py; publish.sh does)

Reads unit_service (detachment column and organizing / muster sentences), unit_attachments
(detachment column) and event_participants (detachment column, Part II troop lists).
One output row per (unit, company, fact). Conservative: a company is only recorded when
the source names it ('Co. "B"', 'Cos. A, B and D', 'Companies A to F', "Co's. 'E' and 'K'"),
or when the row is explicitly for a detachment / battalion / wing / veterans group.
Companies named as the *destination* ("assigned to 15th Ill. Cav. as Co. H", "from original
Co's. A and C") are not this unit's companies and are skipped.
"""
import csv, os, re, sys, collections, hashlib

M = sys.argv[1]
def R(n): return list(csv.DictReader(open(os.path.join(M, n + '.csv'), encoding='utf-8')))

LET = 'ABCDEFGHIKLMN'  # Dyer never uses J
ORD = 'ABCDEFGHIKLMN'
CO = r"""(?:Compan(?:y|ies)|Co\.?'s\.?|Co(?:'s|s)?\.?|Cos\.?|Co's\.?)(?:\s*,)?"""
ITEM = r"""(?:["'\u201c\u201d\u2018\u2019]\s?)?(?:[A-HIK-N]|\d{1,2})\b(?!\.[A-Z])(?:[.,]?["'\u201c\u201d\u2018\u2019]|\.(?!\s*(?!and\b|to\b)[a-z]))?"""
Q = "[\"'\u201c\u201d\u2018\u2019]"
SEP = r"""(?:\s*(?:,|\.|and|&|to|-|\band\b)\s*(?:and\s+)?|\s+(?=""" + Q + r""")|\s(?=[A-HIK-N]\b(?![.']\s*[a-z])))"""  # quoted lists may carry the comma inside the quotes: '"A," "F"'
GROUP = re.compile(CO + r"""\s*(?P<l>""" + ITEM + r"""(?:""" + SEP + ITEM + r""")*)""")
DEST = re.compile(r"""(?:\bas(?:\s+[A-Z][a-z]+)?|\bfrom(?:\s+original)?|\bwith|\binto|\bforming|\bbecame|\bby)\s*$""", re.I)

def letters(s):
    """'"A," "B" and "D"' -> ['A','B','D']; 'A to F' -> A..F (skipping J)."""
    toks = re.findall(r"""([A-HIK-N]|\d{1,2})\b|(\bto\b|-)""", s)
    out = []; rng = False
    for t, op in toks:
        if op: rng = bool(out); continue
        if rng and out:
            a, b = out[-1], t
            if a.isdigit() == b.isdigit():
                if a.isdigit(): out += [str(i) for i in range(int(a) + 1, int(b) + 1)]
                elif a in ORD and b in ORD and ORD.index(a) < ORD.index(b): out += list(ORD[ORD.index(a) + 1:ORD.index(b) + 1])
            rng = False; continue
        out.append(t)
    seen = []
    for x in out:
        if x not in seen and not (x.isdigit() and int(x) > 20): seen.append(x)
    return seen

def groups(s, first_only=False, skip_dest=True):
    res = []
    for m in GROUP.finditer(s):
        pre = s[max(0, m.start() - 25):m.start()]
        if skip_dest and DEST.search(pre): continue
        # "Co. A" must look like a company: a bare 'Co.' followed by a digit is usually a county ('Co. 2'): require quotes or 'Company' for digits
        # "Co. C, 10th Ill. Infy." names the company of *another* regiment the unit came from
        if skip_dest and re.match(r'\s*,?\s*\d+(?:st|nd|rd|th)\b', s[m.end():]): continue
        # 'Cos. "A" and "B," Thielman's Battalion' / 'Co. "C," Schambeck's Company': companies of another named unit
        if re.match(r"""\s*[,"\u201d]*\s*(?:[A-Z][a-z]+(?:'s|s')\s+(?:Independent\s+)?(?:Battalion|Company|Regiment|Squadron|Battery|Cavalry|Infantry)|\d+(?:st|nd|rd|th|d)\s+(?:[A-Z][a-z]*\.?\s+){0,3}(?:Infy|Inf|Infantry|Cav|Cavalry|Arty|Artillery|Regiment|Regt|Militia|H\.\s*A)\b)""", s[m.end():]): continue
        # 'attached to / assigned to / transferred to <unit> ... as Co. H': destination even when far back
        if re.search(r'\b(?:attached|assigned|transferred|consolidated|merged|became|later)\b[^;()]{0,120}\bas\s*$', s[:m.start()], re.I): continue
        ls = letters(m['l'])
        if not ls: continue
        if any(x.isdigit() for x in ls) and not re.match(r'Compan', m.group(0)): continue
        res.append((ls, m))
        if first_only: break
    return res

def label(det):
    """Non-letter group label for a detachment value, or ''."""
    d = det.lower()
    m = re.search(r'\b(\d)(?:st|nd|rd|th)\s+battalion', d)
    if m: return 'battalion ' + m[1]
    if 'right wing' in d: return 'right wing'
    if 'left wing' in d: return 'left wing'
    if re.search(r'non-?veteran', d): return 'non-veterans'
    if re.search(r'veteran', d): return 'veterans'
    if re.search(r'recruit', d): return 'recruits'
    if re.fullmatch(r'sections?', d.strip()): return 'section'
    if re.search(r'\bdet(?:achments?|\.)?\b|\b\d+[ -]co(?:s|\'s)?\b|\bcompan(?:y|ies)\b|\bbattalion\b', d): return 'detachment'
    return ''

def comps(det):
    if not det: return []
    det = det.replace('*', '').replace("'\"", '"')  # OCR noise: Cos. '*H," "L"
    if ';' in det:  # '1 Co,;Cos. "D" and "F"': prefer the segment(s) that name letters over a bare count
        segs = [comps(p) for p in det.split(';') if p.strip()]
        named = [c for sg in segs for c in sg if c in ORD or c.isdigit()]
        if named: return list(dict.fromkeys(named + [c for sg in segs for c in sg if c not in ORD and not c.isdigit()]))
    ls = groups(det, skip_dest=False)
    if ls:
        cs = list(dict.fromkeys(x for g, _ in ls for x in g))
        bn = re.search(r'\b(\d)(?:st|nd|rd|th)\s+battalion', det, re.I)  # 'Cos. "A" and "F" 1st Battalion': keep the battalion too
        wg = re.search(r'\b(right|left)\s+wing\b', det, re.I)
        return cs + (['battalion ' + bn[1]] if bn else []) + ([wg[1].lower() + ' wing'] if wg else [])
    od = ordinals(det)
    if od: return od
    lb = label(det)
    if lb == 'veterans' and re.search(r'recruit', det, re.I): return ['veterans', 'recruits']
    return [lb] if lb else []

ORDCO = re.compile(r'\b(\d{1,2})(?:st|nd|rd|th|d)\s+Co(?:mpany|mpanies|\.|s\.?)?(?![a-z])(?!\.?\s*(?:[A-Z][a-z]*\.?\s*){0,2}(?:H\.\s*A|Heavy|Arty|Artillery|Mass|Me|N\.\s*H|Maine))')
def ordinals(det):
    """'1st Co.', '2d Company', '5th Company, 2nd Battalion' -> ['1st Co.'] (+ 'battalion 2')."""
    out = []
    ns = []
    for m in ORDCO.finditer(det):
        pre = re.search(r'((?:\d{1,2}(?:st|nd|rd|th|d)\s*(?:,|and|&)\s*)+)$', det[:m.start()])  # '6th, 7th and 8th Companies'
        ns += (re.findall(r'(\d{1,2})(?:st|nd|rd|th|d)', pre[1]) if pre else []) + [m[1]]
    for n in map(int, ns):
        if not 0 < n <= 30: continue
        out.append('%d%s Co.' % (n, 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')))
    if out:
        bn = re.search(r'\b(\d)(?:st|nd|rd|th|d)\s+battalion', det, re.I)
        if bn: out.append('battalion ' + bn[1])
    return list(dict.fromkeys(out))

BARE = re.compile(r"""(?<![\w"'])((?:["\u201c][A-HIK-N],?["\u201d]\s*(?:,|and|&)?\s*)+)(?=(?:at|to|on|in|moved|left|joined?|ordered|sent|garrison|march(?:ed)?)\s+[A-Z])""")
def bare(txt):
    """'"E" at Elmira, "F" at Rochester' / 'Cos. "B," "C" at X, "A" and "F" at Y': quoted letters only, followed by a place / movement verb,
    and only when the sentence already speaks of companies (Co./Companies earlier) or the row opens with the list."""
    out = []; ok = False
    for m in BARE.finditer(txt):
        if m.start() <= 2: ok = True
        if not ok and not re.search(CO, txt[:m.start()]): continue
        if re.search(r'\b(?:Battery|Batteries|Ship|Steamer|Fort)\s*$', txt[:m.start()]): continue
        out += re.findall(r'[A-HIK-N]', m[1])
    return list(dict.fromkeys(out))

MONTHS = {m: i + 1 for i, m in enumerate(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'])}
DRX = re.compile(r"""\b(Jan(?:uary|y)?|Feb(?:ruary|y)?|March|Mar|April|Apl|Apr|May|June|Jun|July|Jul|Aug(?:ust)?|Sept(?:ember)?|Sep|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?\s*(\d{1,2})?(?:st|nd|rd|th)?(?:,?\s*(1[86]\d\d))?""")
def mon(s):
    s = s.lower()[:3]
    return MONTHS.get({'apl': 'apr'}.get(s, s))
def dates(seg):
    out = []
    for m in DRX.finditer(seg):
        mo = mon(m[1])
        if not mo: continue
        if not m[2] and not m[3] and not re.match(r'\s*(?:and|to|,)\s*[A-Z]|,?\s*1[86]', seg[m.end():]): continue
        out.append([mo, int(m[2]) if m[2] else None, int(m[3]) if m[3] else None])
    return out
def iso(d, y):
    y = d[2] or y
    if not y: return ''
    return '%04d-%02d' % (y, d[0]) + ('-%02d' % d[1] if d[1] else '')

def kind_of(r, txt):
    st = r['service_type']; t = txt.lower()
    if st in ('organizing', 'organized'): return 'organized'
    if st in ('mustered_in',): return 'mustered_in'
    if st in ('mustered_out', 'muster_out', 'discharged'): return 'mustered_out'
    if st == 'mustered': return 'mustered_out' if re.search(r'mustered out|discharged', t) else 'mustered_in'
    if re.search(r'\btransferred\b', t): return 'transferred'
    if st == 'consolidated' or 'consolidated' in t: return 'consolidated'
    if st == 'attachment_note' or re.match(r'attached\b', t): return 'attached'
    if r.get('event_id'): return 'event'
    return 'service'

ADMIN = {'organized', 'mustered_in', 'mustered_out'}
L = {l['location_id']: l['name'] for l in R('locations')}
EV = {e['event_id']: e for e in R('events')}
out = []; stats = collections.Counter()
def add(u, c, k, d0, d1, loc, ev, text, rid, src, how):
    if re.match(r'\s*no change\b', text, re.I): return
    out.append(dict(unit_id=u, company=c, kind=k, date_start=d0, date_end=d1, place=L.get(loc, ''), location_id=loc,
                    event_id=ev, text=text.strip()[:400], source_row_id=rid, sources=src, basis=how))
    stats[how] += 1

S = R('unit_service')
for r in S:
    txt = r['text'] or ''; det = r['detachment']; loc = (r['location_ids'] or '').split(';')[0]
    k = kind_of(r, txt)
    # 1. organizing / muster sentences that name companies with their own dates: split by ';'
    if k in ADMIN and re.search(CO, txt):
        segs = [s for s in re.split(r';\s*|\.\s+(?=Co)', txt) if s.strip()]
        parsed = []  # (companies, piece text, dates)
        for s in segs:
            g = groups(s)
            if not g: parsed.append((None, s, dates(s))); continue
            cuts = [m.start() for _, m in g] + [len(s)]; cuts[0] = 0
            for i, (gg, _) in enumerate(g):
                pc = s[cuts[i]:cuts[i + 1]].strip(' ,')
                parsed.append((gg, pc, dates(pc)))
        if any(p[0] for p in parsed):
            y0 = int(r['date_start'][:4]) if re.match(r'\d{4}', r['date_start'] or '') else None
            # a year written once at the end ("Co. F, Dec. 15; ... Co. M, May 16, 1863") applies backwards
            nxt = None
            for p in reversed(parsed):
                for d in reversed(p[2]):
                    if d[2]: nxt = d[2]
                    elif nxt: d[2] = nxt
            # "Company B and Company K Sept. 5": a piece without a date takes the next piece's
            nd = None
            for i in range(len(parsed) - 1, -1, -1):
                if parsed[i][2]: nd = parsed[i][2]
                elif nd and parsed[i][0]: parsed[i] = (parsed[i][0], parsed[i][1], nd[:1])
            for cs, s, ds in parsed:
                if not cs: continue
                d0 = iso(ds[0], y0) if ds else r['date_start']
                d1 = iso(ds[1], y0) if len(ds) > 1 and re.search(r'\d\s*(?:,\s*1[86]\d\d)?,?\s*(?:to|till|-)\s*[A-Z]', s) else ''
                t = s.lower()
                kk = ('mustered_out' if re.search(r'mustered out|discharged', t) else 'mustered_in' if re.search(r'mustered in', t) and not re.search(r'organi[sz]ed|\borg\.', t)
                      else 'organized' if re.search(r'organi[sz]ed|\borg\.', t) else k)
                for c in cs: add(r['unit_id'], c, kk, d0, d1 if d1 != d0 else '', loc, r['event_id'], s, r['row_id'], r['sources'], 'service_text')
            continue
    cs = comps(det)
    how = 'service_detachment'
    if not cs and re.match(r"""\s*(?:\(\s*)?""" + CO, txt):  # row text that starts with the company: "Co. 'C' at Fort X till May"
        g = groups(txt[:80], first_only=True, skip_dest=False)
        if g and re.match(r'\s*,?\s*\d+(?:st|nd|rd|th)\b', txt[g[0][1].end():]): g = []
        if g and g[0][1].start() < 4: cs = g[0][0]; how = 'service_text'
    if not cs and not det:  # 'Near Salem September 13 ( Cos. "C," "M").': a parenthetical company list on this unit's own row
        for pm in re.finditer(r"""\(\s*(""" + CO + r"""[^()]{1,80})\)""", txt):
            if re.search(r'\d(?:st|nd|rd|th|d)\s*$', txt[:pm.start()]): continue  # '4th (Cos. "C," "E"), 5th Cavalry' names another regiment's companies
            g = groups(pm[1], skip_dest=False)
            if g and g[0][1].start() == 0: cs = list(dict.fromkeys(x for gg, _ in g for x in gg)); how = 'service_text'; break
    if not det and k not in ADMIN and k not in ('transferred', 'consolidated'):  # quoted letter lists without 'Co.' before each ('"E" at Elmira, "F" at Rochester')
        g = groups(txt) if re.search(CO, txt) else []
        b = bare(txt)
        if b: cs = list(dict.fromkeys(list(cs) + [x for gg, _ in g for x in gg] + b)); how = 'service_text'
    for c in cs:
        add(r['unit_id'], c, k, r['date_start'], r['date_end'], loc, r['event_id'], txt, r['row_id'], r['sources'], how)

have = {(o['unit_id'], o['company'], o['event_id']) for o in out if o['event_id']}
for a in R('unit_attachments'):
    for c in comps(a['detachment']):
        path = ', '.join(x for x in (a['brigade'], a['division'], a['corps'], a['army'], a['department'], a['district_or_post'], a['other_command']) if x) or a['command_path_raw']
        add(a['unit_id'], c, 'attached', a['date_from'], a['date_to'], '', '', 'Attached to ' + path,
            'att:' + hashlib.sha1('|'.join((a['unit_id'], a['command_path_raw'], a['date_from'], a['date_to'], a['detachment'])).encode()).hexdigest()[:12], a['sources'], 'attachment')
for p in R('event_participants'):
    e = EV.get(p['event_id'])
    if not e: continue
    for c in comps(p['detachment']):
        if (p['unit_id'], c, p['event_id']) in have: continue
        have.add((p['unit_id'], c, p['event_id']))
        add(p['unit_id'], c, 'event', e['date_start'], e['date_end'], '', p['event_id'], e['name'], 'ep:' + p['event_id'] + ':' + p['unit_id'], p['sources'], 'participant')

# dedupe identical facts (Part I / Part III twins)
seen = set(); final = []
for o in out:
    key = (o['unit_id'], o['company'], o['kind'], o['date_start'], o['event_id'] or re.sub(r'\W', '', o['text'].lower())[:50])
    if key in seen: continue
    seen.add(key); final.append(o)
def ckey(c): return (0, ORD.index(c)) if c in ORD else (1, int(c)) if c.isdigit() else (1, int(re.match(r'\d+', c)[0]) + 100) if re.match(r'\d+\w* Co\.$', c) else (2, c)
final.sort(key=lambda o: (o['unit_id'], ckey(o['company']), o['date_start'] or '9', o['kind']))
cols = ['unit_id', 'company', 'kind', 'date_start', 'date_end', 'place', 'location_id', 'event_id', 'text', 'source_row_id', 'sources', 'basis']
with open(os.path.join(M, 'unit_companies.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(final)
units = {o['unit_id'] for o in final}
lettered = {o['unit_id'] for o in final if o['company'] in ORD or o['company'].isdigit() or o['company'].endswith(' Co.')}
print('unit_companies rows', len(final), 'units', len(units), 'units with lettered companies', len(lettered))
print('by kind', dict(collections.Counter(o['kind'] for o in final)))
print('by basis', dict(collections.Counter(o['basis'] for o in final)))
print('top non-letter labels', collections.Counter(o['company'] for o in final if o['company'] not in ORD and not o['company'].isdigit()).most_common(20))
