"""Validate casualties_fetched.py, aces_fetched.py and casualties_extra.py; write ../data/casualties.json and ../data/aces.json.
Refresh the fetched modules with: python3 tools/fetch_casualties.py RAWDIR --fetch"""
import json, os, re, sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import casualties_fetched, aces_fetched, casualties_extra as X  # noqa

DATA = os.path.join(HERE, '..', 'data')
CODES = {c['c'] for c in json.load(open(os.path.join(DATA, 'countries.json')))}
ERR = []


def chk(ok, msg):
    if not ok: ERR.append(msg)


def num(v):
    return isinstance(v, int) or (isinstance(v, list) and len(v) == 2 and all(isinstance(x, int) for x in v) and v[0] <= v[1])


def casualties():
    F = casualties_fetched.DATA
    byYear = [{**r, 'v': 1} for r in F['byYear']]
    byFront = [{**r, 'v': 1} for r in F['byFront']]
    monthly = [{k: v for k, v in r.items() if k != 'v1'} | {'v1': 1} for r in F['monthly']]
    branch = [{**r, 'v': 1} for r in F['branch']]
    cities = [{'n': n, 'c': c, 'la': la, 'lo': lo, 'dead': dead, 'cause': cause, 'd': d, 'src': src, 'v': v, 'wiki': X.W + w}
              for n, c, la, lo, dead, cause, d, src, v, w in X.CITIES]
    for r in byYear: chk(r['c'] in CODES and 1937 <= r['y'] <= 1947 and isinstance(r['mil'], int) and r['src'], f'byYear {r}')
    for r in byFront: chk(r['c'] in CODES and r['front'] and isinstance(r['mil'], int) and r['src'], f'byFront {r}')
    for r in monthly: chk(r['c'] in CODES and re.match(r'^19(39|4\d)-(0[1-9]|1[0-2])$', r['m']) and isinstance(r['v'], int) and r['kind'], f'monthly {r}')
    for r in cities:
        chk(r['c'] in CODES and -45 < r['la'] < 70 and -10 < r['lo'] < 150 and num(r['dead']) and re.match(r'^19\d\d-\d\d-\d\d$', r['d'])
            and r['cause'] in ('bombing', 'siege', 'massacre', 'battle', 'atomic') and r['src'], f'city {r["n"]}')
    chk(len({r['n'] for r in cities}) == len(cities), 'duplicate city')
    # The quarterly Soviet sum should match Krivosheev's 11.29 million operational losses (incl. Far East)
    chk(abs(sum(r['mil'] for r in byYear if r['c'] == 'SUN') - 11273027) < 5, 'Soviet quarterly sum')
    return {'byYear': byYear, 'byFront': byFront, 'monthly': monthly, 'cities': cities, 'branch': branch}


def aces():
    A = [dict(r) for r in aces_fetched.ACES]
    have = {r['n'] for r in A}
    # The Polish list includes Polish-Americans who flew for the USAAF: keep them under the United States.
    usa = {r['n'] for r in A if r['c'] == 'USA'}
    A = [r for r in A if not (r['c'] == 'POL' and (r['n'] in usa or r['n'].replace('Stanley ', 'S. ') in usa or 'Gabreski' in r['n']))]
    for n, c, k, unit, ac, fate in X.EXTRA_ACES:
        if n in have and c != 'FRA':
            for r in A:
                if r['n'] == n: r['ac'] = r.get('ac') or ac
            continue
        A.append({'n': n, 'c': c, 'kills': k, 'unit': unit, 'ac': ac, 'fate': fate, 'w': n, 'v': 0, 'src': X.EXTRA_SRC})
    for r in A:
        r['ac'] = r.get('ac') or X.AC.get(r['n'])
        if r['kills'] == int(r['kills']): r['kills'] = int(r['kills'])
    # Keep the top 60 of each nation and everyone with 15 or more.
    by = {}
    for r in sorted(A, key=lambda r: -r['kills']): by.setdefault(r['c'], []).append(r)
    keep = [r for c, rs in by.items() for i, r in enumerate(rs) if i < 60 or r['kills'] >= 15]
    for r in keep:
        chk(r['c'] in CODES and r['n'] and 1 <= r['kills'] <= 400 and r['src'], f'ace {r}')
    out = [{k: r.get(k) for k in ('n', 'c', 'kills', 'unit', 'ac', 'fate', 'w', 'v', 'src') if r.get(k) not in (None, '')} for r in sorted(keep, key=lambda r: -r['kills'])]
    strength = [{'c': c, 'y': y, 'v': v, 'kind': k, 'src': s, 'ok': ok} for c, y, v, k, s, ok in X.STRENGTH]
    losses = [{'c': c, 'y': y, 'v': v, 'src': s, 'ok': ok} for c, y, v, s, ok in X.LOSSES]
    return {'aces': out, 'strength': strength, 'losses': losses}


if __name__ == '__main__':
    C, A = casualties(), aces()
    if ERR:
        print('\n'.join(ERR[:40])); sys.exit(1)
    for name, d in (('casualties', C), ('aces', A)):
        with open(os.path.join(DATA, name + '.json'), 'w') as f: json.dump(d, f, ensure_ascii=False, separators=(',', ':'))
    print({k: len(v) for k, v in C.items()}, {k: len(v) for k, v in A.items()})
    print(Counter(r['c'] for r in A['aces']), 'verified aces', sum(r['v'] for r in A['aces']))
    print('cities verified', sum(r['v'] for r in C['cities']), '/', len(C['cities']))
