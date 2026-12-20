"""Merge moves_europe*.py and moves_asia*.py into data/moves.json.

Each data module defines FORCES = [dict, ...]. A force may give
  st  as a list of {d, la, lo, note?} dicts, or as a multi-line string
      "YYYY-MM-DD lat lon note..." (one stop per line), and
  cmd as a list of {n, a, b} dicts, or as a string "Name a b; Name a b".
"""
import glob, importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'data', 'moves.json')
KINDS = {"army group", "front", "army", "corps", "fleet", "task force", "air fleet", "division"}
DATE = re.compile(r'^\d{4}-\d{2}-\d{2}$')


def load(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return getattr(m, 'FORCES', [])


def parse_st(st):
    if not isinstance(st, str):
        return st
    out = []
    for line in st.strip().splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        p = line.split(None, 3)
        s = {"d": p[0], "la": round(float(p[1]), 2), "lo": round(float(p[2]), 2)}
        if len(p) > 3:
            s["note"] = p[3].strip()
        out.append(s)
    return out


def parse_cmd(cmd):
    if not isinstance(cmd, str):
        return cmd or []
    out = []
    for part in cmd.split(';'):
        p = part.split()
        if not p:
            continue
        if len(p) >= 3 and DATE.match(p[-1]) and DATE.match(p[-2]):
            out.append({"n": ' '.join(p[:-2]), "a": p[-2], "b": p[-1]})
        else:
            out.append({"n": ' '.join(p)})
    return out


def plausible(la, lo, kind, region):
    if not (-60 <= la <= 80 and -180 <= lo <= 180):
        return False
    if region == 'europe':
        return -15 <= la <= 80 and -45 <= lo <= 62
    return True


def main():
    files = sorted(glob.glob(os.path.join(HERE, 'moves_europe*.py'))) + \
        sorted(glob.glob(os.path.join(HERE, 'moves_asia*.py'))) + \
        sorted(glob.glob(os.path.join(HERE, 'moves_corps*.py')))
    forces, ids, errs = [], set(), []
    for f in files:
        b = os.path.basename(f)
        region = 'europe' if 'europe' in b else ('world' if 'corps' in b else 'asia')
        for F in load(f):
            F = dict(F)
            F['st'] = parse_st(F.get('st', []))
            F['cmd'] = parse_cmd(F.get('cmd', []))
            fid = F.get('id')
            tag = f"{os.path.basename(f)}:{fid}"
            if not fid or fid in ids:
                errs.append(f"{tag}: missing/duplicate id")
            ids.add(fid)
            if F.get('side') not in ('A', 'X'):
                errs.append(f"{tag}: bad side {F.get('side')}")
            if F.get('kind') not in KINDS:
                errs.append(f"{tag}: bad kind {F.get('kind')}")
            if not F.get('c') or not F.get('n'):
                errs.append(f"{tag}: missing c/n")
            prev = ''
            for s in F['st']:
                if not DATE.match(s['d']):
                    errs.append(f"{tag}: bad date {s['d']}")
                if s['d'] < prev:
                    errs.append(f"{tag}: dates unsorted at {s['d']}")
                prev = s['d']
                if not plausible(s['la'], s['lo'], F.get('kind'), region):
                    errs.append(f"{tag}: implausible coords {s}")
            if len(F['st']) < 2:
                errs.append(f"{tag}: too few stops")
            F.setdefault('src', [])
            forces.append(F)
    for F in forces:
        if F.get('parent') and F['parent'] not in ids:
            errs.append(f"{F['id']}: unknown parent {F['parent']}")
    if errs:
        print('\n'.join(errs))
        sys.exit(1)
    with open(OUT, 'w') as fh:
        json.dump({"forces": forces}, fh, ensure_ascii=False, separators=(',', ':'))
    n_st = sum(len(F['st']) for F in forces)
    print(f"{len(files)} files, {len(forces)} forces, {n_st} stops -> {OUT}")


if __name__ == '__main__':
    main()
