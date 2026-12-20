"""Helper for b2_asia*.py data files (Asia-Pacific engagements for battles2.json)."""
import re, unicodedata

BATTLES = []  # this helper contributes no records


def slug(t):
    a = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', a.lower()).strip('-')


def R(out, t, s, e, la, lo, th, camp, w, kind, al, ax, cA, cX, strA, strX, losA, losX, res, sig, **k):
    """t = English Wikipedia title. al/ax space-separated codes; cA/cX ';'-separated."""
    n = k.pop('n', t)
    r = {'id': k.pop('id', slug(n)), 'n': n,
         'wiki': 'https://en.wikipedia.org/wiki/' + k.pop('wt', t).replace(' ', '_'),
         's': s, 'e': e, 'la': round(la, 2), 'lo': round(lo, 2), 'th': th, 'camp': camp,
         'w': w, 'kind': kind, 'allies': al.split(), 'axis': ax.split(),
         'cA': [x.strip() for x in cA.split(';') if x.strip()],
         'cX': [x.strip() for x in cX.split(';') if x.strip()]}
    if strA is not None: r['strA'] = strA
    if strX is not None: r['strX'] = strX
    for f in ('tanksA', 'tanksX', 'aircraftA', 'aircraftX', 'ships', 'civ'):
        if f in k: r[f] = k.pop(f)
    if losA: r['losA'] = losA
    if losX: r['losX'] = losX
    r['figs'] = [dict((kk, v) for kk, v in zip(('src', 'A', 'X', 'note'), f) if v is not None) for f in k.pop('figs', [])]
    r['res'] = res
    r['sig'] = sig
    if k.pop('turn', False): r['turn'] = True
    r['src'] = ['Wikipedia: ' + r['wiki'].rsplit('/', 1)[1].replace('_', ' ')] + k.pop('src', [])
    assert not k, (t, k)
    out.append(r)
