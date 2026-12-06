"""Emily McDonald commission tracker: rebuild the page from a Triple Seat export folder.

Usage:
    python3 commissions/emily/build.py <export dir> <snapshot YYYY-MM-DD> [out.html] [--template page.html]

<export dir> holds the weekly Triple Seat CSVs (events and leads, any file names: files are identified
by content). Only events exports are read. [out.html] defaults to commissions/emily/build/index.html.
The template defaults to commissions/emily/site/index.html, the last published page: its HTML, CSS and JS
are kept, the data constants are swapped, and the scripted structural patches below (SHARED_RULES.md)
are applied. Every patch is idempotent, so the script runs the same on the Dec 1 2026 page or on a page
this script already wrote.

Rules: commissions/emily/RULES.md (plan terms, columns, flags) overridden by commissions/SHARED_RULES.md
(decided Dec 6 2026): privacy (1), stacked-proposal holds from pipeline/common.py PENDING_EDITS (2),
cancelled events (3), contracted / qualified definitions (4), Grand Total method (5).

Also writes, next to out.html:
    data.json   every value embedded in the page, plus headline figures (for the restore check / diffs)
    notes.txt   data-quality flags for Marwah (never published)
"""
import ast, csv, glob, hashlib, json, math, os, re, sys
from datetime import date, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OWNER = 'Emily McDonald'
YEARS = (2026, 2027)
LIVE = ('CLOSED', 'DEFINITE', 'TENTATIVE')
CANCEL_RE = re.compile(r'cancel|postpone|resched|refund|void', re.I)       # SHARED_RULES 3
SIGNING_FROM = date(2026, 9, 1)            # "You started selling Aperitivo full time in September"
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September',
          'October', 'November', 'December']
WORDS = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']


# ───────────────────────── reading ─────────────────────────
def money(s):
    s = (s or '').replace('$', '').replace(',', '').strip()
    neg = (s.startswith('(') and s.endswith(')'))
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


def pending_edits():
    """PENDING_EDITS from pipeline/common.py, read without importing it (common imports config, which
    creates folders). One correction there fixes every dashboard (SHARED_RULES 2)."""
    src = open(os.path.join(ROOT, 'pipeline', 'common.py')).read()
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and any(getattr(t, 'id', '') == 'PENDING_EDITS' for t in node.targets):
            return ast.literal_eval(node.value)
    raise SystemExit('PENDING_EDITS not found in pipeline/common.py')


def load_events(folder):
    """{location: (path, header, rows)} for every events export in the folder, by content.
    rows keep their position among the file's data rows (the page's event id)."""
    out, seen = {}, set()
    for f in sorted(glob.glob(os.path.join(folder, '*.csv'))):
        md5 = hashlib.md5(open(f, 'rb').read()).hexdigest()
        if md5 in seen:
            continue
        seen.add(md5)
        with open(f, encoding='utf-8-sig') as fh:
            r = csv.reader(fh)
            h = next(r)
            rows = list(r)
        if not ('Status' in h and 'Rooms' in h and 'Location' in h and 'Event Grand Total' in h):
            continue                                    # leads exports and anything else
        li = h.index('Location')
        data = [(i, x) for i, x in enumerate(rows) if x and x[0] != 'Grand Total' and len(x) > li]
        locs = {x[li] for _, x in data if x[li].strip()}
        assert len(locs) == 1, f'{f}: expected one location, found {sorted(locs)}'
        loc = locs.pop()
        assert loc not in out, f'two events exports for {loc}: {out[loc][0]} and {f}'
        out[loc] = (f, h, data)
    assert 'Le Tesserae' in out, 'no Le Tesserae events export in ' + folder
    assert 'The Astorian' in out, 'no Astorian events export in ' + folder
    return out


def as_dict(h, x):
    """Repeated column names: first occurrence under the plain name, LAST occurrence under name+'#last'.
    RULES 3: the credit card fee is the last 'Other' column (after Service Charge)."""
    d = {}
    for i, k in enumerate(h):
        v = x[i] if i < len(x) else ''
        if k in d:
            d[k + '#last'] = v
        else:
            d[k] = v
    return d


