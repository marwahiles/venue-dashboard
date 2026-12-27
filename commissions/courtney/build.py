"""Build Courtney McCormack's commission tracker from a folder of Triple Seat exports.

Usage:
  python3 commissions/courtney/build.py <export_dir> <snapshot YYYY-MM-DD> [--template PAGE] [--out PAGE]

  export_dir  the week's Triple Seat CSVs (the Astorian and Le Tesserae events exports are found by content;
              leads and Jackson exports in the same folder are ignored)
  snapshot    the date the exports were pulled; drives "executed", pace and the header
  --template  last published page (default commissions/courtney/site/index.html). Its HTML, CSS and JS are kept;
              only the data constants, dates and the "since the last refresh" note are replaced. The first time it
              runs on the pre-Dec 6 page it also applies the SHARED_RULES.md privacy changes (rule 1), once.
  --out       where to write (default commissions/courtney/build/index.html). Never overwrites the template
              unless asked to explicitly.

Rules: commissions/courtney/RULES.md as overridden by commissions/SHARED_RULES.md (Dec 6 2026).
"""
import argparse, glob, json, os, re, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tracker_data as TD  # noqa: E402
sys.path.insert(0, os.path.join(HERE, '..'))
import company as CO  # noqa: E402  the one shared company-revenue figure for every tracker (Marwah, Dec 6 2026)

PRIVACY_MARK = '/* privacy: SHARED_RULES.md rule 1 applied */'
THRESHOLDS = {2026: 6500000, 2027: 10500000, 2028: 10500000}   # TERMS[y].co on the page; checked against it below
QUOTA = 2000000
W_TENT = 0.90


def once(h, old, new):
    n = h.count(old)
    assert n == 1, f'expected exactly one occurrence, found {n}: {old[:80]!r}'
    return h.replace(old, new)


# ─────────────────────────── one-time privacy patch (shared rule 1) ───────────────────────────
COMPANY_HTML = '''<!-- ===================== COMPANY ===================== -->
<div id="sec-company" class="section">
  <div class="top-controls">
    <div class="btn-group" id="c-yr-btns"></div>
  </div>

  <div class="note-bar">
    <strong>Team commission:</strong>
    &nbsp;<span id="c-team-note"></span><br>
    <strong>Shown as a percentage:</strong> company revenue is all bookers at all three venues on the same method as hers (net of sales tax, credit card fees and the 5.36% beverage tax), which includes catering on combined venue invoices, plus Jackson &amp; Company catering billed separately for events at our venues (net of sales tax and card fees). Only its progress to the threshold is shown, as a percentage.
  </div>

  <div class="kpi-grid" id="c-kpis"></div>

  <div class="card">
    <div class="card-pad">
      <div class="stage-lbl" id="c-rail-lbl"></div>
      <div class="rail-wrap">
        <div class="rail" id="c-rail"></div>
        <div class="rail-scale" id="c-rail-scale"></div>
      </div>
      <div class="legend" style="margin-top:12px;margin-bottom:0;">
        <span><span class="ldot" style="background:#185FA5;"></span>Qualified</span>
        <span><span class="ldot" style="background:#378ADD;"></span>Contracted</span>
        <span><span class="ldot" style="background:#EF9F27;"></span>Tentative</span>
      </div>
      <p class="sub" id="c-liq" style="margin-top:11px;"></p>
    </div>
  </div>
</div>

'''

