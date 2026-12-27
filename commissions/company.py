"""One company-revenue figure for every commission tracker's team-threshold percentage (Marwah, Dec 6 2026).

    company_progress(export_dir, snapshot) -> {year: {"q", "c", "t", "p", "teamQ", "teamP", "_dollars": {...}}}

Company revenue =
  (1) every owner's events in the Astorian and Le Tesserae (incl. Aperitivo) venue exports, on the Grand Total method
      with the shared rules (holds, cancellations, statuses): commissions/addie/tracker.py, which reproduces the
      Dec 1 published page row for row.  This already contains catering on combined venue invoices.
  (2) PLUS Jackson & Company catering billed separately through the Jackson portal for events at our venues
      (jackson_events.csv; location() from jackson/pipeline/build.py keeps astorian/lt/aperitivo).  Booking-level
      Status and Name are the LAST occurrence (jackson/RULES.md section 14).  Same stage definitions as the venue
      side; value = Grand Total - Sales Tax - card fee (the Convenience Fee column, plus the last "Other" column,
      which is empty today), floored at 0.  No 5.36% beverage deduction: the venue, not Jackson, sells the liquor.
      Shared rule 3 cancellations apply.
      Double-count guard (guard='catering', the default): a Jackson record is dropped when it matches a counted venue
      record on normalised name (either Name column) + event date AND that venue record carries catering (Catering or
      Food > 0), i.e. the catering is already on the venue invoice; Alira Foundation 14th Annual Gala is dropped by
      name.  On Dec 6 2026 every other name + date match is a venue record with no catering at all (venue rental
      on one invoice, Jackson catering billed separately on another), so dropping those would remove real revenue.
      guard='any' drops every name + date match (the literal reading), for comparison.

VENUE-ONLY YEARS (Marwah, Dec 27 2026): for 2026 the team threshold counts venue revenue only, "because Jackson just
started selling it" (matches the 2026 letters: "company qualified venue revenue above $6,500,000").  So for every year
in VENUE_ONLY_YEARS: (2) is left out entirely, and the Jackson catering share is taken out of each venue record using
the venue dashboard's catering rule (pipeline/common.py): share = Catering / sum(revenue categories) when the record
was quoted on or after CAT_FROM (2026-08-01, second Prospect Date, else Date Created) and the rooms are not
Aperitivo-only, else 0; the record's revenue is scaled by (1 - share).  Holds use their held category values.
2027 onward (Marwah, Dec 27 2026): catering counts when the event is at one of our venues, on the venue invoice or
the Jackson invoice, which is (1) + (2) as above.

q, c, t = qualified, contracted, tentative as % of the year's threshold; p = q + c + 0.9 t (the trackers' projection).
One decimal.  teamQ / teamP = 0.5% above the threshold on qualified / projected, before any personal quota gate.
Keys starting with "_" are dollars for build logs only.  NEVER write them into a page (shared rule 1).
"""
import os, re, sys, glob
from datetime import date

import importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, path):
    # by file path under a unique module name: several trackers have their own build.py on sys.path
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V = _load('_addie_tracker', os.path.join(HERE, 'addie', 'tracker.py'))                     # venue rows, shared rules
J = _load('_jackson_build', os.path.join(HERE, '..', 'jackson', 'pipeline', 'build.py'))   # read(), location(), pdate()

THRESHOLD = {2026: 6500000, 2027: 10500000, 2028: 10500000}
VENUE_ONLY_YEARS = {2026}                     # Marwah, Dec 27 2026: no Jackson catering in the 2026 team figure
CAT_FROM = date(2026, 8, 1)                   # same cutoff as pipeline/common.py
REV_COLS = ['Beverage', 'Venue Rental', 'Staffing', 'Consulting Packages (Staffing)', 'Misc/Rentals/Third Party',
            'Hpd Officers', 'Catering', 'Audio/Visual', 'Other', 'Beverage Forecast', 'Food']   # pipeline/common.py
W_TENT, TEAM_RATE = 0.90, 0.005
OUR_LOCS = ('astorian', 'lt', 'aperitivo')
ALIRA = 'alirafoundation14thannualgala'
norm = lambda s: re.sub(r'[^a-z0-9]', '', (s or '').lower())