# ───────────────────────── the plan ─────────────────────────
def venue_code(loc, rooms):
    """0 Aperitivo, 1 Parlor at Hawthorne, 2 Le Tesserae room (shown and counted as Aperitivo).
    None = outside the plan (The Astorian, or any other location)."""
    rs = [r.strip() for r in rooms.split(',') if r.strip()]
    if any('Parlor' in r for r in rs):
        return 1
    if loc != 'Le Tesserae':
        return None
    return 0 if rs and all(r == 'Aperitivo' for r in rs) else 2


def iso(d):
    return d.isoformat() if d else ''


def build_rows(ex, snap, holds, notes):
    """Emily's events as the page's 16-field rows (+ optional 17th note field), and the side data."""
    EV, side = [], {}
    held_hit = []
    for loc, (f, h, data) in ex.items():
        vkey = {'Le Tesserae': 'lt', 'The Astorian': 'astorian'}.get(loc)
        for idx, x in data:
            d = as_dict(h, x)
            status = d['Status'].strip()
            if not status:
                continue
            for e in holds:                                   # SHARED_RULES 2
                if e['venue'] == vkey and d['Name'].strip() == e['name'] and d['Date'] == e['date']:
                    if 'set_status' in e: d['Status'] = status = e['set_status']
                    if 'set_gt' in e: d['Event Grand Total'] = str(e['set_gt'])
                    for c, v in e.get('set_cols', {}).items(): d[c] = v
                    if d['Owner'].strip() == OWNER:
                        held_hit.append(e['name'])
                        notes.append(f'HOLD applied (SHARED_RULES 2): {e["name"]} {e["date"]} set to ${e["set_gt"]:,.2f}')
            owner = d['Owner']
            ed = pdate(d['Date'])
            if 'Emily McDonald' in owner and owner.strip() != OWNER:
                if status != 'LOST':
                    notes.append(f'OWNER VARIANT on a live record: "{owner}" {d["Name"].strip()} {d["Date"]} {status} (not counted)')
                side.setdefault('variants', set()).add(owner.strip())
            if owner.strip() != OWNER or status not in LIVE or not ed or ed.year not in YEARS:
                continue
            v = venue_code(loc, d['Rooms'])
            name = d['Name'].strip()
            gt = money(d['Event Grand Total'])
            if v is None:
                notes.append(f'OUTSIDE PLAN: {name} at {loc} ({d["Rooms"]}), {ed} {status} ${gt:,.2f}; not counted')
                continue
            tax, fee, bev = money(d['Sales Tax']), money(d['Other#last']), money(d['Beverage'])
            note = ''
            if CANCEL_RE.search(name):                         # SHARED_RULES 3
                if status in ('CLOSED', 'DEFINITE') and gt > 0:
                    tax = fee = bev = 0.0
                    note = 'Cancelled: retained amount counted in full, no deductions'
                    notes.append(f'CANCELLED, retained (SHARED_RULES 3): {name} {ed} {status} ${gt:,.2f} counted with no deductions')
                else:
                    notes.append(f'CANCELLED, dropped (SHARED_RULES 3): {name} {ed} {status} ${gt:,.2f}; mark it Lost in Triple Seat')
                    continue
            due = money(d['Amount Due'])
            signed = status in ('DEFINITE', 'CLOSED')
            executed = ed <= snap                                # SHARED_RULES 4: on or before the snapshot
            paid = executed and round(due, 2) <= 0               # SHARED_RULES 4: Amount Due <= 0
            flags = (3 if signed else 0) | (4 if executed else 0) | (8 if paid else 0) | \
                    (16 if (status == 'CLOSED' and paid) else 0)
            created, closed = pdate(d['Date Created']), pdate(d['Closed Date'])
            row = [str(idx), name, ' '.join(d['Contact'].split()), v, iso(ed), bev, gt, tax, fee,
                   money(d['Discounts']), flags, d['Campaign Source'].strip(), due, iso(created), iso(closed),
                   int(money(d['Guests']))]
            if note:
                row.append(note)
            EV.append(row)
            side[str(idx)] = dict(status=status, definite=pdate(d['Definite Date']), loc=loc, rooms=d['Rooms'])
    EV.sort(key=lambda r: (r[4], int(r[0])))
    return EV, side, held_hit


