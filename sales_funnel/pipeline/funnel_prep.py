"""Sales funnel prep: stage conversion and time-in-stage by venue.

Inputs are identified by content, not filename. Output: funnel_data.json.

Rules (keep in sync with project instructions):
- Cohort = the period an estimate went out: first Prospect Date column,
  falling back to Date Created. The Astorian report carries Prospect Date
  twice; the FIRST occurrence matches Date Created and is used here. The
  second is a later re-stamp.
- Aperitivo rolls into Le Tesserae.
- Stage reached is taken from the stage date OR the current status, so a
  record that skipped a stamp (Definite with no Tentative Date) still counts
  as having reached Tentative. Its missing interval is left out of timing.
- Lost records are assigned to the furthest stage they reached before loss.
- Leads cohort = Submitted date (time stripped). Converted = Converted
  non-empty. Lead to estimate days = Submitted to the linked event's
  Prospect Date. Join on lead Id = event Lead Id, then event Event Id.
- No weighting anywhere. This is a sales view.
"""
import csv, glob, hashlib, json, os, re, statistics
from datetime import datetime, timedelta

# The date the Triple Seat exports were pulled. rebuild.sh passes it in; set it every week.
PULL = datetime.strptime(os.environ['PULL_DATE'], '%Y-%m-%d') if os.environ.get('PULL_DATE') else datetime(2026, 10, 19)
T12_START = PULL - timedelta(days=364)   # Oct 20 2025 .. Oct 19 2026 inclusive
PERIODS = ['2024', '2025', '2026', 't12']
TEST_WORDS = ('TEST', 'SAMPLE', 'PLACEHOLDER', 'DO NOT USE')
# By salesperson tab shows only these four, per Marwah Oct 22 2026.
PEOPLE = ['Addie Ford', 'Courtney McCormack', 'Mallory McNeill', 'Emily McDonald']
OFFSITE_PEOPLE = ['Rebekah Wesley']
OFFSITE_ADDON_TYPES = {'Pantry Order', 'Beverage Only', 'Staff Only'}   # offsite catering only (Marwah, Oct 26 2026)


def norm_owner(s):
    s = (s or '').strip().lstrip('*').strip()
    if s.upper().startswith('NO - '):
        s = s[5:]
    s = s.replace('Walker-Rizzo', 'Walker Rizzo')
    return ' '.join(s.split())


def pdate(s):
    s = (s or '').strip().split(' ')[0]
    try:
        return datetime.strptime(s, '%m/%d/%Y')
    except ValueError:
        return None


def load(f):
    with open(f, encoding='utf-8-sig') as fh:
        r = csv.reader(fh)
        h = next(r)
        rows = [x for x in r if len(x) > 3 and x[0].strip() and x[0] != 'Grand Total']
    return h, rows


def first(h, name):
    return h.index(name)          # list.index = first occurrence, on purpose


def latest_date(h, rows):
    cols = [i for i, k in enumerate(h) if k in ('Submitted', 'Date Created')]
    ds = [pdate(x[i]) for x in rows for i in cols if i < len(x)]
    return max([d for d in ds if d] or [datetime(1900, 1, 1)])


