"""Fetch + parse submarine-war sources into tools/subs_data.py (generated).

Sources (raw copies kept in the scratchpad dir RAW):
  Wikipedia: List of German U-boats in World War II (1-599) / (600-4712)  -> every U-boat, type, commanders, ships sunk, GRT, fate, fate date
  Wikipedia: List of World War II U-boat commanders                       -> aces (patrols, ships, GRT)
  Wikipedia: List of submarines of World War II                           -> Allied/Italian/other boats, commissioned, fate
  Wikipedia: List of most successful American submarines in World War II -> JANAC tonnage / ships for top 25+25 US boats
  Wikipedia per-boat articles (top U-boats by GRT, top US boats)          -> patrols, commissioning date, loss coords
  Wikidata (P729, P730, P625) for every submarine in data/fleet.json + all IJN submarines
  uboat.net: Ships hit by U-boats, month pages; Chart of U-boat losses 1939-1945
Run: python3 tools/subs_fetch.py [--no-net]
"""
import json, os, re, sys, time, html, urllib.request, urllib.parse

RAW = '/private/tmp/claude-501/s/970517614885/scratchpad/raw3/subs'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
UA = 'ww2-explorer/0.1 (educational static site)'
NET = '--no-net' not in sys.argv
MONTHS = {m: i + 1 for i, m in enumerate(['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december'])}
MONTHS.update({k[:3]: v for k, v in list(MONTHS.items())})


def raw(title, fn):
    p = os.path.join(RAW, fn)
    if not os.path.exists(p) or os.path.getsize(p) < 100:
        if not NET:
            return ''
        for k in range(4):
            try:
                u = 'https://en.wikipedia.org/w/index.php?title=' + urllib.parse.quote(title.replace(' ', '_')) + '&action=raw'
                t = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=60).read().decode()
                open(p, 'w').write(t)
                time.sleep(1)
                break
            except Exception as e:
                print('retry', title, e)
                time.sleep(5 * (k + 1))
        else:
            return ''
    t = open(p).read()
    m = re.match(r'#REDIRECT\s*\[\[([^\]#]+)', t, re.I)
    if m:
        return raw(m.group(1), fn + '.r')
    return t


def strip(s):
    s = re.sub(r'<ref[^>]*/>', '', s)
    s = re.sub(r'<ref.*?</ref>', '', s, flags=re.S)
    s = re.sub(r'\{\{(?:efn|Efn|sfn|refn|KIA)[^{}]*\}\}', '', s)
    s = re.sub(r'\{\{(?:GS|USS|HMS|HMAS|HNLMS|ship|Ship|SS|MV|sclass2?|ship prefix)\|([^{}]*)\}\}', lambda m: _shipt(m.group(0)), s)
    s = re.sub(r'\{\{(?:nowrap|small|color\|[^|]*)\|([^{}]*)\}\}', r'\1', s)
    s = re.sub(r'\{\{[^{}]*\}\}', '', s)
    s = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', s)
    s = re.sub(r"'''?", '', s).replace('&nbsp;', ' ')
    s = re.sub(r'<br\s*/?>', ', ', s)
    s = re.sub(r'<[^>]+>', '', s)
    return html.unescape(re.sub(r'\s+', ' ', s)).strip(' ,')


def _shipt(t):
    p = t.strip('{}').split('|')
    k = p[0]
    if k == 'GS':
        return p[1]
    if k in ('USS', 'HMS', 'HMAS', 'HNLMS', 'SS', 'MV'):
        return k + ' ' + p[1]
    if k in ('ship', 'Ship'):
        return (p[2] if len(p) > 2 else p[1])
    if k.startswith('sclass'):
        return p[1] + ' class'
    return p[-1]


def links(s):
    return [m.split('|')[0].strip() for m in re.findall(r'\[\[([^\]]+)\]\]', s)]


def gs_title(cell):
    m = re.search(r'\{\{GS\|([^|}]*)\|?([^|}]*)', cell)
    if not m:
        return None, None
    n, y = m.group(1).strip(), m.group(2).strip()
    return n, 'German submarine %s%s' % (n, ' (%s)' % y if y else '')


def ship_title(cell):
    m = re.search(r'\{\{(USS|HMS|ship|Ship)\|([^|}]*)\|?([^|}]*)\|?([^|}]*)', cell)
    if not m:
        return None, None
    k, a, b, c = m.groups()
    if k in ('ship', 'Ship'):
        return b.strip(), '%s %s%s' % (a.strip(), b.strip(), ' (%s)' % c.strip() if c.strip() else '')
    return '%s %s' % (k, a.strip()), '%s %s%s' % (k, a.strip(), ' (%s)' % b.strip() if b.strip() else '')


