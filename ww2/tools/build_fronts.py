"""Build data/fronts.json and data/oob.json. Run: python3 tools/build_fronts.py"""
import json, math, os, re, sys, datetime as dt
sys.path.insert(0, os.path.dirname(__file__))
from fronts_extra import FINLAND, PACIFIC
from oob_data import SIDES, PARENTS
R = os.path.join(os.path.dirname(__file__), '..')
J = lambda p: json.load(open(os.path.join(R, p)))
def dump(p, o): s = json.dumps(o, separators=(',', ':'), ensure_ascii=False); open(os.path.join(R, p), 'w').write(s); print(p, len(s))

def resample(pts, n):
    if len(pts) < 2: return pts
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; L = sum(seg) or 1; out = []
    for k in range(n):
        tgt = L * k / (n - 1); acc = 0
        for i, s in enumerate(seg):
            if acc + s >= tgt or i == len(seg) - 1:
                f = 0 if s == 0 else min(1, (tgt - acc) / s); a, b = pts[i], pts[i + 1]
                out.append([round(a[0] + (b[0] - a[0]) * f, 2), round(a[1] + (b[1] - a[1]) * f, 2)]); break
            acc += s
    return out
D = lambda s: dt.date.fromisoformat(s)
def frames(key, th, keys, n, step, stop=None):
    """keys: [(date, pts)] -> keyframes resampled to n points + interpolated frames every `step` days."""
    K = [(D(d), resample(p, n)) for d, p in keys]; out = []
    for (da, pa), (db, pb) in zip(K, K[1:] + [(None, None)]):
        out.append({'d': da.isoformat(), 'th': th, 'k': key, 'pts': pa, 'v': 0})
        if db is None: continue
        gap = (db - da).days; still = pa == pb; st = 30 if still else step
        m = 1
        while m * st < gap - 3:
            f = m * st / gap; out.append({'d': (da + dt.timedelta(days=m * st)).isoformat(), 'th': th, 'k': key, 'pts': [[round(a[0] + (b[0] - a[0]) * f, 2), round(a[1] + (b[1] - a[1]) * f, 2)] for a, b in zip(pa, pb)], 'v': 0, 'i': 1}); m += 1
    return out

C = J('data/control.json')['fronts']
k = lambda lst: [(f['d'], f['line']) for f in lst]
nafr = [(d, p if len(p) > 2 else [p[0], [(p[0][0] + p[1][0]) / 2 + .05, (p[0][1] + p[1][1]) / 2], p[1]]) for d, p in k(C['nafrica'])]
L = []
L += frames('east', 'E', k(C['eastern']), 36, 14)
L += frames('finland', 'E', FINLAND, 14, 14)
L += frames('west', 'W', k(C['west']), 24, 14)
L += frames('italy', 'M', k(C['italy']), 12, 14)
L += frames('nafrica', 'M', nafr, 10, 14)
L += frames('china', 'C', k(C['china']), 16, 30)
L += frames('burma', 'B', k(C['burma']), 10, 30)
L += frames('pacific', 'P', PACIFIC, 20, 30)
for l in L:
    assert l['th'] in 'EWMPCB' and 10 <= len(l['pts']) <= 40, (l['k'], l['d'], len(l['pts']))
    for lo, la in l['pts']: assert -180 <= lo <= 200 and -50 <= la <= 75
L.sort(key=lambda l: (l['k'], l['d']))
dump('data/fronts.json', {'note': 'Approximate front lines, hand-digitised from standard campaign atlases and memory (v:0). Frames with i:1 are linear interpolations between key dates. k = line id within a theatre.',
  'src': ['USMA West Point Atlas for the Second World War', 'Keegan (ed.), Times Atlas of the Second World War', 'Glantz & House, When Titans Clashed', 'Wikipedia campaign maps'], 'lines': L})
print(len(L), 'lines,', sum(1 for l in L if not l.get('i')), 'key frames')