COMPANY_JS = '''/* ─── company tab ───────────────────────────────────────────── */
function renderCompany() {
  buildBtns('c-yr-btns', YEARS, it => it.v === cYr, it => cYr = it.v, 'yr-btn');

  const tm = T(cYr), CO = tm.co, tp = teamOf(cYr);
  const mine = split(pick(cYr, REP_IDX));
  const gateOK = mine.qualified >= QUOTA, gateProj = project(mine) >= QUOTA;
  const coFull = '$' + CO.toLocaleString();
  document.getElementById('c-team-note').innerHTML = tm.teamNote;
  document.getElementById('c-rail-lbl').innerHTML = 'Company progress to the ' + coFull + ' threshold';
  document.getElementById('c-rail-scale').innerHTML = '<span>0%</span><span>50%</span><span>100%, the $' + (CO/1000000).toFixed(1).replace(/\\.0$/,'') + 'M threshold</span>';

  document.getElementById('c-kpis').innerHTML = [
    { l:'Company qualified revenue', v:tp.q + '%', s:'of the ' + coFull + ' threshold. ' + tm.coSub },
    { l:'Projected at year end', v:tp.p + '%', s:'of the threshold, with contracted at 100% and tentative at 90%' },
    { l:'Her own quota gate', v: !tm.teamNeedsQuota ? 'Not required' : gateOK ? 'Met' : 'Not yet met',
      s: !tm.teamNeedsQuota ? 'Paid whether or not she meets her own quota' : (gateOK ? 'Her qualified revenue has passed $2,000,000' : (gateProj ? 'On track to pass $2,000,000 on the projection' : 'Her qualified revenue must pass $2,000,000 first')) },
    { l:'Team commission', v: tp.q >= 100 && (!tm.teamNeedsQuota || gateOK) ? 'Threshold passed' : '$0',
      s: tp.q >= 100 ? '0.5% of company qualified revenue above the threshold. The amount is set by the Company at payout' : 'Pays nothing until the company reaches 100%' }
  ].map(k => '<div class="kpi-card"><div class="kpi-label">' + k.l + '</div><div class="kpi-value">' + k.v +
    '</div><div class="kpi-sub">' + k.s + '</div></div>').join('');

  const pQ = Math.min(100, tp.q);
  const pC = Math.min(100 - pQ, tp.c);
  const pT = Math.min(100 - pQ - pC, tp.t);
  document.getElementById('c-rail').innerHTML =
    '<div class="rail-seg" style="width:' + pQ + '%;background:#185FA5;"></div>' +
    '<div class="rail-seg" style="width:' + pC + '%;background:#378ADD;"></div>' +
    '<div class="rail-seg" style="width:' + pT + '%;background:#EF9F27;"></div>';
  document.getElementById('c-liq').innerHTML =
    'Qualified ' + tp.q + '%, contracted ' + tp.c + '%, tentative ' + tp.t + '% of the threshold, to one decimal.';
}

'''