def identify():
    """Find the four exports by content. If several of one kind are uploaded (last week's
    files left behind), the one with the most recent record wins."""
    found, seen = {}, set()
    paths = glob.glob('/mnt/user-data/uploads/*.csv') + glob.glob('/mnt/user-data/attachments/**/*.csv', recursive=True)
    for f in sorted(paths):
        md5 = hashlib.md5(open(f, 'rb').read()).hexdigest()
        if md5 in seen:
            continue
        seen.add(md5)
        h, rows = load(f)
        locs = {x[h.index('Location')] for x in rows if 'Location' in h}
        if 'Submitted' in h and 'Converted' in h:
            kind = 'leads'
        elif 'Status' in h and 'Date Created' in h and 'Rooms' in h:
            kind = 'events'
        else:
            continue
        if locs == {'The Astorian'}:
            v = 'astorian'
        elif locs == {'Le Tesserae'}:
            v = 'lt'
        elif all('Jackson' in l for l in locs if l):
            v = 'jackson'      # Jackson & Company: offsite catering only is used (see offsite_records)
        if (v, kind) in found and latest_date(*found[(v, kind)][1:]) >= latest_date(h, rows):
            continue
        found[(v, kind)] = (f, h, rows)
    need = [(v, k) for v in ('astorian', 'lt') for k in ('events', 'leads')]   # Jackson is optional
    missing = [n for n in need if n not in found]
    assert not missing, f'missing exports: {missing}'
    for v in ('astorian', 'lt'):
        hits = apply_pending(v, *found[(v, 'events')][1:])
        for n, was, now in hits:
            if (n, was) not in _LOGGED:
                _LOGGED.add((n, was)); print(f'pending edit: {n} held at ${now:,.2f} (export shows ${was:,.2f})')
    return found


_LOGGED = set()


# Corrections ahead of the CRM. Stacked proposals (Marwah, Nov 29 2026): on a Definite or Closed record
# count only the signed contract; on a Tentative, the one out for signature or the lowest; on a Prospect,
# flag and leave as is. set_gt scales every money column on the row, so venue revenue, catering and AV
# keep their shares. Remove an entry once the export shows the corrected amount, or it re-applies.
PENDING_EDITS = [
    {'venue': 'astorian', 'name': 'Catapult 2027', 'date': '04/10/2027', 'set_gt': 84660.49,
     'why': 'Second proposal stacked on the signed record Nov 2026: every line and the F&B floor doubled, guests unchanged at 300'},
    {'venue': 'lt', 'name': "Becca & Chad's Wedding C & R", 'date': '3/13/2027', 'set_gt': 33465.10,
     'why': 'Alternative proposals stacked on the signed record Nov 15 2026: F&B floor tripled; matches the executive dashboard hold'},
    {'venue': 'astorian', 'name': 'Charlene & Jeffrey Wedding Reception', 'date': '3/13/2027', 'set_gt': 33924.09,
     'why': 'Proposal stacked on the signed record Dec 6 2026: floor doubled, same 150 guests; Marwah confirmed the hold Dec 6'},
    {'venue': 'lt', 'name': 'Sanji Suresh Wedding Reception', 'date': '3/27/2027', 'set_gt': 98556.59,
     'why': 'Proposal stacked on the signed record Dec 13 2026: floor, deposit, venue rental and AV doubled, same 300 guests; matches the executive dashboard hold; Marwah confirmed Dec 13 2026'},
]


def apply_pending(v, h, rows):
    hits = []
    for e in PENDING_EDITS:
        if e['venue'] != v:
            continue
        for x in rows:
            if x[0].strip() == e['name'] and pdate(x[h.index('Date')]) == pdate(e['date']):
                gi = h.index('Event Grand Total')
                gt = float(x[gi].replace('$', '').replace(',', '') or 0)
                if gt and abs(gt - e['set_gt']) > 0.01:
                    k = e['set_gt'] / gt
                    for i, col in enumerate(h):
                        if col in MONEY or col == 'Event Grand Total':
                            val = x[i].replace('$', '').replace(',', '')
                            try: x[i] = f'{float(val) * k:.2f}' if val else val
                            except ValueError: pass
                    hits.append((e['name'], round(gt, 2), e['set_gt']))
    return hits


def in_period(d, p):
    if d is None:
        return False
    if p == 't12':
        return T12_START <= d <= PULL
    return d.year == int(p)


def summarise(vals):
    vals = sorted(vals)
    if not vals:
        return {'n': 0, 'med': None, 'p75': None}
    q = statistics.quantiles(vals, n=4, method='inclusive') if len(vals) > 1 else [vals[0]] * 3
    return {'n': len(vals), 'med': round(statistics.median(vals), 1), 'p75': round(q[2], 1)}