def rv(r):
    return max(0.0, r[6] - r[7] - r[8] - r[5] * 0.80 * 0.067)


def st(r):
    f = r[10]
    return 2 if (f & 31) == 31 else 1 if (f & 3) == 3 else 0


def headline(EV, year):
    L = [r for r in EV if int(r[4][:4]) == year]
    b = {0: 0.0, 1: 0.0, 2: 0.0}
    ap = {0: 0.0, 1: 0.0, 2: 0.0}
    pa = {0: 0.0, 1: 0.0, 2: 0.0}
    for r in L:
        b[st(r)] += rv(r)
        (pa if r[3] == 1 else ap)[st(r)] += rv(r)
    proj = lambda s: s[2] + s[1] + s[0] * 0.9
    def comm(a, p):
        return (a + p - 850000) * 0.02 if (a + p >= 850000 and a >= 500000 and p >= 350000) else 0.0
    return dict(events=len(L), qualified_events=sum(1 for r in L if st(r) == 2),
                qualified=round(b[2], 2), contracted=round(b[1], 2), tentative=round(b[0], 2),
                projected=round(proj(b), 2), progress_pct=round(proj(b) / 850000 * 100, 1),
                aperitivo_pct=round(proj(ap) / 500000 * 100, 1), parlor_pct=round(proj(pa) / 350000 * 100, 1),
                earned_commission=comm(ap[2], pa[2]), projected_commission=comm(proj(ap), proj(pa)))


def close_p90(ex, snap):
    """RULES 8: 90th percentile of (Closed Date - event date) over every 2026 CLOSED event in the Le Tesserae
    location export (all bookers; reproduces the published 28 days on Dec 1 2026). Nearest-rank percentile.
    Only the resulting day count is written to the page."""
    f, h, data = ex['Le Tesserae']
    gaps = []
    for _, x in data:
        d = as_dict(h, x)
        ed, cd = pdate(d['Date']), pdate(d['Closed Date'])
        if d['Status'].strip() == 'CLOSED' and ed and ed.year == 2026 and cd and ed <= snap:
            gaps.append((cd - ed).days)
    gaps.sort()
    if not gaps:
        return 28, gaps
    return gaps[max(0, math.ceil(0.9 * len(gaps)) - 1)], gaps


def signed_text(EV, side, snap):
    """Green box line 1 (RULES 9.3): CLOSED and DEFINITE events with a Definite Date on or after Sep 1 2026."""
    S = [r for r in EV if side[r[0]]['status'] in ('CLOSED', 'DEFINITE') and side[r[0]]['definite']
         and SIGNING_FROM <= side[r[0]]['definite'] <= snap]
    by = {}
    for r in S:
        m = side[r[0]]['definite']
        by[(m.year, m.month)] = by.get((m.year, m.month), 0) + 1
    total = sum(rv(r) for r in S)
    # name the two most recent completed months, then the current month if it has any signings so far
    cur = (snap.year, snap.month)
    prev = [((snap.year, snap.month - i) if snap.month - i > 0 else (snap.year - 1, snap.month - i + 12))
            for i in (2, 1)]
    prev = [m for m in prev if m >= (SIGNING_FROM.year, SIGNING_FROM.month)]
    parts = [f'{by.get(m, 0)} in {MONTHS[m[1] - 1]}' for m in prev]
    if by.get(cur):
        parts.append(f'{by[cur]} so far in {MONTHS[cur[1] - 1]}')
    detail = (', including ' + (' and '.join(parts) if len(parts) <= 2 else ', '.join(parts[:-1]) + ' and ' + parts[-1])) if parts else ''
    return (f"Since then you've signed {len(S)} events worth ${round(total):,}{detail}.", len(S), round(total, 2), by)


