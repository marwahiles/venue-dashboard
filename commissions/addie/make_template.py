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


# ---- plain page (Marwah, Dec 6 2026: "too noisy"): a salesperson needs her numbers, her progress, what to chase ---
resub(r'  <div class="note-bar">\n    <strong>Qualified revenue:</strong> the event grand total.*?<strong>Projection:</strong> &nbsp;an estimate\. Qualified and contracted count at 100%, tentative at 90%\.\n  </div>\n',
"""  <div class="note-bar">
    <strong>How it's counted</strong><br>
    &bull; Qualified revenue: the grand total, less sales tax, the card fee and 5.36% of beverage (the mixed beverage tax). Catering counts. Planner fees aren't in Triple Seat, so figures run slightly high.<br>
    &bull; Qualified means closed and paid in full. Contracted means signed but not yet held or paid. Tentative means the contract is out for signature. Only qualified revenue pays commission.<br>
    &bull; Projection: qualified plus contracted, plus 90% of tentative.<br>
    &bull; Cancelled events count at what the client forfeited. Events with extra proposals count at the signed contract.
  </div>
""")
sub("""      s: s.qualified > QUOTA ? 'Every dollar here pays 2%' : 'Nothing pays on the individual track until this reaches zero' },""",
    """      s: s.qualified > QUOTA ? 'Every dollar here pays 2%' : 'Commission starts once this reaches zero' },""")
sub("""      s:'Signed and deposited. Counts once the event runs and the client pays in full' },""",
    """      s:'Counts once the event is held and paid in full' },""")
sub("""      s: fmt(earned) + ' earned so far &middot; individual commission; team commission is shown as a percentage on the Company tab &middot; projection assumes contracted collects in full and tentative converts at 90%' }""",
    """      s: fmt(earned) + ' earned so far. Team commission is on the Company tab' }""")
resub(r"  const bevAll = sum\(list, e => bev\(e\)\);\n.*?fmt\(liqAll\) \+ ' on ' \+ fmt\(bevAll\) \+ '\.';\n", '')
sub("""      <p class="sub" id="r-liq" style="margin-top:11px;"></p>\n""", '')
sub("""<span class="sub" style="font-weight:400;">incl. definites, tentative &times;90%</span>""",
    """<span class="sub" style="font-weight:400;">tentative at 90%</span>""")
sub("""      pd: weighted > QUOTA ? fmt(weighted - QUOTA) + ' above quota &times; 2%' : fmt(QUOTA - weighted) + ' short at 90% weighting' },""",
    """      pd: weighted > QUOTA ? fmt(weighted - QUOTA) + ' above quota &times; 2%' : fmt(QUOTA - weighted) + ' short' },""")
sub("""    { n:'New client bonus', d:'No events flagged as originations yet', v: bonus, p: bonus, pd:'Needs an origination list' },""",
    """    { n:'New client bonus', d:'None recorded yet', v: bonus, p: bonus, pd:'' },""")
sub("""    '<tr><td>Team commission<span class="sub">0.5% of qualified company revenue above the ' + coK + ' threshold' +
      (P.gate ? (teamOK ? '. Your own quota gate is met' : '. Needs your own quota met first') : '. Paid even if you miss your own quota') +
      '. Shown as a percentage only; the amount is set by the Company at payout</span></td>' +
    '<td class="num" style="font-size:15px;color:#1a1a18;">' + pct(C.q) + '<span class="sub">company qualified, of the threshold</span></td>' +
    '<td class="num" style="font-size:15px;color:#1a1a18;">' + pct(C.p) + '<span class="sub">company projected, of the threshold' +""",
    """    '<tr><td>Team commission<span class="sub">Company progress to the ' + coK + ' threshold' +
      (P.gate ? (teamOK ? '. Your quota is met' : '. Needs your own quota met first') : '') + '</span></td>' +
    '<td class="num" style="font-size:15px;color:#1a1a18;">' + pct(C.q) + '</td>' +
    '<td class="num" style="font-size:15px;color:#1a1a18;">' + pct(C.p) + '<span class="sub">' +""")
sub("""    '<tr class="tot"><td>Total<span class="sub">Individual commission and bonus. Team commission is shown as a percentage only</span></td>' +""",
    """    '<tr class="tot"><td>Total<span class="sub">Excludes team commission</span></td>' +""")
sub("""s: catLift > 0 ? 'Projected at year end. Without catering credit the projection would be ' + fmt(commNoCat) : 'No lift yet at this year\\'s projection' }""",
    """s: catLift > 0 ? 'Without catering the projection would be ' + fmt(commNoCat) : 'No lift yet' }""")
sub("""    (rYr === 2026 ? 'Venue plus catering bookings are credited to the salesperson in full from September 2026. ' : 'Under the 2027 letter you own venue and catering on every event you book; for events booked before January 1, 2027, catering counts where it was on your proposal or contract. ') + 'Catering dollars shown as booked; they sit inside the grand total and go through the same deductions as the rest of the event.';""",
    """    rYr === 2026 ? '' : 'For events booked before January 1, 2027, catering counts where it was on your proposal or contract.';""")
sub("""          payout: 'Paid in Q1 of the following year, and only to employees still active at payout. Cancelled, refunded or discounted events may be deducted from a later payment.',
          teamNote: '0.5% on qualified company revenue above $6,500,000, paid to each rep even if they miss their personal quota.' },""",
    """          payout: 'Paid in Q1 2027, to employees still active at payout.',
          teamNote: '0.5% of company qualified revenue above $6,500,000, paid even if you miss your own quota.' },""")
