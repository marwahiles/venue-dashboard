"""Restore check (shared rule 7): rebuild from an export folder and compare with a published Addie page.

Usage: python3 restore_check.py <export folder> <snapshot YYYY-MM-DD> [published page, default site/index.html]

Step 1 runs with every shared rule switched off and must reproduce the published EV array exactly, every row
and every value, all owners.  Step 2 then switches the shared rules on one at a time and lists, by event and
dollar amount, each difference in Addie's qualified-revenue basis and the rule that causes it.  Step 3 shows
what shared rule 1 (privacy) removes from the page.
"""
import json, os, sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tracker as T

folder, snap = sys.argv[1], date.fromisoformat(sys.argv[2])
page = sys.argv[3] if len(sys.argv) > 3 else os.path.join(T.HERE, 'site', 'index.html')
h = open(page).read()


def const(name):
    i = h.index(f'const {name}=') + len(f'const {name}=')
    return json.loads(h[i:h.index(';\n', i)])


PUB, PUB_OWNERS = const('EV'), const('OWNERS')
LEG = {'holds': False, 'cancel': False, 'status': False}


def legacy_row(e):
    oi = PUB_OWNERS.index(e['owner']) if e['owner'] in PUB_OWNERS else -1
    return [e['id'], e['name'], e['contact'], oi, e['venue'], e['date'], e['gt'], e['tax'], e['fee'], e['bev'],
            e['disc'], e['flags'], e['source'], e['note'], e['cat']]


# ---- step 1: exact reproduction with the shared rules off --------------------------------------------------
ev, _ = T.rows_from(folder, snap, LEG)
mine = {r[0]: r for r in map(legacy_row, ev)}
pub = {r[0]: r for r in PUB}
cols = ['id', 'name', 'contact', 'owner', 'venue', 'date', 'gt', 'tax', 'fee', 'bev', 'disc', 'flags', 'source',
        'note', 'catering']
bad = []
for k in sorted(set(mine) | set(pub)):
    a, b = mine.get(k), pub.get(k)
    if a is None or b is None:
        bad.append((k, 'only in ' + ('published' if a is None else 'rebuild')))
        continue
    for c, x, y in zip(cols, a, b):
        same = abs(x - y) < 0.005 if isinstance(x, float) or isinstance(y, float) else x == y
        if not same:
            bad.append((k, f'{c}: rebuild {x!r} vs published {y!r}'))
order_ok = [r[0] for r in map(legacy_row, ev)] == [r[0] for r in PUB]
print(f'STEP 1  rules off: {len(mine)} rows rebuilt, {len(pub)} published, {len(bad)} value differences, '
      f'row order {"identical" if order_ok else "DIFFERENT"}')
for b in bad:
    print('   ', *b)

# ---- step 2: each shared rule on its own, Addie's rows ---------------------------------------------------
def addie(rules):
    ev, dq = T.rows_from(folder, snap, rules)
    return {e['id']: e for e in ev if e['owner'] == T.REP}, ev


def label(e):
    return f"{e['name'].strip()} ({e['date']})"


base, base_all = addie(LEG)
print('\nSTEP 2  differences in Addie\'s rows, one shared rule at a time (qualified-revenue basis, rv):')
steps = [('holds', 'rule 2 stacked-proposal hold'), ('cancel', 'rule 3 cancelled events'),
         ('status', 'rule 4 contracted/qualified definitions')]
for key, why in steps:
    r = dict(LEG, **{key: True})
    new, _ = addie(r)
    for k in sorted(set(base) | set(new), key=lambda k: (base.get(k) or new.get(k))['date']):
        a, b = base.get(k), new.get(k)
        if a is None:
            print(f'   [{why}] added {label(b)}: {T.rv(b):,.2f} as {"TCQ"[T.st(b)]}')
        elif b is None:
            print(f'   [{why}] dropped {label(a)}: {T.rv(a):,.2f} was {"TCQ"[T.st(a)]}')
        else:
            d = T.rv(b) - T.rv(a)
            if abs(d) >= 0.005 or T.st(a) != T.st(b) or a['flags'] != b['flags']:
                print(f'   [{why}] {label(a)}: rv {T.rv(a):,.2f} -> {T.rv(b):,.2f} ({d:+,.2f}); '
                      f'stage {"TCQ"[T.st(a)]} -> {"TCQ"[T.st(b)]}; flags {a["flags"]} -> {b["flags"]}')
    # same rule, other owners: company figure effect only
    _, alln = addie(r)
    co_a, co_b = T.split(base_all), T.split(alln)
    print(f'   [{why}] company basis change, all years: qualified {co_b["qualified"] - co_a["qualified"]:+,.2f}, '
          f'projected {T.project(co_b) - T.project(co_a):+,.2f} (not shown on the page; feeds the % only)')

# ---- step 3: totals before and after -------------------------------------------------------------------
full, dq = T.rows_from(folder, snap, T.ALL_RULES)
print('\nSTEP 3  Addie by year: published (rules off) -> shared rules on')
for y in T.YEARS:
    a = T.split([e for e in base.values() if e['date'][:4] == str(y)])
    b = T.split([e for e in full if e['owner'] == T.REP and e['date'][:4] == str(y)])
    f = lambda s: f"Q {s['qualified']:,.0f} C {s['contracted']:,.0f} T {s['tentative']:,.0f} proj {T.project(s):,.0f}"
    print(f'   {y}: {f(a)}\n         -> {f(b)}')
co_old, co_new = T.company(base_all), T.company(full)
for y in T.YEARS:
    print(f'   {y} company progress to ${T.THRESHOLD[y]:,}: qualified {co_old[y]["qPct"]}% -> {co_new[y]["qPct"]}%, '
          f'projected {co_old[y]["pPct"]}% -> {co_new[y]["pPct"]}%')
others = [r for r in PUB if r[3] != 0]
print(f'\n   rule 1 privacy: {len(others)} rows of other bookers removed from the page data; '
      f'owner list {len(PUB_OWNERS)} names -> Addie only; company dollar KPIs, by-venue chart and by-booker table removed')
print('\n   data quality notes:', *dq, sep='\n     ')
