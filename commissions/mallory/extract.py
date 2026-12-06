"""Mallory McNeill commission tracker: turn the Triple Seat exports into the page's data constants.

Rules: commissions/mallory/RULES.md, overridden where they differ by commissions/SHARED_RULES.md (Dec 6 2026).
Only Mallory's own rows go into the page. Company-wide figures are reduced to a single percentage of the
team threshold here, in the build, and nothing else about other bookers leaves this module.
"""
import csv, glob, hashlib, os, re, sys
from datetime import date, datetime

HERE = os.path.dirname(os.path.abspath(__file__))


def _load_holds():
    """Shared rule 2: the venue dashboard's PENDING_EDITS, read as a literal from pipeline/common.py
    (common.py itself imports a local config module, so it is parsed rather than imported)."""
    import ast
    src = open(os.path.join(HERE, '..', '..', 'pipeline', 'common.py')).read()
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and any(getattr(t, 'id', '') == 'PENDING_EDITS' for t in node.targets):
            return ast.literal_eval(node.value)
    raise SystemExit('PENDING_EDITS not found in pipeline/common.py')


PENDING_EDITS = _load_holds()

PERSON = 'Mallory McNeill'
VENUES = ["The Astorian", "Le Tesserae", "Aperitivo", "Jackson & Company", "Unassigned"]
VEN_IX = {v: i for i, v in enumerate(VENUES)}
ST_IX = {'PROSPECT': 0, 'TENTATIVE': 1, 'DEFINITE': 2, 'CLOSED': 3}
CANCEL_RX = re.compile(r'cancel|postpon|resched|refund|void', re.I)
MBT = 0.0536
FIRST_YEAR = 2026            # 2024 and 2025 have no plan terms (RULES.md 7.4)
FIRST_VENUE_YEAR = 2027      # 2026 is her catering book only (RULES.md 7.1)
TEAM_THRESHOLD = 10_500_000  # 2027 letter; 2028 carries 2027 terms
MENU_CATS = ['Menu', 'Beverages', 'Rentals', 'Staff Services', 'Additional Items', 'Security', 'Valet', 'Other']


# ---------- reading ----------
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


def read(path):
    """Header with duplicates renamed: the first occurrence keeps its name, later ones get __1, __2 (RULES.md 8.3).
    For Name/Status/Lost Reason the FIRST occurrence is the event; the later one belongs to the nested lead/booking block."""
    with open(path, encoding='utf-8-sig', newline='') as fh:
        r = csv.reader(fh)
        raw = next(r)
        seen, h = {}, []
        for c in raw:
            n = seen.get(c, 0)
            h.append(c if n == 0 else f'{c}__{n}')
            seen[c] = n + 1
        rows = []
        for x in r:
            if not x or (x[0] or '').strip() == 'Grand Total':
                continue
            d = {k: (x[i] if i < len(x) else '') for i, k in enumerate(h)}
            rows.append(d)
    return raw, h, rows


def identify(folder):
    """Identify the three events exports by content, never by file name."""
    found, seen = {}, set()
    for f in sorted(glob.glob(os.path.join(folder, '*.csv'))):
        md5 = hashlib.md5(open(f, 'rb').read()).hexdigest()
        if md5 in seen:
            continue
        seen.add(md5)
        raw, h, rows = read(f)
        if 'Status' not in raw or 'Event Grand Total' not in raw:
            continue                               # leads exports
        if 'Production Fee' in raw and 'Event Actual' in raw:
            kind = 'jackson'
        elif 'Hpd Officers' in raw:
            kind = 'astorian'
        elif 'Food' in raw:
            kind = 'lt'
        else:
            continue
        assert kind not in found, f'two {kind} events exports: {found[kind][0]} and {f}'
        found[kind] = (f, raw, h, rows)
    missing = {'jackson', 'astorian', 'lt'} - set(found)
    assert not missing, f'missing events exports: {sorted(missing)}'
    return found


