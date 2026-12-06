"""Addie Ford commission tracker: load the Triple Seat events exports and compute the event rows.

Rules: commissions/addie/RULES.md, overridden where they differ by commissions/SHARED_RULES.md (Dec 6 2026).
Each shared rule is a switch in RULESET so the restore check can attribute every difference from the
last hand-built page to one rule.  The published build always runs with every shared rule on.
"""
import csv, glob, hashlib, os, re
from datetime import date, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
COMMON = os.path.join(HERE, '..', '..', 'pipeline', 'common.py')


def _pending_edits():
    """Shared rule 2: the venue dashboard's holds, read straight out of pipeline/common.py.  Parsed rather than
    imported, because importing common pulls in config.py, which creates the venue pipeline's work folders."""
    import ast
    tree = ast.parse(open(COMMON).read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, 'id', '') == 'PENDING_EDITS' for t in node.targets):
            return ast.literal_eval(node.value)
    raise SystemExit('PENDING_EDITS not found in pipeline/common.py')


PENDING_EDITS = _pending_edits()

REP = 'Addie Ford'
OWNERS = ['Addie Ford', 'Courtney McCormack', 'Deborah Walker-Rizzo', 'Emily McDonald', 'Dani Collins',
          'Rebecca Marek', 'Mallory McNeill', 'Sebastien Laval', 'Erick Ramirez', 'Rebekah Wesley']
VENUES = ['The Astorian', 'Le Tesserae', 'Aperitivo']
KEEP = ('CLOSED', 'DEFINITE', 'TENTATIVE')
BEV_TAX = 0.80 * 0.067
QUOTA, RATE, TEAM_RATE, W_TENT = 2000000, 0.02, 0.005, 0.90
THRESHOLD = {2026: 6500000, 2027: 10500000, 2028: 10500000}
GATE = {2026: False, 2027: True, 2028: True}
YEARS = (2026, 2027, 2028)
CANCEL_WORDS = ('cancel', 'postpone', 'resched', 'refund', 'void')   # shared rule 3

# Every shared rule on: what the published tracker uses.  restore_check.py switches them off one at a time.
ALL_RULES = {'holds': True, 'cancel': True, 'status': True, 'short_notes': True}
# short_notes: plain row notes for the salesperson (Marwah, Dec 6 2026).  Off in the restore check, which compares
# against the hand-built page's wording.

# Hand-written row notes carried from the published page (RULES.md 8.6), keyed by event id.  Kept for the restore
# check only; the plain page (Dec 6 2026) leaves this history out.
ROW_NOTES = {
    '56314627': 'Guest count revised from 450 to 229 in the Dec 1 export; the earlier $157K figure is gone',
}


def money(s):
    s = (s or '').replace('$', '').replace(',', '').strip()
    neg = s.startswith('(') and s.endswith(')') or s.startswith('-')
    s = s.strip('()').lstrip('-')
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


def norm_owner(o):
    o = (o or '').strip()
    o = re.sub(r'^(\*|NO - )\s*', '', o)
    o = ' '.join(o.split())
    return {'Deborah Walker Rizzo': 'Deborah Walker-Rizzo'}.get(o, o)


def read(path):
    with open(path, encoding='utf-8-sig', newline='') as fh:
        r = csv.reader(fh)
        h = next(r)
        rows = [x for x in r if len(x) == len(h)]      # drops the "Grand Total" summary row and malformed rows
    return h, [x for x in rows if x[0] != 'Grand Total']