# Venue revenue = Grand Total less the pro-rata catering and AV shares, exactly as the executive
# dashboard computes it (project instructions: JACKSON CATERING and PREMIER AV). Reconciled to the
# dollar against the Oct 19 2026 dashboard for 2025, 2026 and 2027, every venue.
CAT_FROM = datetime(2026, 8, 1)
AV_FROM = datetime(2026, 9, 1)
REV_COLS = ['Beverage', 'Venue Rental', 'Staffing', 'Consulting Packages (Staffing)', 'Misc/Rentals/Third Party',
            'Hpd Officers', 'Catering', 'Audio/Visual', 'Other', 'Beverage Forecast', 'Food']   # never Deposit
MONEY = set(REV_COLS) | {'Event F&B Min', 'Deposit', 'Amount Due', 'Sales Tax', 'Service Charge', 'Rental Fee', 'Discounts'}


def venue_revenue(h, x):
    idx = {k: i for i, k in enumerate(h)}
    m = lambda col: float(x[idx[col]].replace('$', '').replace(',', '') or 0) if col in idx else 0.0
    gt = m('Event Grand Total')
    s = sum(m(col) for col in REV_COLS)
    rooms = [r.strip() for r in x[idx['Rooms']].split(',') if r.strip()]
    apo = bool(rooms) and all(r == 'Aperitivo' for r in rooms)
    lastP = [i for i, k in enumerate(h) if k == 'Prospect Date'][-1]   # same column the dashboard reads
    q = pdate(x[lastP]) or pdate(x[idx['Date Created']])
    cs = m('Catering') / s if s and q and q >= CAT_FROM and not apo else 0
    av = m('Audio/Visual') / s if s and q and q >= AV_FROM else 0
    if cs + av > 1:
        k = 1 / (cs + av); cs *= k; av *= k
    return gt * (1 - cs - av), apo


# Offsite catering (Marwah, Oct 26 2026): Jackson & Company events held away from our venues.
# Catering at the Astorian, Le Tesserae, Aperitivo or the Parlor is venue catering and left out, judged
# on Offsite Venue AND Offsite Address because Offsite Venue was mostly blank before 2025. Mallory
# sells venue catering only, so her records are never offsite. Tastings and $0 records are not sales.
OUR_VENUES = re.compile(r'astorian|tesserae|aperitivo|parlor at hawthorne|2500 summer|2940 riverby|707 hawthorne', re.I)
NOT_OFFSITE_OWNERS = {'Mallory McNeill'}
# Aperitivo track (Marwah, Oct 26 2026): Emily's book. Anything on the Le Tesserae report booked in
# Aperitivo only, or anything owned by Emily on either report. Aperitivo sold with Le Tesserae under
# Addie, Courtney or Mallory stays with Le Tesserae. Personal credit always follows the owner.
APERITIVO_OWNER = 'Emily McDonald'


def offsite_records(h, rows):
    idx = {k: i for i, k in enumerate(h)}
    g = lambda x, col: x[idx[col]] if col in idx else ''
    out = []
    for x in rows:
        st = g(x, 'Status')
        if not st or any(w in x[0].upper() for w in TEST_WORDS):
            continue
        gt = float(g(x, 'Event Grand Total').replace('$', '').replace(',', '') or 0)
        owner = norm_owner(g(x, 'Owner'))
        if gt <= 0 or g(x, 'Type').strip() == 'Tasting' or owner in NOT_OFFSITE_OWNERS:
            continue
        if OUR_VENUES.search(g(x, 'Offsite Venue') + ' ' + g(x, 'Offsite Address')):
            continue
        P = pdate(g(x, 'Prospect Date')) or pdate(g(x, 'Date Created'))
        out.append(dict(nm=x[0].strip(), ct=' '.join(g(x, 'Contact').split()), gt=gt, vr=gt, apo=False,
                        ed=pdate(g(x, 'Date')), owner=owner, status=st, P=P,
                        T=pdate(g(x, 'Tentative Date')), D=pdate(g(x, 'Definite Date')),
                        C=pdate(g(x, 'Closed Date')), L=pdate(g(x, 'Lost Date')),
                        # Orders, not proposals (Marwah, Nov 1 2026): add-on records on an event and anything
                        # entered straight as Definite within a day. Their revenue counts; they are left out of
                        # the offsite funnel, win rate and Definites per week.
                        order=g(x, 'Type').strip() in OFFSITE_ADDON_TYPES or bool(
                            st in ('CLOSED', 'DEFINITE') and pdate(g(x, 'Definite Date')) and P
                            and (pdate(g(x, 'Definite Date')) - P).days <= 1),
                        rc=st == 'CLOSED', rd=st in ('CLOSED', 'DEFINITE') or bool(pdate(g(x, 'Definite Date'))),
                        rt=st in ('CLOSED', 'DEFINITE', 'TENTATIVE') or bool(pdate(g(x, 'Definite Date')) or pdate(g(x, 'Tentative Date'))),
                        where=(g(x, 'Offsite Venue').strip() or ' '.join(g(x, 'Offsite Address').split()).split(',')[0])[:40]))
    return out