def apply_holds(kind, d):
    """Shared rule 2: the venue dashboard's stacked-proposal holds, matched on venue + Name + Date."""
    v = {'astorian': 'astorian', 'lt': 'lt'}.get(kind)
    for e in PENDING_EDITS:
        if e['venue'] == v and d['Name'].strip() == e['name'] and d['Date'].strip() == e['date']:
            if 'set_status' in e:
                d['Status'] = e['set_status']
            if 'set_gt' in e:
                d['Event Grand Total'] = str(e['set_gt'])
            for c, val in e.get('set_cols', {}).items():
                d[c] = val
            return e
    return None


def last_other(h):
    """The credit card fee is the LAST column headed Other (RULES.md 8.3.3)."""
    o = [k for k in h if k == 'Other' or k.startswith('Other__')]
    return o[-1]


# ---------- row construction ----------
def norm(row, kind, h):
    """Common shape for one events row, any export."""
    d = row
    held = apply_holds(kind, d) if kind in ('astorian', 'lt') else None
    ed = pdate(d['Date'])
    name = d['Name'].strip()
    status = d['Status'].strip().upper()
    gt = money(d['Event Grand Total'])
    tax = money(d.get('Sales Tax'))
    if kind == 'jackson':
        cf = money(d.get('Convenience Fee'))   # the grand-total-level Other is not deducted (published behaviour); flagged instead
        bev = money(d.get('Beverages'))
        pf = money(d.get('Production Fee'))
        ven = (d.get('Offsite Venue') or '').strip()
        ven = VEN_IX.get(ven, VEN_IX['Unassigned'])
    else:
        cf = money(d.get(last_other(h)))
        bev = money(d.get('Beverage'))
        pf = money(d.get('Service Charge'))
        rooms = [r.strip() for r in (d.get('Rooms') or '').split(',') if r.strip()]
        if kind == 'lt' and rooms and all(r == 'Aperitivo' for r in rooms):
            ven = VEN_IX['Aperitivo']
        else:
            ven = VEN_IX['The Astorian'] if kind == 'astorian' else VEN_IX['Le Tesserae']
    return dict(kind=kind, src='C' if kind == 'jackson' else 'V', name=name, ed=ed, status=status,
                owner=' '.join((d.get('Owner') or '').replace('*', '').split()),
                gt=gt, tax=tax, cf=cf, bev=bev, pf=pf, due=money(d.get('Amount Due')),
                dep=money(d.get('Deposit')), typ=(d.get('Type') or '').strip(), ven=ven,
                held=held, raw=d)


def is_cancelled(r):
    return bool(CANCEL_RX.search(r['name']))


def qual_amount(r, pf_in, deduct=True):
    if not deduct:
        return max(0.0, r['gt'])
    v = r['gt'] - r['tax'] - r['cf'] - r['bev'] * MBT
    if not pf_in:
        v -= r['pf']
    return max(0.0, v)


def r2(x):
    return round(x + 0.0, 2)


