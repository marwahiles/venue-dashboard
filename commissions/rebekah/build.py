"""Rebekah Wesley commission tracker: rebuild the page from a Triple Seat export folder.

Usage:
  python3 commissions/rebekah/build.py <export_dir> <snapshot YYYY-MM-DD>
        [--template commissions/rebekah/site/index.html]
        [--out commissions/rebekah/build/index.html]
        [--floor YEAR]           (scope floor; default 2026 until 2027-04-01, then the snapshot year)
        [--json payload.json]    (also write the payload and build facts as JSON)

The page is the last published tracker with only its data constants (VENUES, EV,
DROPPED_TASTINGS, DROPPED_CANCELLED), its snapshot dates and the scripted shared-rule
patches swapped in (see patch_template). Rules: commissions/rebekah/RULES.md, overridden
by commissions/SHARED_RULES.md where they differ.
"""
import argparse, csv, glob, json, os, re, sys
from collections import Counter
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import page_copy  # noqa: E402
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
OWNER = 'Rebekah Wesley'
CANCEL_RE = re.compile(r'cancel|postpone|resched|refund|void', re.I)   # shared rule 3
TEST_RE = re.compile(r'\btest\b', re.I)                               # RULES.md section 5
NEED = ['Name', 'Status', 'Date', 'Type', 'Owner', 'Event Actual', 'Event Grand Total', 'Amount Due',
        'Deposit', 'Offsite Venue', 'Offsite Address', 'Menu', 'Beverages', 'Rentals', 'Rentals   Astorian',
        'Venue Rental', 'Staff Services', 'Additional Items', 'Security', 'Valet', 'Other', 'Sales Tax',
        'Production Fee', 'Convenience Fee']
STATUS_CODE = {'TENTATIVE': 0, 'DEFINITE': 1, 'CLOSED': 2, 'PROSPECT': 3}


def money(s):
    s = (s or '').replace('$', '').replace(',', '').strip()
    neg = (s.startswith('(') and s.endswith(')')) or s.startswith('-')
    s = s.strip('()').lstrip('-')
    try:
        v = float(s or 0)
    except ValueError:
        v = 0.0
    return -v if neg else v


def iso(d):
    m, dd, y = d.strip().split(' ')[0].split('/')
    return f'{int(y):04d}-{int(m):02d}-{int(dd):02d}'


def r2(v):
    v = round(v + 0.0, 2)
    return 0.0 if v == 0 else v


def load_holds():
    """PENDING_EDITS from pipeline/common.py (shared rule 2), read without importing the pipeline."""
    src = open(os.path.join(REPO, 'pipeline', 'common.py')).read()
    i = src.index('PENDING_EDITS = [')
    j = src.index('\n]\n', i) + 2
    ns = {}
    exec(src[i:j], ns)
    return ns['PENDING_EDITS']


def find_jackson(folder):
    """Identify the Jackson events export by content, not file name."""
    hits = []
    for f in sorted(glob.glob(os.path.join(folder, '*.csv'))):
        with open(f, encoding='utf-8-sig') as fh:
            h = next(csv.reader(fh))
        if {'Offsite Address', 'Menu', 'Production Fee', 'Staff Services', 'Owner'} <= set(h):
            hits.append(f)
    assert len(hits) == 1, f'expected one Jackson events export in {folder}, found {hits}'
    return hits[0]


def read_rows(f):
    with open(f, encoding='utf-8-sig') as fh:
        r = csv.reader(fh)
        h = next(r)
        rows = [x for x in r if x and x[0].strip() and x[0] != 'Grand Total']
    pos = {}
    for i, c in enumerate(h):
        pos.setdefault(c, []).append(i)
    missing = [c for c in NEED if c not in pos]
    assert not missing, f'export is missing columns {missing}; re-pull with the RULES.md section 4 columns'
    assert len(pos['Other']) == 2, 'expected two columns headed Other (item category, then grand-total level)'
    out = []
    for x in rows:
        x = x + [''] * (len(h) - len(x))
        d = {c: x[p[0]] for c, p in pos.items()}               # first occurrence under the plain name
        for c, p in pos.items():
            if len(p) > 1:
                d[c + '#2'] = x[p[-1]]                          # last occurrence (booking level)
        out.append(d)
    return h, pos, out


