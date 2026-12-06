"""Week-over-week movement in the Jackson export: python3 diff.py LAST.csv THIS.csv
Pairs on event name + date (RULES.md section 6), falls back to contact + date; booking-level status."""
import sys, collections, build as J
def load(f):
    h, rows = J.read(f); I = {k: i for i, k in enumerate(h)}
    out = []
    for x in rows:
        st = x[I['Status']].strip()
        if not st: continue
        out.append(dict(n=x[0].strip(), d=x[I['Date']], st=st, gt=J.money(x[I['Event Grand Total']]), c=' '.join(x[I['Contact']].split()).lower(),
                        o=' '.join(x[I['Owner']].split()), loc=J.location(x[I['Offsite Address']], x[I['Offsite Venue']]),
                        test=any(w in x[0].upper() for w in ('SAMPLE', 'MOCK', 'TEST', 'POPUP', 'PROMO')) or ('TASTING' in x[0].upper() and J.money(x[I['Event Grand Total']]) == 0)))
    return out
A, B = load(sys.argv[1]), load(sys.argv[2])
ia = collections.defaultdict(list)
for r in A: ia[(r['n'], r['d'])].append(r)
ic = collections.defaultdict(list)
for r in A: ic[(r['c'], r['d'])].append(r)
used = set(); mv = collections.defaultdict(list)
for r in B:
    p = next((x for x in ia.get((r['n'], r['d']), []) if id(x) not in used), None) or next((x for x in ic.get((r['c'], r['d']), []) if id(x) not in used and r['c']), None)
    if p: used.add(id(p))
    if r['test']: continue
    if not p: mv['new ' + r['st']].append((r, None)); continue
    if p['st'] != r['st']: mv[f"{p['st']} -> {r['st']}"].append((r, p))
    elif abs(p['gt'] - r['gt']) > 2000 and r['st'] != 'LOST': mv['GT edit ' + r['st']].append((r, p))
for k in sorted(mv):
    L = mv[k]; print(f'== {k}: {len(L)}, ${sum(r["gt"] for r, _ in L):,.0f}')
    for r, p in sorted(L, key=lambda t: -t[0]['gt'])[:12]:
        print(f"   {r['loc']:10} {r['n'][:46]:46} {r['d']:10} {r['o'][:18]:18} ${r['gt']:,.0f}" + (f" (was ${p['gt']:,.0f})" if p and 'GT' in k else ''))
gone = [x for x in A if id(x) not in used and not x['test'] and x['st'] != 'LOST']
print('left the export:', [(x['n'], x['d'], x['st'], x['gt']) for x in gone])