def date(s):
    s = strip(s)
    m = re.search(r'(\d{1,2})\s+([A-Za-z]+)\.?,?\s+(\d{4})', s)
    if m and m.group(2).lower() in MONTHS:
        return '%s-%02d-%02d' % (m.group(3), MONTHS[m.group(2).lower()], int(m.group(1)))
    m = re.search(r'([A-Za-z]+)\.?\s+(\d{1,2}),\s+(\d{4})', s)
    if m and m.group(1).lower() in MONTHS:
        return '%s-%02d-%02d' % (m.group(3), MONTHS[m.group(1).lower()], int(m.group(2)))
    m = re.search(r'([A-Za-z]+)\s+(\d{4})', s)
    if m and m.group(1).lower() in MONTHS:
        return '%s-%02d' % (m.group(2), MONTHS[m.group(1).lower()])
    m = re.search(r'\b(19[34]\d)\b', s)
    return m.group(1) if m else None


def num(s):
    s = strip(s).replace(',', '')
    m = re.search(r'\d+', s)
    return int(m.group(0)) if m else None


def table_rows(text, start_pat):
    """Parse the first wikitable after start_pat into rows of raw cell strings, expanding rowspans."""
    i = text.find(start_pat)
    if i < 0:
        return []
    j = text.find('\n|}', i)
    body = text[i:j]
    rows, cur = [], []
    for line in body.split('\n'):
        if line.startswith('|-'):
            if cur:
                rows.append(cur)
            cur = []
        elif line.startswith('|+') or line.startswith('{|'):
            continue
        elif line.startswith('!') or line.startswith('|'):
            hdr = line.startswith('!')
            parts = re.split(r'\|\||!!', line[1:]) if not re.search(r'\{\{[^}]*\|\|', line) else [line[1:]]
            for p in parts:
                cur.append(('!' if hdr else '') + p)
        elif cur:
            cur[-1] += '\n' + line
    if cur:
        rows.append(cur)
    out, pend = [], {}
    for r in rows:
        if all(c.startswith('!') for c in r) and not any('scope="row"' in c or "scope=row" in c for c in r):
            continue
        cells, ci, k = [], 0, 0
        cells_in = list(r)
        while cells_in or ci in pend:
            if ci in pend:
                v, n = pend[ci]
                cells.append(v)
                if n <= 1:
                    del pend[ci]
                else:
                    pend[ci] = (v, n - 1)
                ci += 1
                continue
            c = cells_in.pop(0).lstrip('!')
            m = re.match(r'\s*([^|\[{]*?)\|(?!\|)(.*)$', c, re.S)
            attrs, val = (m.group(1), m.group(2)) if m and ('=' in m.group(1)) else ('', c)
            rs = re.search(r'rowspan\s*=\s*"?(\d+)', attrs)
            cs = re.search(r'colspan\s*=\s*"?(\d+)', attrs)
            for _ in range(int(cs.group(1)) if cs else 1):
                if rs and int(rs.group(1)) > 1:
                    pend[ci] = (val, int(rs.group(1)) - 1)
                cells.append(val)
                ci += 1
        out.append(cells)
    return out


# ---------------------------------------------------------------- German U-boats
def german():
    boats = []
    for fn, t in (('de1.txt', 'List of German U-boats in World War II (1-599)'), ('de2.txt', 'List of German U-boats in World War II (600-4712)')):
        txt = raw(t, fn)
        for r in table_rows(txt, '{| class="wikitable sortable"'):
            if len(r) < 17:
                continue
            n, w = gs_title(r[0])
            if not n:
                continue
            g = [num(x) or 0 for x in r[4:14]]
            fate = strip(r[14])
            boats.append(dict(n=n, w=w, c='DEU', type=strip(r[2]), cy=strip(r[1]), cmd=[strip(x) for x in links(r[3])] or [x for x in strip(r[3]).split(', ') if x],
                              ws=g[0], wgrt=g[1], ms=g[4], mgrt=g[5], dam=g[2] + g[6], tl=g[8],
                              sunk=g[0] + g[4] + g[8], grt=g[1] + g[5] + g[9], fate=fate, fd=date(r[15]), note=strip(r[16]),
                              src='Wikipedia: ' + t, v=1))
    return boats


def aces():
    txt = raw('List of World War II U-boat commanders', 'aces.txt')
    out = []
    for r in table_rows(txt, '{| class="wikitable sortable"'):
        if len(r) < 4:
            continue
        nm = links(r[0])
        name = strip(r[0])
        bl = re.findall(r'\{\{GS\|([^|}]+)', r[4] if len(r) > 4 else '')
        out.append(dict(n=name, w=nm[0] if nm else None, c='DEU', boats=list(dict.fromkeys(bl)), pat=num(r[1]), sunk=num(r[2]), grt=num(r[3]),
                        kia='KIA' in r[0], src='Wikipedia: List of World War II U-boat commanders', v=1))
    return [a for a in out if a['grt']]


