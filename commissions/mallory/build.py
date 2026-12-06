"""Build Mallory McNeill's commission tracker from a Triple Seat export folder.

Usage:
    python3 commissions/mallory/build.py <export folder> <snapshot YYYY-MM-DD> [--template PAGE] [--out PAGE]

Defaults: template = commissions/mallory/site/index.html (the last published page),
          out      = commissions/mallory/build/index.html

The page's HTML, CSS and JS are kept from the template; only the data constants, the snapshot date and the
shared-rule patches (SHARED_RULES.md, Dec 6 2026) change. Every patch is idempotent, so the template can be
either the Dec 1 2026 published page or any page this script produced since.
Also writes commissions/mallory/reports/data_quality_<snapshot>.txt (the RULES.md section 9 pass, for Marwah;
kept outside the page folder so it is never deployed).
"""
import argparse, json, os, re, sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import extract  # noqa: E402

MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December']


def long_date(d):
    return f'{MONTHS[d.month - 1]} {d.day}, {d.year}'


def set_const(h, name, value):
    """Replace `const NAME=<json>;` (single line) with a fresh JSON value."""
    pat = re.compile(r'const ' + name + r'\s*=\s*.*?;\n')
    new = f'const {name}={json.dumps(value, ensure_ascii=False)};\n'
    h, n = pat.subn(lambda m: new, h, count=1)
    assert n == 1, f'const {name} not found in template'
    return h


MARK = '/* plain-language page, Dec 6 2026 */'


def patch(h, old, new, label):
    """Apply a one-off code patch. Idempotent: skip when the new text is already present, or when the template
    has already been through declutter() (which rewrites some of the patched regions)."""
    if new in h or MARK in h:
        return h
    assert h.count(old) == 1, f'patch "{label}": anchor found {h.count(old)} times'
    return h.replace(old, new)


