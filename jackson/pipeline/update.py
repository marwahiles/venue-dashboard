"""Swap this week's SALES, MIX, TEAM, CATER into last week's Jackson page and advance the dates.
Usage: python3 update.py <last week's page> <data dir> <REFRESH_DATE YYYY-MM-DD> <out.html>"""
import sys, json, re
from datetime import date
src, d, rd, out = sys.argv[1:5]
R = date.fromisoformat(rd); h = open(src).read()
for n in ('SALES', 'MIX', 'TEAM', 'CATER'):
    i = h.index(f'const {n} = ') + len(f'const {n} = '); j = h.index(';\n', i)
    h = h[:i] + json.dumps(json.load(open(f'{d}/{n}.json'))) + h[j:]
label = R.strftime('%B ') + str(R.day) + R.strftime(', %Y')
h, n1 = re.subn(r'Data snapshot [A-Z][a-z]+ \d{1,2}, \d{4}', 'Data snapshot ' + label, h)
h, n2 = re.subn(r'const SNAPSHOT_DATE = new Date\(\d+,\d+,\d+\)', f'const SNAPSHOT_DATE = new Date({R.year},{R.month - 1},{R.day})', h)
# fully closed 2026 months are actuals (RULES.md: advances only when a month fully closes)
am = 12 if R.year > 2026 else R.month - 1
h, n3 = re.subn(r'const ACTUAL_MONTHS_2026 = \d+', f'const ACTUAL_MONTHS_2026 = {am}', h)
ML = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
note = f'Jan&ndash;{ML[am - 1]} 2026 are actuals; ' + ('Dec is forecast' if am == 11 else f'{ML[am]}&ndash;Dec are forecast' if am < 11 else 'all months are actuals')
h, n4 = re.subn(r'Jan&ndash;[A-Z][a-z]{2} 2026 are actuals; (?:[A-Z][a-z]{2}&ndash;Dec are forecast|Dec is forecast|all months are actuals)', note, h)
assert n1 >= 1 and n2 == 1 and n3 == 1, (n1, n2, n3, n4)
open(out, 'w').write(h)
print('snapshot', label, 'ACTUAL_MONTHS_2026', am, 'note replaced', n4)
