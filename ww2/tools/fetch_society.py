"""Fetch Commons data for society views: posters (raw file from posters step) and photo lead images.
Writes tools/society_commons.json. Uses curl with retries (Commons rate-limits)."""
import json, os, re, subprocess, sys, time, urllib.parse, html
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from society_photos import PHOTOS
RAW = '/private/tmp/claude-501/s/970517614885/scratchpad/raw3/society/'

def api(params, host='commons.wikimedia.org'):
    u = f'https://{host}/w/api.php?' + urllib.parse.urlencode({**params, 'format': 'json'})
    for i in range(8):
        out = subprocess.run(['curl', '-s', '-A', 'ww2-explorer/0.1', u], capture_output=True, text=True).stdout
        try: return json.loads(out)
        except Exception: time.sleep(10 * (i + 1))
    raise SystemExit('failed ' + u)

def clean(s):
    s = re.sub(r'<[^>]+>', '', s or ''); s = html.unescape(s); return re.sub(r'\s+', ' ', s).strip()

def year(s):
    m = re.search(r'(19[0-9]{2})', s or ''); return int(m.group(1)) if m else None

def meta(p):
    ii = p['imageinfo'][0]; em = ii.get('extmetadata', {}); g = lambda k: clean(em.get(k, {}).get('value'))
    return dict(f=p['title'][5:], thumb=ii.get('thumburl'), url=ii.get('descriptionurl'), d=g('DateTimeOriginal')[:40],
                desc=g('ImageDescription')[:300] or g('ObjectName'), by=g('Artist')[:120], lic=g('LicenseShortName'))

IIP = {'prop': 'imageinfo', 'iiprop': 'url|extmetadata', 'iiurlwidth': 400,
       'iiextmetadatafilter': 'DateTimeOriginal|ImageDescription|Artist|LicenseShortName|ObjectName'}

def photos():
    titles = [p[0] for p in PHOTOS]; lead = {}
    for i in range(0, len(titles), 50):
        d = api({'action': 'query', 'titles': '|'.join(titles[i:i + 50]), 'prop': 'pageimages', 'piprop': 'name', 'pilicense': 'any', 'redirects': 1}, 'en.wikipedia.org')
        q = d['query']; back = {}
        for r in q.get('normalized', []) + q.get('redirects', []): back[r['to']] = back.get(r['from'], r['from'])
        for p in q['pages'].values():
            if p.get('pageimage'): lead[back.get(p['title'], p['title'])] = p['pageimage']
        time.sleep(2)
    files = sorted(set(lead.values())); info = {}
    for i in range(0, len(files), 40):
        d = api({'action': 'query', 'titles': '|'.join('File:' + f for f in files[i:i + 40]), **IIP})
        q = d['query']; norm = {r['to']: r['from'] for r in q.get('normalized', [])}
        for p in q['pages'].values():
            if p.get('imageinfo'): info[norm.get(p['title'], p['title'])[5:]] = meta(p)
        time.sleep(2)
    out = []
    for t, th, y in PHOTOS:
        f = lead.get(t)
        if not f or f.replace(' ', '_') not in {k.replace(' ', '_') for k in info}: print('no image', t, f); continue
        m = next(v for k, v in info.items() if k.replace(' ', '_') == f.replace(' ', '_'))
        if f.lower().endswith(('.svg', '.png')) and 'map' in f.lower(): print('skip map', t, f); continue
        out.append({**m, 'th': th, 'y': y, 'art': t, 'w': 'https://en.wikipedia.org/wiki/' + t.replace(' ', '_')})
    return out

def posters():
    raw = json.load(open(RAW + 'posters_raw.json')); out = []
    for c, ps in raw.items():
        seen = set(); n = 0
        for p in sorted(ps, key=lambda p: p['title']):
            if p['title'] in seen or not p['title'].lower().endswith(('.jpg', '.jpeg', '.png', '.tif', '.tiff')): continue
            seen.add(p['title']); m = meta(p); m['c'] = c; m['y'] = year(m['d']) or year(m['f']) or year(m['desc'])
            if m['y'] and not 1936 <= m['y'] <= 1946: continue
            out.append(m); n += 1
    return out

if __name__ == '__main__':
    res = {'posters': posters(), 'photos': photos()}
    json.dump(res, open(os.path.join(HERE, 'society_commons.json'), 'w'), ensure_ascii=False, indent=0)
    print(len(res['posters']), 'posters', len(res['photos']), 'photos')