def ap_count(ex):
    """All bookers' 2026 events in the Aperitivo room only, CLOSED/DEFINITE/TENTATIVE (RULES 9.3, the old
    AP_ALL.events). Count only: SHARED_RULES 1 removes every dollar figure for other bookers."""
    f, h, data = ex['Le Tesserae']
    n = 0
    for _, x in data:
        d = as_dict(h, x)
        ed = pdate(d['Date'])
        if d['Status'].strip() in LIVE and ed and ed.year == 2026 and d['Rooms'].strip() == 'Aperitivo' \
                and not (CANCEL_RE.search(d['Name']) and (d['Status'].strip() == 'TENTATIVE' or money(d['Event Grand Total']) <= 0)):
            n += 1
    return n


# ───────────────────────── the page ─────────────────────────
PATCHES = [   # (old text in the Dec 1 2026 page, replacement, marker that shows the patch is already in)
    # SHARED_RULES 1: no company dollar totals. AP_ALL carried all-booker Aperitivo revenue, average and median,
    # and the green box showed Emily's share of it, from which the all-booker total (and so everyone else's
    # revenue) can be worked out. Only the event count stays.
    ('/* All-booker Aperitivo figures for 2026 from the same export, for comparison only */\n'
     'const AP_ALL = { events: 37, revenue: 344299, avg: 9305, median: 7642, guests: 58 };',
     '/* All-booker 2026 Aperitivo-room event count. Count only: no dollar figures for other bookers (SHARED_RULES 1) */\n'
     'const AP_COUNT = 0;',
     'const AP_COUNT = '),
    ("' of Aperitivo\\'s ' + AP_ALL.events + ' events this year, ' +\n"
     "      Math.round(sum(apYear, rv) / AP_ALL.revenue * 100) + '% of the venue\\'s event revenue across all bookers.';",
     "' of Aperitivo\\'s ' + AP_COUNT + ' events this year.';",
     "' + AP_COUNT + ' events this year.';"),
    # green box line 1, formerly hand-typed, now generated (RULES 9.3)
    ("<strong>You started selling Aperitivo full time in September.</strong> Since then you\\'ve signed 18 events worth $132,877, including 8 in October and 6 in November.<br>' +",
     "<strong>You started selling Aperitivo full time in September.</strong> ' + SIGNED_TEXT + '<br>' +",
     "' + SIGNED_TEXT + '<br>'"),
    ("const CLOSE_P90 = ",
     "const SIGNED_TEXT = \"\";\nconst CLOSE_P90 = ",
     "const SIGNED_TEXT = "),
    # SHARED_RULES 3: optional 17th field carries a note (cancelled, retained amount counted in full)
    ("        (flags.length ? '<span class=\"sub\">' + flags.join(' &middot; ') + '</span>' : '') +\n",
     "        (flags.length ? '<span class=\"sub\">' + flags.join(' &middot; ') + '</span>' : '') +\n"
     "        (e[16] ? '<span class=\"sub\">' + e[16] + '</span>' : '') +\n",
     "(e[16] ? "),
]


def patch(h):
    """Apply each structural patch exactly once; skip it when its marker shows a page this script wrote."""
    for old, new, marker in PATCHES:
        if marker in h:
            continue
        assert h.count(old) == 1, 'patch not applicable: ' + old[:120]
        h = h.replace(old, new)
        assert marker in h
    return h


def swap_const(h, name, js):
    m = re.search(r'const ' + name + r' = (.*?);\n', h)
    assert m and len(re.findall(r'const ' + name + r' = ', h)) == 1, name
    return h[:m.start(1)] + js + h[m.end(1):]


def label(d):
    return d.strftime('%B ') + str(d.day) + d.strftime(', %Y')