resub(r"          payout: 'Paid twice a year: the last payday of July 2027.*?',\n          teamNote: '0\.5% on qualified company revenue above \$10,500,000, and only if the rep.*?' \},",
    """          payout: 'Paid twice a year: late July 2027 for revenue above quota qualified by June 30, and late January 2028 for the rest. Only to employees active on the payout date.',
          teamNote: '0.5% of company qualified revenue above $10,500,000, paid only once your own $2,000,000 quota is met.' },""")
sub("""  2028: { co: 10500000, gate: true, label: '2027 plan terms assumed (no 2028 letter yet)',
          payout: 'No 2028 letter yet. Shown on 2027 terms: paid twice a year, only to employees still active on the payout date.',
          teamNote: '0.5% on qualified company revenue above $10,500,000, only if the rep has met their own quota. 2027 terms assumed until a 2028 letter exists.' }""",
    """  2028: { co: 10500000, gate: true, label: '2027 plan terms (no 2028 letter yet)',
          payout: 'No 2028 letter yet. Shown on 2027 terms.',
          teamNote: '0.5% of company qualified revenue above $10,500,000, paid only once your own $2,000,000 quota is met.' }""")
resub(r'    <strong>Qualified revenue:</strong> same method as the commission tab, for every booker across all three venues \(including catering.*?no company dollar totals\.\n',
    '    <strong>Company revenue:</strong> every event at our three venues plus Jackson &amp; Company catering held there, counted the same way as yours.\n')
sub("""<span class="ldot" style="background:#378ADD;"></span>Projected at year end (contracted, tentative at 90%)</span>""",
    """<span class="ldot" style="background:#378ADD;"></span>Projected at year end</span>""")
sub("""s:'of the ' + fmtK(P.co) + ' threshold. All bookers, all three venues' },""", """s:'of the ' + fmtK(P.co) + ' threshold' },""")
sub("""s:'Qualified and contracted in full, tentative at 90%' },""", """s:'of the threshold' },""")
sub("""      s: !P.gate ? 'The 2026 letter pays team commission even if you miss your own quota'""", """      s: !P.gate ? 'Paid even if you miss your own quota'""")
resub(r"  document\.getElementById\('c-liq'\)\.innerHTML =\n    'Shown as a percentage of the threshold only.*?Commission tab\.';\n", '')
sub("""      <p class="sub" id="c-liq" style="margin-top:11px;"></p>\n""", '')
# data quality notes leave the page (they go to build/data_quality.txt)
sub("""  <div class="note-bar warn" id="e-dq" style="display:none;"></div>\n""", '')
resub(r"  const dq = document\.getElementById\('e-dq'\);\n.*?DQ\.join\('<br>'\);\n\n", '')
resub(r"const DQ=/\*DQ\*/\[\];\n", '')
sub("""          (e[10] ? '<span class="sub">' + fmt(e[10]) + ' discount already in the total</span>' : '') + '</td>' +""", """          '</td>' +""")
sub("if (!(f & 1)) o.push('contract unsigned');", "if (!(f & 1)) o.push('contract not signed');")
sub("o.push('not yet executed');", "o.push('not yet held');")
sub("o.push('balance outstanding or not closed out');", "o.push('balance due or not closed out');")
h = h.replace('&mdash;', '&ndash;')
resub(r'<footer>\n  Built from the Tripleseat exports dated /\*SNAPLABEL\*/\..*?\n</footer>',
      """<footer>
  Triple Seat data as of /*SNAPLABEL*/. Estimates from event records, not a statement of amounts owed. Final commission is set by the Company after events close.
</footer>""")
sub('Tripleseat snapshot /*SNAPLABEL*/', 'Triple Seat data as of /*SNAPLABEL*/')


# ---- no stage definitions on the page (Marwah, Dec 6 2026: "we all know definitions"); actionable hints stay ----
sub('    &bull; Qualified means closed and paid in full. Contracted means signed but not yet held or paid. Tentative means the contract is out for signature. Only qualified revenue pays commission.<br>\n', '')
sub("""      s:'Counts once the event is held and paid in full' },""", """      s:'' },""")
sub("""s: catList.filter(e => st(e) === 2).length + ' events run and paid in full' },""", """s: catList.filter(e => st(e) === 2).length + ' events' },""")
sub("""    { l:'Contracted catering', v:fmt(catC + catT), s:'Counts once those events run and collect' },""", """    { l:'Contracted catering', v:fmt(catC + catT), s:'' },""")
sub("""  if (!(f & 1)) o.push('contract not signed');
    if (!(f & 4)) o.push('not yet held');
  else if (!(f & 8)) o.push('balance due or not closed out');""",
    """  if ((f & 4) && !(f & 1)) o.push('held but contract not signed');
  else if ((f & 4) && !(f & 8)) o.push('balance due or not closed out');""")

for leftover in ('coQualified', 'coProj', 'c-booker-table', 'c-chart', 'Courtney', 'OWNERS[e[3]]', 'teamQ', 'teamP', 'teamProj', 'C.qPct', 'DQ', 'r-liq', 'c-liq', 'e-dq', 'Attribution'):
    if leftover == 'OWNERS[e[3]]':
        continue                       # the events table still prints the booker; OWNERS is Addie only
    assert not re.search(r'(?<![\w.])' + re.escape(leftover) + r'(?!\w)', h), f'{leftover} still in the template'
open(out, 'w').write(h)
print('wrote', out, len(h), 'bytes')
