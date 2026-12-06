"""Venue catering category for the Jackson dashboard (RULES.md section 3 + Dec 6 2026 decisions).
Same rule as the venue dashboard's Catering tab: catering quoted on/after 2026-08-01, rooms not
Aperitivo-only, Grand Total x catering share (service charge and tax follow the catering), holds applied.
Venue weighting: Definite/Closed 100%, Tentative 90%, Prospect 12.5%, Lost excluded. By event date.
Double-count guard: drop any record that also exists in the Jackson portal (name + event date), and
Alira Foundation 14th Annual Gala (9/18/2026) by name.
Usage (from the repo root, REFRESH_DATE set): python3 jackson/pipeline/cater.py <jackson_export.csv> <out_dir>"""
import sys, os, json, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'pipeline'))
from common import load_all
import build as J
YEARS = J.YEARS; W = {'CLOSED': 1.0, 'DEFINITE': 1.0, 'TENTATIVE': 0.9, 'PROSPECT': 0.125}
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
h, rows = J.read(sys.argv[1]); I = {k: i for i, k in enumerate(h)}
jk = {(norm(x[I['Name']]), J.pdate(x[I['Date']])) for x in rows} | {(norm(x[0]), J.pdate(x[I['Date']])) for x in rows}
_, E, _ = load_all()
C = {v: {y: {k: [0.0] * 12 for k in ('wtd', 'gross', 'signed')} | {k: [0] * 12 for k in ('n_prospect', 'n_signed', 'n_lost')} for y in YEARS} for v in ('astorian', 'lt')}
excluded = []
for e in E:
    if e['bucket'] not in C or e['cat'] <= 0.005 or not e['ed'] or str(e['ed'].year) not in YEARS: continue
    if (norm(e['name']), e['ed']) in jk or e['name'].startswith('Alira Foundation 14th Annual Gala'):
        excluded.append((e['name'], e['raw']['Date'], round(e['cat'], 2))); continue
    b = C[e['bucket']][str(e['ed'].year)]; m = e['ed'].month - 1; st = e['status']
    if st == 'LOST': b['n_lost'][m] += 1; continue
    if st not in W: continue
    b['wtd'][m] += e['cat'] * W[st]; b['gross'][m] += e['cat']
    if st in ('CLOSED', 'DEFINITE'): b['signed'][m] += e['cat']; b['n_signed'][m] += 1
    else: b['n_prospect'][m] += 1
for v in C:
    for y in C[v]:
        for k in ('wtd', 'gross', 'signed'): C[v][y][k] = [round(x, 2) for x in C[v][y][k]]
json.dump(C, open(os.path.join(sys.argv[2], 'CATER.json'), 'w'))
print('excluded (double-count guard):', excluded)
for v in C:
    print(v, {y: round(sum(C[v][y]['wtd'])) for y in YEARS})