def _jackson_file(export_dir):
    for f in sorted(glob.glob(os.path.join(export_dir, '*.csv'))):
        h, _ = J.read(f)
        if 'Offsite Venue' in h and 'Production Fee' in h:
            return f
    raise SystemExit(f'no Jackson events export in {export_dir}')


def jackson_rows(export_dir, snapshot, venue_keys, all_keys=frozenset()):
    h, rows = J.read(_jackson_file(export_dir))
    first, last = {}, {}
    for i, k in enumerate(h):
        first.setdefault(k, i)
        last[k] = i
    f = lambda x, k: x[first[k]] if k in first else ''
    l = lambda x, k: x[last[k]] if k in last else ''
    kept, dropped = [], []
    for x in rows:
        loc = J.location(f(x, 'Offsite Address'), f(x, 'Offsite Venue'), x[0])
        d = J.pdate(f(x, 'Date'))
        status = l(x, 'Status').strip().upper()
        if loc not in OUR_LOCS or not d or d.year not in THRESHOLD or status not in V.KEEP:
            continue
        d = d.date()
        ev_name, bk_name = f(x, 'Name').strip(), l(x, 'Name').strip()
        gt = V.money(f(x, 'Event Grand Total'))
        rec = dict(name=ev_name, booking=bk_name, date=d.isoformat(), loc=loc, status=status, gt=gt,
                   owner=V.norm_owner(f(x, 'Owner')))
        mine = {(norm(ev_name), d), (norm(bk_name), d)}
        hit = mine & venue_keys
        rec['name_date_match'] = bool(mine & all_keys)          # reported; kept unless the venue side has catering
        if hit or ALIRA in (norm(ev_name), norm(bk_name)) or norm(ev_name).startswith(ALIRA) or norm(bk_name).startswith(ALIRA):
            rec['why'] = 'Alira Foundation 14th Annual Gala, by name' if not hit else \
                'matches a venue record on name + date that carries catering'
            dropped.append(rec)
            continue
        canc = any(w in (ev_name + ' ' + bk_name).lower() for w in V.CANCEL_WORDS)
        tax = V.money(f(x, 'Sales Tax'))
        fee = V.money(f(x, 'Convenience Fee')) + V.money(x[last['Other']])
        if canc:
            if status == 'TENTATIVE' or gt <= 0:
                rec['why'] = 'cancelled, not Closed/Definite (shared rule 3)'
                dropped.append(rec)
                continue
            tax = fee = 0.0
        due = V.money(f(x, 'Amount Due'))
        signed = status in ('CLOSED', 'DEFINITE')
        qualified = status == 'CLOSED' and due <= 0 and d <= snapshot
        rec.update(rv=max(0.0, gt - tax - max(0.0, fee)), stage=2 if qualified else 1 if signed else 0)
        kept.append(rec)
    return kept, dropped


_d = lambda x: x.date() if hasattr(x, 'hour') else x


def catering_shares(export_dir):
    """{(venue, name, iso date): Jackson catering share of the record} under the venue dashboard's catering rule."""
    out = {}
    for v, (_, h, rows) in V.identify(export_dir).items():
        for x in rows:
            d = {}
            for i, k in enumerate(h):
                val = x[i] if i < len(x) else ''
                if k in d:
                    d[k + '#2'] = val
                else:
                    d[k] = val
            name, dstr = d['Name'].strip(), d['Date'].strip()
            ed = V.pdate(dstr)
            if not ed:
                continue
            held = V.hold_for(v, name, dstr)
            if held:
                for c_, val_ in held.get('set_cols', {}).items():
                    d[c_] = val_
            rooms = [r.strip() for r in d.get('Rooms', '').split(',') if r.strip()]
            apo = v == 'lt' and bool(rooms) and all(r == 'Aperitivo' for r in rooms)
            q = V.pdate(d.get('Prospect Date#2') or d.get('Prospect Date', '')) or V.pdate(d.get('Date Created', ''))
            cats = {c: V.money(d[c]) for c in REV_COLS if c in d}
            tot = sum(cats.values())
            share = cats.get('Catering', 0) / tot if tot and q and _d(q) >= CAT_FROM and not apo else 0.0
            out[(v, name, _d(ed).isoformat())] = min(max(share, 0.0), 1.0)
    return out


