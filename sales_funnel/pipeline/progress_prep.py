"""Adds the Progress tab's data to funnel_data.json. Run after funnel_prep.py and tour_prep.py.

Everything is rebuilt from the Triple Seat stage dates in each week's export, so no history file
is needed: a past Monday's open pipeline is reconstructed from who was at Prospect on that date.

Measures (decided with Marwah Oct 23 2026):
  1. Definites per person per week, against Romain's goal of one per person per week.
     Counted by Definite Date and current Owner. Mallory is not on the goal yet.
  2. Prospect to Tentative within 30 days, rolling 3 months, by venue. A month only appears once
     its newest Prospect is 30 days old, so every point gets the same time to play out.
  4. Looking ahead (d['outlook']): expected Definites in the next 28 days from what is in the
     pipeline today, by person, using each stage's historical 28-day odds. Tentatives on hand each
     Monday next to the Definites that followed, to show the pipeline stalling before it happens.
  3. Live Prospects past day 60 on each Monday, by venue. Day 60 is when the follow-up plan says
     to mark a dead proposal Lost, so this should trend toward zero.
"""
import json, os
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, 'funnel_data.json')
GOAL_PEOPLE = ['Addie Ford', 'Courtney McCormack', 'Emily McDonald', 'Mallory McNeill']
NOT_ON_GOAL = {'Mallory McNeill'}
LOST_DAY = 60
CONV_DAYS = 30
N_WEEKS = 13
N_MONTHS = 12
CUTOFF_SHARE = 0.90   # "needed per week" runs to the month the last two years had signed this share of the year
HORIZON = 28          # days ahead for the outlook
HIST_WEEKS = 26
# Annual event targets by venue, by event month. 2026's from the venue dashboard stand in for 2027
# until the 2027 budget is set. Replace and set the flag False when the real numbers arrive.
TARGETS = {'astorian': [5, 6, 6, 11, 11, 6, 5, 5, 9, 12, 11, 13],
           'lt':       [4, 4, 4, 8, 10, 7, 7, 7, 9, 12, 13, 13]}
TARGETS_ARE_PLACEHOLDER = True
# Marwah, Oct 23 2026: the 2027 goal is 10% more events than 2026 actually delivered, per venue.
# Set to None to use TARGETS instead. Base = events for the prior year at Definite or Closed in the
# current export, so it firms up as the last weeks of that year finish signing.
GROWTH_OVER_PRIOR_YEAR = 0.10
# The goal of record (Marwah, Oct 23 2026): $4,000,000 of venue revenue per venue per year.
REVENUE_GOAL = {'astorian': 4_000_000, 'lt': 4_000_000}
OFFSITE_GROWTH = 0.20   # offsite catering: 20% over the prior year (Marwah, Oct 26 2026)
APERITIVO_OWNER = 'Emily McDonald'
APERITIVO_GOAL = 500_000   # Emily's annual Aperitivo goal, tied to her commission (Marwah, Oct 26 2026)
APERITIVO_GROWTH = None    # e.g. 0.20 for 20% over the last 12 months

D = lambda s: date.fromisoformat(s) if s else None


def month_end(y, m):
    return date(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1)