def render(template, payload, snap):
    h = open(template, encoding='utf-8').read()

    # ---- data constants ----
    for k in ('VENUES', 'EV', 'DROPPED', 'CANCELLED', 'LOSTN'):
        h = set_const(h, k, payload[k])
    if 'const DQ=' not in h and MARK not in h:      # only needed by the pre-declutter patches below
        h = h.replace('const LOSTN=', 'const DQ=[];\nconst LOSTN=', 1)
    if 'const TEAM=' not in h:
        h = h.replace('const LOSTN=', 'const TEAM={};\nconst LOSTN=', 1)
    h = set_const(h, 'TEAM', payload['TEAM'])

    # ---- snapshot date ----
    lbl = long_date(snap)
    h, n1 = re.subn(r'Tripleseat snapshot [A-Z][a-z]+ \d{1,2}, \d{4}', 'Tripleseat snapshot ' + lbl, h)
    h, n2 = re.subn(r'Built from the Tripleseat exports pulled [A-Z][a-z]+ \d{1,2}, \d{4}',
                    'Built from the Tripleseat exports pulled ' + lbl, h)
    h, n3 = re.subn(r"const SNAPSHOT = new Date\('\d{4}-\d{2}-\d{2}T00:00:00'\);",
                    f"const SNAPSHOT = new Date('{snap.isoformat()}T00:00:00');", h)
    assert (n1, n2, n3) == (1, 1, 1), (n1, n2, n3)
    if 'const SNAPSHOT_ISO' not in h:
        h = h.replace("const SNAPSHOT = new Date(", "const SNAPSHOT_ISO = '';\nconst SNAPSHOT = new Date(", 1)
    h, n4 = re.subn(r"const SNAPSHOT_ISO = '[\d-]*';", f"const SNAPSHOT_ISO = '{snap.isoformat()}';", h)
    assert n4 == 1

    # ---- shared rule 4: paid in full subsumes the deposit condition; qualified needs the event to have happened ----
    h = patch(h, "2027: {threshold:2000000, rate:0.02, pf:true,  venue:true,  periods:'H',\n         depositGate:true,",
              "2027: {threshold:2000000, rate:0.02, pf:true,  venue:true,  periods:'H',\n         depositGate:false,",
              'deposit gate off')
    h = patch(h, "if (!(e[F.ST]===SG.QUALIFIED && e[F.DUE]<=0)) return false;",
              "if (!(e[F.ST]===SG.QUALIFIED && e[F.DUE]<=0 && e[F.DATE]<=SNAPSHOT_ISO)) return false;",
              'qualified on or before snapshot')
    h = patch(h, "if (st===SG.DEFINITE && e[F.ST]!==SG.QUALIFIED) o.push('event not yet completed');",
              "if (st===SG.DEFINITE && (e[F.ST]!==SG.QUALIFIED || e[F.DATE]>SNAPSHOT_ISO)) o.push('event not yet completed');",
              'future closed events are not completed')
    h = patch(h, "   From 2027 the letter also requires a deposit on record. */",
              "   The 2027 letter's deposit condition is met by payment in full (shared rule 4). */",
              'deposit comment')

    # ---- shared rule 3: a cancelled event counted at its retained amount carries a note (field 13) ----
    h = patch(h, "(bl.length?'<span class=\"sub\">'+bl.join(', ')+'</span>':'')+'</td>'+",
              "(bl.length?'<span class=\"sub\">'+bl.join(', ')+'</span>':'')+(e[13]?'<span class=\"sub\">'+e[13]+'</span>':'')+'</td>'+",
              'event note')

    # ---- shared rule 1: team commission as a percentage of the threshold only ----
    h = patch(h, "' is additional, and is payable only if the individual quota is also met. It is not shown here.' : '');",
              "' is additional, and is payable only if the individual quota is also met.'+teamLine(s) : '');",
              'team percentage')
    h = patch(h, "/* ============ EVENTS ============ */",
              "/* team threshold progress: percentages only, computed in the build from every booker's records */\n"
              "function teamLine(s) {\n"
              "  const t=TEAM[rYr]; if(!t) return '';\n"
              "  const met=s.qualified>=PL.threshold;\n"
              "  return ' The company is at '+t.q+'&#37; of the '+fmtK(10500000)+' threshold in qualified revenue ('+t.p+\n"
              "    '&#37; counting contracted and tentative business). Individual quota: '+(met?'met.':'not yet met.');\n"
              "}\n\n/* ============ EVENTS ============ */",
              'teamLine function')
    # ---- Marwah, Dec 6 2026: venue credit where she sold both the venue and the catering, 2026 included ----
    # SRC 'B' = her venue record for such an event in 2026 (from 2027 every venue booking she leads already counts).
    # The venue side uses the venue team's Grand Total method, so its service charge is not taken out in 2026.
    h = patch(h, "const isVenueBooking = e => e[F.SRC]==='V';",
              "const isVenueBooking = e => e[F.SRC]==='V' || e[F.SRC]==='B';", 'B rows are venue bookings')
    h = patch(h, "return EV.filter(e => yrOf(e)===year && (pl.venue || !isVenueBooking(e)));",
              "return EV.filter(e => yrOf(e)===year && (pl.venue || !isVenueBooking(e) || e[F.SRC]==='B'));",
              'B rows count in 2026')
    h = patch(h, "  if (!pl.pf) v -= e[F.PF];", "  if (!pl.pf && !isVenueBooking(e)) v -= e[F.PF];", 'venue side keeps service charge')
    h = patch(h, "return e[F.TAX] + e[F.CF] + e[F.BEV]*MBT + ((pl||PL).pf ? 0 : e[F.PF]);",
              "return e[F.TAX] + e[F.CF] + e[F.BEV]*MBT + ((pl||PL).pf || isVenueBooking(e) ? 0 : e[F.PF]);",
              'excl matches qual')
    h = patch(h, "const pf=sum(src,e=>e[F.PF]), cf=",
              "const pf=sum(src,e=>(PL.pf||!isVenueBooking(e))?e[F.PF]:0), cf=", 'treatment table: catering fee only in 2026')
    h = patch(h, ": 'Qualified revenue is catering only, with the service charge excluded. ')+",
              ": 'Qualified revenue is catering only, with the service charge excluded'+(hasVenue?', plus the venue on events where she sold both the venue and the catering (venue grand total method, service charge included)':'')+'. ')+",
              '2026 note: both events')
    h = patch(h, ": 'Catering only. ')+", ": (pick(eYr).some(isVenueBooking)?'Catering, plus the venue where she sold both. ':'Catering only. '))+",
              'events note: both events')
    h = patch(h, "DROPPED+' zero-revenue tastings.';",
              "DROPPED+' zero-revenue tastings.'+(DQ.length?'<br><strong>Data quality.</strong> '+DQ.join(' '):'');",
              'data-quality notes on the events tab')
    return declutter(h)


