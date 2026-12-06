"""Courtney McCormack commission tracker: read the Triple Seat events exports into event rows.

Two rule sets:
  legacy  - the rules in commissions/courtney/RULES.md as the tracker was published up to Dec 1 2026
            (used only by restore_check.py to prove the parser reproduces the published page)
  shared  - RULES.md as overridden by commissions/SHARED_RULES.md (Dec 6 2026). This is what build.py publishes.

Every event of every booker is returned (owner flag 0 = Courtney, 1 = other). Only Courtney's rows are ever written
into the page. Since Dec 6 2026 the team-threshold percentage comes from commissions/company.py (venue exports plus
Jackson catering at our venues), shared with Addie's tracker, not from these rows.
"""
import csv, glob, hashlib, os, sys
from datetime import date, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'pipeline'))
from common import PENDING_EDITS  # noqa: E402  the venue dashboard's stacked-proposal holds (shared rule 2)

ME = 'Courtney McCormack'
YEARS = (2026, 2027, 2028)
KEEP = ('CLOSED', 'DEFINITE', 'TENTATIVE')
CANCEL_WORDS = ('cancel', 'postpone', 'resched', 'refund', 'void')
VENUES = ['The Astorian', 'Le Tesserae', 'Aperitivo']
REQUIRED = ['Name', 'Status', 'Date', 'Location', 'Rooms', 'Owner', 'Contact', 'Event Grand Total', 'Amount Due',
            'Discounts', 'Beverage', 'Catering', 'Sales Tax', 'Other', 'Campaign Source']
CANCEL_NOTE_LEGACY = 'Flagged as cancelling in Tripleseat; revenue retained so it stays in the book'
CANCEL_NOTE_SHARED = 'Cancelled. Counts the amount the client forfeited'   # plain wording, Dec 6 2026


def money(s):
    s = (s or '').replace('$', '').replace(',', '').strip()
    neg = s.startswith('(') and s.endswith(')')
    s = s.strip('()')
    try:
        v = float(s or 0)
    except ValueError:
        v = 0.0
    return -v if neg else v


def pdate(s):
    s = (s or '').strip().split(' ')[0]
    try:
        return datetime.strptime(s, '%m/%d/%Y').date()
    except ValueError:
        return None


def read_csv(path):
    with open(path, encoding='utf-8-sig', newline='') as fh:
        r = csv.reader(fh)
        h = next(r)
        rows = [x for x in r if x and x[0].strip() != 'Grand Total']
    return h, rows


def find_exports(folder):
    """Identify the Astorian and Le Tesserae events exports by content, not file name."""
    found, seen = {}, set()
    for f in sorted(glob.glob(os.path.join(folder, '*.csv'))):
        md5 = hashlib.md5(open(f, 'rb').read()).hexdigest()
        if md5 in seen:
            continue
        seen.add(md5)
        h, rows = read_csv(f)
        if not ('Status' in h and 'Rooms' in h and 'Event Grand Total' in h and 'Location' in h):
            continue                                   # leads exports and anything else
        if 'Production Fee' in h or 'Offsite Venue' in h:
            continue                                   # Jackson & Company catering export
        locs = {x[h.index('Location')] for x in rows if len(x) > h.index('Location')}
        v = 'astorian' if locs == {'The Astorian'} else 'lt' if locs == {'Le Tesserae'} else None
        if v:
            assert v not in found, f'two {v} events exports: {found[v][0]} and {f}'
            found[v] = (f, h, rows)
    missing = [v for v in ('astorian', 'lt') if v not in found]
    assert not missing, f'missing events exports in {folder}: {missing}'
    return found


def sanity(v, h, rows):
    miss = [c for c in REQUIRED if c not in h]
    assert not miss, f'{v} export missing columns {miss}'
    others = [i for i, k in enumerate(h) if k == 'Other']
    assert len(others) == 2, f'{v}: expected two "Other" columns, found {len(others)}'
    assert len({len(x) for x in rows}) == 1, f'{v}: ragged rows'
    return others[-1]


def hold_for(v, name, dstr):
    for e in PENDING_EDITS:
        if e['venue'] == v and name == e['name'] and dstr == e['date']:
            return e
    return None