def event_records(h, rows):
    c = lambda n: first(h, n)
    out, skipped = [], 0
    for x in rows:
        if not x[c('Status')]:
            continue
        if any(w in x[0].upper() for w in TEST_WORDS):
            skipped += 1
            continue
        st = x[c('Status')]
        P = pdate(x[c('Prospect Date')]) or pdate(x[c('Date Created')])
        T, D, C, L = (pdate(x[c(n)]) for n in ('Tentative Date', 'Definite Date', 'Closed Date', 'Lost Date'))
        reach_c = st == 'CLOSED'
        reach_d = reach_c or st == 'DEFINITE' or D is not None
        reach_t = reach_d or st == 'TENTATIVE' or T is not None
        gt = float(x[c('Event Grand Total')].replace('$', '').replace(',', '') or 0)
        vr, apo = venue_revenue(h, x)
        out.append(dict(vr=vr, apo=apo, nm=x[0].strip(), ct=' '.join(x[c('Contact')].split()), gt=gt, ed=pdate(x[c('Date')]), owner=norm_owner(x[c('Owner')]), status=st, P=P, T=T, D=D, C=C, L=L,
                        rt=reach_t, rd=reach_d, rc=reach_c,
                        lead_id=x[c('Lead Id')].strip(),
                        event_id=x[c('Event Id')].strip() if 'Event Id' in h else ''))
    return out, skipped


def days(a, b):
    if a and b and b >= a:
        return (b - a).days
    return None


def event_block(evs, p):
    co = [e for e in evs if in_period(e['P'], p)]
    lost = [e for e in co if e['status'] == 'LOST']
    blk = {
        'estimates': len(co),
        'contracts': sum(e['rt'] for e in co),
        'signed': sum(e['rd'] for e in co),
        'completed': sum(e['rc'] for e in co),
        # where the cohort sits today
        'open_prospect': sum(e['status'] == 'PROSPECT' for e in co),
        'open_tentative': sum(e['status'] == 'TENTATIVE' for e in co),
        'open_definite': sum(e['status'] == 'DEFINITE' for e in co),
        # losses by the furthest stage reached
        'lost_at_prospect': sum(1 for e in lost if not e['rt']),
        'lost_at_tentative': sum(1 for e in lost if e['rt'] and not e['rd']),
        'lost_after_signing': sum(1 for e in lost if e['rd']),
    }
    tm = {
        'p_to_t': [days(e['P'], e['T']) for e in co],
        't_to_d': [days(e['T'], e['D']) for e in co],
        'p_to_d': [days(e['P'], e['D']) for e in co],
        'd_to_c': [days(e['D'], e['C']) for e in co],
        'p_to_lost': [days(e['P'], e['L']) for e in lost if not e['rt']],
        't_to_lost': [days(e['T'], e['L']) for e in lost if e['rt'] and not e['rd']],
    }
    blk['time'] = {k: summarise([v for v in vs if v is not None]) for k, vs in tm.items()}
    return blk