ITEM_COLS = ['Menu', 'Beverages', 'Rentals', 'Rentals   Astorian', 'Venue Rental', 'Staff Services',
             'Additional Items', 'Security', 'Valet']


def other_check(rows):
    """RULES.md section 4: sum the item categories with each Other and compare to Event Actual."""
    res = {}
    for key in ('Other', 'Other#2'):
        bad = sum(1 for d in rows if abs(sum(money(d[c]) for c in ITEM_COLS) + money(d[key]) - money(d['Event Actual'])) > 0.01)
        res[key] = bad
    return res


def build(export_dir, snap, floor):
    f = find_jackson(export_dir)
    h, pos, rows = read_rows(f)
    log = [f'export: {f} ({len(rows)} rows, {len(h)} columns)']
    oc = other_check(rows)
    log.append(f"Other disambiguation, rows where items != Event Actual: first Other {oc['Other']}, second Other {oc['Other#2']}")
    item_other = 'Other' if oc['Other'] <= oc['Other#2'] else 'Other#2'
    gt_other = 'Other#2' if item_other == 'Other' else 'Other'
    assert item_other == 'Other', 'the first Other no longer reconciles to Event Actual; check the export layout'

    mine = [d for d in rows if d['Owner'].strip() == OWNER]
    log.append(f'owner filter: {len(mine)} of {len(rows)} rows are {OWNER}; {len({d["Owner"].strip() for d in rows})} distinct owners in export')
    statuses = Counter(d['Status'].strip() for d in mine)
    log.append(f'statuses present (her rows, all years): {dict(statuses)}')
    for s in ('PROSPECT', 'LOST'):
        if s not in statuses:
            log.append(f'WARNING: no {s} rows in this pull')

    holds = load_holds()
    snap_iso = snap.isoformat()
    ev, flags = [], {'cancel_dropped': [], 'cancel_retained': [], 'status_mismatch': [], 'hold_match': [],
                     'no_deposit_qualified': 0, 'past_open': [], 'neg_balance': 0, 'no_detail': 0,
                     'out_of_range': [], 'tests': [], 'recon_breaks': Counter()}
    dropped_tastings = dropped_cancelled = 0
    for d in mine:
        name, st = d['Name'].strip(), d['Status'].strip()
        if not d['Date'].strip():
            continue
        dt = iso(d['Date'])
        yr = int(dt[:4])
        if st != d.get('Status#2', st).strip():
            flags['status_mismatch'].append((name, dt, st, d['Status#2'].strip()))
        gt, actual = money(d['Event Grand Total']), money(d['Event Actual'])
        cats = {c: money(d[c]) for c in ITEM_COLS}
        cats['Other'] = money(d[item_other])
        allzero = gt == 0 and actual == 0 and all(v == 0 for v in cats.values())
        if TEST_RE.search(name) and allzero:
            flags['tests'].append((name, dt, st))
            continue
        if yr < floor:
            continue
        if yr > snap.year + 1 and st != 'LOST':
            flags['out_of_range'].append((name, dt, st))
        if st in ('LOST', 'PROSPECT') or st not in STATUS_CODE:
            continue                                            # prospect out by ruling (RULES.md section 3)
        for e in holds:
            # Shared rule 2. The holds are venue-export records with venue category columns, so they cannot be
            # applied to a Jackson record's line items; a name + date match here stops the build for a decision.
            if name.lower() == e['name'].lower() and dt == iso(e['date']):
                flags['hold_match'].append((name, dt, e['name'], e['date']))
        cancelled = bool(CANCEL_RE.search(name))
        if cancelled:                                           # shared rule 3
            if st in ('CLOSED', 'DEFINITE') and gt > 0:
                flags['cancel_retained'].append((name, dt, st, gt))
            else:
                flags['cancel_dropped'].append((name, dt, st, gt))
                dropped_cancelled += 1
                continue
        if d['Type'].strip().lower() == 'tasting' and gt == 0 and actual == 0:
            # zero-revenue tastings (RULES.md section 5). Keyed on Type = Tasting, as the published
            # tracker did: blank-type records with "Tasting" in the name are kept.
            dropped_tastings += 1
            continue
        due = money(d['Amount Due'])
        code = STATUS_CODE[st]
        venue = d['Offsite Venue'].strip() or 'Offsite / unassigned'
        if cancelled and code in (1, 2):
            # retained cancellation revenue: the Grand Total, no deductions (shared rule 3)
            row = [name, dt, venue, d['Type'].strip(), 0.0, 0.0, 0.0, 0.0, gt, 0.0, 0.0, 0.0, code, due, 0, gt, 1, 0.0]
        else:
            rent = cats['Rentals'] + cats['Rentals   Astorian']
            # add-ons (field 17) are the part of "other" that the 2027 letter's page 2 note counts at markup only:
            # decor, valet, entertainment, ice sculptures, security officers (countersigned Dec 15 2026). They stay
            # inside field 8 too, so 2026 and older pages read exactly as before.
            addon = cats['Additional Items'] + cats['Security'] + cats['Valet']
            oth = addon + cats['Venue Rental'] + cats['Other']
            hold = 1 if code in (0, 1) and dt < snap_iso and due <= 0 else 0
            row = [name, dt, venue, d['Type'].strip(), cats['Menu'], cats['Beverages'], rent, cats['Staff Services'],
                   oth, money(d['Production Fee']), money(d['Convenience Fee']), money(d['Sales Tax']), code, due, hold, gt,
                   0, addon]
            if hold:
                flags['past_open'].append((name, dt, st))
        recon = actual + money(d['Production Fee']) + money(d['Convenience Fee']) + money(d[gt_other]) + money(d['Sales Tax'])
        if abs(recon - gt) > 0.01:
            flags['recon_breaks'][(yr, st)] += 1
        if gt and actual == 0:
            flags['no_detail'] += 1
        if due < 0:
            flags['neg_balance'] += 1
        if code == 2 and due <= 0 and money(d['Deposit']) == 0:
            flags['no_deposit_qualified'] += 1
        ev.append(row)

    ev.sort(key=lambda r: r[1])                                 # stable: export order within a date
    venues = ['Offsite / unassigned']
    for r in ev:
        if r[2] not in venues:
            venues.append(r[2])
    for r in ev:
        r[2] = venues.index(r[2])
        for i in (4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17):
            r[i] = r2(r[i])
    facts = dict(export=f, snapshot=snap_iso, floor=floor, events=len(ev), dropped_tastings=dropped_tastings,
                 dropped_cancelled=dropped_cancelled, item_other=item_other)
    return dict(VENUES=venues, EV=ev, facts=facts, flags=flags, log=log)


