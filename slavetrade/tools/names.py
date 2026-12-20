"""Build data/names.json from the SlaveVoyages African Names Database (AfricanNamesDatabase.csv).

Usage: python -I tools/names.py path/to/AfricanNamesDatabase.csv
Output is grouped by voyage, column-oriented to keep it small:
  {"sex": [...labels], "orig": [...origin labels], "voy": {id: {"s": source, "y": year, "sh": ship, "at": place landed, "p": [[name, age, sex, orig, height], ...]}}}
age/height are null when missing; orig is -1 when no origin was recorded.
"""
import csv, json, sys, os

SEX = ['Man', 'Woman', 'Boy', 'Girl', 'Male', 'Female', '']

def num(s):
    try:
        f = float(s)
        return int(f) if f == int(f) else f
    except (TypeError, ValueError):
        return None

def main(path):
    orig, oi, voy = [], {}, {}
    with open(path, encoding='utf-8-sig', newline='') as fh:
        for r in csv.DictReader(fh):
            vid = num(r.get('voyageId'))
            name = (r.get('name') or '').strip()
            if vid is None or not name:
                continue
            o = (r.get('country') or '').strip()
            if o and o not in oi:
                oi[o] = len(orig); orig.append(o)
            sx = (r.get('sexage') or '').strip()
            d = voy.setdefault(str(vid), {'s': (r.get('source') or '').strip(), 'y': num(r.get('datearr')),
                                          'sh': (r.get('shipname') or '').strip(), 'at': (r.get('majselpt') or '').strip(), 'p': []})
            d['p'].append([name, num(r.get('age')), SEX.index(sx) if sx in SEX else 6,
                           oi[o] if o else -1, num(r.get('height'))])
    out = os.path.join(os.path.dirname(__file__), '..', 'data', 'names.json')
    with open(out, 'w', encoding='utf-8') as fh:
        json.dump({'sex': SEX, 'orig': orig, 'voy': voy}, fh, ensure_ascii=False, separators=(',', ':'))
    print(sum(len(v['p']) for v in voy.values()), 'people,', len(voy), 'voyages,', len(orig), 'origins')

if __name__ == '__main__':
    main(sys.argv[1])
