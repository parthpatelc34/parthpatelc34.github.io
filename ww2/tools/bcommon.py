"""Helpers for battles data chunks. Each chunk appends records to D via B()."""
import re, unicodedata

D = []

def slug(t):
    a = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', a.lower()).strip('-')

def L(**k):
    return k

def B(t, s, e, ll, th, camp, w, kind, al, ax, cA, cX, st, los, res, sig, **k):
    """t = exact English Wikipedia title; ll=(lat,lon); st=(strA,strX) or None;
    los=(losA,losX) or None; al/ax/cA/cX are space / ';' separated strings."""
    wt = k.pop('wt', t)  # optional Wikipedia title when it differs from t (id stays slug(t))
    r = {'id': slug(t), 'n': k.pop('n', t),
         'wiki': 'https://en.wikipedia.org/wiki/' + wt.replace(' ', '_'),
         's': s, 'e': e}
    if k.get('dp'): r['dp'] = k.pop('dp')
    r.update(la=round(ll[0], 2), lo=round(ll[1], 2), th=th, camp=camp, w=w, kind=kind,
             allies=al.split(), axis=ax.split(),
             cA=[x.strip() for x in cA.split(';') if x.strip()],
             cX=[x.strip() for x in cX.split(';') if x.strip()])
    if st:
        if st[0] is not None: r['strA'] = st[0]
        if st[1] is not None: r['strX'] = st[1]
    for f in ('tanksA', 'tanksX', 'aircraftA', 'aircraftX', 'ships'):
        if f in k: r[f] = k.pop(f)
    if los:
        if los[0]: r['losA'] = los[0]
        if los[1]: r['losX'] = los[1]
    if 'civ' in k: r['civ'] = k.pop('civ')
    figs = k.pop('figs', None)
    r['figs'] = [dict(zip(('src', 'A', 'X', 'note'), f)) for f in figs] if figs else []
    for f in r['figs']:
        for kk in ('A', 'X', 'note'):
            if f.get(kk) is None: f.pop(kk, None)
    r['res'] = res
    r['sig'] = sig
    if k.pop('turn', False): r['turn'] = True
    if 'note' in k: r['note'] = k.pop('note')
    r['src'] = ['Wikipedia: ' + wt] + k.pop('src', [])
    assert not k, (t, k)
    D.append(r)