def offsite_block(evs, p):
    # Most offsite events go straight from Prospect to Definite with no Tentative Date, so the two
    # step timings through Tentative rest on a handful of records. Blank them; Prospect to Definite stands.
    blk = event_block(evs, p)
    for k in ('p_to_t', 't_to_d'):
        blk['time'][k] = summarise([])
    return blk


def lead_block(h, rows, evs, p):
    c = lambda n: first(h, n)
    by_lead = {e['lead_id']: e for e in evs if e['lead_id']}
    by_ev = {e['event_id']: e for e in evs if e['event_id']}
    co = [x for x in rows if in_period(pdate(x[c('Submitted')]), p)]
    conv = [x for x in co if x[c('Converted')].strip()]
    gaps, neg = [], 0
    for x in conv:
        e = by_lead.get(x[c('Id')].strip()) or by_ev.get(x[c('Event Id')].strip())
        if not e:
            continue
        g = (e['P'] - pdate(x[c('Submitted')])).days if e['P'] else None
        if g is None:
            continue
        if g < 0:
            neg += 1        # event record predates the lead (repeat client re-inquiring)
            continue
        gaps.append(g)
    return {'leads': len(co), 'converted': len(conv),
            'l_to_p': summarise(gaps), 'l_to_p_excluded': neg}


