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


def patch(h, old, new, label):
    """Apply a one-off code patch. Idempotent: skip when the new text is already present."""
    if new in h:
        return h
    assert h.count(old) == 1, f'patch "{label}": anchor found {h.count(old)} times'
    return h.replace(old, new)


def render(template, payload, snap):
    h = open(template, encoding='utf-8').read()

    # ---- data constants ----
    for k in ('VENUES', 'EV', 'DROPPED', 'CANCELLED', 'LOSTN'):
        h = set_const(h, k, payload[k])
    if 'const DQ=' not in h:
        h = h.replace('const LOSTN=', 'const DQ=[];\nconst LOSTN=', 1)
    h = set_const(h, 'DQ', payload['DQ'])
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