# ---- order of battle
norm = lambda s: re.sub(r'[^a-z0-9]+', ' ', s.lower().replace('(headquarters)', '')).strip()
units = J('data/units.json'); UQ = {}
for u in units: UQ.setdefault(norm(u['n']), []).append(u)
US, UK, DE, SU, JP = 'United States', 'United Kingdom', 'Nazi Germany', 'Soviet Union', 'Japan'
CTRY = {'east': ({SU, 'Poland'}, {DE, 'Romania'}), 'us': ({US}, {JP}), 'west': ({US, UK, 'Canada', 'British Raj', 'Poland', 'New Zealand', 'Australia', 'France'}, {DE, 'Italy'})}
BC = {b: CTRY['east'] for b in ('battle-of-berlin', 'battle-of-stalingrad', 'battle-of-kursk', 'battle-of-moscow', 'operation-bagration')}
BC.update({b: CTRY['us'] for b in ('battle-of-midway', 'battle-of-iwo-jima', 'battle-of-leyte-gulf', 'attack-on-pearl-harbor', 'battle-of-tarawa', 'battle-of-okinawa')})
PRE = {'us': {US}, 'british': {UK}, 'german': {DE}, 'soviet': {SU}, 'japanese': {JP}, 'french': {'France', 'French Third Republic'}, 'polish': {'Poland'}, 'romanian': {'Romania'}, 'italian': {'Italy', 'Kingdom of Italy'}, 'canadian': {'Canada'}}
forces = J('data/moves.json')['forces']; FI = {}
for f in forces: FI.setdefault(norm(re.sub(r'\(\d{4}\)', '', f['n'])), []).append(f)
people = {p['n'] for p in J('data/wpeople.json')}
side_c = {'A': 'Allies', 'X': 'Axis'}
def match_unit(n, bid, sd):
    b = norm(re.sub(r'\(.*?\)', '', n)); w0 = b.split(' ')[0]
    want = PRE.get(w0) or BC.get(bid, CTRY['west'])[sd == 'X']
    if w0 in PRE: b = b[len(w0) + 1:]
    if re.search(r'\((Wessex|Highland|Northumbrian|Guards|Lowland|West Riding|London)', n): want = {UK}
    if 'ss' in b.split() or 'panzer' in b.split() or 'volksgrenadier' in b: want = want | {DE}
    for u in UQ.get(b, []):
        if set(u.get('c') or []) & want: return u['id']
def match_force(n, side, d):
    b = norm(re.sub(r'\(.*?\)', '', n))
    for c in [b] + [b.replace(w, '').strip() for w in ('german ', 'us ', 'soviet ', 'japanese ')]:
        for f in FI.get(c, []):
            if f['side'] == side and f['st'] and f['st'][0]['d'] <= d <= f['st'][-1]['d'] + 'z': return f['id']
OOB = {}; nu = nq = nf = 0
for x in J('data/tactical/index.json'):
    T = J(f"data/tactical/{x['id']}.json"); S = SIDES[x['id']]; par = PARENTS.get(x['id'], {}); ids = {u['id'] for u in T['units']}; d = T['start'][:10]
    sides = []
    for sd in 'AX':
        cm, st = S[sd]; us = []
        for u in T['units']:
            if u['side'] != sd: continue
            r = {'id': u['id'], 'n': u['n'], 'kind': u['kind']}
            if u.get('cmd'): r['cmd'] = u['cmd']
            if par.get(u['id']) in ids: r['parent'] = par[u['id']]
            q = match_unit(u['n'], x['id'], sd); f = match_force(u['n'], sd, d)
            if q: r['uq'] = q; nq += 1
            if f: r['fid'] = f; nf += 1
            us.append(r); nu += 1
        sides.append({'side': sd, 'name': side_c[sd], 'cmdr': cm, 'cmdrIn': cm in people, 'str': st, 'units': us})
    OOB[x['id']] = {'sides': sides, 'src': S['src'] + '; unit list from this site\'s battle map', 'v': 0}
dump('data/oob.json', OOB); print(len(OOB), 'battles', nu, 'units', nq, 'unit QIDs', nf, 'force ids')