# ---------------------------------------------------------------- page assembly
def js(v):
    return json.dumps(v, ensure_ascii=False, separators=(',', ':'))


def long_date(d):
    return d.strftime('%B ') + str(d.day) + d.strftime(', %Y')


def sub1(pat, rep, h, label, count=1):
    h2, n = re.subn(pat, rep, h)
    assert n == count, f'{label}: expected {count} replacement(s), got {n}'
    return h2


def patch_template(h):
    """Scripted page changes required by SHARED_RULES.md. Each is idempotent so the
    patched page can itself serve as next week's template."""
    # Shared rule 4: qualified needs the event date on or before the snapshot.
    old = 'const isQual = e => e[F.ST]===2 && e[F.DUE]<=0;'
    new = ("const SNAP_ISO = SNAPSHOT.getFullYear()+'-'+String(SNAPSHOT.getMonth()+1).padStart(2,'0')+'-'+String(SNAPSHOT.getDate()).padStart(2,'0');\n"
           "const isQual = e => e[F.ST]===2 && e[F.DUE]<=0 && e[F.DATE]<=SNAP_ISO;")
    if old in h:
        h = h.replace(old, new, 1)
    assert new in h, 'isQual patch missing'
    # A closed, paid event dated after the snapshot is contracted, not qualified: say why on the Events tab.
    old = "else if (e[F.ST]===2 && e[F.DUE]>0) o.push('closed');"
    new = old + "\n  else if (e[F.ST]===2 && e[F.DATE]>SNAP_ISO) o.push('closed and paid, event date still ahead');"
    if new not in h:
        assert h.count(old) == 1, 'blockers patch anchor missing'
        h = h.replace(old, new, 1)
    # (The Events note wording, including the tasting count, now lives in page_copy.py.)
    # Shared rule 3: retained cancellation revenue is labelled where it appears.
    old = "'<td>'+e[F.NAME]+'<span class=\"sub\">'+VENUES[e[F.VEN]]+(e[F.TYPE]?' &middot; '+e[F.TYPE]:'')+'</span></td>'+\n      '<td><span class=\"pill '"
    new = "'<td>'+e[F.NAME]+'<span class=\"sub\">'+VENUES[e[F.VEN]]+(e[F.TYPE]?' &middot; '+e[F.TYPE]:'')+(e[F.CXL]?' &middot; cancelled, retained amount counted with no deductions':'')+'</span></td>'+\n      '<td><span class=\"pill '"
    if old in h:
        h = h.replace(old, new, 1)
    assert new in h, 'cancel-label patch missing'
    old = 'HOLD:14,GT:15};'
    new = 'HOLD:14,GT:15,CXL:16};'
    if old in h:
        h = h.replace(old, new, 1)
    assert new in h, 'field-map patch missing'
    return patch_addons(h)