def identify(folder):
    """Find the two venue events exports by content, not by file name."""
    found, seen = {}, set()
    for f in sorted(glob.glob(os.path.join(folder, '*.csv'))):
        md5 = hashlib.md5(open(f, 'rb').read()).hexdigest()
        if md5 in seen:
            continue
        seen.add(md5)
        h, rows = read(f)
        if not ('Status' in h and 'Rooms' in h and 'Event Grand Total' in h and 'Location' in h):
            continue                                    # leads exports and the Jackson export are not used
        locs = {x[h.index('Location')] for x in rows}
        v = 'astorian' if locs == {'The Astorian'} else 'lt' if locs == {'Le Tesserae'} else None
        if v:
            assert v not in found, f'two {v} events exports: {found[v][0]} and {f}'
            assert ('Hpd Officers' in h) == (v == 'astorian'), f'{f}: column layout does not match {v}'
            found[v] = (f, h, rows)
    missing = [v for v in ('astorian', 'lt') if v not in found]
    assert not missing, f'missing events exports in {folder}: {missing}'
    return found


def first(h, x, k):
    return x[h.index(k)] if k in h else ''


def last(h, x, k):
    i = max(i for i, c in enumerate(h) if c == k)
    return x[i]


def hold_for(v, name, dstr):
    for e in PENDING_EDITS:
        if e['venue'] == v and name.strip() == e['name'] and dstr == e['date']:
            return e
    return None


def is_cancelled(name, rules):
    n = name.lower()
    if rules['cancel']:
        return any(w in n for w in CANCEL_WORDS)
    return name.strip().upper().startswith('CANCEL')            # RULES.md 4.4 (before Dec 6)


def rows_from(folder, snapshot, rules=ALL_RULES):
    """Every kept event, all owners, as dicts.  The page only ever receives Addie's (shared rule 1)."""
    found = identify(folder)
    out, dq = [], []
    for v in ('astorian', 'lt'):
        _, h, rows = found[v]
        for x in rows:
            name, status, dstr = first(h, x, 'Name'), first(h, x, 'Status').strip().upper(), first(h, x, 'Date').strip()
            d = pdate(dstr)
            if not d or d.year < 2026:
                continue
            owner = norm_owner(first(h, x, 'Owner'))
            gt = money(first(h, x, 'Event Grand Total'))
            tax = money(first(h, x, 'Sales Tax'))
            fee = money(last(h, x, 'Other'))                       # RULES.md 2.4: the last "Other" is the card fee
            bev = money(first(h, x, 'Beverage'))
            disc = money(first(h, x, 'Discounts'))
            cat = money(first(h, x, 'Catering')) + money(first(h, x, 'Food'))
            dep, due = money(first(h, x, 'Deposit')), money(first(h, x, 'Amount Due'))
            canc = is_cancelled(name, rules)
            notes = []

            if status not in KEEP:
                continue
            if rules['cancel'] and canc and (status == 'TENTATIVE' or gt <= 0):
                # shared rule 3: a cancelled Tentative/Prospect is the old proposal, not money retained
                if owner == REP:
                    dq.append(f'{name.strip()} ({d.isoformat()}, {status.title()}, ${gt:,.0f}) is named as cancelled '
                              f'but is not marked Lost in Triple Seat, so it is left out until it is.')
                continue

            held = rules['holds'] and hold_for(v, name, dstr)
            if held and abs(gt - held['set_gt']) > 0.005:
                # shared rule 2: count the signed contract.  Sales tax and the card fee follow the proposal they sit
                # on, so they scale with the held total unless the hold gives them; beverage takes the held value.
                # PENDING_EDITS carries no Sales Tax today, so the scaling is an approximation (Charlene & Jeffrey:
                # scaled $1,340.16 against $1,334.64 in the unstacked Dec 1 export, $5.52 of qualified revenue).
                k = held['set_gt'] / gt if gt else 0
                tax, fee, gt = round(tax * k, 2), round(fee * k, 2), held['set_gt']
                for c, val in held.get('set_cols', {}).items():
                    if c == 'Beverage':
                        bev = float(val)
                    if c == 'Catering':
                        cat = float(val)
                    if c == 'Sales Tax':                 # an exact held figure, when the hold carries one
                        tax = float(val)
                notes.append(f'Counted at the signed contract, ${gt:,.0f}')
            elif held:
                pass                                                 # export already shows the held value

            cat_export = cat                                         # catering on the record (after any hold)
            if canc:
                tax = fee = bev = cat = 0.0
                notes.append(f'Cancelled. Counts the ${gt:,.0f} the client forfeited' if rules.get('short_notes') else
                             f'Cancelled. Client forfeited ${gt:,.0f}, counted at that amount with no deductions, '
                             'as the 2027 letter provides for retained cancellation revenue')
            elif fee < 0:
                notes.append(f'Export shows a negative fee/other line of {fee:,.2f}; treated as zero')
                fee = 0.0

            signed = status in ('DEFINITE', 'CLOSED')
            if rules['status']:
                deposit_bit = signed                                  # shared rule 4: no separate deposit test
            else:
                deposit_bit = dep > 0 or status == 'CLOSED'
            flags = (1 if signed else 0) | (2 if deposit_bit else 0) | (4 if d <= snapshot else 0) | \
                    (8 if status == 'CLOSED' and due <= 0 else 0)
            if status == 'CLOSED' and due < 0:
                notes.append(f'Credit balance of ${-due:,.0f} on the account')
            if rules['status'] and owner == REP and (flags & 15) == 15 and dep <= 0 and not canc:
                dq.append(f'{name.strip()} ({d.isoformat()}) is Closed and paid in full with no deposit recorded; '
                          'it qualifies (paid in full covers the deposit condition).')

            if v == 'astorian':
                vid, eid = 0, first(h, x, 'Event Id').strip()
            else:
                rooms = first(h, x, 'Rooms')
                vid, eid = (1 if 'Le Tesserae' in rooms else 2), f'{name}|{dstr}'
            if eid in ROW_NOTES and not rules.get('short_notes'):
                notes.append(ROW_NOTES[eid])
            out.append(dict(id=eid, name=name, contact=first(h, x, 'Contact').strip(), owner=owner, venue=vid,
                            date=d.isoformat(), gt=gt, tax=tax, fee=fee, bev=bev, disc=disc, flags=flags,
                            source=first(h, x, 'Campaign Source'), note='. '.join(notes), cat=cat,
                            status=status, canc=canc, cat_export=cat_export))
    out.sort(key=lambda e: (e['date'], e['name']))
    return out, dq