def privatise(h):
    """Remove every other-booker row and company dollar figure from the pre-Dec 6 page. Applied once."""
    if PRIVACY_MARK in h:
        return h
    h = once(h, '''/* Row: id, name, contact, owner (0 = Courtney, 1 = other bookers), venue, date,
   beverage, event grand total, sales tax, credit card fee (the second "Other" column),
   discount memo, status flags, source, note, catering. Other bookers are held only so the
   company total can be computed; they are never shown. */''',
             PRIVACY_MARK + '''
/* Row: id, name, contact, owner (always 0, Courtney), venue, date,
   beverage, event grand total, sales tax, credit card fee (the second "Other" column),
   discount memo, status flags, source, note, catering. Courtney's events only.
   TEAM: company progress to the year's team threshold, percentages to one decimal computed in the build
   by commissions/company.py, the same figure on every tracker
   (q qualified, c contracted, t tentative, p projected with tentative at 90%). No company dollars. */
const TEAM = {};''')
    h = once(h, "The letter counts Jackson &amp; Company venue catering in the company figure; that revenue is not in these exports, so the company number here runs low.",
             "The letter counts Jackson &amp; Company venue catering in the company figure, and the percentage here includes it.")
    h = once(h, "Le Tesserae and Aperitivo. Jackson &amp; Company catering not included'",
             "Le Tesserae and Aperitivo, plus Jackson &amp; Company catering billed separately'")
    # commission tab: team commission as a percentage, never dollars
    h = once(h, '''function coQualified(year) {
  return sum(pick(year).filter(e => st(e) === 2), e => rv(e));
}''', '''function teamOf(year) { return TEAM[year] || { q:0, c:0, t:0, p:0 }; }''')
    h = once(h, '''  const coQ = coQualified(rYr);
  const tm = T(rYr);
  document.getElementById('r-pay').innerHTML = tm.pay;
  const teamOK = !tm.teamNeedsQuota || s.qualified >= QUOTA;
  const team = teamOK ? Math.max(0, coQ - tm.co) * TEAM_RATE : 0;
  const earned = over * RATE + bonus + team;''', '''  const tp = teamOf(rYr);
  const tm = T(rYr);
  document.getElementById('r-pay').innerHTML = tm.pay;
  const teamOK = !tm.teamNeedsQuota || s.qualified >= QUOTA;
  const earned = over * RATE + bonus;   // team commission is tracked as a percentage only (shared rule 1)''')
    h = once(h, '''    { l:'Projected commission', v:fmt(projComm + team),
      s: fmt(earned) + ' earned so far &middot; projection assumes contracted collects in full and tentative converts at 90%' }''',
             '''    { l:'Projected commission', v:fmt(projComm),
      s: fmt(earned) + ' earned so far &middot; individual commission; team commission is tracked as a percentage on the Company tab &middot; projection assumes contracted collects in full and tentative converts at 90%' }''')
    h = once(h, '''  const coAll  = split(pick(rYr));
  const coProj = project(coAll);
  const teamProjOK = !tm.teamNeedsQuota || weighted >= QUOTA;
  const teamProj = teamProjOK ? Math.max(0, coProj - tm.co) * TEAM_RATE : 0;
  const coM''', '''  const teamProjOK = !tm.teamNeedsQuota || weighted >= QUOTA;
  const coM''')
    h = once(h, '''    { n:'Team commission',
      d: (coQ > tm.co ? fmt(coQ - tm.co) + ' above ' + coM + ' &times; 0.5%' : 'Company is ' + fmt(tm.co - coQ) + ' short of ' + coM) + (tm.teamNeedsQuota && !teamOK ? '. Needs her own quota met first' : ''),
      v: team, p: teamProj,
      pd: (coProj > tm.co ? fmt(coProj - tm.co) + ' above ' + coM + ' &times; 0.5%' : 'Company projects ' + fmt(tm.co - coProj) + ' short') + (tm.teamNeedsQuota && !teamProjOK ? '. Needs her own quota met first' : '') }
  ].map(l => '<tr><td>' + l.n + '<span class="sub">' + l.d + '</span></td>' + money(l.v) +
    '<td class="num" style="font-size:15px;' + (l.p > 0 ? 'color:#0f6e56;font-weight:500;' : 'color:#b4b2a9;') + '">' +
    fmt(l.p) + '<span class="sub">' + l.pd + '</span></td></tr>').join('') +
    '<tr class="tot"><td>Total</td>' + money(earned, true) + money(projComm + bonus + teamProj, true) + '</tr></tbody>';''',
             '''  ].map(l => '<tr><td>' + l.n + '<span class="sub">' + l.d + '</span></td>' + money(l.v) +
    '<td class="num" style="font-size:15px;' + (l.p > 0 ? 'color:#0f6e56;font-weight:500;' : 'color:#b4b2a9;') + '">' +
    fmt(l.p) + '<span class="sub">' + l.pd + '</span></td></tr>').join('') +
    '<tr><td>Team commission<span class="sub">Company at ' + tp.q + '% of the ' + coM + ' threshold' +
      (tm.teamNeedsQuota ? (teamOK ? '. Her own quota gate is met' : '. Needs her own quota met first') : '. Paid whether or not her quota is met') + '</span></td>' +
    '<td class="num" style="font-size:15px;color:#b4b2a9;">' + (tp.q >= 100 && teamOK ? 'Threshold passed' : '$0') + '</td>' +
    '<td class="num" style="font-size:15px;color:#b4b2a9;">' + tp.p + '%<span class="sub">of the threshold projected' +
      (tm.teamNeedsQuota && !teamProjOK ? '. Needs her own quota met first' : '') + '</span></td></tr>' +
    '<tr class="tot"><td>Total<span class="sub">Individual commission and bonus. Team commission is shown as a percentage only</span></td>' + money(earned, true) + money(projComm + bonus, true) + '</tr></tbody>';''')
    i, j = h.index('<!-- ===================== COMPANY ===================== -->'), h.index('<!-- ===================== EVENTS ===================== -->')
    h = h[:i] + COMPANY_HTML + h[j:]
    i, j = h.index('/* ─── company tab ─'), h.index('/* ─── events tab ─')
    h = h[:i] + COMPANY_JS + h[j:]
    return h


# ─────────────────────────── plain page (Marwah, Dec 6 2026: "too noisy") ───────────────────────────
PLAIN_MARK = '/* plain: salesperson-facing wording applied */'


