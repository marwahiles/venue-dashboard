"""Shared loading for the venue dashboard pipeline. Inputs identified by content."""
import csv, glob, hashlib
from datetime import datetime

import config
UP = config.INCOMING
CAT_FROM = datetime(2026, 8, 1)
AV_FROM = datetime(2026, 9, 1)
YEARS = ['2024', '2025', '2026', '2027', '2028']
LEAD_YEARS = ['2024', '2025', '2026']
TEST_WORDS = ('TEST', 'SAMPLE', 'PLACEHOLDER', 'DO NOT USE')
REV_COLS = ['Beverage', 'Venue Rental', 'Staffing', 'Consulting Packages (Staffing)', 'Misc/Rentals/Third Party',
            'Hpd Officers', 'Catering', 'Audio/Visual', 'Other', 'Beverage Forecast', 'Food']   # never Deposit

# Confirmed verbally by Marwah <date>, not yet in the CRM. Remove each entry
# once the export shows it, or it double-applies.  Empty as of Oct 26 2026.
# Nov 15 2026: Catapult 2027 and Durotech both cleared in the CRM (one proposal each); block empty.
PENDING_EDITS = [
    # Dec 13 2026, stacked-proposal rule (Definite: signed contract only): Grand Total $98,557 -> $163,679 with the F&B floor
    # doubling ($10,000 -> $20,000), deposit $15,600 -> $31,200, Venue Rental $15,000 -> $30,750, AV $2,500 -> $5,000 at an
    # unchanged 300 guests; Catering unchanged. Held at the Dec 6 (signed) value. Marwah confirmed the hold Dec 13 2026.
    {'venue': 'lt', 'name': 'Sanji Suresh Wedding Reception', 'date': '3/27/2027', 'set_gt': 98556.59, 'set_cols': {'Event F&B Min': '10000.00', 'Beverage': '20700.00', 'Audio/Visual': '2500.00', 'Venue Rental': '15000.00', 'Staffing': '8566.00'}, 'why': 'proposal stacked on a signed record'},
    # Dec 6 2026, stacked-proposal rule (Definite: signed contract only): Grand Total $33,924 -> $70,172 with the F&B floor
    # doubling ($10,000 -> $20,000) and Venue Rental $13,500 -> $27,750 at an unchanged 150 guests; deposit unchanged.
    # Held at the Nov 29 value. Marwah confirmed the hold Dec 6 2026.
    {'venue': 'astorian', 'name': 'Charlene & Jeffrey Wedding Reception', 'date': '3/13/2027', 'set_gt': 33924.09, 'set_cols': {'Event F&B Min': '10000.00', 'Beverage': '11100.00', 'Venue Rental': '13500.00', 'Staffing': '5077.50'}, 'why': 'proposal stacked on a signed record'},
    # Nov 29 2026, stacked-proposal rule (Definite: signed contract only): Grand Total $84,660 -> $160,165 with the F&B floor
    # doubling ($10,000 -> $20,000). Second time this record has been stacked (held Nov 1-8 at $58,930). Held at the Nov 21 value.
    {'venue': 'astorian', 'name': 'Catapult 2027', 'date': '4/10/2027', 'set_gt': 84660.49, 'set_cols': {'Event F&B Min': '10000.00', 'Beverage': '13095.00', 'Venue Rental': '11500.00', 'Staffing': '6233.00', 'Catering': '42620.00'}, 'why': 'proposal stacked again on a signed record'},
    # Nov 15 2026, stacked-proposal rule (Definite: count the signed contract only): Grand Total $33,465 -> $107,881 with the
    # F&B floor exactly tripled ($10,000 -> $30,000), the Sydney and Robert pattern. Held at last week's signed value.
    # Remove once the export shows one proposal.
    {'venue': 'lt', 'name': "Becca & Chad's Wedding C & R", 'date': '3/13/2027', 'set_gt': 33465.1, 'set_cols': {'Event F&B Min': '10000.00', 'Beverage': '10530.00', 'Venue Rental': '12750.00', 'Staffing': '5878.00'}, 'why': 'alternative proposals stacked on a signed record'},
]


def pdate(s):
    s = (s or '').strip().split(' ')[0]
    try:
        return datetime.strptime(s, '%m/%d/%Y')
    except ValueError:
        return None


def money(s):
    s = (s or '').replace('$', '').replace(',', '').strip()
    neg = s.startswith('(') and s.endswith(')')
    s = s.strip('()')
    try:
        v = float(s or 0)
    except ValueError:
        v = 0.0
    return -v if neg else v


