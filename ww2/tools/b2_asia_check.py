"""Self-check for b2_asia*.py files. Run: python3 b2_asia_check.py"""
import json, re, importlib, glob, os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
old = {b['id'] for b in json.load(open(os.path.join(here, '..', 'data', 'battles.json')))}
REQ = ['id', 'n', 'wiki', 's', 'e', 'la', 'lo', 'th', 'camp', 'w', 'kind', 'allies', 'axis', 'cA', 'cX', 'res', 'sig', 'figs']
KINDS = {'battle', 'operation', 'siege', 'naval', 'air', 'amphibious', 'bombing', 'uprising'}
CODES = {'ALB','AUS','BEL','BGR','BRA','CAN','CHN','CSK','DEU','FIN','FRA','GBR','GRC','HUN','IND','ITA','JPN','MEX','MNG','MNK','NLD','NOR','NZL','PHL','POL','ROU','SUN','THA','USA','VFR','YUG','ZAF'}
seen, errs, n = set(), [], 0
for f in sorted(glob.glob(os.path.join(here, 'b2_asia*.py'))):
    mod = os.path.basename(f)[:-3]
    if mod == 'b2_asia_check': continue
    for b in importlib.import_module(mod).BATTLES:
        n += 1; i = b.get('id')
        e = lambda m: errs.append(f'{mod}:{i}: {m}')
        for k in REQ:
            if k not in b or b[k] in ('', None): e('missing ' + k)
        if i in old: e('id exists in battles.json')
        if i in seen: e('duplicate id')
        seen.add(i)
        if not re.fullmatch(r'[a-z0-9-]+', i or '') or len(i) > 70: e('bad id')
        if re.search(r'[?:]', b['n'] + b['wiki'].split('/wiki/')[1]): e('odd title ' + b['n'])
        if not (re.fullmatch(r'19\d\d-\d\d-\d\d', b['s']) and re.fullmatch(r'19\d\d-\d\d-\d\d', b['e'])) or b['s'] > b['e']: e('dates')
        if not ('1931' <= b['s'] <= '1945-12-31'): e('date range')
        if not (-60 <= b['la'] <= 70 and -180 <= b['lo'] <= 180) or (b['la'] == 0 and b['lo'] == 0): e('coords')
        if b['kind'] not in KINDS: e('kind')
        if b['w'] not in ('A', 'X', 'I'): e('w')
        if b['th'] not in 'CBPWEMAG': e('th')
        for c in b['allies'] + b['axis']:
            if c not in CODES: e('code ' + c)
        if len(b['sig']) < 60: e('sig short')
print(n, 'records;', len(errs), 'errors'); print('\n'.join(errs))