def ensure(h, old, new, label):
    """Idempotent single replacement: done if `new` is already there, else `old` must appear exactly once."""
    if new in h:
        return h
    assert h.count(old) == 1, f'{label}: anchor not found exactly once'
    return h.replace(old, new, 1)


def patch_addons(h):
    """2027 letter, page 2 note, countersigned by Rebekah Dec 15 2026 and agreed by Seb: additional items
    (decor, valet, entertainment, ice sculptures, security officers) count at the markup only, like rentals.
    Field 17 carries the add-on dollars (Additional Items + Security + Valet), already inside field 8. 2026 is
    unchanged: its plan keeps add-ons at gross. The markup uses the same placeholder as rentals (rentMargin)
    until Rebekah's cost spreadsheet is loaded (Marwah, Jan 1 2027)."""
    h = ensure(h, 'GT:15,CXL:16};', 'GT:15,CXL:16,ADD:17};', 'field map ADD')
    h = ensure(h, "   single line. 2026 is settled. 2027 is taken from the signed letter of\n"
                  "   October 30 2026; the properties marked OPEN are not resolved and are\n"
                  "   listed on the page itself so nobody reads them as settled.",
                  "   single line. 2026 is settled. 2027 is taken from the letter of October 30\n"
                  "   2026, countersigned December 15 2026 with the page 2 note on add-ons.\n"
                  "   Anything still open is listed on the page itself.", 'plan header comment')
    h = ensure(h, "    rentMargin:   1.00,\n",
                  "    rentMargin:   1.00,\n    addons:       'gross',                    // decor, valet, security etc. at full value\n",
                  '2026 addons')
    h = ensure(h, "    staff:        'gross',                    // OPEN: not on either list in the letter\n"
                  "    rentals:      'margin',                   // agreed, but absent from the letter\n"
                  "    rentMargin:   0.67,                       // OPEN: placeholder from the worked\n"
                  "                                              // example ($10 cost on a $30 charge),\n"
                  "                                              // not measured. Replace with actuals.\n",
                  "    staff:        'gross',                    // not named in the letter and not excluded\n"
                  "    rentals:      'margin',                   // markup only: page 2 note, countersigned 12.15.26\n"
                  "    addons:       'margin',                   // same note: decor, valet, entertainment,\n"
                  "                                              // ice sculptures, security officers\n"
                  "    rentMargin:   0.67,                       // placeholder from the worked example ($10 cost\n"
                  "                                              // on a $30 charge) until her cost records load\n",
                  '2027 plan lines')
    h = ensure(h, "    open:         ['Staff services appear on neither the included nor the excluded list. Carried here at gross, matching 2026.',\n"
                  "                   'Rentals are counted at margin by agreement, but that rule does not appear in the letter.',\n"
                  "                   'No rental cost data exists in Tripleseat. The margin is a placeholder from a worked example, not a measurement.']",
                  "    open:         ['Rentals and add-ons count at the markup only. Until her cost records are loaded, the markup is a placeholder of 67% of the charge.']",
                  '2027 open list')
    h = ensure(h, "  else if (p.rentals==='margin') v += e[F.RENT]*p.rentMargin;\n",
                  "  else if (p.rentals==='margin') v += e[F.RENT]*p.rentMargin;\n"
                  "  if (p.addons==='margin')  v -= (e[F.ADD]||0)*(1-p.rentMargin);\n", 'qualP addons')
    h = ensure(h, "  if (p.rentals==='margin')      v += e[F.RENT]*(1-p.rentMargin);\n",
                  "  if (p.rentals==='margin')      v += e[F.RENT]*(1-p.rentMargin);\n"
                  "  if (p.addons==='margin')       v += (e[F.ADD]||0)*(1-p.rentMargin);\n", 'exclP addons')
    h = ensure(h, "['Other',sum(qlist,e=>e[F.OTH]),'#b4b2a9']",
                  "['Other',sum(qlist,e=>e[F.OTH]-(P.addons==='margin'?(e[F.ADD]||0)*(1-P.rentMargin):0)),'#b4b2a9']",
                  'chart other')
    h = ensure(h, "rentExcl=(P.rentals==='margin')?sum(qlist,e=>e[F.RENT])*(1-P.rentMargin):0;\n",
                  "rentExcl=(P.rentals==='margin')?sum(qlist,e=>e[F.RENT])*(1-P.rentMargin):0;\n"
                  "  const addExcl=(P.addons==='margin')?sum(qlist,e=>(e[F.ADD]||0))*(1-P.rentMargin):0;\n", 'addExcl')
    h = ensure(h, "Excluded. Only the upcharge counts.</td></tr>' : '')+\n",
                  "Excluded. Only the upcharge counts.</td></tr>' : '')+\n"
                  "    (P.addons==='margin' ? '<tr class=\"dr\"><td>Add-on pass-through cost</td><td class=\"num\">'+fmt(addExcl)+'</td><td class=\"sub\" style=\"display:table-cell\">Excluded. Only the markup counts.</td></tr>' : '')+\n",
                  'exclusions row')
    h = ensure(h, "fmt(pfExcl+rentExcl+cf+tx+liq)", "fmt(pfExcl+rentExcl+addExcl+cf+tx+liq)", 'exclusions total')
    return h