def rv(e):
    return max(0.0, e['gt'] - e['tax'] - e['fee'] - e['bev'] * BEV_TAX)


def st(e):
    f = e['flags']
    return 2 if (f & 15) == 15 else 1 if (f & 3) == 3 else 0


def split(events):
    b = [0.0, 0.0, 0.0]
    for e in events:
        b[st(e)] += rv(e)
    return dict(tentative=b[0], contracted=b[1], qualified=b[2])


def project(s):
    return s['qualified'] + s['contracted'] + s['tentative'] * W_TENT


def company(events):
    """Venue-exports-only company percentages, used by restore_check.py to attribute shared-rule effects.
    The page takes its company figure from commissions/company.py (venue exports plus Jackson catering)."""
    out = {}
    for y in YEARS:
        ev = [e for e in events if e['date'][:4] == str(y)]
        s = split(ev)
        co_q, co_p = s['qualified'], project(s)
        thr = THRESHOLD[y]
        out[y] = dict(qPct=round(co_q / thr * 100, 1), pPct=round(co_p / thr * 100, 1),
                      teamQ=round(max(0.0, co_q - thr) * TEAM_RATE, 2), teamP=round(max(0.0, co_p - thr) * TEAM_RATE, 2),
                      _coQ=co_q, _coP=co_p)       # underscore keys are for the build log and restore check only
    return out


def page_row(e):
    """RULES.md 8 row layout.  The owner index is always 0 (Addie): shared rule 1 keeps every other booker out."""
    assert e['owner'] == REP, e['owner']
    return [e['id'], e['name'], e['contact'], 0, e['venue'], e['date'], e['gt'], e['tax'], e['fee'], e['bev'],
            e['disc'], e['flags'], e['source'], e['note'], e['cat']]
