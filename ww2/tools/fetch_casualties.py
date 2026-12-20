"""Fetch Wikipedia pages for casualties and air aces, parse their tables, and write
casualties_fetched.py and aces_fetched.py (Python literals, every record v:1).
Usage: python3 tools/fetch_casualties.py RAWDIR [--fetch]"""
import os, sys, time, subprocess, pprint
import re, json
def load(p):
    return json.load(open(p))['parse']['wikitext']['*']
def clean(s):
    s = re.sub(r'<ref[^>]*/>', '', s); s = re.sub(r'<ref[^>]*>.*?</ref>', '', s, flags=re.S)
    s = re.sub(r'\{\{sfn[^{}]*\}\}', '', s, flags=re.I)
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    for _ in range(4):
        s = re.sub(r'\{\{sortname\|([^|{}]*)\|([^|{}]*)(\|[^{}]*)?\}\}', r'\1 \2', s, flags=re.I)
        s = re.sub(r'\{\{(?:nowrap|nobr|small)\|([^{}]*)\}\}', r'\1', s, flags=re.I)
        s = re.sub(r'\{\{(?:sort|sortname)\|[^|{}]*\|([^{}]*)\}\}', r'\1', s, flags=re.I)
        s = re.sub(r'\{\{ill\|([^|{}]*)[^{}]*\}\}', r'\1', s, flags=re.I)
        s = re.sub(r'\{\{(?:flagicon|flag|flagdeco)[^{}]*\}\}', '', s, flags=re.I)
        s = re.sub(r'\{\{(?:endash|ndash)\}\}', '–', s, flags=re.I)
        s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    s = re.sub(r'\[\[(?:File|Image):[^\[\]]*(\[\[[^\]]*\]\][^\[\]]*)*\]\]', '', s, flags=re.I)
    s = re.sub(r'\[\[[^\]|]*\|([^\]]*)\]\]', r'\1', s); s = re.sub(r'\[\[([^\]]*)\]\]', r'\1', s)
    s = re.sub(r'<br\s*/?>', ', ', s); s = re.sub(r'<[^>]+>', '', s)
    s = s.replace("'''", '').replace("''", '').replace('&nbsp;', ' ')
    return re.sub(r'\s+', ' ', s).strip(' ,')
def link(s):
    m = re.search(r'\{\{sortname\|([^|{}]*)\|([^|{}]*)(?:\|([^|{}]*))?', s, flags=re.I)
    if m and 'nolink' not in s: return (m.group(3) or '').strip() or (m.group(1).strip() + ' ' + m.group(2).strip())
    m = re.search(r'\[\[([^\]|#]+)', s)
    return m.group(1).strip() if m and not re.match(r'(File|Image):', m.group(1), re.I) else None
def splitattr(c):
    # strip leading "attr=... |" (single pipe not inside [[ ]] or {{ }})
    d = 0; i = 0
    while i < len(c):
        if c[i:i+2] in ('[[', '{{'): d += 1; i += 2; continue
        if c[i:i+2] in (']]', '}}'): d -= 1; i += 2; continue
        if c[i] == '|' and d == 0 and '=' in c[:i]: return c[:i], c[i+1:]
        i += 1
    return '', c
def tables(t):
    out = []
    for m in re.finditer(r'\n\{\|(.*?)\n\|\}', t, flags=re.S):
        body = '\n' + m.group(1).split('\n',1)[1] if '\n' in m.group(1) else ''; rows = re.split(r'\n\|-[^\n]*', body); hdr = None; R = []; span = {}
        for r in rows:
            r = r.strip('\n')
            if not r.strip(): continue
            if r.lstrip().startswith('!') and hdr is None:
                cells = re.split(r'\n!|!!', '\n' + r.lstrip()); hdr = [clean(splitattr(c)[1]) for c in cells if c.strip()]; continue
            lines = [l for l in r.split('\n') if l.startswith('|') or l.startswith('!')]
            if not lines: continue
            raw = []
            for l in r.split('\n'):
                if l.startswith('|') or l.startswith('!'): raw += re.split(r'\|\||!!', l[1:])
                elif raw: raw[-1] += '\n' + l
            cells = []; ci = 0; it = iter(raw)
            pending = list(raw)
            while pending or ci in span:
                if ci in span:
                    v, n = span[ci]; cells.append(v)
                    if n <= 1: del span[ci]
                    else: span[ci] = (v, n - 1)
                    ci += 1; continue
                c = pending.pop(0); a, v = splitattr(c); m2 = re.search(r'rowspan\s*=\s*"?(\d+)', a)
                if m2 and int(m2.group(1)) > 1: span[ci] = (v, int(m2.group(1)) - 1)
                cells.append(v); ci += 1
            R.append(cells)
        out.append((hdr or [], R))
    return out