def company_progress(export_dir, snapshot, guard='catering', venue_only_years=VENUE_ONLY_YEARS):
    assert guard in ('catering', 'any')
    if isinstance(snapshot, str):
        snapshot = date.fromisoformat(snapshot)
    venue, _ = V.rows_from(export_dir, snapshot)
    key = lambda e: (norm(e['name']), date.fromisoformat(e['date']))
    all_keys = {key(e) for e in venue}
    venue_keys = all_keys if guard == 'any' else {key(e) for e in venue if e['cat_export'] > 0}
    jk, jdrop = jackson_rows(export_dir, snapshot, venue_keys, all_keys)
    shares = catering_shares(export_dir) if venue_only_years else {}
    out = {}
    for y, thr in THRESHOLD.items():
        ve = [e for e in venue if e['date'][:4] == str(y)]
        js = [0.0, 0.0, 0.0]
        cat_out = 0.0
        if y in venue_only_years:
            vb = [0.0, 0.0, 0.0]
            for e in ve:
                sh = shares.get(('astorian' if e['venue'] == 0 else 'lt', e['name'].strip(), e['date']), 0.0)
                r_ = V.rv(e)
                vb[V.st(e)] += r_ * (1 - sh)
                cat_out += r_ * sh
            vs = dict(tentative=vb[0], contracted=vb[1], qualified=vb[2])
        else:
            vs = V.split(ve)
            for r in jk:
                if r['date'][:4] == str(y):
                    js[r['stage']] += r['rv']
        Q, C, T = vs['qualified'] + js[2], vs['contracted'] + js[1], vs['tentative'] + js[0]
        P = Q + C + T * W_TENT
        pct = lambda v: round(v / thr * 100, 1)
        out[y] = dict(q=pct(Q), c=pct(C), t=pct(T), p=pct(P),
                      teamQ=round(max(0.0, Q - thr) * TEAM_RATE, 2), teamP=round(max(0.0, P - thr) * TEAM_RATE, 2),
                      _dollars=dict(threshold=thr,
                                    venue=dict(q=vs['qualified'], c=vs['contracted'], t=vs['tentative'],
                                               p=V.project(vs)),
                                    jackson=dict(q=js[2], c=js[1], t=js[0], p=js[2] + js[1] + js[0] * W_TENT,
                                                 n=0 if y in venue_only_years else sum(1 for r in jk if r['date'][:4] == str(y))),
                                    total=dict(q=Q, c=C, t=T, p=P), venue_catering_removed=round(cat_out, 2),
                                    venue_only_year=y in venue_only_years,
                                    venue_only_pct=dict(q=pct(vs['qualified']), p=pct(V.project(vs)))))
    out['_jackson_dropped'] = [r for r in jdrop]
    out['_jackson_kept'] = jk
    return out


def public(progress):
    """The part a page may carry: percentages and the person's own team commission inputs, no dollars."""
    return {y: {k: v for k, v in c.items() if not k.startswith('_')} for y, c in progress.items()
            if not str(y).startswith('_')}


if __name__ == '__main__':
    pr = company_progress(sys.argv[1], sys.argv[2], *(sys.argv[3:4] or ['catering']))
    for y in THRESHOLD:
        c, d = pr[y], pr[y]['_dollars']
        print(f"{y} (threshold ${d['threshold']:,}): q {c['q']}%  c {c['c']}%  t {c['t']}%  p {c['p']}%   "
              f"[venue only q {d['venue_only_pct']['q']}% p {d['venue_only_pct']['p']}%]")
        print(f"   venue    Q {d['venue']['q']:>13,.2f}  C {d['venue']['c']:>13,.2f}  T {d['venue']['t']:>12,.2f}  P {d['venue']['p']:>13,.2f}")
        print(f"   jackson  Q {d['jackson']['q']:>13,.2f}  C {d['jackson']['c']:>13,.2f}  T {d['jackson']['t']:>12,.2f}  P {d['jackson']['p']:>13,.2f}  ({d['jackson']['n']} records)")
    kept_m = [r for r in pr['_jackson_kept'] if r['name_date_match']]
    print(f"Jackson records kept although they match a venue record on name + date (venue record has no catering): "
          f"{len(kept_m)}, value {sum(r['rv'] for r in kept_m):,.2f}")
    print('Jackson records dropped:')
    for r in pr['_jackson_dropped']:
        print(f"   {r['date']} {r['loc']:9} {r['status']:9} ${r['gt']:>11,.2f}  {r['name']} / {r['booking']}  ({r['why']})")