def main():
    found = identify()
    data = {'pull': PULL.strftime('%B %-d, %Y'),
            't12_from': T12_START.strftime('%B %-d, %Y'),
            'pull_iso': PULL.strftime('%Y-%m-%d'), 't12_iso': T12_START.strftime('%Y-%m-%d'),
            'venues': {}, 'notes': {}}
    per = {}
    for v in ('astorian', 'lt'):
        fe, he, re_ = found[(v, 'events')]
        fl, hl, rl = found[(v, 'leads')]
        evs, skipped = event_records(he, re_)
        per[v] = (evs, hl, rl)
        data['notes'][v] = {'events_file': fe.split('/')[-1], 'leads_file': fl.split('/')[-1],
                            'test_skipped': skipped, 'events_used': len(evs)}
    offs = []
    if ('jackson', 'events') in found:
        fj, hj, rj = found[('jackson', 'events')]
        offs = offsite_records(hj, rj)
        data['notes']['jackson_file'] = fj.split('/')[-1]
        # Offsite catering as its own funnel: Pipeline and Team (Rebekah), never part of 'both'
        offp = [e for e in offs if not e['order']]   # proposals only
        data['venues']['offsite'] = {p: offsite_block(offp, p) for p in PERIODS}
    for v in ('astorian', 'lt', 'both'):
        data['venues'][v] = {}
        for p in PERIODS:
            if v == 'both':
                evs = per['astorian'][0] + per['lt'][0]
                eb = event_block(evs, p)
                la = lead_block(per['astorian'][1], per['astorian'][2], per['astorian'][0], p)
                ll = lead_block(per['lt'][1], per['lt'][2], per['lt'][0], p)
                # pool the raw gaps for a true combined median
                lb = {'leads': la['leads'] + ll['leads'], 'converted': la['converted'] + ll['converted'],
                      'l_to_p_excluded': la['l_to_p_excluded'] + ll['l_to_p_excluded']}
                lb['l_to_p'] = pooled_gaps(per, p)
            else:
                evs, hl, rl = per[v]
                eb = event_block(evs, p)
                lb = lead_block(hl, rl, evs, p)
            eb.update(lb)
            data['venues'][v][p] = eb
    data['people_list'] = PEOPLE
    data['people'] = {}
    for v in ('astorian', 'lt', 'both'):
        evs = per['astorian'][0] + per['lt'][0] if v == 'both' else per[v][0]
        data['people'][v] = {p: {n: event_block([e for e in evs if e['owner'] == n], p) for n in PEOPLE}
                             for p in PERIODS}
    data['offsite_people'] = OFFSITE_PEOPLE
    if offs:
        data['people']['offsite'] = {p: {n: offsite_block([e for e in offp if e['owner'] == n], p) for n in OFFSITE_PEOPLE}
                                     for p in PERIODS}
    # client-level records for the click-through lists (2024 onward only)
    fmt = lambda d: d.strftime('%Y-%m-%d') if d else None
    recs = []
    for v in ('astorian', 'lt'):
        for e in per[v][0]:
            if not e['P'] or e['P'].year < 2023:   # 2023 so 2024 tours can link to late-2023 Prospects
                continue
            recs.append({'v': v, 'n': e['nm'], 'c': e['ct'], 'o': e['owner'], 's': e['status'],
                         'p': fmt(e['P']), 't': fmt(e['T']), 'd': fmt(e['D']), 'cl': fmt(e['C']), 'l': fmt(e['L']),
                         'ed': fmt(e['ed']), 'gt': round(e['gt'], 2), 'vr': round(e['vr'], 2), 'apo': int(e['apo']),
                         'rt': int(e['rt']), 'rd': int(e['rd']), 'tour': 0})
    data['records'] = recs
    # Follow-up tab: every live Prospect and Tentative (event still ahead), as of the pull date.
    # Day counts from the LAST Prospect Date column (when the proposal was last sent), matching the
    # Oct 19 2026 Sales Team Follow-Up List exactly. The funnel tabs keep the first column.
    NO_AV_TYPES = {'Birthday', 'Quinceanera', 'Rehearsal Dinner'}
    fu = []
    for v in ('astorian', 'lt'):
        f, h, rows = found[(v, 'events')]
        c = lambda n: h.index(n)
        lastP = [i for i, k in enumerate(h) if k == 'Prospect Date'][-1]
        money = lambda x, n: float(x[c(n)].replace('$', '').replace(',', '') or 0) if n in h else 0.0
        for x in rows:
            if x[c('Status')] not in ('PROSPECT', 'TENTATIVE') or any(w in x[0].upper() for w in TEST_WORDS):
                continue
            ed = pdate(x[c('Date')])
            if not ed or ed < PULL:
                continue
            rooms = [r.strip() for r in x[c('Rooms')].split(',') if r.strip()]
            apo = bool(rooms) and all(r == 'Aperitivo' for r in rooms)
            st = x[c('Status')]
            out = pdate(x[c('Tentative Date')]) if st == 'TENTATIVE' else (pdate(x[lastP]) or pdate(x[c('Prospect Date')]) or pdate(x[c('Date Created')]))
            av, cat, fb, gt = money(x, 'Audio/Visual'), money(x, 'Catering'), money(x, 'Event F&B Min'), money(x, 'Event Grand Total')
            typ = x[c('Type')].strip()
            owner_n = norm_owner(x[c('Owner')])
            fu.append({'v': v, 'trk': 'aperitivo' if (apo or owner_n == APERITIVO_OWNER) else v,
                       'room': 'Aperitivo' if apo else ('The Astorian' if v == 'astorian' else 'Le Tesserae'),
                       'n': x[0].strip(), 'c': ' '.join(x[c('Contact')].split()), 'o': norm_owner(x[c('Owner')]),
                       's': st, 'out': fmt(out), 'day': (PULL - out).days if out else None, 'ed': fmt(ed), 'gt': round(gt, 2),
                       'av': '-' if apo or typ in NO_AV_TYPES else ('yes' if av > 0 else 'no'),
                       'cat': '-' if apo else ('yes' if cat > 0 else 'no'),
                       'nofb': int(gt > 75000 and fb == 0), 'zero': int(gt == 0),
                       'cancel': int(bool(re.search(r'CANCEL', x[0].upper())))})
    # Offsite catering: client-level records (for the pace card) and live follow-up rows
    data['offsite_records'] = []
    if offs:
        for e in offs:
            if not e['P'] or e['P'].year < 2023:
                continue
            data['offsite_records'].append({'v': 'offsite', 'n': e['nm'], 'c': e['ct'], 'o': e['owner'], 's': e['status'],
                'p': fmt(e['P']), 't': fmt(e['T']), 'd': fmt(e['D']), 'cl': fmt(e['C']), 'l': fmt(e['L']),
                'ed': fmt(e['ed']), 'gt': round(e['gt'], 2), 'vr': round(e['gt'], 2),
                'rt': int(e['rt']), 'rd': int(e['rd']), 'ord': int(e['order'])})
            if e['status'] in ('PROSPECT', 'TENTATIVE') and e['ed'] and e['ed'] >= PULL:
                out = e['T'] if e['status'] == 'TENTATIVE' else e['P']
                fu.append({'v': 'offsite', 'trk': 'offsite', 'room': 'Offsite', 'where': e['where'][:32],
                           'n': e['nm'], 'c': e['ct'], 'o': e['owner'], 's': e['status'], 'out': fmt(out),
                           'day': (PULL - out).days if out else None, 'ed': fmt(e['ed']), 'gt': round(e['gt'], 2),
                           'av': '-', 'cat': '-', 'nofb': 0, 'zero': 0,
                           'cancel': int(bool(re.search(r'CANCEL', e['nm'].upper())))})
    data['followup'] = fu
    # inputs for the Recommendations tab, all as of the pull date
    data['actions'] = {}
    for v in ('astorian', 'lt', 'both'):
        evs = per['astorian'][0] + per['lt'][0] if v == 'both' else per[v][0]
        opn = [e for e in evs if e['status'] == 'PROSPECT' and e['P'] and (e['ed'] is None or e['ed'] >= PULL)]
        age = lambda e, d: (PULL - d).days
        tent = [e for e in evs if e['status'] == 'TENTATIVE' and (e['ed'] is None or e['ed'] >= PULL)]
        t12 = [e for e in evs if in_period(e['P'], 't12')]
        signed = sorted(e['gt'] for e in t12 if e['rd'] and e['gt'] > 0)
        other = [e for e in t12 if e['owner'] not in PEOPLE]
        past_open = [e for e in evs if e['status'] in ('PROSPECT', 'TENTATIVE') and e['ed'] and e['ed'] < PULL]
        data['actions'][v] = {
            'open_est': len(opn),
            'open_0_14': sum(age(e, e['P']) <= 14 for e in opn),
            'open_15_30': sum(15 <= age(e, e['P']) <= 30 for e in opn),
            'open_31_60': sum(31 <= age(e, e['P']) <= 60 for e in opn),
            'open_60p': sum(age(e, e['P']) > 60 for e in opn),
            'open_tent': len(tent),
            'tent_over_14': sum(1 for e in tent if e['T'] and age(e, e['T']) > 14),
            'median_signed_gt': round(statistics.median(signed)) if signed else None,
            'signed_n': len(signed),
            'other_owner_est': len(other),
            'other_owner_signed': sum(e['rd'] for e in other),
            'other_owner_open': sum(e['status'] == 'PROSPECT' for e in other),
            'past_event_still_open': len(past_open),
        }
    json.dump(data, open('funnel_data.json', 'w'), indent=1)
    print(json.dumps(data['notes'], indent=1))


def pooled_gaps(per, p):
    gaps = []
    for v in ('astorian', 'lt'):
        evs, h, rows = per[v]
        c = lambda n: first(h, n)
        by_lead = {e['lead_id']: e for e in evs if e['lead_id']}
        by_ev = {e['event_id']: e for e in evs if e['event_id']}
        for x in rows:
            s = pdate(x[c('Submitted')])
            if not in_period(s, p) or not x[c('Converted')].strip():
                continue
            e = by_lead.get(x[c('Id')].strip()) or by_ev.get(x[c('Event Id')].strip())
            if e and e['P'] and (e['P'] - s).days >= 0:
                gaps.append((e['P'] - s).days)
    return summarise(gaps)


if __name__ == '__main__':
    main()
