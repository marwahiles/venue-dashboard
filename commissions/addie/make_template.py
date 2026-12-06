"""One-time: turn the last hand-built page (site/index.html, Dec 1 2026) into template.html under SHARED_RULES.md.

Usage: python3 make_template.py [source page] [out template]

Layout, styling and the commission tab are kept.  Changes, each asserted to apply exactly once:
  rule 1  privacy: OWNERS/REPS hold Addie only; every row in EV is hers; the Company tab shows progress to the team
          threshold as percentages only (CO block from commissions/company.py, shared with every tracker: venue
          exports plus Jackson catering at our venues); company dollar KPIs, the all-bookers venue chart and the
          by-booker table are gone.  Team commission is a percentage only, never dollars (Marwah, Dec 6 2026): the
          ledger's team row reads in percent and the totals and the projected-commission KPI exclude it.
  rule 3  note bar explains the cancellation rule; rule 4 status wording; a data-quality note bar on Events (DQ).
Data blocks become placeholders that build.py fills: EV, CO, DQ, snapshot date (header, SNAPSHOT, footer).
Already applied: re-running it on template.html fails its own assertions rather than editing twice.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'site', 'index.html')
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'template.html')
h = open(src).read()


def sub(old, new, count=1):
    global h
    n = h.count(old)
    assert n == count, f'expected {count} of {old[:70]!r}, found {n}'
    h = h.replace(old, new)


def resub(pat, new):
    global h
    h, n = re.subn(pat, lambda m: new, h, flags=re.S)
    assert n == 1, f'{pat[:60]!r} matched {n} times'


# ---- data placeholders ----------------------------------------------------------------------------------------
resub(r'const OWNERS=\[.*?\];\nconst REPS=\[.*?\];\n', 'const OWNERS=["Addie Ford"];\nconst REPS=["Addie Ford"];\n')
resub(r'const EV=\[.*?\];\n', 'const EV=/*EV*/[];\n/* Company progress to the team threshold in percent of the threshold, one decimal: q qualified, c contracted,\n   t tentative, p projected (tentative at 90%). From commissions/company.py, the same figure on every tracker\n   (venue exports plus Jackson & Company catering billed separately at our venues). No company dollars (rule 1). */\nconst CO=/*CO*/{};\nconst DQ=/*DQ*/[];\n')
sub("const SNAPSHOT = new Date('2026-12-01T00:00:00');", "const SNAPSHOT = new Date('/*SNAPISO*/T00:00:00');")
sub('Tripleseat snapshot December 1, 2026', 'Tripleseat snapshot /*SNAPLABEL*/')
sub('Built from the Tripleseat exports dated December 1, 2026.', 'Built from the Tripleseat exports dated /*SNAPLABEL*/.')

# ---- commission tab: status wording (rule 4), cancellation and holds (rules 2, 3) -------------------------------
sub('''    &nbsp;<span class="pill pc">Qualified</span> contract signed, deposit received, event executed, paid in full &middot;
    <span class="pill pd">Contracted</span> signed and deposited, not yet run or collected &middot;
    <span class="pill pp">Tentative</span> no signed contract or deposit. Only qualified revenue pays commission.<br>''',
'''    &nbsp;<span class="pill pc">Qualified</span> Closed in Tripleseat, paid in full, event executed (paid in full covers the deposit condition) &middot;
    <span class="pill pd">Contracted</span> Definite or Closed (contract and deposit together), not yet run or collected &middot;
    <span class="pill pp">Tentative</span> contract out for signature. Only qualified revenue pays commission.<br>
    <strong>Cancellations and corrections:</strong> a cancelled event that is Closed or Definite counts at the amount the client forfeited, with no deductions. A cancelled event still Tentative is left out until it is marked Lost. Where Tripleseat holds extra proposals on a signed event, the event counts at the signed contract, the same correction the leadership dashboards use.<br>''')
sub("if (!(f & 2)) o.push('no deposit recorded');\n", '')
sub("const isRep  = e => e[3] < REPS.length;\n", '')
sub('''function coQualified(year) {
  return sum(pick(year).filter(e => st(e) === 2), e => rv(e));
}
''', '''const CO0 = { q:0, c:0, t:0, p:0 };
const coOf = y => CO[y] || CO0;
const pct  = v => (Math.round(v * 10) / 10).toFixed(1) + '%';
''')
sub('''  const coQ = coQualified(rYr);
  const teamOK = !P.gate || s.qualified >= QUOTA;
  const team = teamOK ? Math.max(0, coQ - P.co) * TEAM_RATE : 0;''',
'''  const C = coOf(rYr);
  const teamOK = !P.gate || s.qualified >= QUOTA;
  const team = 0;   // team commission is shown as a percentage only, never dollars (Marwah, Dec 6 2026)''')
sub('''    { l:'Projected commission', v:fmt(projComm + team),
      s: fmt(earned) + ' earned so far &middot; projection assumes contracted collects in full and tentative converts at 90%' }''',
'''    { l:'Projected commission', v:fmt(projComm),
      s: fmt(earned) + ' earned so far &middot; individual commission; team commission is shown as a percentage on the Company tab &middot; projection assumes contracted collects in full and tentative converts at 90%' }''')
sub('''  const coAll  = split(pick(rYr));
  const coProj = project(coAll);
  const teamProjOK = !P.gate || weighted >= QUOTA;
  const teamProj = teamProjOK ? Math.max(0, coProj - P.co) * TEAM_RATE : 0;''',
'''  const teamProjOK = !P.gate || weighted >= QUOTA;''')
sub('''    { n:'Team commission',
      d: !teamOK ? 'Needs your own quota met first' : coQ > P.co ? fmt(coQ - P.co) + ' above ' + coK + ' &times; 0.5%' : 'Company is ' + fmt(P.co - coQ) + ' short of ' + coK,
      v: team, p: teamProj,
      pd: !teamProjOK ? 'Needs your own quota met first' : coProj > P.co ? fmt(coProj - P.co) + ' above ' + coK + ' &times; 0.5%' : 'Company projects ' + fmt(P.co - coProj) + ' short' }
  ].map(l => '<tr><td>' + l.n + '<span class="sub">' + l.d + '</span></td>' + money(l.v) +
    '<td class="num" style="font-size:15px;' + (l.p > 0 ? 'color:#0f6e56;font-weight:500;' : 'color:#b4b2a9;') + '">' +
    fmt(l.p) + '<span class="sub">' + l.pd + '</span></td></tr>').join('') +
    '<tr class="tot"><td>Total</td>' + money(earned, true) + money(projComm + bonus + teamProj, true) + '</tr></tbody>';''',
'''  ].map(l => '<tr><td>' + l.n + '<span class="sub">' + l.d + '</span></td>' + money(l.v) +
    '<td class="num" style="font-size:15px;' + (l.p > 0 ? 'color:#0f6e56;font-weight:500;' : 'color:#b4b2a9;') + '">' +
    fmt(l.p) + '<span class="sub">' + l.pd + '</span></td></tr>').join('') +
    '<tr><td>Team commission<span class="sub">0.5% of qualified company revenue above the ' + coK + ' threshold' +
      (P.gate ? (teamOK ? '. Your own quota gate is met' : '. Needs your own quota met first') : '. Paid even if you miss your own quota') +
      '. Shown as a percentage only; the amount is set by the Company at payout</span></td>' +
    '<td class="num" style="font-size:15px;color:#1a1a18;">' + pct(C.q) + '<span class="sub">company qualified, of the threshold</span></td>' +
    '<td class="num" style="font-size:15px;color:#1a1a18;">' + pct(C.p) + '<span class="sub">company projected, of the threshold' +
      (P.gate && !teamProjOK ? '. Needs your own quota met first' : '') + '</span></td></tr>' +
    '<tr class="tot"><td>Total<span class="sub">Individual commission and bonus. Team commission is shown as a percentage only</span></td>' +
    money(earned, true) + money(projComm + bonus, true) + '</tr></tbody>';''')
sub("Company revenue now includes Jackson &amp; Company venue catering, which is not in these exports, so the company figures here run low.",
    "Company revenue includes Jackson &amp; Company catering billed separately for events at our venues, and the percentages here include it.")

# ---- company tab: percentages only (rule 1) ---------------------------------------------------------------------
resub(r'    <strong>Qualified revenue:</strong> same method as the commission tab\. Grand total less sales tax, the credit card fee and 5\.36% of beverage, for every booker across all three venues\.\n',
      '    <strong>Qualified revenue:</strong> same method as the commission tab, for every booker across all three venues (including catering on combined venue invoices), plus Jackson &amp; Company catering billed separately for events at our venues, net of sales tax and card fees. Company progress is shown as a percentage of the threshold only; this page carries no company dollar totals.\n')
sub('''        <span><span class="ldot" style="background:#378ADD;"></span>Contracted</span>
        <span><span class="ldot" style="background:#EF9F27;"></span>Tentative</span>
      </div>
      <p class="sub" id="c-liq" style="margin-top:11px;"></p>''',
'''        <span><span class="ldot" style="background:#378ADD;"></span>Projected at year end (contracted, tentative at 90%)</span>
      </div>
      <p class="sub" id="c-liq" style="margin-top:11px;"></p>''')
resub(r'\n  <div class="card">\n    <div class="card-pad">\n      <div class="stage-lbl">All bookers, by event month and venue</div>.*?<table id="c-booker-table"></table></div>\n  </div>\n', '\n')
resub(r'/\* ─── company tab ─+ \*/\nfunction renderCompany\(\) \{.*?\n\}\n\n/\* ─── events tab', '''/* ─── company tab ───────────────────────────────────────────── */
function renderCompany() {
  buildBtns('c-yr-btns', YEARS, it => it.v === cYr, it => cYr = it.v, 'yr-btn');

  const P = plan(cYr), C = coOf(cYr);
  const mine = split(pick(cYr, REP_IDX)), mineProj = project(mine);
  const qMet = mine.qualified >= QUOTA, pMet = mineProj >= QUOTA;
  document.getElementById('c-team-note').innerHTML = P.teamNote;
  document.getElementById('c-rail-lbl').textContent = 'Company progress to the $' + P.co.toLocaleString() + ' team threshold';
  document.getElementById('c-rail-scale').innerHTML = '<span>0%</span><span>50%</span><span>100% = ' + fmtK(P.co) + ' threshold</span>';

  document.getElementById('c-kpis').innerHTML = [
    { l:'Company qualified revenue', v:pct(C.q), s:'of the ' + fmtK(P.co) + ' threshold. All bookers, all three venues' },
    { l:'Company projected at year end', v:pct(C.p), s:'Qualified and contracted in full, tentative at 90%' },
    { l:'Team threshold', v:'$' + P.co.toLocaleString(), s:'0.5% of qualified company revenue above it' },
    { l:'Your quota gate', v: !P.gate ? 'Not required' : qMet ? 'Met' : 'Not yet met',
      s: !P.gate ? 'The 2026 letter pays team commission even if you miss your own quota'
         : qMet ? 'Your qualified revenue has cleared $2,000,000'
         : 'Team commission needs your own $2,000,000 qualified first' + (pMet ? '. Your projection clears it' : '') }
  ].map(k => '<div class="kpi-card"><div class="kpi-label">' + k.l + '</div><div class="kpi-value">' + k.v +
    '</div><div class="kpi-sub">' + k.s + '</div></div>').join('');

  const pQ = Math.min(100, C.q);
  const pP = Math.max(0, Math.min(100 - pQ, C.p - C.q));
  document.getElementById('c-rail').innerHTML =
    '<div class="rail-seg" style="width:' + pQ + '%;background:#185FA5;"></div>' +
    '<div class="rail-seg" style="width:' + pP + '%;background:#378ADD;"></div>';
  document.getElementById('c-liq').innerHTML =
    'Shown as a percentage of the threshold only, so no company dollar figures appear on this page. ' +
    'Your team commission is in the earnings ledger on the Commission tab.';
}

/* ─── events tab''')

# ---- events tab: data quality notes -----------------------------------------------------------------------------
sub('''  <div class="card">
    <div class="table-scroll"><table id="e-table"></table></div>''',
'''  <div class="note-bar warn" id="e-dq" style="display:none;"></div>
  <div class="card">
    <div class="table-scroll"><table id="e-table"></table></div>''')
sub('''  const pills = ['<span class="pill pp">Tentative</span>',''',
'''  const dq = document.getElementById('e-dq');
  dq.style.display = DQ.length ? '' : 'none';
  dq.innerHTML = '<strong>Data quality notes for Tripleseat</strong> (these do not change anything above):<br>' + DQ.join('<br>');

  const pills = ['<span class="pill pp">Tentative</span>',''')

for leftover in ('coQualified', 'coProj', 'c-booker-table', 'c-chart', 'Courtney', 'OWNERS[e[3]]', 'teamQ', 'teamP', 'teamProj', 'C.qPct'):
    if leftover == 'OWNERS[e[3]]':
        continue                       # the events table still prints the booker; OWNERS is Addie only
    assert not re.search(r'(?<![\w.])' + re.escape(leftover) + r'(?!\w)', h), f'{leftover} still in the template'
open(out, 'w').write(h)
print('wrote', out, len(h), 'bytes')