def build(folder, snapshot):
    """Returns (payload dict for the page, report dict for the build log)."""
    snap = snapshot if isinstance(snapshot, date) else date.fromisoformat(snapshot)
    found = identify(folder)
    rows = {k: [norm(d, k, found[k][2]) for d in found[k][3] if (d.get('Name') or '').strip() and (d.get('Date') or '').strip()]
            for k in found}
    rep = dict(snapshot=snap.isoformat(), files={k: os.path.basename(v[0]) for k, v in found.items()},
               dq=[], removed={}, holds_applied=[])

    # ---- Jackson export checks on her rows (RULES.md 4.3, 8.3.3, 8.4) ----
    jh = found['jackson'][2]
    mine_j = [r for r in rows['jackson'] if r['owner'] == PERSON]
    keys = [(r['name'], r['ed']) for r in mine_j]
    assert len(keys) == len(set(keys)), 'Name + Date collision in her Jackson rows'
    ea_fail = [r['name'] for r in mine_j
               if abs(money(r['raw'].get('Event Actual')) - sum(money(r['raw'].get(c)) for c in MENU_CATS)) > 0.01]
    assert not ea_fail, f'Event Actual != sum of menu categories on: {ea_fail[:5]}'
    lo = last_other(jh)
    # RULES.md 8.3.3 expects this column empty on her book. It is not always: report rather than silently deduct.
    rep['jackson_other_nonempty'] = [(r['name'], r['ed'].isoformat() if r['ed'] else '', r['status'], money(r['raw'].get(lo)))
                                     for r in mine_j if money(r['raw'].get(lo)) != 0]
    gt_fail = [r for r in mine_j if r['status'] != 'LOST' and abs(r['gt'] - (money(r['raw'].get('Event Actual')) + r['pf'] +
               money(r['raw'].get('Convenience Fee')) + r['tax'] + money(r['raw'].get(lo)))) > 0.02]
    rep['gt_identity_failures_her_rows'] = len(gt_fail)
    statuses = sorted({r['status'] for r in mine_j})
    rep['statuses_present'] = statuses
    for s in ('CLOSED', 'DEFINITE', 'TENTATIVE', 'PROSPECT', 'LOST'):
        if s not in statuses:
            rep['dq'].append(f'Status {s} is missing from her Jackson rows; check the saved report.')

    # ---- her rows, filtered in the published order: lost, cancelled, zero revenue, out of scope ----
    removed = dict(lost=0, cancelled=0, zero=0, early=0)
    out, notes = [], {}
    for kind in ('jackson', 'astorian', 'lt'):
        for r in rows[kind]:
            if r['owner'] != PERSON or r['ed'] is None:
                continue
            y = r['ed'].year
            if r['status'] == 'LOST' or r['status'] not in ST_IX:
                removed['lost'] += kind == 'jackson'
                continue
            canc = is_cancelled(r)
            if canc and not (r['status'] in ('CLOSED', 'DEFINITE') and r['gt'] > 0):
                # shared rule 3: Tentative/Prospect cancellations and anything at $0 are dropped and flagged
                removed['cancelled'] += kind == 'jackson'
                if y >= FIRST_YEAR and r['status'] in ('TENTATIVE', 'PROSPECT'):
                    rep['dq'].append(f'Cancelled but still {r["status"]}: {r["name"]} ({r["ed"].isoformat()}), '
                                     f'grand total ${r["gt"]:,.2f}. Dropped; mark it Lost in Triple Seat.')
                continue
            if r['gt'] <= 0 and r['typ'] == 'Tasting':
                # zero-revenue tastings are dropped; tastings with real charges and other $0 records stay (as published)
                removed['zero'] += kind == 'jackson'
                continue
            if y < (FIRST_YEAR if kind == 'jackson' else FIRST_VENUE_YEAR):
                removed['early'] += kind == 'jackson'
                continue
            st = ST_IX[r['status']]
            if canc:   # shared rule 3: retained amount, counted with no deductions
                r = dict(r, tax=0.0, cf=0.0, bev=0.0, pf=0.0)
                notes[len(out)] = 'cancelled; grand total is the retained amount, counted with no deductions'
                rep['dq'].append(f'Cancelled event counted at its retained amount: {r["name"]} '
                                 f'({r["ed"].isoformat()}), ${r["gt"]:,.2f}.')
            if r['held']:
                rep['holds_applied'].append(f'{r["name"]} ({r["ed"].isoformat()}) held at ${r["gt"]:,.2f}')
            out.append(r)
    rep['removed'] = removed

    # ---- data quality notes (RULES.md section 9; shared rule 4) ----
    for r in out:
        tag = f'{r["name"]} ({r["ed"].isoformat()})'
        if r['ed'] < snap and r['due'] <= 0 and r['status'] in ('DEFINITE', 'TENTATIVE'):
            rep['dq'].append(f'Past-dated and paid in full but still {r["status"]}: {tag}. Close it out in Triple Seat.')
        if r['ed'] < snap and r['status'] == 'DEFINITE' and r['due'] > 0:
            rep['dq'].append(f'Past-dated DEFINITE with ${r["due"]:,.2f} still due: {tag}.')
        if r['status'] == 'CLOSED' and r['ed'].year >= 2027 and r['dep'] <= 0:
            rep['dq'].append(f'Closed with no deposit recorded (not a blocker, shared rule 4): {tag}.')
        if r['gt'] <= 0:
            rep['dq'].append(f'Zero-value {r["status"]} record kept in the book at $0: {tag}.')
        if r['due'] < 0:
            rep['dq'].append(f'Credit balance of ${-r["due"]:,.2f}: {tag}.')
    for n, dt, st, v in rep['jackson_other_nonempty']:
        if st in ST_IX and dt >= f'{FIRST_YEAR}':
            rep['dq'].append(f'Jackson grand-total "Other" column holds ${v:,.2f} on {n} ({dt}), {st}. RULES.md expects it empty; '
                             'not deducted, so qualified revenue may be overstated by up to that amount.')
    no_dep_2026 = sum(1 for r in out if r['status'] == 'CLOSED' and r['dep'] <= 0)
    rep['closed_no_deposit'] = no_dep_2026

    # ---- page rows: catering by date, then venue rows in export order (as published) ----
    cat = sorted([r for r in out if r['src'] == 'C'], key=lambda r: (r['ed'], r['name']))
    ven = [r for r in out if r['src'] == 'V']
    order = cat + ven
    note_of = {id(out[i]): n for i, n in notes.items()}
    EV = []
    for r in order:
        row = [r['name'], r['ven'], r['ed'].isoformat(), r2(r['gt']), r2(r['tax']), r2(r['cf']), r2(r['bev']),
               r2(r['pf']), ST_IX[r['status']], r2(r['due']), r['typ'], r2(r['dep']), r['src']]
        if id(r) in note_of:
            row.append(note_of[id(r)])
        EV.append(row)

    # ---- team threshold, as a percentage only (shared rule 1) ----
    rep['team'] = team_progress(rows, snap)
    payload = dict(VENUES=VENUES, EV=EV, DROPPED=removed['zero'], CANCELLED=removed['cancelled'],
                   LOSTN=removed['lost'], TEAM=rep['team']['page'])
    return payload, rep, out