def assemble(template, data, snap):
    h = open(template).read()
    old_snap = re.search(r"const SNAPSHOT\s*=\s*new Date\('(\d{4}-\d{2}-\d{2})T00:00:00'\);", h)
    assert old_snap, 'SNAPSHOT constant not found in template'
    old = date.fromisoformat(old_snap.group(1))
    h = h.replace(old_snap.group(0), f"const SNAPSHOT    = new Date('{snap.isoformat()}T00:00:00');")
    # prose dates: only the old snapshot date, never other dates (RULES.md section 9 step 5)
    if old != snap:
        n_before = h.count(long_date(old))
        assert n_before >= 2, f'expected the old snapshot date in header and footer, found {n_before}'
        h = h.replace(long_date(old), long_date(snap))
    h = patch_template(h)
    h = page_copy.apply(h, long_date(snap))   # wording only, no numbers (Marwah, Dec 6 2026)
    ev = [r + [1 if r[0] and CANCEL_RE.search(r[0]) and r[12] in (1, 2) else 0] if len(r) == 16 else r for r in data['EV']]
    h = sub1(r'const VENUES=\[.*?\];\n', lambda m: 'const VENUES=' + js(data['VENUES']) + ';\n', h, 'VENUES')
    h = sub1(r'const EV=\[.*?\];\n', lambda m: 'const EV=' + js(ev) + ';\n', h, 'EV')
    h = sub1(r'const DROPPED_TASTINGS=\d+, DROPPED_CANCELLED=\d+;',
             f"const DROPPED_TASTINGS={data['facts']['dropped_tastings']}, DROPPED_CANCELLED={data['facts']['dropped_cancelled']};", h, 'DROPPED')
    return h


