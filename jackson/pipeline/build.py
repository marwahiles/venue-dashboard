"""Jackson & Company dashboard data from the Jackson portal export (RULES.md section 3 and 11).
Usage: python3 build.py <jackson_export.csv> <out_dir>   writes SALES.json, MIX.json, TEAM.json"""
import csv, json, sys, os, re, collections
from datetime import datetime
YEARS = ['2024', '2025', '2026', '2027', '2028']
LOCS = ['astorian', 'lt', 'aperitivo', 'jackson', 'other', 'unassigned']
LIVE_YEAR, THEFT_YEAR = 2026, 2025
PINNED = ['Rebekah Wesley', 'Mallory McNeill']
FIELDS = ['closed', 'definite', 'prospect', 'tentative', 'repeat', 'theft']

def money(s):
    s = (s or '').replace('$', '').replace(',', '').strip(); neg = s.startswith('(')
    try: v = float(s.strip('()') or 0)
    except ValueError: v = 0.0
    return -v if neg else v

def pdate(s):
    try: return datetime.strptime((s or '').strip().split(' ')[0], '%m/%d/%Y')
    except ValueError: return None

def read(f):
    with open(f, encoding='utf-8-sig') as fh:
        r = csv.reader(fh); h = next(r)
        rows = [x for x in r if len(x) > 3 and x[0].strip() and x[0] != 'Grand Total']
    # Records counted at $0 until Triple Seat catches up (exclusions.py, Dec 20 2026). Only Jackson exports are touched.
    # JACKSON_NO_EXCLUDE=1 switches this off for restore checks against pages published before an exclusion existed.
    if 'Production Fee' in h and not os.environ.get('JACKSON_NO_EXCLUDE'):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import exclusions
        exclusions.apply(h, rows)
    return h, rows

def location(addr, venue, name=''):
    """Offsite Address first, Offsite Venue as tiebreaker (RULES.md section 3). The place name written in
    the address wins (Le Tesserae's old 3100 Clinton address is still Le Tesserae); a bare 2940 Riverby
    address splits by suite (500B = Aperitivo, otherwise Le Tesserae)."""
    a, v = (addr or '').lower(), (venue or '').lower()
    if not a.strip() and not v.strip(): return 'unassigned'
    for t in ([a, v] if a.strip() else [v]):
        if 'aperitivo' in t: return 'aperitivo'
        if 'astorian' in t or '2500 summer' in t: return 'astorian'   # "TBD Astorian or Le Tesserae" goes to the Astorian
        if 'tesserae' in t: return 'lt'
        if '707 hawthorne' in t: return 'jackson'
        if '2940 riverby' in t: return 'aperitivo' if re.search(r'500\s*-?\s*b\b', t) else 'lt'
    return 'other'


def build(f):
    h, rows = read(f)
    # Duplicate headers (Name, Status, Lost Reason, Other): the LAST occurrence wins, the booking-level
    # columns, as the published build has always read them (csv.DictReader semantics). Example: CNS
    # President's Reception is LOST as an event but its booking, CNS 2024 Annual Meeting, is CLOSED.
    I = {k: i for i, k in enumerate(h)}
    g = lambda x, k: x[I[k]] if k in I else ''
    recs = []
    for x in rows:
        st = g(x, 'Status').strip()
        if not st: continue
        ed = pdate(g(x, 'Date'))
        recs.append(dict(x=x, name=x[0].strip(), st=st, ed=ed, gt=money(g(x, 'Event Grand Total')), fb=money(g(x, 'Event F&B Min')),
                         contact=' '.join(g(x, 'Contact').split()).lower(), owner=' '.join(g(x, 'Owner').split()),
                         loc=location(g(x, 'Offsite Address'), g(x, 'Offsite Venue'), x[0])))
    closed_by_contact = collections.defaultdict(list)
    for r in recs:
        if r['st'] == 'CLOSED' and r['ed'] and r['contact']: closed_by_contact[r['contact']].append(r)
    S = {l: {y: [dict(closed=0, closed_rev=0.0, definite=0, definite_rev=0.0, prospect=0, prospect_rev=0.0, tentative=0, tentative_rev=0.0,
                       repeat=0, repeat_rev=0.0, theft=0, theft_rev=0.0, lost=0) for _ in range(12)] for y in YEARS} for l in LOCS}
    cats = {'menu': 'Menu', 'beverages': 'Beverages', 'rentals': 'Rentals', 'staff': 'Staff Services', 'production': 'Production Fee',
            'convenience': 'Convenience Fee', 'tax': 'Sales Tax'}
    MIX = {l: {y: {k: 0.0 for k in list(cats) + ['other']} for y in YEARS} for l in LOCS}
    team = {y: collections.OrderedDict() for y in YEARS}
    for r in recs:
        if not r['ed'] or str(r['ed'].year) not in YEARS: continue
        y = str(r['ed'].year); m = r['ed'].month - 1; b = S[r['loc']][y][m]; st = r['st']
        kind = None
        if st == 'PROSPECT' and abs(r['fb'] - 1.0) < 0.005:
            if r['ed'].year < LIVE_YEAR: continue          # mis-dated clone
            kind = 'repeat'; val = r['gt']
            if val <= 0:
                prior = [c for c in closed_by_contact.get(r['contact'], []) if c['ed'].year < r['ed'].year]
                val = max(prior, key=lambda c: c['ed'])['gt'] if prior else 0.0
        elif st == 'PROSPECT' and r['ed'].year == THEFT_YEAR: kind, val = 'theft', r['gt']
        elif st == 'LOST': b['lost'] += 1
        else: kind, val = st.lower(), r['gt']
        if kind:
            b[kind] += 1; b[kind + '_rev'] += val
        if st in ('CLOSED', 'DEFINITE'):
            mx = MIX[r['loc']][y]; s7 = 0.0
            for k, col in cats.items():
                v = money(r['x'][I[col]]) if col in I else 0.0; mx[k] += v; s7 += v
            mx['other'] += r['gt'] - s7
        if r['owner']:
            t = team[y].setdefault(r['owner'], dict(name=r['owner'], total=0, closed=0, definite=0, tentative=0, prospect=0, lost=0, rev=0.0))
            t['total'] += 1
            if st.lower() in t: t[st.lower()] += 1
            if st in ('CLOSED', 'DEFINITE'): t['rev'] += r['gt']
    rnd = lambda o: json.loads(json.dumps(o), parse_float=lambda s: round(float(s), 2))
    TEAM = {}
    for y in YEARS:
        L = sorted(team[y].values(), key=lambda t: -round(t['rev'], 2))   # by booked revenue, stable on ties
        L = [t for p in PINNED for t in L if t['name'] == p] + [t for t in L if t['name'] not in PINNED]
        TEAM[y] = L
    for l in LOCS:
        for y in YEARS:
            for b in S[l][y]:
                for k in b:
                    if k.endswith('_rev'): b[k] = round(b[k], 2)
            MIX[l][y] = {k: round(v, 2) for k, v in MIX[l][y].items()}
    for y in YEARS:
        for t in TEAM[y]: t['rev'] = round(t['rev'], 2)
    return S, MIX, TEAM

if __name__ == '__main__':
    S, M, T = build(sys.argv[1]); out = sys.argv[2] if len(sys.argv) > 2 else '.'
    for n, o in (('SALES', S), ('MIX', M), ('TEAM', T)): json.dump(o, open(os.path.join(out, n + '.json'), 'w'))
    print('ok')