def team_progress(rows, snap):
    """Company qualified revenue for the team commission, every owner, The Astorian + Le Tesserae + Aperitivo
    (venue exports) + Jackson & Company catering (the 2027 letter includes catering), same method and rules as her
    own figures (shared rules 2-5). q = qualified; p = qualified + contracted + tentative (90% venue, 100% catering),
    prospects excluded. Only percentages of the threshold leave this function for the page."""
    page, detail = {}, {}
    for y in (2027, 2028):
        q = p = 0.0
        for k in ('astorian', 'lt', 'jackson'):
            for r in rows[k]:
                if r['ed'] is None or r['ed'].year != y or r['status'] not in ST_IX:
                    continue
                # no de-duplication between portals: a venue record and a Jackson record on the same name and
                # date are separate contracts (venue and catering sold separately before Aug 2026)
                canc = is_cancelled(r)
                if r['gt'] <= 0 or (canc and r['status'] in ('TENTATIVE', 'PROSPECT')):
                    continue
                v = qual_amount(r, pf_in=True, deduct=not canc)
                st = r['status']
                if st == 'CLOSED' and r['due'] <= 0 and r['ed'] <= snap:
                    q += v; p += v
                elif st in ('CLOSED', 'DEFINITE'):
                    p += v
                elif st == 'TENTATIVE':
                    p += v * (1.0 if k == 'jackson' else 0.90)
                # prospects are left out of the company figure, as on the venue team's trackers
        page[str(y)] = dict(q=round(q / TEAM_THRESHOLD * 100, 1), p=round(p / TEAM_THRESHOLD * 100, 1))
        detail[str(y)] = dict(qualified=q, projected=p)
    return dict(page=page, detail=detail)
