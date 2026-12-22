#!/usr/bin/env python3
"""Regenerate OR_S1V1.sqlite from csv/*.csv, reusing the DDL of the existing database (tables, PK/FK, junction tables).
Use after qa_fixes.py so CSV-level fixes propagate. Then run build_xlsx.py."""
import csv, sqlite3, os, re, json, shutil
BASE = '/Users/parthp/Downloads/OR_S1V1'
DB = BASE + '/OR_S1V1.sqlite'
old = sqlite3.connect(DB)
ddl = old.execute("SELECT type,name,sql FROM sqlite_master WHERE sql IS NOT NULL AND name NOT LIKE 'sqlite_%' ORDER BY type DESC").fetchall()
info = {n: [(c[1], c[2]) for c in old.execute(f'PRAGMA table_info("{n}")')] for t, n, s in ddl if t == 'table'}
old.close()
tmp = DB + '.new'
if os.path.exists(tmp): os.remove(tmp)
con = sqlite3.connect(tmp)
for t, n, s in ddl:
    if t == 'table': con.execute(s)
def conv(v, typ):
    if v == '' or v is None: return None
    if typ == 'INTEGER':
        if v in ('True', 'False'): return int(v == 'True')
        try: return int(v)
        except ValueError:
            try: return int(float(v)) if float(v).is_integer() else float(v)
            except ValueError: return v
    if typ == 'REAL':
        try: return float(v)
        except ValueError: return v
    return v
counts = {}
for n, cols in info.items():
    if '__' in n: continue
    path = f'{BASE}/csv/{n}.csv'
    if not os.path.exists(path): continue
    rows = list(csv.DictReader(open(path, encoding='utf-8')))
    con.executemany(f'INSERT INTO "{n}" VALUES ({",".join("?" * len(cols))})',
                    [[conv(r.get(c, ''), typ) for c, typ in cols] for r in rows])
    counts[n] = len(rows)
# junction tables  <table>__<col>  (pk, item, seq)
for n, cols in info.items():
    if '__' not in n: continue
    t, c = n.split('__', 1)
    rows = list(csv.DictReader(open(f'{BASE}/csv/{t}.csv', encoding='utf-8')))
    pk = cols[0][0]
    rr = []
    for r in rows:
        for i, x in enumerate([x for x in (r.get(c) or '').split(';') if x.strip()], 1): rr.append((r[pk], x.strip(), i))
    con.executemany(f'INSERT INTO "{n}" VALUES (?,?,?)', rr)
    counts[n] = len(rr)
for t, n, s in ddl:
    if t == 'index': con.execute(s)
con.commit()
viol = con.execute('PRAGMA foreign_key_check').fetchall()
con.close()
shutil.move(tmp, DB)
man = json.load(open(BASE + '/work/build/build_manifest.json'))
for k, v in counts.items():
    if '__' not in k: man['counts'][k] = v
man['fk_violations'] = len(viol)
json.dump(man, open(BASE + '/work/build/build_manifest.json', 'w'), indent=1)
print('FK violations', len(viol), viol[:5]); print(counts)