HERE = os.path.dirname(os.path.abspath(__file__))
PAGES = ['World_War_II_casualties', 'World_War_II_casualties_of_the_Soviet_Union', 'German_casualties_in_World_War_II', 'United_States_Army_Air_Forces', 'Luftwaffe']
ACEF = {'Germany': 'DEU', 'the_Soviet_Union': 'SUN', 'the_United_States': 'USA', 'the_United_Kingdom': 'GBR', 'Japan': 'JPN', 'Finland': 'FIN', 'Italy': 'ITA', 'Poland': 'POL', 'Australia': 'AUS', 'Canada': 'CAN', 'Hungary': 'HUN', 'Romania': 'ROU', 'South_Africa': 'ZAF', 'Croatia': 'HRV', 'New_Zealand': 'NZL'}
def acepage(k): return ('List_of_World_War_II_flying_aces_from_' if k == 'Romania' else 'List_of_World_War_II_aces_from_') + k


def fetch(raw, p):
    f = f'{raw}/{p}.json'
    for t in range(6):
        subprocess.run(['curl', '-s', '-A', 'ww2-explorer/0.1', '-o', f, f'https://en.wikipedia.org/w/api.php?action=parse&page={p}&prop=wikitext&format=json&redirects=1'])
        if open(f, 'rb').read(1) == b'{': return
        time.sleep(8 * (t + 1))


def n(s):
    s = clean(s).replace(',', '').strip('()')
    m = re.match(r'\d+', s)
    return int(m.group()) if m else None


def casualties(raw):
    G = tables(load(f'{raw}/German_casualties_in_World_War_II.json'))
    S = tables(load(f'{raw}/World_War_II_casualties_of_the_Soviet_Union.json'))
    W = load(f'{raw}/World_War_II_casualties.json'); WT = tables(W)
    OV = 'Overmans, Deutsche militärische Verluste im Zweiten Weltkrieg (2000), via Wikipedia: German casualties in World War II'
    OKW = 'OKW casualty reports to 31 Dec 1944, via Wikipedia: German casualties in World War II'
    KR = 'Krivosheev, Soviet Casualties and Combat Losses (1997), via Wikipedia: World War II casualties of the Soviet Union'
    byYear, byFront, monthly, branch = [], [], [], []
    hdr, rows = next((h, r) for h, r in G if h[:2] == ['Year', 'January'] and h[-1] == 'Total')
    for r in rows:
        y = clean(r[0])
        if not re.match(r'^\d{4}$', y): continue
        for i in range(12):
            v = n(r[i + 1])
            if v: monthly.append({'c': 'DEU', 'm': f'{y}-{i + 1:02d}', 'v': v, 'kind': 'dead', 'src': OV, 'v1': 1})
        byYear.append({'c': 'DEU', 'y': int(y), 'mil': n(r[13]), 'src': OV})
    hdr, rows = next((h, r) for h, r in G if h[:2] == ['Year', 'Casualties'])
    for r in rows:
        y, k = clean(r[0]), clean(r[1]).lower()
        for i in range(12):
            v = n(r[i + 2])
            if v: monthly.append({'c': 'DEU', 'm': f'{y}-{i + 1:02d}', 'v': v, 'kind': 'okw-' + k, 'src': OKW, 'v1': 1})
    hdr, rows = next((h, r) for h, r in G if h and h[0].startswith('Eastern Front until'))
    byFront.append({'c': 'DEU', 'front': 'Eastern Front, to the end of 1944', 'mil': n(hdr[0].split('|')[-1]), 'src': OV})
    for r in rows:
        f = clean(r[0])
        if f.startswith('+') or f == 'Total': continue
        byFront.append({'c': 'DEU', 'front': f, 'mil': n(r[-1].split('|')[-1]), 'src': OV})
    hdr, rows = next((h, r) for h, r in S if h and h[0] == 'Description' and 'Irrecoverable losses' in h)
    qy = {}
    for r in rows:
        m = re.match(r'(\d{4}) (\d)(?:st|nd|rd|th) Q', clean(r[0]))
        if not m: continue
        y, q = int(m.group(1)), int(m.group(2))
        monthly.append({'c': 'SUN', 'm': f'{y}-{3 * q - 2:02d}', 'q': 1, 'v': n(r[1]), 'kind': 'irrecoverable', 'src': KR, 'v1': 1})
        monthly.append({'c': 'SUN', 'm': f'{y}-{3 * q - 2:02d}', 'q': 1, 'v': n(r[2]), 'kind': 'wounded-sick', 'src': KR, 'v1': 1})
        qy[y] = qy.get(y, 0) + n(r[1])
    for y, v in sorted(qy.items()): byYear.append({'c': 'SUN', 'y': y, 'mil': v, 'src': KR + ' (sum of quarterly field reports; before deduction of re-conscripted missing and returned POWs)'})
    i = W.find('<u>Japan Proper'); seg = clean(W[i:W.find('Total', i)])
    for m in re.finditer(r'([A-Z][^:]*?): ([\d,]+), ([\d,]+), \(([\d,]+)\)', seg):
        byFront.append({'c': 'JPN', 'front': m.group(1).strip(), 'mil': n(m.group(4)), 'army': n(m.group(2)), 'navy': n(m.group(3)), 'src': 'Japanese Ministry of Health and Welfare, Relief Bureau (March 1964), via Wikipedia: World War II casualties'})
    hdr, rows = next((h, r) for h, r in WT if h[:2] == ['Country', 'Branch of service'])
    cmap = {'Germany': 'DEU', 'Japan': 'JPN', 'Italy': 'ITA', 'Soviet Union': 'SUN', 'British Empire and Commonwealth': 'GBR', 'United States': 'USA'}
    for r in rows:
        c = cmap.get(clean(r[0]))
        if not c or len(r) < 4: continue
        b = clean(r[1]); k = clean(r[3])
        nums = [int(x.replace(',', '')) for x in re.findall(r'[\d,]{3,}', k)]
        if not nums: continue
        branch.append({'c': c, 'b': b, 'served': n(r[2]), 'dead': nums if len(nums) == 2 else nums[0], 'src': 'Wikipedia: World War II casualties (killed and missing by branch of service)'})
    return {'byYear': byYear, 'byFront': byFront, 'monthly': monthly, 'branch': branch}