def region(h, start, end, new, label):
    """Replace the text from `start` up to (not including) `end`; both anchors must occur once."""
    assert h.count(start) == 1, f'region "{label}": start found {h.count(start)} times'
    i = h.index(start)
    j = h.index(end, i)
    return h[:i] + new + h[j:]


HOW_JS = MARK + """
/* "How it's counted": the page's only method note (Marwah, Dec 6 2026). Plain, at most four lines; no stage definitions. */
function howCounted(hasVenue) {
  const L = PL.venue
    ? ['<strong>Qualified revenue:</strong> venue and catering together at the grand total, less sales tax, the card fee and 5.36&#37; of beverage (the mixed beverage tax). The 20&#37; service charge counts. Planner fees are not in Triple Seat, so figures run slightly high.']
    : ['<strong>Qualified revenue:</strong> catering at the grand total, less sales tax, the card fee, the production fee and 5.36&#37; of beverage (the mixed beverage tax).'+
       (hasVenue ? ' Where the venue was sold too, the venue counts, service charge included.' : '')+' Planner fees are not in Triple Seat, so figures run slightly high.'];
  L.push('<strong>Projection:</strong> qualified plus definite, plus tentative ('+pct(W_TENT_CATERING)+' catering'+(hasVenue?', '+pct(W_TENT_VENUE)+' venue':'')+') and '+pct(W_PROSPECT)+' of prospects.');
  L.push('<strong>Commission:</strong> '+pct(PL.rate)+' of qualified revenue above '+fmt(PL.threshold)+
    (PL.periods==='H' ? ' for the year. July pays only if the full quota is met by June 30; otherwise the year pays in January '+(rYr+1)+'.' : ', paid quarterly.'));
  L.push('<strong>Also:</strong> cancelled events count at what the client forfeited. Events with extra proposals count at the signed contract.');
  return '<strong>How it&#39;s counted</strong><br>'+L.join('<br>');
}
"""