# ---------------------------------------------------------------- other nations
NAVY = {'United States': 'USA', 'Kingdom of Italy': 'ITA', 'Italian Social Republic': 'ITA', 'United Kingdom': 'GBR', 'France': 'FRA', 'Free France': 'FRA',
        'Soviet Union': 'SUN', 'Nazi Germany': 'DEU', 'Poland': 'POL', 'Netherlands': 'NLD', 'Norway': 'NOR', 'Empire of Japan': 'JPN', 'Greece': 'GRC',
        'Kingdom of Yugoslavia': 'YUG', 'Kingdom of Romania': 'ROU', 'Latvia': 'LVA', 'Estonia': 'EST', 'Turkey': 'TUR', 'Spain': 'ESP', 'Chile': 'CHL',
        'Finland': 'FIN', 'Thailand': 'THA', 'Sweden': 'SWE', 'Denmark': 'DNK', 'Portugal': 'PRT', 'Argentina': 'ARG', 'Brazil': 'BRA', 'Peru': 'PER'}


def others():
    txt = raw('List of submarines of World War II', 'ww2.txt')
    out = []
    for r in table_rows(txt, '{| class="wikitable sortable plainrowheaders" style="width:100%'):
        if len(r) < 7:
            continue
        n, w = ship_title(r[0])
        if not n:
            continue
        m = re.search(r'\{\{navy\|([^|}]+)', r[1])
        c = NAVY.get(m.group(1).strip()) if m else None
        if not c or c == 'DEU':
            continue
        fate = strip(r[6])
        out.append(dict(n=n, w=w, c=c, type=strip(r[2]), comm=date(r[5]), fate=fate, fd=date(fate), src='Wikipedia: List of submarines of World War II', v=1))
    return out


def us_top():
    txt = raw('List of most successful American submarines in World War II', 'us.txt')
    t = {}
    for key, pat in (('grt', 'by tonnage sunk'), ('sunk', 'by ships sunk')):
        i = txt.find(pat)
        for r in table_rows(txt[i - 400:], '{| class'):
            if len(r) < 3:
                continue
            n, w = ship_title(r[0])
            if n:
                t.setdefault(w, {'n': n})[key] = num(r[2])
    return t


# ---------------------------------------------------------------- Wikidata
def wikidata():
    rows = json.load(open(os.path.join(RAW, 'wd_subs.json'))) + json.load(open(os.path.join(RAW, 'wd_jp.json')))
    by = {}
    for b in rows:
        q = b['s']['value'].rsplit('/', 1)[1]
        d = by.setdefault(q, {'q': q})
        d['label'] = b.get('sLabel', {}).get('value')
        if 'art' in b:
            d['w'] = urllib.parse.unquote(b['art']['value'].rsplit('/wiki/', 1)[1]).replace('_', ' ')
        for k, kk in (('comm', 'comm'), ('ret', 'ret'), ('end', 'ret')):
            if k in b and kk not in d:
                d[kk] = b[k]['value'][:10]
        if 'coord' in b and 'la' not in d:
            m = re.match(r'Point\(([-\d.]+) ([-\d.]+)\)', b['coord']['value'])
            if m:
                d['lo'], d['la'] = round(float(m.group(1)), 3), round(float(m.group(2)), 3)
        if b.get('opLabel'):
            d['op'] = b['opLabel']['value']
        if b.get('clsLabel'):
            d['cls'] = b['clsLabel']['value']
    for b in json.load(open(os.path.join(RAW, 'wd_ev.json'))):
        q = b['s']['value'].rsplit('/', 1)[1]
        if q in by:
            by[q].setdefault('ev', {}).setdefault(b['evLabel']['value'], b['t']['value'][:10])
    for d in by.values():
        ev = d.pop('ev', {})
        if ev.get('ship commissioning') and len(d.get('comm') or '') < 10:
            d['comm'] = ev['ship commissioning']
        for k in ('sinking', 'scuttling', 'shipwrecking', 'destruction', 'capitulation', 'ship decommissioning'):
            if ev.get(k):
                d.setdefault('lossd', ev[k]); d.setdefault('lossk', k)
    jp = {b['s']['value'].rsplit('/', 1)[1] for b in json.load(open(os.path.join(RAW, 'wd_jp.json')))}
    for q in jp:
        by[q]['op'] = 'Imperial Japanese Navy'
    return by