def main(argv):
    args = [a for a in argv if not a.startswith('--')]
    tpl = os.path.join(HERE, 'site', 'index.html')
    if '--template' in argv:
        tpl = argv[argv.index('--template') + 1]
        args.remove(tpl)
    folder, snap_s = args[0], args[1]
    out = args[2] if len(args) > 2 else os.path.join(HERE, 'build', 'index.html')
    snap = date.fromisoformat(snap_s)
    notes = []
    ex = load_events(folder)
    holds = pending_edits()
    EV, side, held_hit = build_rows(ex, snap, holds, notes)

    p90, gaps = close_p90(ex, snap)
    text, n_signed, signed_total, by_month = signed_text(EV, side, snap)
    apc = ap_count(ex)

    h = patch(open(tpl, encoding='utf-8').read())
    h = swap_const(h, 'EV', json.dumps(EV, ensure_ascii=False).replace('</', '<\\/'))
    h = swap_const(h, 'AP_COUNT', str(apc))
    h = swap_const(h, 'SIGNED_TEXT', json.dumps(text, ensure_ascii=False))
    h = re.sub(r"const CLOSE_P90 = \d+;", f'const CLOSE_P90 = {p90};', h)
    h, n = re.subn(r"const SNAPSHOT = new Date\('\d{4}-\d{2}-\d{2}T00:00:00'\);",
                   f"const SNAPSHOT = new Date('{snap.isoformat()}T00:00:00');", h)
    assert n == 1
    h, n1 = re.subn(r'Tripleseat snapshot [A-Z][a-z]+ \d{1,2}, \d{4}', 'Tripleseat snapshot ' + label(snap), h)
    h, n2 = re.subn(r'Built from the Tripleseat export of [A-Z][a-z]+ \d{1,2}, \d{4}',
                    'Built from the Tripleseat export of ' + label(snap), h)
    assert n1 == 1 and n2 == 1, (n1, n2)

    # data-quality flags for Marwah (RULES 12.7, SHARED_RULES 3/4); never on the page
    for r in EV:
        s = side[r[0]]
        if r[10] & 4 and not r[10] & 8:
            notes.append(f'BALANCE DUE after the event: {r[1]} {r[4]} ${r[12]:,.2f} due on ${r[6]:,.2f}')
        if s['status'] == 'DEFINITE' and r[10] & 8:
            notes.append(f'PAID, NOT CLOSED OUT: {r[1]} {r[4]} DEFINITE with $0 due; close it in Triple Seat to qualify')
        if s['status'] in ('DEFINITE', 'CLOSED') and r[6] <= 0:
            notes.append(f'ZERO-VALUE {s["status"]}: {r[1]} {r[4]} (possible internal event; awaiting confirmation)')
    for nm in ('Candace Metz Photo Session', 'Basil Hayden Cognac Launch', 'The Chirados Tasting'):
        for r in EV:
            if r[1].startswith(nm):
                notes.append(f'INTERNAL EVENT? (RULES 4, awaiting leadership): {r[1]} {r[4]} counted at ${rv(r):,.2f} qualified')
    if not any(r[3] == 1 for r in EV):
        notes.append('PARLOR: no Parlor at Hawthorne events in any export yet')
    if side.get('variants'):
        notes.append('OWNER VARIANTS on Emily records (all excluded): ' + ', '.join(sorted(side['variants'])))
    notes.append(f'CLOSE_P90 = {p90} days (90th percentile of close-out lag, {len(gaps)} closed 2026 Le Tesserae-location events; published Dec 1: 28)')
    notes.append(f'Signed since Sep 1 by Definite month: ' + ', '.join(f'{MONTHS[m-1][:3]} {y}: {n}' for (y, m), n in sorted(by_month.items())))

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(h)
    hl = {y: headline(EV, y) for y in YEARS}
    json.dump(dict(snapshot=snap.isoformat(), EV=EV, AP_COUNT=apc, CLOSE_P90=p90, SIGNED_TEXT=text,
                   signed=dict(count=n_signed, qualified=signed_total), headline=hl,
                   holds_applied_to_emily=held_hit, sources={k: v[0] for k, v in ex.items()}),
              open(os.path.join(os.path.dirname(os.path.abspath(out)), 'data.json'), 'w'), indent=1, default=str)
    open(os.path.join(os.path.dirname(os.path.abspath(out)), 'notes.txt'), 'w').write('\n'.join(notes) + '\n')
    print(f'wrote {out}: {len(EV)} events, snapshot {snap}')
    for y in YEARS:
        print(y, hl[y])
    print('\n'.join(notes))


if __name__ == '__main__':
    main(sys.argv[1:])