def load(folder, snapshot, rules='shared'):
    """Return (rows, checks). rows: list of dicts, every booker. snapshot: datetime.date."""
    assert rules in ('legacy', 'shared')
    out, checks = [], {'card_fee_ratio': [], 'holds': [], 'dropped_cancel': [], 'files': {}}
    for v, (f, h, rows) in sorted(find_exports(folder).items()):
        fee_i = sanity(v, h, rows)
        checks['files'][v] = os.path.basename(f)
        ix = {}
        for i, k in enumerate(h):
            ix.setdefault(k, i)                        # first occurrence of every repeated header
        g = lambda x, k: x[ix[k]]
        for x in rows:
            raw_name = g(x, 'Name')
            name = raw_name.strip()
            status = g(x, 'Status').strip().upper()
            ed = pdate(g(x, 'Date'))
            if not ed or status not in KEEP or ed.year not in YEARS:
                continue
            gt, due = money(g(x, 'Event Grand Total')), money(g(x, 'Amount Due'))
            tax, fee = money(g(x, 'Sales Tax')), money(x[fee_i])
            bev, cat, disc = money(g(x, 'Beverage')), money(g(x, 'Catering')), money(g(x, 'Discounts'))
            owner = 0 if g(x, 'Owner').strip() == ME else 1
            note, held_from = '', None
            # shared rule 2: stacked-proposal holds, same as the venue dashboard
            hd = hold_for(v, name, g(x, 'Date').strip()) if rules == 'shared' else None
            if hd and abs(gt - hd['set_gt']) > 0.005:
                k = hd['set_gt'] / gt if gt else 0
                before = gt
                sc = hd.get('set_cols', {})
                bev = money(sc['Beverage']) if 'Beverage' in sc else bev * k
                cat = money(sc['Catering']) if 'Catering' in sc else cat * k
                tax, fee, disc = round(tax * k, 2), round(fee * k, 2), round(disc * k, 2)   # follow the held total pro rata
                due = round(due - (gt - hd['set_gt']), 2)                                     # payments unchanged
                gt, held_from = hd['set_gt'], before
                note = ('Counted at the signed contract, $' + f'{gt:,.0f}') if rules == 'shared' else \
                       ('Counted at the signed contract, $' + f'{gt:,.0f}' + '. Tripleseat shows $' + f'{before:,.0f}' +
                        ' with more than one proposal on the record')
                checks['holds'].append((v, name, ed.isoformat(), owner, before, gt))
            # cancellations
            if any(w in name.lower() for w in CANCEL_WORDS):
                if gt <= 0:
                    checks['dropped_cancel'].append((name, ed.isoformat(), status, gt, owner, 'grand total <= 0'))
                    continue
                if rules == 'shared':
                    if status not in ('CLOSED', 'DEFINITE'):          # shared rule 3: old proposal, nothing retained
                        checks['dropped_cancel'].append((name, ed.isoformat(), status, gt, owner, 'tentative cancellation'))
                        continue
                    tax = fee = bev = cat = 0.0
                    note = CANCEL_NOTE_SHARED
                else:
                    note = CANCEL_NOTE_LEGACY
            rooms = g(x, 'Rooms').strip()
            venue = 2 if rooms == 'Aperitivo' else (0 if g(x, 'Location').strip() == 'The Astorian' else 1)
            signed = status in ('CLOSED', 'DEFINITE')
            executed = ed <= snapshot if rules == 'shared' else ed < snapshot
            flags = (3 if signed else 0) | (4 if executed else 0) | (8 if signed and due <= 0 else 0) | (16 if status == 'CLOSED' else 0)
            if due < 0 and not note:
                note = 'Credit balance of $' + f'{round(-due):,}' + ' on the account'
            eid = g(x, 'Event Id').strip() if 'Event Id' in ix else ''
            if not eid:
                eid = 'LT:' + name + '|' + ed.isoformat()
            if owner == 0 and gt and signed and not note.startswith('Cancelled'):
                checks['card_fee_ratio'].append(fee / gt)
            out.append(dict(id=eid, name=name, contact=g(x, 'Contact').strip(), owner=owner, venue=venue, date=ed.isoformat(),
                            bev=bev, gt=gt, tax=tax, fee=fee, disc=disc, flags=flags,
                            source=g(x, 'Campaign Source').strip(), note=note, cat=cat, status=status, due=due,
                            dep=money(g(x, 'Deposit')) if 'Deposit' in ix else 0.0, held_from=held_from))
    return out, checks


# ── the page's own arithmetic, mirrored so the build can compute the team percentage ──
BEV_TAX = 0.80 * 0.067


def rv(e):
    return max(0.0, e['gt'] - e['tax'] - e['fee'] - e['bev'] * BEV_TAX)


def stage(e):
    f = e['flags']
    return 2 if (f & 31) == 31 else 1 if (f & 3) == 3 else 0


def split(rows):
    b = [0.0, 0.0, 0.0]
    for e in rows:
        b[stage(e)] += rv(e)
    return dict(tentative=b[0], contracted=b[1], qualified=b[2])


def to_row(e):
    """Page row: id, name, contact, owner, venue, date, beverage, grand total, sales tax, card fee,
    discount memo, status flags, source, note, catering."""
    r2 = lambda v: round(float(v), 2)
    return [e['id'], e['name'], e['contact'], e['owner'], e['venue'], e['date'], r2(e['bev']), r2(e['gt']),
            r2(e['tax']), r2(e['fee']), r2(e['disc']), e['flags'], e['source'], e['note'], r2(e['cat'])]
