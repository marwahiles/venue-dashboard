"""Swap this week's SALES, MIX, TEAM, CATER into last week's Jackson page and advance the dates.
Usage: python3 update.py <last week's page> <data dir> <REFRESH_DATE YYYY-MM-DD> <out.html>"""
import sys, json, re
from datetime import date
src, d, rd, out = sys.argv[1:5]
R = date.fromisoformat(rd); h = open(src).read()
for n in ('SALES', 'MIX', 'TEAM', 'CATER'):
    i = h.index(f'const {n} = ') + len(f'const {n} = '); j = h.index(';\n', i)
    h = h[:i] + json.dumps(json.load(open(f'{d}/{n}.json'))) + h[j:]

# Dec 27 2026 (Marwah): venue-contract catering counts in the Sales Summary totals, not only in its own card.
# Idempotent page-code patches, applied every week (the page is carried forward from last week).
JS_PATCHES = [
    ("function renderSales(){",
     "function catSum(v,yr,k){ if(typeof CATER==='undefined'||!CATER) return 0; const one=vv=>{const o=CATER[vv]&&CATER[vv][yr];return o&&o[k]?o[k].reduce((s,x)=>s+x,0):0;}; if(v==='all') return one('astorian')+one('lt'); if(v==='astorian'||v==='lt') return one(v); return 0; }\nfunction renderSales(){"),
    ("const cat=catData(sVenue,sCur), tCat=cat.reduce((s,x)=>s+x,0), hasCater=tCat>0.5;",
     "const cat=catData(sVenue,sCur), tCat=cat.reduce((s,x)=>s+x,0), hasCater=tCat>0.5; const cS=catSum(sVenue,sCur,'signed'), pS=catSum(sVenue,sPrev,'signed'), pCat=catSum(sVenue,sPrev,'wtd');"),
    ("{label:'Confirmed revenue',cur:fmt(tConf),sub:`${fmt(pConf)} last yr`,pct:deltaHtml(tConf,pConf)},",
     "{label:'Confirmed revenue',cur:fmt(tConf+cS),sub:`${fmt(pConf+pS)} last yr${cS>0.5?' · incl. '+fmt(cS)+' catering on venue contracts':''}`,pct:deltaHtml(tConf+cS,pConf+pS)},"),
    ("{label:'Total (confirmed + weighted)',cur:fmt(tTotal),sub:`${fmt(pTotal)} last yr`,pct:deltaHtml(tTotal,pTotal)},",
     "{label:'Total (confirmed + weighted)',cur:fmt(tTotal+tCat),sub:`${fmt(pTotal+pCat)} last yr${tCat>0.5?' · incl. venue-contract catering':''}`,pct:deltaHtml(tTotal+tCat,pTotal+pCat)},"),
    ("sub:`Combined-proposal catering · Tent ×90% · all-in ${fmt(tTotal+tCat)}`",
     "sub:`Catering on combined venue contracts, included in the totals · Tent ×90%`"),
]
for a, b in JS_PATCHES:
    if b in h:
        continue
    assert h.count(a) == 1, f'Jackson page patch target not found exactly once: {a[:60]!r}'
    h = h.replace(a, b)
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