def resub_once(h, pat, new):
    h, n = re.subn(pat, lambda m: new, h, flags=re.S)
    assert n == 1, f'{pat[:60]!r} matched {n} times'
    return h


def plain(h, snap):
    """A salesperson needs her numbers, her progress and what to chase. Method history, rule references,
    caveats and data-quality detail come off the page. Wording only: no data constant changes."""
    if PLAIN_MARK in h:
        return h
    h = once(h, 'const VENUES=', PLAIN_MARK + '\nconst VENUES=')
    h = resub_once(h, r'  <div class="note-bar">\n    <strong>Qualified revenue:</strong> the event grand total.*?<strong>Projection:</strong> &nbsp;an estimate\. Qualified and contracted count at 100%, tentative at 90%\.\n  </div>\n',
"""  <div class="note-bar">
    <strong>How it's counted</strong><br>
    &bull; Qualified revenue: the grand total, less sales tax, the card fee and 5.36% of beverage (the mixed beverage tax). Catering counts. Planner fees aren't in Triple Seat, so figures run slightly high.<br>
    &bull; Qualified means closed and paid in full. Contracted means signed but not yet held or paid. Tentative means the contract is out for signature. Only qualified revenue pays commission.<br>
    &bull; Projection: qualified plus contracted, plus 90% of tentative.<br>
    &bull; Cancelled events count at what the client forfeited. Events with extra proposals count at the signed contract.
  </div>
""")
    for a, b in [
        ("s.qualified > QUOTA ? 'Every dollar here pays 2%' : 'Nothing pays on the individual track until this reaches zero' },",
         "s.qualified > QUOTA ? 'Every dollar here pays 2%' : 'Commission starts once this reaches zero' },"),
        ("s:'Signed and deposited. Counts once the event runs and the client pays in full' },",
         "s:'Counts once the event is held and paid in full' },"),
        ("s: fmt(earned) + ' earned so far &middot; individual commission; team commission is tracked as a percentage on the Company tab &middot; projection assumes contracted collects in full and tentative converts at 90%' }",
         "s: fmt(earned) + ' earned so far. Team commission is on the Company tab' }"),
        ('      <p class="sub" id="r-liq" style="margin-top:11px;"></p>\n', ''),
        ('<span class="sub" style="font-weight:400;">incl. definites, tentative &times;90%</span>',
         '<span class="sub" style="font-weight:400;">tentative at 90%</span>'),
        ("fmt(QUOTA - weighted) + ' short at 90% weighting' },", "fmt(QUOTA - weighted) + ' short' },"),
        ("{ n:'New client bonus', d:'No events flagged as originations yet', v: bonus, p: bonus, pd:'Needs an origination list' },",
         "{ n:'New client bonus', d:'None recorded yet', v: bonus, p: bonus, pd:'' },"),
        ("<span class=\"sub\">Individual commission and bonus. Team commission is shown as a percentage only</span>",
         "<span class=\"sub\">Excludes team commission</span>"),
        ("s: catLift > 0 ? 'Projected at year end. Without catering credit the projection would be ' + fmt(commNoCat) : 'No lift yet at this year\\'s projection' }",
         "s: catLift > 0 ? 'Without catering the projection would be ' + fmt(commNoCat) : 'No lift yet' }"),
        ("'Venue plus catering bookings are credited to her in full for 2026 and 2027. Catering dollars shown as booked; they sit inside the grand total and go through the same deductions as the rest of the event.';",
         "'For 2027 events booked before January 1, 2027, catering counts where it was on her proposal or contract.';"),
        ("pay: 'Paid in Q1 of the following year, and only to employees still active at payout. Cancelled, refunded or discounted events may be deducted from a later payment.',",
         "pay: 'Paid in Q1 2027, to employees still active at payout.',"),
        ("teamNote: '0.5% on qualified company revenue above $6,500,000, paid to each rep even if they miss their personal quota.', coSub: 'All bookers, all three venues' },",
         "teamNote: '0.5% of company qualified revenue above $6,500,000, paid even if she misses her own quota.', coSub: '' },"),
        ("label: '2027 plan terms, signed October 30, 2026',", "label: '2027 plan terms',"),
        ("label: '2028, no letter yet. 2027 terms shown as a placeholder', pay: 'No 2028 letter yet. 2027 payment terms shown as a placeholder.',",
         "label: '2027 plan terms (no 2028 letter yet)', pay: 'No 2028 letter yet. Shown on 2027 terms.',"),
        ("teamNote: 'Placeholder. 2027 terms carried forward until a 2028 letter is issued.', coSub: 'All bookers, The Astorian, Le Tesserae and Aperitivo' }",
         "teamNote: '0.5% of company qualified revenue above $10,500,000, paid only once her own $2,000,000 quota is met.', coSub: '' }"),
        ('<strong>Shown as a percentage:</strong> company revenue is all bookers at all three venues on the same method as hers (net of sales tax, credit card fees and the 5.36% beverage tax), which includes catering on combined venue invoices, plus Jackson &amp; Company catering billed separately for events at our venues (net of sales tax and card fees). Only its progress to the threshold is shown, as a percentage.',
         '<strong>Company revenue:</strong> every event at our three venues plus Jackson &amp; Company catering held there, counted the same way as hers.'),
        ("s:'of the ' + coFull + ' threshold. ' + tm.coSub },", "s:'of the ' + coFull + ' threshold' },"),
        ("s:'of the threshold, with contracted at 100% and tentative at 90%' },", "s:'of the threshold' },"),
        ("'0.5% of company qualified revenue above the threshold. The amount is set by the Company at payout'",
         "'0.5% of company qualified revenue above the threshold'"),
        ("'% of the threshold, to one decimal.';", "'% of the threshold.';"),
        ("(e[10] ? '<span class=\"sub\">' + fmt(e[10]) + ' discount already in the total</span>' : '') +", ''),
        ("  if (!(f & 1)) o.push('contract unsigned');", "  if (!(f & 1)) o.push('contract not signed');"),
        ("  if (!(f & 2)) o.push('no deposit recorded');\n", ''),
        ("o.push('not yet executed');", "o.push('not yet held');"),
        ("o.push('balance outstanding');", "o.push('balance due');"),
        ("o.push('paid but not closed out in Tripleseat');", "o.push('paid, not closed out in Triple Seat');"),
    ]:
        h = once(h, a, b)
    h = resub_once(h, r"  const bevAll = sum\(list, e => e\[6\]\);\n.*?fmt\(liqAll\) \+ ' on ' \+ fmt\(bevAll\) \+ '\.';\n", '')
    h = resub_once(h, r"pay: 'Paid twice a year: July 2027 on revenue above quota as at June 30.*?',\n          teamNote: '0\.5% on qualified company revenue above \$10,500,000, venue plus catering.*?', coSub: '.*?' \},",
                   "pay: 'Paid twice a year: July 2027 on revenue above quota as at June 30, if quota is met, and January 2028 for the rest. Only to employees active on the payout date.',\n"
                   "          teamNote: '0.5% of company qualified revenue above $10,500,000, paid only once her own $2,000,000 quota is met.', coSub: '' },")
    h = resub_once(h, r'<footer>\n  Built from the Tripleseat exports of .*?\n</footer>',
                   '<footer>\n  Triple Seat data as of ' + label(snap) + '. Estimates from event records, not a statement of amounts owed. '
                   'The 2027 letter also requires each event to be profitable, properly recorded in Triple Seat and to list her as lead salesperson. '
                   'Final commission is set by the Company after events close.\n</footer>')
    # no stage definitions on the page (Marwah, Dec 6 2026: "we all know definitions"); actionable hints stay
    for a, b in [
        ('    &bull; Qualified means closed and paid in full. Contracted means signed but not yet held or paid. Tentative means the contract is out for signature. Only qualified revenue pays commission.<br>\n', ''),
        ("s:'Counts once the event is held and paid in full' },", "s:'' },"),
        ("s: catList.filter(e => st(e) === 2).length + ' events run and paid in full' },", "s: catList.filter(e => st(e) === 2).length + ' events' },"),
        ("s: catList.filter(e => st(e) !== 2).length + ' events. Counts once they run and collect' },", "s: catList.filter(e => st(e) !== 2).length + ' events' },"),
        ("  if (!(f & 1)) o.push('contract not signed');\n  if (!(f & 4)) o.push('not yet held');\n  else if (!(f & 8)) o.push('balance due');",
         "  if (!(f & 4)) {}\n  else if (!(f & 1)) o.push('held but contract not signed');\n  else if (!(f & 8)) o.push('balance due');"),
    ]:
        h = once(h, a, b)
    h = h.replace('&mdash;', '&ndash;')
    return h