# ---------------------------------------------------------------- per-boat articles
def article(w):
    fn = 'art/' + re.sub(r'[^A-Za-z0-9]+', '_', w) + '.txt'
    t = raw(w, fn)
    r = {}
    m = re.search(r'\|\s*(?:operations|Ship operations)\s*=\s*\*?\s*(\d+)\s+patrols?', t, re.I) or re.search(r'(\d+)\s+(?:war )?patrols?:', t)
    if m:
        r['pat'] = int(m.group(1))
    m = re.search(r'\|\s*(?:Ship )?commissioned\s*=([^\n]*)', t, re.I)
    if m and date(m.group(1)):
        r['comm'] = date(m.group(1))
    # loss position: only a coord inside the infobox fate field
    fm = re.search(r'\|\s*(?:Ship )?fate\s*=(.*?)\n\s*\|\s*\w', t, re.I | re.S)
    m = fm and re.search(r'\{\{\s*coord\s*\|([^}]*)\}\}', fm.group(1), re.I)
    if m:
        ll = coord(m.group(1))
        if ll:
            r['la'], r['lo'] = ll
    return r


def coord(s):
    p = [x.strip() for x in s.split('|') if x.strip() and '=' not in x and ':' not in x]
    try:
        if len(p) >= 2 and not any(x in ('N', 'S', 'E', 'W') for x in p) and all(re.match(r'^-?[\d.]+$', x) for x in p[:2]):
            return round(float(p[0]), 3), round(float(p[1]), 3)
        nums, out = [], []
        for x in p:
            if x in ('N', 'S', 'E', 'W'):
                v = sum(float(n) / 60 ** i for i, n in enumerate(nums))
                out.append(-v if x in 'SW' else v)
                nums = []
            else:
                nums.append(x)
        if len(out) == 2:
            return round(out[0], 3), round(out[1], 3)
    except ValueError:
        pass
    return None


# ---------------------------------------------------------------- uboat.net monthly
def monthly():
    loss = {}
    t = open(os.path.join(RAW, 'ub_fates_losses_chart.htm'), errors='ignore').read()
    for tr in re.findall(r'<tr.*?</tr>', t, re.S):
        cells = re.findall(r'<t[dh]([^>]*)>(.*?)</t[dh]>', tr, re.S)
        if not cells:
            continue
        y = re.sub(r'<[^>]+>', '', cells[0][1]).strip()
        if not re.match(r'19[34]\d$', y):
            continue
        mo = 0
        for a, v in cells[1:]:
            cs = re.search(r'colspan="?(\d+)', a)
            k = int(cs.group(1)) if cs else 1
            if mo >= 12:
                break
            if k == 1:
                loss['%s-%02d' % (y, mo + 1)] = int(re.sub(r'<[^>]+>', '', v).strip() or 0)
            mo += k
    out = []
    for fn in sorted(os.listdir(os.path.join(RAW, 'ubm'))):
        m = fn[:7]
        t = open(os.path.join(RAW, 'ubm', fn), errors='ignore').read()
        n = g = 0
        for grt, how in re.findall(r"\(([\d,]+) (?:GRT|tons)\)\s*(sunk|damaged|total loss|captured|declared total loss)", t):
            if how in ('sunk', 'total loss', 'declared total loss'):
                n += 1
                g += int(grt.replace(',', ''))
        out.append(dict(m=m, allied_lost_ships=n, allied_lost_grt=g, uboats_lost=loss.get(m, 0)))
    return out


def main():
    de = german()
    print('german', len(de))
    ac = aces()
    print('aces', len(ac))
    ot = others()
    print('others', len(ot))
    us = us_top()
    print('us top', len(us))
    wd = wikidata()
    print('wikidata', len(wd))
    top = sorted(de, key=lambda b: -b['grt'])[:160]
    arts = {}
    for b in top:
        arts[b['w']] = article(b['w'])
    for w in us:
        arts[w] = article(w)
    print('articles', len(arts), sum('pat' in a for a in arts.values()))
    mo = monthly()
    print('months', len(mo))
    with open(os.path.join(HERE, 'subs_data.py'), 'w') as f:
        f.write('# Generated by tools/subs_fetch.py from Wikipedia, Wikidata and uboat.net. Do not hand-edit; rerun the fetcher.\n')
        for k, v in (('GERMAN', de), ('ACES', ac), ('OTHERS', ot), ('US_TOP', us), ('WIKIDATA', wd), ('ARTICLES', arts), ('MONTHLY', mo)):
            f.write('%s = %s\n' % (k, json.dumps(v, ensure_ascii=False).replace('null', 'None').replace('true', 'True').replace('false', 'False')))


if __name__ == '__main__':
    main()
