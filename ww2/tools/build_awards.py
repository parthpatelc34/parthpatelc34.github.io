"""Build data/awards.json from the Wikidata pulls made by fetch_awards.py.
usage: python3 tools/build_awards.py RAWDIR
Join to people: a recipient's person-page id is slug(w) (w = enwiki title), the same id
loadPeople() gives wpeople entries via wikiSlug(wiki); q matches wpeople[].q."""
import json, os, re, sys, unicodedata
from fetch_awards import AWARDS

CT = {'SUN': 'Q15180 Q34266 Q159 Q2184 Q133356 Q212 Q184 Q232 Q211 Q37 Q191 Q211 Q227 Q399 Q265 Q813 Q863 Q874 Q230',
      'POL': 'Q36 Q207272 Q211274', 'USA': 'Q30', 'GBR': 'Q145 Q174193 Q161885', 'IND': 'Q668 Q129286',
      'DEU': 'Q183 Q1206012 Q7318 Q43287 Q41304 Q713750 Q16957', 'AUT': 'Q40 Q28513', 'ITA': 'Q38 Q172579',
      'JPN': 'Q17 Q188712', 'FRA': 'Q142', 'CAN': 'Q16', 'AUS': 'Q408', 'NZL': 'Q664', 'ZAF': 'Q258 Q193619',
      'IRL': 'Q27', 'CSK': 'Q33946', 'NLD': 'Q55', 'BEL': 'Q31', 'NOR': 'Q20', 'DNK': 'Q35', 'GRC': 'Q41',
      'YUG': 'Q36704 Q83286', 'HUN': 'Q28', 'ROU': 'Q218', 'FIN': 'Q33', 'CHN': 'Q148 Q13426199', 'ESP': 'Q29'}
QC = {q: c for c, qs in CT.items() for q in qs.split()}


def slug(s):
    s = unicodedata.normalize('NFD', s); s = re.sub(r'[\u0300-\u036f]', '', s).lower()
    return re.sub(r'^-|-$', '', re.sub(r'[^a-z0-9]+', '-', s))


def val(b, k): return b[k]['value'] if k in b else None


def main(raw):
    awards, rec = [], []
    for aid, qs, n, c, grade in AWARDS:
        awards.append({k: v for k, v in dict(id=aid, q=qs[0], n=n, c=c, grade=grade).items() if v is not None})
        P = {}
        for b in json.load(open(os.path.join(raw, 'rec', aid + '.json'))):
            q = val(b, 'p').rsplit('/', 1)[1]
            p = P.setdefault(q, dict(n=val(b, 'pLabel'), w=None, ds=set(), born=None, cs=set(), br=set(), ww2=0, ll=None))
            if b.get('art'): p['w'] = re.sub(r'_', ' ', __import__('urllib.parse').parse.unquote(val(b, 'art').split('/wiki/')[1]))
            if b.get('d'): p['ds'].add(val(b, 'd')[:10])
            if b.get('born'): p['born'] = val(b, 'born')[:4]
            if b.get('ctry'): p['cs'].add(val(b, 'ctry').rsplit('/', 1)[1])
            if b.get('brLabel'): p['br'].add(val(b, 'brLabel'))
            if b.get('ww2'): p['ww2'] = 1
            if b.get('lat') and not p['ll']: p['ll'] = [round(float(val(b, 'lat')), 3), round(float(val(b, 'lon')), 3)]
        kept = 0
        for q, p in P.items():
            if re.fullmatch(r'Q\d+', p['n'] or ''): continue          # no English label
            war = sorted(d for d in p['ds'] if '1937' <= d[:4] <= '1946')
            by = int(p['born']) if p['born'] and p['born'].lstrip('-').isdigit() else None
            if p['ds'] and not war: continue                          # dated, but not in the war
            if not war:
                if aid.startswith('rk'): pass                         # Knight's Cross existed only 1939-45
                elif p['ww2']: pass
                elif by and 1901 <= by <= 1928: pass
                else: continue
            cs = [QC[x] for x in p['cs'] if x in QC]
            r = dict(q=q, n=p['n'], a=aid)
            if p['w']: r['w'] = p['w']
            if war: r['d'] = war[0]
            if cs: r['c'] = c if c in cs else sorted(cs)[0]
            if p['br']: r['br'] = sorted(p['br'])[0]
            if p['ll']: r['ll'] = p['ll']
            rec.append(r); kept += 1
        print(aid, len(P), '->', kept)
    # validate
    ids = {a['id'] for a in awards}
    for r in rec:
        assert r['a'] in ids and re.fullmatch(r'Q\d+', r['q']) and r['n']
        assert 'd' not in r or re.fullmatch(r'19(3[7-9]|4[0-6])-\d\d-\d\d', r['d'])
    rec.sort(key=lambda r: (r['a'], r['n']))
    out = dict(src='Wikidata (P166 award received, with P585 point in time where given), fetched Dec 2026', v=1, awards=awards, rec=rec)
    json.dump(out, open(os.path.join(os.path.dirname(__file__), '..', 'data', 'awards.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
    wp = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', 'wpeople.json')))
    wq = {p['q'] for p in wp}
    print('records', len(rec), 'people', len({r['q'] for r in rec}), 'in wpeople', len({r['q'] for r in rec if r['q'] in wq}))


if __name__ == '__main__':
    main(sys.argv[1])