# ─────────────────────────── data ───────────────────────────
def team_block(export_dir, snap):
    """Company progress to each threshold from commissions/company.py (venue exports plus Jackson catering at our
    venues), so Courtney's and Addie's trackers show the same percentages.  Only q/c/t/p reach the page."""
    pr = CO.company_progress(export_dir, snap)
    assert CO.THRESHOLD == THRESHOLDS, 'company.py thresholds differ from this tracker'
    return {y: {k: pr[y][k] for k in ('q', 'c', 't', 'p')} for y in THRESHOLDS}, pr


def label(d):
    return d.strftime('%B ') + str(d.day) + d.strftime(', %Y')


def page_ev(h):
    i = h.index('const EV=') + len('const EV=')
    return json.loads(h[i:h.index(';\n', i)])


def page_snapshot(h):
    m = re.search(r"const SNAPSHOT = new Date\('(\d{4}-\d{2}-\d{2})T00:00:00'\);", h)
    return date.fromisoformat(m.group(1))


def rv_row(r):
    return max(0.0, r[7] - r[8] - r[9] - r[6] * TD.BEV_TAX)


def st_row(r):
    f = r[11]
    return 2 if (f & 31) == 31 else 1 if (f & 3) == 3 else 0


def usd(v):
    return '$' + f'{round(v):,}'


