"""COO catering billing workbook (jackson/RULES.md section 8): signed (Definite/Closed) catering on combined
venue proposals, to bill each venue and transfer to Jackson the day before the event. Gross, not weighted.
Same rows as cater.py (Aug 1 2026 cutoff, Aperitivo-only exempt, holds applied, Alira and Jackson-portal
matches excluded). Usage (repo root, REFRESH_DATE set): python3 jackson/pipeline/billing.py <jackson export> <out.xlsx>"""
import sys, os, re
from datetime import timedelta
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'pipeline'))
from common import load_all
import config, build as J
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
h, rows = J.read(sys.argv[1]); I = {k: i for i, k in enumerate(h)}
jk = {(norm(x[I['Name']]), J.pdate(x[I['Date']])) for x in rows} | {(norm(x[0]), J.pdate(x[I['Date']])) for x in rows}
_, E, _ = load_all()
VN = {'astorian': 'The Astorian', 'lt': 'Le Tesserae'}
R = []
for e in E:
    if e['bucket'] not in VN or e['cat'] <= 0.005 or not e['ed'] or e['status'] not in ('DEFINITE', 'CLOSED'): continue
    if (norm(e['name']), e['ed']) in jk or e['name'].startswith('Alira Foundation 14th Annual Gala'): continue
    R.append((e['ed'] - timedelta(days=1), e['ed'], e['ed'].strftime('%Y-%m'), VN[e['bucket']], e['name'], e['status'].title(),
              round(e['cat_raw'], 2), round(e['cat'] - e['cat_raw'], 2)))
R.sort()
F = lambda **k: Font(name='Arial', **k)
wb = Workbook(); ws = wb.active; ws.title = 'Billing Schedule'
asof = config.SNAP_LABEL
ws['A1'] = 'Jackson & Company — Catering Billing Schedule'; ws['A1'].font = F(bold=True, size=14)
ws['A2'] = f'Committed catering (definite and closed only) to bill the venues and transfer to Jackson. As of {asof} (catering from this week’s venue exports).'
ws['A3'] = 'Cash moves to Jackson the day before each event. Amounts are each proposal’s catering plus its pro-rata service charge and tax. Tentatives and prospects are excluded until they firm up.'
hdr = ['Cash moves', 'Event date', 'Month', 'Venue', 'Event', 'Status', 'Catering', 'Service & tax', 'Total to Jackson']
for c, v in enumerate(hdr, 1):
    x = ws.cell(5, c, v); x.font = F(bold=True); x.fill = PatternFill('solid', fgColor='D9E2F3')
r0 = 6
for i, row in enumerate(R):
    r = r0 + i
    for c, v in enumerate(row, 1):
        x = ws.cell(r, c, v); x.font = F()
        if c <= 2: x.number_format = 'mm/dd/yyyy'
        if c >= 7: x.number_format = '$#,##0.00'
    x = ws.cell(r, 9, f'=G{r}+H{r}'); x.font = F(); x.number_format = '$#,##0.00'
last = r0 + len(R) - 1; t = last + 1
ws.cell(t, 5, 'Total to bill').font = F(bold=True)
for c in 'GHI':
    x = ws[f'{c}{t}']; x.value = f'=SUM({c}{r0}:{c}{last})'; x.font = F(bold=True); x.number_format = '$#,##0.00'
for col, w in zip('ABCDEFGHI', (12, 12, 9, 14, 46, 10, 13, 13, 16)): ws.column_dimensions[col].width = w
ws2 = wb.create_sheet('Monthly Summary')
ws2['A1'] = 'Monthly Summary — Total to Jackson by month and venue'; ws2['A1'].font = F(bold=True, size=14)
ws2['A2'] = 'Committed catering only (definite / closed).'; ws2['A2'].font = F()
for c, v in enumerate(['Month', 'The Astorian', 'Le Tesserae', 'Month total'], 1):
    x = ws2.cell(4, c, v); x.font = F(bold=True); x.fill = PatternFill('solid', fgColor='D9E2F3')
months = sorted({row[2] for row in R})
for i, m in enumerate(months):
    r = 5 + i; ws2.cell(r, 1, m).font = F()
    for c, v in ((2, 'The Astorian'), (3, 'Le Tesserae')):
        x = ws2.cell(r, c, f"=SUMIFS('Billing Schedule'!$I${r0}:$I${last},'Billing Schedule'!$C${r0}:$C${last},$A{r},'Billing Schedule'!$D${r0}:$D${last},\"{v}\")")
        x.font = F(); x.number_format = '$#,##0.00'
    x = ws2.cell(r, 4, f'=B{r}+C{r}'); x.font = F(); x.number_format = '$#,##0.00'
tr = 5 + len(months); ws2.cell(tr, 1, 'Total').font = F(bold=True)
for c in 'BCD':
    x = ws2[f'{c}{tr}']; x.value = f'=SUM({c}5:{c}{tr - 1})'; x.font = F(bold=True); x.number_format = '$#,##0.00'
for col, w in zip('ABCD', (12, 16, 16, 16)): ws2.column_dimensions[col].width = w
ws3 = wb.create_sheet('Notes & Method'); ws3.column_dimensions['A'].width = 120
notes = ['Jackson & Company — Catering Billing Report: notes',
         'Committed events only (Definite or Closed). Tentatives and prospects are excluded until they firm up.',
         'Catering plus each proposal’s pro-rata service charge and tax. Total to Jackson = Catering + Service & tax.',
         f'Catering is refreshed every week from the venue events exports (this edition: {asof}).',
         'Which catering is Jackson’s: quoted on or after August 1, 2026, rooms not Aperitivo-only (same rule as the venue dashboard).',
         'Signed contracts only: records holding stacked proposals (Catapult 2027, Becca & Chad’s, Charlene & Jeffrey) are billed at the signed contract.',
         'Service fee basis to confirm with finance: the proposals’ service + tax averages ~21% on the catering. A flat 20% service',
         'plus 8.25% tax would be ~30%. This report uses the actual proposal amounts; confirm the intended basis before billing.',
         'Excludes the Alira Foundation 14th Annual Gala (already in the Jackson portal), any event that also has a Jackson portal record, and Aperitivo-only events.']
for i, n in enumerate(notes, 1):
    ws3.cell(i, 1, n).font = F(bold=(i == 1), size=14 if i == 1 else 10)
wb.save(sys.argv[2])
cat = sum(r[6] for r in R); st = sum(r[7] for r in R)
print(len(R), 'events', round(cat, 2), round(st, 2), round(cat + st, 2), 'months', months)
for r in R: print('  ', r[0].date(), r[3], r[4][:44], r[5], r[6], r[7])