def num(s):
    s = clean(s).replace('½', '.5'); m = re.match(r'\s*(\d+(?:\.\d+)?)(?:\s+(\d)/(\d))?', s)
    if not m: return None
    return round(float(m.group(1)) + (int(m.group(2)) / int(m.group(3)) if m.group(2) else 0), 2)


def fate(s):
    for k, pat in [('KIA', r'\bKIA\b|killed in action'), ('KIFA', r'\bKIFA\b|killed in (a )?flying accident|killed in (an )?accident'), ('MIA', r'\bMIA\b|missing in action'), ('POW', r'\bPOW\b|prisoner of war|taken prisoner'), ('Survived', r'[Ss]urvived')]:
        if re.search(pat, s): return k
    return None


def aces(raw):
    out = []
    for key, c in ACEF.items():
        f = f'{raw}/{acepage(key)}.json'
        if not os.path.exists(f): continue
        page = json.load(open(f))['parse']['title']
        for hdr, rows in tables(load(f)):
            H = [h.lower() for h in hdr]
            ni = next((i for i, h in enumerate(H) if h.startswith('name')), None)
            ki = next((i for i, h in enumerate(H) if re.search(r'total wartime|^total$|total victories|^victories$|^kills$|wartime victories|victories total', h)), None)
            if ni is None or ki is None: continue
            ui = next((i for i, h in enumerate(H) if re.search(r'squadron|unit', h)), None)
            si = next((i for i, h in enumerate(H) if re.search(r'service|branch', h)), None)
            oi = next((i for i, h in enumerate(H) if h.startswith('notes')), None)
            for r in rows:
                if len(r) <= max(ni, ki): continue
                raw_n = r[ni]; nm = clean(raw_n)
                if c in ('GBR', 'ITA', 'POL', 'AUS', 'CAN', 'ZAF', 'HUN', 'NZL') and re.match(r'^[^,]+,\s*[^,]+', nm):
                    last, first = nm.split(',', 1); first = re.sub(r'\s*\(.*?\)|\s*".*?"', '', first).strip(); nm = (first + ' ' + last).strip()
                nm = re.sub(r'\s*\([^)]*\)|\*|\s*"[^"]*"|\s*\'[^\']*\'(?=\s)|\{\{\w+\|', '', nm).strip()
                k = num(r[ki])
                if not nm or k is None or k < 5: continue
                note = clean(r[oi]) if oi is not None and oi < len(r) else ''
                unit = clean(r[ui]) if ui is not None and ui < len(r) else (clean(r[si]) if si is not None and si < len(r) else None)
                out.append({'n': nm, 'c': c, 'kills': k, 'unit': unit or None, 'fate': fate(note), 'w': link(raw_n), 'v': 1, 'src': 'Wikipedia: ' + page})
    best = {}
    for r in out:
        k = (r['n'], r['c'])
        if k not in best or r['kills'] > best[k]['kills']: best[k] = r
    return sorted(best.values(), key=lambda r: (r['c'], -r['kills']))


if __name__ == '__main__':
    raw = sys.argv[1]; os.makedirs(raw, exist_ok=True)
    if '--fetch' in sys.argv:
        for p in PAGES + [acepage(k) for k in ACEF]: fetch(raw, p); time.sleep(3)
    with open(f'{HERE}/casualties_fetched.py', 'w') as f:
        f.write('# Generated by fetch_casualties.py from Wikipedia wikitext. Do not edit.\nDATA = ' + pprint.pformat(casualties(raw), width=160, sort_dicts=False) + '\n')
    A = aces(raw)
    with open(f'{HERE}/aces_fetched.py', 'w') as f:
        f.write('# Generated by fetch_casualties.py from Wikipedia wikitext. Do not edit.\nACES = ' + pprint.pformat(A, width=200, sort_dicts=False) + '\n')
    print(len(A), 'aces')