def read(f):
    with open(f, encoding='utf-8-sig') as fh:
        r = csv.reader(fh)
        h = next(r)
        rows = [x for x in r if len(x) > 3 and x[0].strip() and x[0] != 'Grand Total']
    return h, rows


def identify(paths=None):
    found, seen = {}, set()
    for f in sorted(paths or glob.glob(UP + '/*.csv')):
        md5 = hashlib.md5(open(f, 'rb').read()).hexdigest()
        if md5 in seen:
            continue
        seen.add(md5)
        h, rows = read(f)
        if 'Location' not in h:
            continue
        locs = {x[h.index('Location')] for x in rows}
        kind = 'leads' if ('Submitted' in h and 'Converted' in h) else 'events' if ('Status' in h and 'Rooms' in h) else None
        v = 'astorian' if locs == {'The Astorian'} else 'lt' if locs == {'Le Tesserae'} else None
        if kind and v:
            assert (v, kind) not in found, f'two {v} {kind} exports: {found[(v,kind)][0]} and {f}'
            found[(v, kind)] = (f, h, rows)
    need = [(v, k) for v in ('astorian', 'lt') for k in ('events', 'leads')]
    missing = [n for n in need if n not in found]
    assert not missing, f'missing exports: {missing}'
    return found


def events(v, h, rows):
    """One dict per live record. Duplicate-named columns: first occurrence under the plain name,
    last occurrence under name+'#2' (the Astorian report pulls five fields twice)."""
    out = []
    for x in rows:
        d = {}
        for i, k in enumerate(h):
            val = x[i] if i < len(x) else ''
            if k in d:
                d[k + '#2'] = val
            else:
                d[k] = val
        for k in list(d):
            if k + '#2' not in d and k in ('Prospect Date', 'Tentative Date', 'Lost Date', 'Closed Date'):
                d[k + '#2'] = d[k]
        if not d['Status'].strip():
            continue
        for e in PENDING_EDITS:
            if e['venue'] == v and d['Name'].strip() == e['name'] and d['Date'] == e['date']:
                if 'set_status' in e: d['Status'] = e['set_status']
                if 'set_gt' in e: d['Event Grand Total'] = str(e['set_gt'])
                for c_, val_ in e.get('set_cols', {}).items(): d[c_] = val_
        rooms = [r.strip() for r in d['Rooms'].split(',') if r.strip()]
        apo = v == 'lt' and bool(rooms) and all(r == 'Aperitivo' for r in rooms)
        gt = money(d['Event Grand Total'])
        cats = {c: money(d[c]) for c in REV_COLS if c in d}
        s = sum(cats.values())
        q = pdate(d['Prospect Date#2']) or pdate(d['Date Created'])
        cs = cats.get('Catering', 0) / s if s and q and q >= CAT_FROM and not apo else 0
        av = cats.get('Audio/Visual', 0) / s if s and q and q >= AV_FROM else 0
        if cs + av > 1:
            k = 1 / (cs + av); cs *= k; av *= k
        out.append(dict(
            venue=v, bucket='aperitivo' if apo else v, apo=apo, raw=d,
            name=d['Name'].strip(), contact=' '.join(d['Contact'].split()), status=d['Status'].strip(),
            ed=pdate(d['Date']), created=pdate(d['Date Created']), owner=d['Owner'],
            P=pdate(d['Prospect Date']), P2=pdate(d['Prospect Date#2']), T=pdate(d['Tentative Date#2']),
            D=pdate(d['Definite Date']), C=pdate(d['Closed Date#2']), L=pdate(d['Lost Date#2']),
            gt=gt, catsum=s, cat_raw=cats.get('Catering', 0), av_raw=cats.get('Audio/Visual', 0),
            fb=money(d.get('Event F&B Min', '')), rooms=d['Rooms'], phone=(d.get('Contact Phone','') or d.get('Contact Mobile','')).strip(), mobile=d.get('Contact Mobile','').strip(), email=d.get('Contact Email','').strip(),
            cat=gt * cs, av=gt * av, vr=gt * (1 - cs - av),
            test=any(w in d['Name'].upper() for w in TEST_WORDS),
            lead_id=d.get('Lead Id', '').strip(), event_id=d.get('Event Id', '').strip()))
    return out


def load_all():
    f = identify()
    E = []
    for v in ('astorian', 'lt'):
        _, h, rows = f[(v, 'events')]
        E += events(v, h, rows)
    L = {}
    for v in ('astorian', 'lt'):
        _, h, rows = f[(v, 'leads')]
        L[v] = [dict(zip(h, x)) for x in rows]
    return f, E, L
