#!/usr/bin/env python3
"""Write OR_S1V1.xlsx (one sheet per CSV). Run with the scratchpad venv python (openpyxl)."""
import csv, json, glob, os
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
BASE = '/Users/parthp/Downloads/OR_S1V1'
man = json.load(open(BASE + '/work/build/build_manifest.json'))
wb = Workbook(); wb.remove(wb.active)
names = list(man['columns'].keys())
for t in names:
    ws = wb.create_sheet(t[:31])
    with open(f'{BASE}/csv/{t}.csv', encoding='utf-8') as f:
        rd = csv.reader(f)
        for i, row in enumerate(rd):
            if i: row = [int(v) if v.lstrip('-').isdigit() and len(v) < 15 and not v.startswith('0') or v == '0' else (float(v) if v.replace('.', '', 1).lstrip('-').isdigit() and v.count('.') == 1 else v) for v in row]
            ws.append(row)
    ws.freeze_panes = 'A2'; ws.auto_filter.ref = ws.dimensions
    for j, c in enumerate(ws[1], 1):
        ws.column_dimensions[get_column_letter(j)].width = min(45, max(10, len(str(c.value)) + 2))
ws = wb.create_sheet('unresolved_refs')
for row in csv.reader(open(BASE + '/reports/unresolved_refs.csv', encoding='utf-8')): ws.append(row)
wb.save(BASE + '/OR_S1V1.xlsx'); print('sheets', len(wb.sheetnames))
