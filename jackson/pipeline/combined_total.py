"""Jackson & Company combined total for the Monday email's Catering Side (added Dec 13 2026, Marwah's request).

Jackson portal confirmed (closed + definite) plus catering on signed combined venue contracts (CATER.json 'signed'),
for the year, against Romain's $6MM goal and the prior year's confirmed. Run after build.py and cater.py:
    python3 jackson/pipeline/combined_total.py [year]
Prints the figures and a ready-to-paste sentence. Every number comes from jackson/build/*.json.
"""
import json, os, sys

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build')
GOAL = 6_000_000
y = sys.argv[1] if len(sys.argv) > 1 else '2026'
S = json.load(open(os.path.join(B, 'SALES.json')))
C = json.load(open(os.path.join(B, 'CATER.json')))

def conf(yr): return sum(m['closed_rev'] + m['definite_rev'] for v in S for m in S[v].get(yr, []))
portal = conf(y)
venue = sum(sum(C[v][y]['signed']) for v in C if y in C[v])
total = portal + venue
prev = conf(str(int(y) - 1))

print(f'portal confirmed {portal:,.0f}  venue-contract catering {venue:,.0f}  combined {total:,.0f}')
print(f'vs {int(y)-1} confirmed {prev:,.0f}: {total-prev:+,.0f}   vs $6MM goal: {total-GOAL:+,.0f}')
m = f'${total/1e6:.2f}M'
if total >= GOAL:
    s = f'Including catering on our combined venue contracts, JCO is at {m} confirmed for {y}, past $6MM!'
else:
    s = f'Including catering on our combined venue contracts, JCO is at {m} confirmed for {y}, ${GOAL-total:,.0f} from $6MM.'
print('\nSENTENCE: ' + s)