def names(rs, n=2):
    rs = sorted(rs, key=lambda r: -rv_row(r))
    out = [r[1] for r in rs[:n]]
    return ', '.join(out) + (' and others' if len(rs) > n else '')


def short(name):
    """Event name without PO numbers, for the weekly note."""
    return re.sub(r'\s*-?\s*PO[:#\s].*$', '', name, flags=re.I).strip()


def amber_note(prev, new, prev_snap, snap, holds, first_private=False):
    """'Since the last refresh' note, generated from an event-by-event diff of her rows."""
    yr = snap.year
    P = {r[0]: r for r in prev if r[3] == 0}
    N = {r[0]: r for r in new}
    sq = lambda rows, y: sum(rv_row(r) for r in rows if st_row(r) == 2 and int(r[5][:4]) == y)
    out = []
    q0, q1 = sq(P.values(), yr), sq(N.values(), yr)
    nowq = [r for k, r in N.items() if st_row(r) == 2 and (k not in P or st_row(P[k]) != 2)]
    if nowq:
        out.append(f'{len(nowq)} event{"s" if len(nowq) > 1 else ""} closed out and paid ({names(nowq)}), taking {yr} qualified revenue from {usd(q0)} to {usd(q1)}.')
    else:
        out.append(f'No new events qualified; {yr} qualified revenue is {usd(q1)}' + (f', was {usd(q0)}.' if abs(q1 - q0) >= 1 else ', unchanged.'))
    out.append(f'She is {usd(QUOTA - q1)} short of quota.' if q1 < QUOTA else f'She is {usd(q1 - QUOTA)} above quota.')
    signed = [r for k, r in N.items() if k in P and st_row(P[k]) == 0 and st_row(r) >= 1]
    if signed:
        out.append(f'Signed: ' + '; '.join(f'{short(r[1])} ({usd(rv_row(r))})' for r in sorted(signed, key=lambda r: r[5])) + '.')
    added = [r for k, r in N.items() if k not in P]
    if added:
        by = {}
        for r in added:
            by.setdefault(r[5][:4], []).append(r)
        out.append('New: ' + '; '.join(f'{len(v)} for {y} worth {usd(sum(rv_row(r) for r in v))}' for y, v in sorted(by.items())) + '.')
    gone = [r for k, r in P.items() if k not in N]
    if gone:
        out.append('No longer on her book: ' + '; '.join(f'{short(r[1])} ({usd(rv_row(r))})' for r in gone) + '.')
    held = {h[1] for h in holds if h[3] == 0}
    moved = [(P[k], r) for k, r in N.items() if k in P and abs(rv_row(r) - rv_row(P[k])) > 1]
    for a, b in moved:
        if b[1] in held:
            out.append(f'{short(b[1])} now counts at the signed contract, {usd(b[7])}.')
    other = [(a, b) for a, b in moved if b[1] not in held]
    if other:
        net = sum(rv_row(b) - rv_row(a) for a, b in other)
        out.append(f'{len(other)} price change{"s" if len(other) > 1 else ""}, net {"+" if net >= 0 else "-"}{usd(abs(net))}.')
    chase = [r for r in N.values() if int(r[5][:4]) == yr and (r[11] & 4) and st_row(r) != 2]
    if chase:
        def why(r):
            f = r[11]
            return 'not signed' if not f & 1 else 'balance due' if not f & 8 else 'not closed out'
        out.append('To chase: ' + '; '.join(f'{short(r[1])} ({why(r)})' for r in sorted(chase, key=lambda r: r[5])) + '.')
    return f'<strong>Since the {prev_snap.strftime("%B ")}{prev_snap.day} refresh:</strong> ' + ' '.join(out)