def main():
    d = json.load(open(PATH))
    R = d['records']
    pull = D(d['pull_iso'])
    for r in R:
        for k in ('p', 't', 'd', 'cl', 'l', 'ed'):
            r[k + '_'] = D(r[k])
    # Offsite catering (Rebekah's book), from the Jackson export. Kept apart from the venue team.
    O = []
    for r in d.get('offsite_records', []):
        o = dict(r)
        for k in ('p', 't', 'd', 'cl', 'l', 'ed'):
            o[k + '_'] = D(r.get(k))
        O.append(o)
    OFF_PEOPLE = d.get('offsite_people', [])
    O_all = O                                   # every offsite record: revenue pace
    O = [o for o in O_all if not o.get('ord')]  # proposals only: outlook and Definites per week

    # 1. Definites per person per week (Monday to Sunday), last N_WEEKS full weeks
    this_monday = pull - timedelta(days=pull.weekday())
    # A week counts once its Sunday is in the export (a Sunday pull closes its own week).
    last_full = this_monday if pull.weekday() == 6 else this_monday - timedelta(weeks=1)
    weeks = [last_full - timedelta(weeks=k) for k in range(N_WEEKS - 1, -1, -1)]
    defs = {n: [sum(1 for r in R if r['o'] == n and r['d_'] and w <= r['d_'] < w + timedelta(days=7)) for w in weeks]
            for n in GOAL_PEOPLE}
    defs_off = {n: [sum(1 for r in O if r['o'] == n and r['d_'] and w <= r['d_'] < w + timedelta(days=7)) for w in weeks]
                for n in OFF_PEOPLE}

    # 2. Prospect to Tentative within 30 days, rolling 3 months
    months, y, m = [], pull.year, pull.month
    while len(months) < N_MONTHS + 6:
        months.insert(0, (y, m)); y, m = (y, m - 1) if m > 1 else (y - 1, 12)
    conv_labels, conv = [], {'astorian': [], 'lt': []}
    for i in range(2, len(months)):
        (y0, m0), (y1, m1) = months[i - 2], months[i]
        start, end = date(y0, m0, 1), month_end(y1, m1)
        if end + timedelta(days=CONV_DAYS) > pull:
            continue
        conv_labels.append(f'{y1}-{m1:02d}')
        for v in conv:
            c = [r for r in R if r['v'] == v and r['p_'] and start <= r['p_'] <= end]
            hit = sum(1 for r in c if (r['t_'] or r['d_']) and ((r['t_'] or r['d_']) - r['p_']).days <= CONV_DAYS)
            conv[v].append({'rate': round(hit / len(c), 4) if c else None, 'n': len(c), 'hit': hit})
    conv_labels = conv_labels[-N_MONTHS:]
    conv = {v: x[-N_MONTHS:] for v, x in conv.items()}

    # 3. Live Prospects past day 60, reconstructed for each Monday
    mondays = [this_monday - timedelta(weeks=k) for k in range(N_WEEKS - 1, -1, -1)]

    def at_prospect(r, X):
        return (r['p_'] and r['p_'] <= X and r['ed_'] and r['ed_'] >= X
                and all(not r[k] or r[k] > X for k in ('t_', 'd_', 'l_', 'cl_')))
    past = {v: [sum(1 for r in R if r['v'] == v and at_prospect(r, X) and (X - r['p_']).days > LOST_DAY) for X in mondays]
            for v in ('astorian', 'lt')}

    # 4. Looking ahead: chance a record becomes Definite within 28 days, by where it sits on a Monday.
    # Rates are learned from every past Monday since 2024 whose 28 days have fully passed, so they
    # refresh each week. Backtested Oct 2026: within ~2.5 Definites of actual on a ~10 base.
    def status_on(r, X):
        if not r['p_'] or r['p_'] > X: return None
        if r['ed_'] and r['ed_'] < X: return None
        if r['l_'] and r['l_'] <= X: return None
        dd = r['d_'] or r['cl_']
        if dd and dd <= X: return None
        if r['t_'] and r['t_'] <= X: return 'T'
        return 'P'

    def bucket(r, X):
        s_ = status_on(r, X)
        if s_ == 'T': return 0
        if s_ == 'P':
            a_ = (X - r['p_']).days
            return 1 if a_ <= 14 else 2 if a_ <= 30 else 3 if a_ <= LOST_DAY else 4
        return None

    def defined_within(r, X, h=HORIZON):
        dd = r['d_'] or r['cl_']
        return bool(dd and X < dd <= X + timedelta(days=h))

    fit_mondays = [date(2024, 1, 1) + timedelta(weeks=k) for k in range(400)]
    fit_mondays = [X for X in fit_mondays if X + timedelta(days=HORIZON) <= pull]
    def fit_rates(Rs):
        n_, h_ = [0] * 5, [0] * 5
        for X in fit_mondays:
            for r in Rs:
                b = bucket(r, X)
                if b is not None:
                    n_[b] += 1; h_[b] += defined_within(r, X)
        return [round(h_[i] / n_[i], 4) if n_[i] else 0 for i in range(5)]
    rates = fit_rates(R)
    rates_off = fit_rates(O) if O else None
    # share of Definites in a 4-week window that came from records already in the pipeline that Monday
    tot = inp = 0
    for X in fit_mondays[-52:]:
        for r in R:
            if defined_within(r, X):
                tot += 1; inp += bool(r['p_'] and r['p_'] <= X)
    in_pipe_share = round(inp / tot, 3) if tot else None

    def outlook(rows_, X, rt=None):
        rt = rt or rates
        c = [0] * 5
        for r in rows_:
            b = bucket(r, X)
            if b is not None: c[b] += 1
        return {'counts': c, 'expected': round(sum(c[i] * rt[i] for i in range(5)), 1)}
    # New business: Definites in a 28-day window from records that did not exist yet on that Monday,
    # averaged over the last 52 Mondays. Added to the pipeline figure for a full four-week outlook.
    last52 = fit_mondays[-52:]
    def new_biz(rows_):
        return round(sum(1 for X in last52 for r in rows_ if defined_within(r, X) and r['p_'] and r['p_'] > X) / len(last52), 1) if last52 else 0
    def full(rows_, rt=None):
        o = outlook(rows_, pull, rt); o['new_biz'] = new_biz(rows_); o['total'] = round(o['expected'] + o['new_biz'], 1)
        return o
    by_person = {n: full([r for r in R if r['o'] == n]) for n in GOAL_PEOPLE}
    by_person['other'] = full([r for r in R if r['o'] not in GOAL_PEOPLE])
    team = full(R)
    by_person_off = {n: full([r for r in O if r['o'] == n], rates_off) for n in OFF_PEOPLE} if O else {}
    # weekly history: Tentatives on hand each Monday and the Definites that followed in 28 days
    hist_m = [this_monday - timedelta(weeks=k) for k in range(HIST_WEEKS - 1, -1, -1)]
    hist = []
    for X in hist_m:
        tent = sum(1 for r in R if status_on(r, X) == 'T')
        done = X + timedelta(days=HORIZON) <= pull
        nxt = sum(1 for r in R if defined_within(r, X)) if done else None
        hist.append({'monday': X.isoformat(), 'tent': tent, 'next4': nxt,
                     'expected': round(outlook(R, X)['expected'] + team['new_biz'], 1)})
    d['outlook'] = {'rates': rates, 'buckets': ['Tentative', 'Prospect, day 0 to 14', 'Prospect, day 15 to 30',
                    f'Prospect, day 31 to {LOST_DAY}', f'Prospect, past day {LOST_DAY}'],
                    'fit_from': fit_mondays[0].isoformat(), 'fit_weeks': len(fit_mondays), 'horizon': HORIZON,
                    'in_pipe_share': in_pipe_share, 'by_person': by_person, 'team': team, 'hist': hist,
                    'rates_offsite': rates_off, 'by_person_offsite': by_person_off}

    # 5. Next year's venue revenue on the books against the goal (Marwah, Oct 23 2026): $4,000,000 of
    # venue revenue per venue, catering and AV excluded. Le Tesserae counts Aperitivo only when it was
    # sold with Le Tesserae; Aperitivo-only events (Emily's book) are separate and left out.
    # Events are tracked alongside as a second line, never as the goal.
    TY = pull.year + 1
    def signed_on(r):
        return r['d_'] or (r['cl_'] if r['s'] == 'CLOSED' else None)
    def mend(y, m):
        return date(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1)
    apt = lambda r: bool(r.get('apo')) or r['o'] == APERITIVO_OWNER     # Aperitivo track, see funnel_prep
    def cohort(v, Y):
        return [r for r in R if r['v'] == v and not apt(r) and r['ed_'] and r['ed_'].year == Y and signed_on(r)]
    vr = lambda rows_: sum(r['vr'] for r in rows_)
    pace = {'year': TY, 'goal_label': 'venue revenue', 'months': [], 'venues': {}}
    pace['months'] = [mend(TY - 1 + k // 12, k % 12 + 1).isoformat() for k in range(24)]
    weeks_left = (date(TY, 12, 31) - pull).days / 7
    for v in ('astorian', 'lt'):
        goal = REVENUE_GOAL[v]
        prior_rows = {Y: cohort(v, Y) for Y in (TY - 2, TY - 1)}
        # typical share of a year's venue revenue already signed at each month-end, past two years
        shares = []
        for k in range(24):
            vals = []
            for Y, co in prior_rows.items():
                X = mend(Y - 1 + k // 12, k % 12 + 1)
                if co and X <= pull:
                    vals.append(vr([r for r in co if signed_on(r) <= X]) / vr(co))
            shares.append(sum(vals) / len(vals) if vals else None)
        by_now = [vr([r for r in co if signed_on(r) <= date(Y - 1, pull.month, pull.day)]) / vr(co)
                  for Y, co in prior_rows.items() if co]
        share_now = sum(by_now) / len(by_now)
        co = cohort(v, TY)
        actual = [round(vr([r for r in co if signed_on(r) <= min(X, pull)])) if X.replace(day=1) <= pull else None
                  for X in (date.fromisoformat(m_) for m_ in pace['months'])]
        booked = vr([r for r in co if signed_on(r) <= pull])
        n_booked = sum(1 for r in co if signed_on(r) <= pull)
        last13 = vr([r for r in co if pull - timedelta(weeks=13) < signed_on(r) <= pull]) / 13
        prior_same = {Y: round(vr([r for r in c2 if signed_on(r) <= date(Y - 1, pull.month, pull.day)]))
                      for Y, c2 in prior_rows.items()}
        prior_full = {Y: round(vr(c2)) for Y, c2 in prior_rows.items()}
        avg_booked = booked / n_booked if n_booked else None
        # Marwah, Oct 26 2026: spreading the gap to Dec 31 of the event year isn't realistic, events need
        # lead time. Use the first month-end of the event year by which the last two years had signed
        # CUTOFF_SHARE of the year's venue revenue (July 31 for both venues in 2026), and the pace needed
        # to be at that share of the goal by then.
        ci = next((k for k in range(12, 24) if shares[k] is not None and shares[k] >= CUTOFF_SHARE), 23)
        cutoff = date.fromisoformat(pace['months'][ci])
        weeks_to_cutoff = max(1, (cutoff - pull).days / 7)
        need_by_cutoff = max(0, goal * shares[ci] - booked) / weeks_to_cutoff
        pace['venues'][v] = {
            'goal': goal, 'booked': round(booked), 'events': n_booked, 'avg_event': round(avg_booked) if avg_booked else None,
            'share_now': round(share_now, 3), 'should_be': round(goal * share_now),
            'need_per_week': round(max(0, goal - booked) / weeks_left), 'rate_now': round(last13),
            'cutoff': cutoff.isoformat(), 'cutoff_share': round(shares[ci], 3), 'weeks_to_cutoff': round(weeks_to_cutoff),
            'need_by_cutoff': round(need_by_cutoff),
            'prior_same_point': prior_same, 'prior_full': prior_full,
            'events_needed': round(goal / avg_booked) if avg_booked else None,
            'prior_events': len(prior_rows[TY - 1]),
            'on_track': [round(goal * x) if x is not None else None for x in shares], 'actual': actual}
    # Aperitivo and offsite catering book close in. Offsite (Marwah, Oct 26 2026): goal = 20% more than the last 12 months of offsite catering,
    # Grand Total by event date (when the cash moves). Pace is signings per week against goal / 52,
    # because offsite books too close in for a next-year on-the-books comparison to mean anything yet.
    def short_lead(O, val, growth, goal_fixed=None):
        # value field val; goal = fixed, or growth over the last 12 months (event date); paced weekly
        oc = lambda Y: [r for r in O if r['ed_'] and r['ed_'].year == Y and signed_on(r)]
        gsum = lambda rows_: sum(r[val] for r in rows_)
        t12_from = pull - timedelta(days=364)
        base = gsum([r for r in O if r['ed_'] and t12_from <= r['ed_'] <= pull and signed_on(r)])
        goal = goal_fixed if goal_fixed else (round(base * (1 + growth), -3) if growth is not None else None)
        co = oc(TY)
        return {'goal': goal, 'base': round(base), 'growth': growth, 'booked': round(gsum([r for r in co if signed_on(r) <= pull])),
                'events': len(co), 'live': round(sum(r[val] for r in O if r['s'] in ('PROSPECT', 'TENTATIVE') and r['ed_'] and r['ed_'] >= pull)),
                'rate_now': round(gsum([r for r in O if signed_on(r) and pull - timedelta(weeks=13) < signed_on(r) <= pull]) / 13),
                'rate_prior': round(gsum([r for r in O if signed_on(r) and pull - timedelta(days=364) < signed_on(r) <= pull]) / 52),
                'rate_needed': round(goal / 52) if goal else None}
    if O:
        pace['venues']['offsite'] = short_lead(O_all, 'gt', OFFSITE_GROWTH)
    A = [r for r in R if apt(r)]
    if A:
        pace['venues']['aperitivo'] = short_lead(A, 'vr', APERITIVO_GROWTH, APERITIVO_GOAL)
    d['pace'] = pace

    d['progress'] = {
        'weeks': [w.isoformat() for w in weeks], 'defs': defs, 'defs_offsite': defs_off, 'not_on_goal': sorted(NOT_ON_GOAL),
        'conv_labels': conv_labels, 'conv': conv, 'conv_days': CONV_DAYS,
        'mondays': [x.isoformat() for x in mondays], 'past': past, 'lost_day': LOST_DAY,
    }
    for r in R:
        for k in ('p', 't', 'd', 'cl', 'l', 'ed'):
            r.pop(k + '_', None)
    json.dump(d, open(PATH, 'w'), indent=1)
    return d['progress']


if __name__ == '__main__':
    p = main()
    print('weeks', p['weeks'][0], '..', p['weeks'][-1])
    for n, x in p['defs'].items():
        print(f'  {n:20}', x, 'last 4 avg', sum(x[-4:]) / 4)
    o = json.load(open(PATH))['outlook']
    print('rates', o['rates'], 'fit weeks', o['fit_weeks'], 'in pipeline share', o['in_pipe_share'])
    print('  team', o['team'])
    pc = json.load(open(PATH))['pace']
    for v, x in pc['venues'].items(): print('  pace', v, {k: x.get(k) for k in ('base', 'goal', 'rate_needed', 'rate_prior', 'live', 'booked', 'events', 'avg_event', 'should_be', 'share_now', 'need_per_week', 'rate_now', 'prior_same_point', 'prior_full', 'events_needed', 'prior_events')})
