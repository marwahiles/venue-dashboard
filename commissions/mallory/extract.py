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
MISFILED_PF_RATE = 0.20      # Marwah, Dec 6 2026: a grand-total "Other" of ~20% of Event Actual is the production fee
MISFILED_PF_TOL = 0.005      # within 0.5% of Event Actual (or $1)
VENUE_REV_COLS = ['Beverage', 'Venue Rental', 'Staffing', 'Consulting Packages (Staffing)', 'Misc/Rentals/Third Party',
                  'Hpd Officers', 'Catering', 'Audio/Visual', 'Other', 'Beverage Forecast', 'Food']   # never Deposit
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
        lists = [x for x in r if x and (x[0] or '').strip() != 'Grand Total']
    # Jackson records counted at $0 until Triple Seat catches up (jackson/pipeline/exclusions.py, Dec 20 2026).
    if 'Production Fee' in raw and not os.environ.get('JACKSON_NO_EXCLUDE'):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'jackson', 'pipeline'))
        import exclusions
        exclusions.apply(raw, lists, quiet=True)
    rows = [{k: (x[i] if i < len(x) else '') for i, k in enumerate(h)} for x in lists]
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
        cf = money(d.get('Convenience Fee'))
        # Grand-total "Other": a mis-filed production fee when it is ~20% of Event Actual (Marwah, Dec 6 2026).
        # It then joins the production fee, which her 2026 plan excludes. Anything else there is left in the
        # grand total (not deducted) and flagged.
        go, ea = money(d.get(last_other(h))), money(d.get('Event Actual'))
        misfiled_pf = go > 0 and ea > 0 and abs(go - MISFILED_PF_RATE * ea) <= max(1.0, MISFILED_PF_TOL * ea)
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
        go, misfiled_pf = 0.0, False
    if misfiled_pf:
        pf += go
    return dict(misfiled_pf=go if misfiled_pf else 0.0, note='',kind=kind, src='C' if kind == 'jackson' else 'V', name=name, ed=ed, status=status,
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
    gt_fail = [r for r in mine_j if r['status'] != 'LOST' and abs(r['gt'] - (money(r['raw'].get('Event Actual')) + money(r['raw'].get('Production Fee')) +
               money(r['raw'].get('Convenience Fee')) + r['tax'] + money(r['raw'].get(lo)))) > 0.02]
    rep['gt_identity_failures_her_rows'] = len(gt_fail)
    statuses = sorted({r['status'] for r in mine_j})
    rep['statuses_present'] = statuses
    for s in ('CLOSED', 'DEFINITE', 'TENTATIVE', 'PROSPECT', 'LOST'):
        if s not in statuses:
            rep['dq'].append(f'Status {s} is missing from her Jackson rows; check the saved report.')

    # ---- events where she sold both the venue and the catering (Marwah, Dec 6 2026) ----
    # She owns the venue record, and catering is on it (Catering or Food > 0) or she owns the matching Jackson
    # record (normalised name + date, or contact + date). Such venue records count in 2026 too.
    nn = lambda t: re.sub(r'[^a-z0-9]', '', re.sub(r'\(.*?\)', '', (t or '').lower()))
    cn = lambda r: ' '.join((r['raw'].get('Contact') or '').lower().split())
    her_j = [r for r in mine_j if r['status'] in ST_IX and r['ed']]
    def jackson_match(v):
        return [j for j in her_j if j['ed'] == v['ed'] and (nn(j['name']) == nn(v['name']) or
                (cn(v) and cn(j) == cn(v)))]

    # ---- her rows, filtered in the published order: lost, cancelled, zero revenue, out of scope ----
    removed = dict(lost=0, cancelled=0, zero=0, early=0)
    out = []
    rep['both_added'] = []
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
            both = False
            if kind != 'jackson':
                cat_on = money(r['raw'].get('Catering')) + money(r['raw'].get('Food'))
                jm = jackson_match(r)
                both = cat_on > 0 or bool(jm)
                if jm and cat_on > 0:
                    # never count catering twice: the venue record's catering share comes out, pro rata
                    cats = sum(money(r['raw'].get(c)) for c in VENUE_REV_COLS)
                    k = 1 - cat_on / cats if cats else 1
                    r = dict(r, gt=r['gt'] * k, tax=r['tax'] * k, cf=r['cf'] * k, bev=r['bev'] * k, pf=r['pf'] * k)
                    rep['dq'].append(f'Venue record {r["name"]} ({r["ed"].isoformat()}) carries catering also on her '
                                     f'Jackson record {jm[0]["name"]}; venue side counted without its catering share.')
            if y < FIRST_YEAR or (kind != 'jackson' and y < FIRST_VENUE_YEAR and not both):
                removed['early'] += kind == 'jackson'
                continue
            if kind != 'jackson' and y < FIRST_VENUE_YEAR:
                r = dict(r, src='B')
                rep['both_added'].append(r)
            if canc:   # shared rule 3: retained amount, counted with no deductions
                r = dict(r, tax=0.0, cf=0.0, bev=0.0, pf=0.0,
                         note='Cancelled: counts at the amount kept.')
                rep['dq'].append(f'Cancelled event counted at its retained amount: {r["name"]} '
                                 f'({r["ed"].isoformat()}), ${r["gt"]:,.2f}.')
            if r['misfiled_pf']:
                r = dict(r, note=(r['note'] + '; ' if r['note'] else '') +
                         ('Production fee was filed under Other; excluded.' if r['ed'].year < 2027 else 'Production fee was filed under Other.'))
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
    page_dq = []
    for r in out:
        if r['misfiled_pf']:
            m = (f'{r["name"]} ({r["ed"].isoformat()}): ${r["misfiled_pf"]:,.2f} in the grand-total Other column is '
                 f'{MISFILED_PF_RATE:.0%} of the menu items, so it is a mis-filed production fee and is treated as one'
                 + (' (excluded under the 2026 plan).' if r['ed'].year < 2027 else ' (included from 2027).'))
            rep['dq'].append(m); page_dq.append(m)
    for n, dt, st, v in rep['jackson_other_nonempty']:
        if st in ST_IX and dt >= f'{FIRST_YEAR}' and not any(r['misfiled_pf'] and r['name'] == n for r in out):
            rep['dq'].append(f'Jackson grand-total "Other" column holds ${v:,.2f} on {n} ({dt}), {st}. Not a production '
                             'fee (not 20% of the menu items); left in the grand total, so qualified revenue may run high by that amount.')
    no_dep_2026 = sum(1 for r in out if r['status'] == 'CLOSED' and r['dep'] <= 0)
    rep['closed_no_deposit'] = no_dep_2026

    # ---- page rows: catering by date, then venue rows in export order (as published) ----
    cat = sorted([r for r in out if r['src'] == 'C'], key=lambda r: (r['ed'], r['name']))
    ven = [r for r in out if r['src'] in ('V', 'B')]
    order = cat + ven
    EV = []
    for r in order:
        row = [r['name'], r['ven'], r['ed'].isoformat(), r2(r['gt']), r2(r['tax']), r2(r['cf']), r2(r['bev']),
               r2(r['pf']), ST_IX[r['status']], r2(r['due']), r['typ'], r2(r['dep']), r['src']]
        if r['note']:
            row.append(r['note'])
        EV.append(row)

    # ---- team threshold, as a percentage only (shared rule 1) ----
    rep['team'] = team_progress(folder, snap)
    payload = dict(VENUES=VENUES, EV=EV, DROPPED=removed['zero'], CANCELLED=removed['cancelled'],
                   LOSTN=removed['lost'], TEAM=rep['team']['page'], DQ=page_dq)
    return payload, rep, out


def team_progress(folder, snap):
    """Team-threshold progress from the shared commissions/company.py (one figure for every tracker).
    Only the percentages q (qualified) and p (qualified + contracted + 90% tentative) for 2027 and 2028 reach the
    page; her 2026 plan has no team commission. company.py's dollar keys (underscore) never leave this function."""
    import importlib.util
    path = os.path.join(HERE, '..', 'company.py')
    if not os.path.exists(path):
        # HOOK: commissions/company.py missing. Nothing is computed locally; the page shows no team percentage.
        return dict(page={}, detail='commissions/company.py not found; team percentage omitted')
    spec = importlib.util.spec_from_file_location('_commissions_company', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    pub = mod.public(mod.company_progress(folder, snap))
    page = {str(y): dict(q=pub[y]['q'], p=pub[y]['p']) for y in (2027, 2028) if y in pub}
    return dict(page=page, detail=page)