def staff_names(folder):
    """Every person named in an Owner / Lead Owner / Managers column of any export in the folder, except Courtney."""
    names = set()
    for f in glob.glob(os.path.join(folder, '*.csv')):
        h, rows = TD.read_csv(f)
        for i, k in enumerate(h):
            if k in ('Owner', 'Lead Owner', 'Managers'):
                for r in rows:
                    for n in (r[i] if i < len(r) else '').split(','):
                        n = ' '.join(n.replace('*', ' ').split())
                        if n.startswith('NO - '):
                            n = n[5:]
                        if n and n != TD.ME:
                            names.add(n)
    return names


def privacy_check(h, folder):
    """Shared rule 1, enforced on the page before it is written."""
    ev = page_ev(h)
    assert all(r[3] == 0 for r in ev), 'another booker\'s row is in EV'
    low = ' '.join(h.lower().split())
    hits = sorted(n for n in staff_names(folder) if ' '.join(n.lower().replace('-', ' ').split()) in low.replace('-', ' '))
    assert not hits, f'staff names on the page: {hits}'
    for w in ('by booker', 'other bookers', '">by venue</div>', 'team commission per rep', 'qualified company revenue\', v:fmt'):
        assert w not in low, f'"{w}" still on the page'
    t = json.loads(re.search(r'const TEAM = (\{.*?\});', h).group(1))
    assert all(isinstance(v, (int, float)) and round(v, 1) == v for y in t.values() for v in y.values()) and \
        all(set(y) == {'q', 'c', 't', 'p'} for y in t.values()), 'TEAM must hold percentages (one decimal) only'
    assert 'c-venue-table' not in h and 'c-chart' not in h, 'company dollar views still on the page'
    print(f'privacy check passed: {len(ev)} rows all hers, none of {len(staff_names(folder))} staff names present, team figures are percentages only')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('export_dir')
    ap.add_argument('snapshot')
    ap.add_argument('--template', default=os.path.join(HERE, 'site', 'index.html'))
    ap.add_argument('--out', default=os.path.join(HERE, 'build', 'index.html'))
    a = ap.parse_args()
    snap = date.fromisoformat(a.snapshot)
    assert os.path.abspath(a.out) != os.path.abspath(a.template) or os.environ.get('OVERWRITE_TEMPLATE') == '1', \
        'refusing to overwrite the template; set OVERWRITE_TEMPLATE=1 to publish over it'
    tpl = open(a.template, encoding='utf-8').read()
    prev_ev, prev_snap = page_ev(tpl), page_snapshot(tpl)

    rows, checks = TD.load(a.export_dir, snap, 'shared')
    mine = [e for e in rows if e['owner'] == 0]
    EV = [TD.to_row(e) for e in mine]
    TEAM, company_log = team_block(a.export_dir, snap)

    h = privatise(tpl)
    # Dec 27 2026 (Marwah): 2026 team figure is venue revenue only; idempotent wording fix
    h = h.replace('every event at our three venues plus Jackson &amp; Company catering held there', 'every event at our three venues, plus (from 2027) Jackson &amp; Company catering held there')
    for y, th in THRESHOLDS.items():
        assert re.search(rf'{y}: {{ co: {th},', h), f'TERMS[{y}].co on the page is not {th}'
    i = h.index('const EV=') + len('const EV=')
    h = h[:i] + json.dumps(EV, separators=(',', ':')) + h[h.index(';\n', i):]
    h = re.sub(r'const TEAM = \{.*?\};', lambda m: 'const TEAM = ' + json.dumps({str(k): v for k, v in TEAM.items()}, separators=(',', ':')) + ';', h, count=1)
    h, n1 = re.subn(r"const SNAPSHOT = new Date\('\d{4}-\d{2}-\d{2}T00:00:00'\);", f"const SNAPSHOT = new Date('{snap.isoformat()}T00:00:00');", h)
    h, n2 = re.subn(r'Tripleseat snapshot [A-Z][a-z]+ \d{1,2}, \d{4}', 'Tripleseat snapshot ' + label(snap), h)
    h, n3 = re.subn(r'(Built from the Tripleseat exports of|Triple Seat data as of) [A-Z][a-z]+ \d{1,2}, \d{4}\.', lambda m: f'{m.group(1)} {label(snap)}.', h)
    assert (n1, n2, n3) == (1, 1, 1), (n1, n2, n3)
    if snap != prev_snap:
        note = amber_note(prev_ev, EV, prev_snap, snap, checks['holds'], first_private=PRIVACY_MARK not in tpl)
        h, n4 = re.subn(r'(<div class="note-bar warn">\s*).*?(\s*</div>)', lambda m: m.group(1) + note + m.group(2), h, count=1, flags=re.S)
        assert n4 == 1
    h = plain(h, snap)
    privacy_check(h, a.export_dir)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    open(a.out, 'w', encoding='utf-8').write(h)

    # ── build log ──
    print(f'snapshot {label(snap)} from {a.export_dir} ({checks["files"]}); template snapshot {label(prev_snap)}')
    print(f'her events {len(EV)}; other bookers used only for the team percentage: {len(rows) - len(mine)} (not written)')
    for y in THRESHOLDS:
        s = TD.split([e for e in mine if int(e['date'][:4]) == y])
        proj = s['qualified'] + s['contracted'] + s['tentative'] * W_TENT
        print(f'  {y}: qualified {usd(s["qualified"])}  contracted {usd(s["contracted"])}  tentative {usd(s["tentative"])}  '
              f'projected {usd(proj)}  projected individual commission {usd(max(0, proj - QUOTA) * 0.02)}  '
              f'earned {usd(max(0, s["qualified"] - QUOTA) * 0.02)}  team: company {TEAM[y]["q"]}% qualified, {TEAM[y]["p"]}% projected of {usd(THRESHOLDS[y])}')
    # card fee sits in the LAST "Other" column; card payments run 3.4-3.85% of what is charged, so the fee can be lower
    # (part paid by check) but never above ~4% of the grand total, and never negative on her rows
    fr = [r for r in checks['card_fee_ratio'] if abs(r) > 1e-4]
    bad = [r for r in fr if r < 0 or r > 0.04]
    print(f'card fee check: {len(fr)} of her signed events carry a fee, highest {max(fr) * 100:.2f}% of grand total, {len(bad)} negative or above 4%')
    assert not bad, 'card fee column looks wrong: check which "Other" column holds the fee'
    for hd in checks['holds']:
        print(f'  hold (shared rule 2): {hd[1]} {hd[2]} {"hers" if hd[3] == 0 else "other booker"} {usd(hd[4])} -> {usd(hd[5])}')
    for d in checks['dropped_cancel']:
        if d[4] == 0:
            print(f'  dropped cancellation (shared rule 3): {d[0]} {d[1]} {d[2]} {usd(d[3])} ({d[5]})')
    nodep = [e for e in mine if e['status'] == 'CLOSED' and e['dep'] <= 0]
    print(f'data quality: {len(nodep)} of her CLOSED events have no deposit recorded (shared rule 4: noted, not a blocker)'
          + ''.join(f'\n  {e["name"]} {e["date"]}' for e in nodep))
    for y in THRESHOLDS:   # dollars for the log only, never the page
        dd = company_log[y]['_dollars']
        print(f"  company {y}: venue P {usd(dd['venue']['p'])} + Jackson P {usd(dd['jackson']['p'])} "
              f"({dd['jackson']['n']} records); venue-only {dd['venue_only_pct']['q']}% / {dd['venue_only_pct']['p']}%")
    print('wrote', a.out)


if __name__ == '__main__':
    main()
