"""Build Addie Ford's commission tracker page from a folder of Triple Seat exports.

Usage: python3 build.py <export folder> <snapshot YYYY-MM-DD> [out.html]
       out defaults to commissions/addie/build/index.html.  site/index.html is only replaced by hand after
       Marwah approves (shared rule 6).

Reads the Astorian and Le Tesserae events exports (found by content), computes every booker's events under
RULES.md + SHARED_RULES.md (tracker.py), and fills template.html with Addie's rows only, the company's progress
to the team threshold as percentages.  Data quality notes go to build/data_quality.txt, not the page.  Then checks the page for privacy (rule 1).
"""
import html, json, os, re, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tracker as T
sys.path.insert(0, os.path.join(HERE, '..'))
import company as CP   # the one shared company-revenue figure for every tracker (Marwah, Dec 6 2026)

folder, snap = sys.argv[1], date.fromisoformat(sys.argv[2])
out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, 'build', 'index.html')
label = snap.strftime('%B ') + str(snap.day) + snap.strftime(', %Y')

ev, dq = T.rows_from(folder, snap)
mine = [e for e in ev if e['owner'] == T.REP]
co = CP.company_progress(folder, snap)
co_page = {y: {k: co[y][k] for k in ('q', 'c', 't', 'p')} for y in T.YEARS}   # percentages only, no team dollars

h = open(os.path.join(HERE, 'template.html')).read()
J = lambda o: json.dumps(o, separators=(',', ':'), ensure_ascii=False)
for ph, val in (('/*EV*/[]', J([T.page_row(e) for e in mine])), ('/*CO*/{}', J(co_page)),
                ('/*SNAPISO*/', snap.isoformat())):
    assert h.count(ph) == 1, ph
    h = h.replace(ph, val)
assert h.count('/*SNAPLABEL*/') == 2
h = h.replace('/*SNAPLABEL*/', label)

# ---- shared rule 1: privacy check on the finished page -----------------------------------------------------
others = sorted({e['owner'] for e in ev} - {T.REP}) + T.OWNERS[1:]
leaks = sorted({o for o in others if o and o in h})
co_dollars = []
for y in T.YEARS:
    d = co[y]['_dollars']
    for v in [d[part][k] for part in ('venue', 'jackson', 'total') for k in ('q', 'c', 't', 'p')] + \
             [max(0.0, d['total'][k] - d['threshold']) * CP.TEAM_RATE for k in ('q', 'p')]:
        if v >= 1000:
            co_dollars += [f'{round(v):,}', str(round(v)), f'{v:.2f}', f'{round(v / 1000)}K']
leaks += [s for s in co_dollars if re.search(r'(?<![\d.,])' + re.escape(s) + r'(?![\d,])', h)]
assert not leaks, f'privacy: page contains {leaks}'
assert all(r[3] == 0 for r in json.loads(h[h.index('const EV=') + 9:h.index(';\n', h.index('const EV='))]))

os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
open(out, 'w').write(h)
# data quality notes are for Marwah, not the salesperson: written beside the page, never into it or into site/
dq_path = os.path.join(os.path.dirname(os.path.abspath(out)), 'data_quality.txt')
assert os.path.basename(os.path.dirname(os.path.abspath(dq_path))) != 'site'
open(dq_path, 'w').write(f'Addie Ford tracker, Triple Seat data as of {label}\n' + ''.join(f'- {s}\n' for s in dq))

# ---- summary for the weekly note ---------------------------------------------------------------------------
print(f'{out}: snapshot {label}, {len(mine)} of Addie\'s events, privacy check passed; {len(dq)} data quality notes in {dq_path}')
for y in T.YEARS:
    s = T.split([e for e in mine if e['date'][:4] == str(y)])
    p = T.project(s)
    print(f"  {y}: qualified {s['qualified']:,.0f}  contracted {s['contracted']:,.0f}  tentative {s['tentative']:,.0f}  "
          f"projected {p:,.0f}  projected commission {max(0, p - T.QUOTA) * T.RATE:,.0f}  "
          f"company {co[y]['q']}% qualified / {co[y]['p']}% projected of ${T.THRESHOLD[y]:,}")
    d = co[y]['_dollars']        # log only, never the page
    print(f"        company dollars (log only): venue P {d['venue']['p']:,.0f} + Jackson P {d['jackson']['p']:,.0f} "
          f"({d['jackson']['n']} records); venue-only {d['venue_only_pct']['q']}% / {d['venue_only_pct']['p']}%")