def declutter(h):
    """Marwah, Dec 6 2026: fewer words. One 'How it's counted' block replaces the method notes; internal caveats,
    the treatment table, removal counts and data-quality detail leave the page (they stay in reports/).
    Changes text only; no number and no data constant."""
    if MARK in h:
        i = h.index(MARK); j = h.index('/* ============ COMMISSION ============ */', i)
        return h[:i] + HOW_JS.rstrip('\n') + '\n\n' + h[j:] if h[i:j].strip() != HOW_JS.strip() else h
    h = h.replace('/* ============ COMMISSION ============ */', HOW_JS + '\n/* ============ COMMISSION ============ */', 1)
    h = region(h, "  document.getElementById('r-note').innerHTML =", "\n\n  const kpis=[",
               "  document.getElementById('r-note').innerHTML = howCounted(hasVenue);", 'note bar')
    h = region(h, "pct(PL.guarantee.share)+' of final '", "]\n          : ['Pace'",
               "pct(PL.guarantee.share)+' of final '+floor.basis+' commission, if '+fmtK(floor.trigger)+' is reached. A floor, not an addition.'",
               'guarantee sub')
    h = region(h, "  document.getElementById('r-ledger-note').innerHTML = byMonth", "\n\n  /* ---- stage breakdown",
               "  document.getElementById('r-ledger-note').innerHTML = '';", 'ledger note')
    h = h.replace("(sub.length?ws:'&mdash;')", "(sub.length?ws:'-')", 1)
    h = region(h, "  /* ---- treatment of add-on charges ---- */", "\n}\n\n/* team threshold",
               "  /* ---- team commission: progress to the company threshold, as a percentage only ---- */\n"
               "  document.getElementById('r-team').innerHTML = PL.venue ? teamLine(s) : '';", 'treatment table')
    h = region(h, "function teamLine(s) {", "\n}\n",
               "function teamLine(s) {\n"
               "  const t=TEAM[rYr]; if(!t) return '';\n"
               "  return 'Team commission ('+pct(0.005)+' above '+fmtK(10500000)+' of company revenue): the company is at '+t.q+\n"
               "    '&#37; qualified, '+t.p+'&#37; counting signed and tentative business. It pays only once the individual quota is met'+\n"
               "    (s.qualified>=PL.threshold?' (met).':' (not yet).');", 'team line')
    h = region(h, '  <div class="card-sm" style="margin-bottom:1.25rem">\n      <div class="stage-lbl" id="r-cat-lbl">',
               '  <div class="card card-pad">\n    <div class="stage-lbl">Pipeline by stage</div>', '', 'empty category card')
    h = region(h, '  <div class="card card-pad">\n    <div class="stage-lbl">Treatment of add-on charges</div>', '</div>\n\n<div id="sec-events"',
               '', 'treatment card')
    h = h.replace('<div class="legend" id="r-rail-legend" style="margin-top:12px"></div>',
                  '<div class="legend" id="r-rail-legend" style="margin-top:12px"></div>\n    <div class="rail-note" id="r-team"></div>', 1)
    h = region(h, "  if (st===SG.PROSPECT)  o.push('prospect, weighted '", "  if (st===SG.DEFINITE &&", "", 'weights out of blockers')
    h = region(h, "  document.getElementById('e-note').innerHTML =", "\n  const rows=list.map",
               "  document.getElementById('e-note').innerHTML =\n"
               "    '<strong>'+list.length+' events.</strong>'+(pick(eYr).some(isVenueBooking)?' \"Full event\" marks venue and catering sold together.':'');",
               'events note')
    h = h.replace("+\n      '<td class=\"num muted\">'+fmt(excl(e,pl))+'</td></tr>';", "+'</tr>';", 1)
    h = h.replace("'<th class=\"num\">Excluded</th></tr></thead><tbody>'+rows+", "'</tr></thead><tbody>'+rows+", 1)
    h = h.replace("'</td><td class=\"num\">'+fmt(sum(list,e=>excl(e,pl)))+'</td></tr></tbody>';", "'</td></tr></tbody>';", 1)
    h = re.sub(r'const DQ=.*?;\n', '', h, count=1)
    m = re.search(r'<footer>\n  Built from the Tripleseat exports pulled ([A-Z][a-z]+ \d{1,2}, \d{4})\..*?</footer>', h, re.S)
    assert m, 'footer'
    h = h[:m.start()] + ('<footer>\n  Built from the Tripleseat exports pulled ' + m.group(1) + '. 2026 terms: letter of July 3, 2024. '
                         '2027 terms: signed letter of November 25, 2026.<br>\n  Working estimate, not a statement of amounts owed.\n</footer>') + h[m.end():]
    for gone in ('r-excl', 'DQ.join', 'LOSTN+', '&mdash;', '\u2014'):
        assert gone not in h, f'declutter left {gone!r}'
    return h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('exports')
    ap.add_argument('snapshot')
    ap.add_argument('--template', default=os.path.join(HERE, 'site', 'index.html'))
    ap.add_argument('--out', default=os.path.join(HERE, 'build', 'index.html'))
    a = ap.parse_args()
    snap = date.fromisoformat(a.snapshot)
    payload, rep, _ = extract.build(a.exports, snap)
    html = render(a.template, payload, snap)

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    assert os.path.abspath(a.out) != os.path.abspath(os.path.join(HERE, 'site', 'index.html')), \
        'refusing to overwrite the published page'
    open(a.out, 'w', encoding='utf-8').write(html)

    lines = [f'Mallory McNeill tracker, snapshot {snap.isoformat()}, exports {a.exports}',
             f'files: {rep["files"]}',
             f'rows in page: {len(payload["EV"])}  removed: {rep["removed"]}',
             f'Jackson grand-total identity failures on her rows: {rep["gt_identity_failures_her_rows"]}',
             f'closed events with no deposit recorded: {rep["closed_no_deposit"]} (not a blocker, shared rule 4)',
             f'holds applied to her rows: {rep["holds_applied"] or "none"}',
             f'team threshold progress written to page (percent): {payload["TEAM"]}',
             '', 'Data quality:'] + ['  - ' + d for d in rep['dq']]
    dq_dir = os.path.join(HERE, 'reports')      # kept out of the page folder so it is never deployed
    os.makedirs(dq_dir, exist_ok=True)
    open(os.path.join(dq_dir, f'data_quality_{snap.isoformat()}.txt'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    print('wrote', a.out)


if __name__ == '__main__':
    main()