def headline(data, snap):
    """The page's own 2026/2027 arithmetic, replayed in Python for the build log."""
    out = {}
    plans = {2026: dict(tiers=[(1000000, .03)], staff=1, rent=1.0, addon=1.0, pf=0),
             2027: dict(tiers=[(1000000, .03), (1300000, .04)], staff=1, rent=0.67, addon=0.67, pf=1)}
    def qual(e, p):
        add = e[17] if len(e) > 17 else 0
        return (e[4] + e[5] * (1 - .8 * .067) + (e[8] - add) + add * p['addon'] + e[7] * p['staff'] + e[6] * p['rent']
                + (e[9] if p['pf'] else 0))
    def comm(v, p):
        c = 0
        for i, (fr, rate) in enumerate(p['tiers']):
            to = p['tiers'][i + 1][0] if i + 1 < len(p['tiers']) else float('inf')
            c += max(0, min(v, to) - fr) * rate
        return c
    s_iso = snap.isoformat()
    for y in sorted({int(e[1][:4]) for e in data['EV']}):
        p = plans.get(y, plans[2026])
        lst = [e for e in data['EV'] if int(e[1][:4]) == y]
        q = sum(qual(e, p) for e in lst if e[12] == 2 and e[13] <= 0 and e[1] <= s_iso)
        c = sum(qual(e, p) for e in lst if e[12] in (1, 2) and not (e[12] == 2 and e[13] <= 0 and e[1] <= s_iso))
        t = sum(qual(e, p) for e in lst if e[12] == 0)
        held = [e for e in lst if e[14] == 1 and qual(e, p) > 0]
        out[y] = dict(qualified=round(q, 2), contracted=round(c, 2), tentative=round(t, 2), projected=round(q + c + t, 2),
                      commission=round(comm(q, p), 2), projected_commission=round(comm(q + c + t, p), 2),
                      threshold_pct=round(q / 1000000 * 100, 1), events=len(lst), qualified_events=sum(1 for e in lst if e[12] == 2 and e[13] <= 0 and e[1] <= s_iso),
                      held=len(held), held_value=round(sum(qual(e, p) for e in held), 2))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('export_dir')
    ap.add_argument('snapshot')
    ap.add_argument('--template', default=os.path.join(HERE, 'site', 'index.html'))
    ap.add_argument('--out', default=os.path.join(HERE, 'build', 'index.html'))
    ap.add_argument('--floor', type=int, help='scope floor year; default 2026 until 2027-04-01, then the snapshot year')
    ap.add_argument('--json')
    a = ap.parse_args()
    snap = date.fromisoformat(a.snapshot)
    # Marwah, Dec 6 2026: keep 2026 visible into January while December 2026 events close and Q4 is paid.
    floor = a.floor or (2026 if snap < date(2027, 4, 1) else snap.year)
    print(f'scope floor: {floor}')
    data = build(a.export_dir, snap, floor)
    for l in data['log']:
        print(l)
    fl = data['flags']
    print(f"kept {data['facts']['events']} events; dropped {data['facts']['dropped_tastings']} zero-revenue tastings, {data['facts']['dropped_cancelled']} cancelled")
    assert not fl['hold_match'], f"a stacked-proposal hold matches a record in this book, decide how to apply it: {fl['hold_match']}"
    print(f"stacked-proposal holds checked: {len(load_holds())} in PENDING_EDITS, none on this book")
    for k in ('cancel_retained', 'cancel_dropped', 'status_mismatch', 'past_open', 'tests', 'out_of_range'):
        if fl[k]:
            print(f'{k}: {fl[k]}')
    print(f"closed and paid with no deposit recorded: {fl['no_deposit_qualified']}; negative balances: {fl['neg_balance']}; totals with no line detail: {fl['no_detail']}")
    print('reconciliation breaks by (year, status):', dict(fl['recon_breaks']))
    hl = headline(data, snap)
    for y, v in hl.items():
        print(y, v)
    page = assemble(a.template, data, snap)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    open(a.out, 'w').write(page)
    print('wrote', a.out)
    if a.json:
        json.dump(dict(VENUES=data['VENUES'], EV=data['EV'], facts=data['facts'], headline=hl,
                       flags={k: (dict((str(kk), vv) for kk, vv in v.items()) if isinstance(v, Counter) else v) for k, v in fl.items()}),
                  open(a.json, 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
