"""Extract all dashboard aggregates from the four Triple Seat exports into data.json."""
import json, statistics, collections, sys
from common import *

ST = {'CLOSED': 'closed', 'DEFINITE': 'definite', 'PROSPECT': 'prospect', 'TENTATIVE': 'tentative', 'LOST': 'lost'}
TULEN_PAID = {'Google Ads', 'Facebook Ads', 'Meta Ads', 'Meta Ads - Instagram', 'Meta Ads - Facebook', 'Event Info - Google Ads'}
# Tagged but NOT Tulen (project instructions): event Contact lowercased
TULEN_NOT = {'lan cao', 'michelle stewart', 'madison waguespack'}


def blank():
    return dict(closed=0, closed_rev=0.0, definite=0, definite_rev=0.0, prospect=0, prospect_rev=0.0,
                tentative=0, tentative_rev=0.0, lost=0)


def main():
    found, E, L = load_all()
    # standing guard: category sum / GT near 0.86
    for v in ('astorian', 'lt'):
        r = [e['catsum'] / e['gt'] for e in E if e['venue'] == v and e['gt'] > 0 and e['catsum'] > 0]
        med = statistics.median(r)
        print(v, 'median catsum/GT', round(med, 3))
        assert 0.8 < med < 0.92, 'non-revenue column in category list?'
    live = E   # prior dashboards count TEST records (all Lost, no revenue); flagged for deletion instead
    tests = [e for e in E if e['test']]
    out = {'SALES': {}, 'CATERING': {}, 'AVREV': {}, 'TEAM': {}}
    for b in ('astorian', 'lt', 'aperitivo'):
        for k in ('SALES', 'CATERING', 'AVREV'):
            out[k][b] = {y: [dict(blank(), **({} if k == 'SALES' else {'events': 0, 'with_cat': 0})) for _ in range(12)] for y in YEARS}
    for e in live:
        if not e['ed'] or str(e['ed'].year) not in YEARS or e['status'] not in ST:
            continue
        y, m, s = str(e['ed'].year), e['ed'].month - 1, ST[e['status']]
        for k, val in (('SALES', e['vr']), ('CATERING', e['cat']), ('AVREV', e['av'])):
            r = out[k][e['bucket']][y][m]
            r[s] += 1
            if s != 'lost':
                r[s + '_rev'] += val
                if k != 'SALES':
                    r['events'] += 1
                    r['with_cat'] += val > 0.005
    # TEAM: venue-level (LT includes Aperitivo), raw owner names
    for v in ('astorian', 'lt'):
        out['TEAM'][v] = {}
        for y in YEARS:
            acc = collections.OrderedDict()
            for e in live:
                if e['venue'] != v or not e['ed'] or str(e['ed'].year) != y or e['status'] not in ST:
                    continue
                p = acc.setdefault(e['owner'], dict(name=e['owner'], total=0, closed=0, definite=0, lost=0, rev=0.0))
                p['total'] += 1
                s = ST[e['status']]
                if s in ('closed', 'definite', 'lost'):
                    p[s] += 1
                if s != 'lost':
                    p['rev'] += e['vr']
            out['TEAM'][v][y] = sorted(acc.values(), key=lambda p: -p['total'])
    # LEADS
    out['LEADS'] = {}
    for v in ('astorian', 'lt'):
        out['LEADS'][v] = {}
        for y in LEAD_YEARS:
            rows = [x for x in L[v] if (pdate(x['Submitted']) or datetime(1900, 1, 1)).year == int(y)]
            out['LEADS'][v][y] = dict(total=len(rows), converted=sum(1 for x in rows if x['Converted'].strip()))
    # TULEN
    ev_by_id = {}
    for e in E:
        if e['event_id']: ev_by_id[e['event_id']] = e
    ev_by_lead = {e['lead_id']: e for e in E if e['lead_id']}
    out['TULEN'] = {}
    SK = ['no_status', 'prospect', 'tentative', 'definite', 'closed', 'lost']
    for v in ('astorian', 'lt'):
        def roll():
            return dict(total=0, closed=0, definite=0, prospect=0, tentative=0, lost=0, no_status=0, rev=0.0)
        T = {'summary': roll(), 'organic': roll(), 'unknown': roll(), 'other': roll()}
        monthly = collections.OrderedDict()
        for y in range(2024, 2027):
            for m in range(1, 13):
                z = {'month': f'{y}-{m:02d}', 'paid': 0, 'organic': 0, 'unknown': 0, 'other': 0}
                for b in ('paid', 'organic', 'unknown'):
                    for k in SK: z[f'{b}_{k}'] = 0
                    z[b + '_rev'] = 0.0
                monthly[z['month']] = z
        for x in L[v]:
            sd = pdate(x['Submitted'])
            if not sd: continue
            mk = f'{sd.year}-{sd.month:02d}'
            src, med = x['Campaign Source'].strip(), x['Campaign Medium'].strip()
            e = ev_by_id.get(x['Event Id'].strip()) or ev_by_lead.get(x['Id'].strip())
            if src == 'Tulen Agency' and e is not None and e['contact'].lower() in TULEN_NOT:
                src = ''
            if src == 'Tulen Agency':
                if med in TULEN_PAID or (not med and v == 'astorian'): b, key = 'paid', 'summary'
                elif med: b, key = 'organic', 'organic'
                else: b, key = 'unknown', 'unknown'
            else:
                b, key = 'other', 'other'
            st = (x['Status'].strip().lower() or 'no_status')
            gt = money(x['Event Grand Total'])
            R = T[key]; R['total'] += 1; R[st] += 1; R['rev'] += gt
            if mk in monthly:
                z = monthly[mk]; z[b] += 1
                if b != 'other':
                    z[f'{b}_{st}'] += 1; z[b + '_rev'] += gt
        T['monthly'] = [z for z in monthly.values() if z['month'] <= max(m for m in monthly if any(monthly[m][k] for k in ('paid', 'organic', 'unknown', 'other')))]
        for b, key in (('paid', 'summary'), ('organic', 'organic'), ('unknown', 'unknown')):
            assert T[key]['total'] == sum(z[b] for z in T['monthly'] if z['month'] >= '2024-01'), (v, b)
        out['TULEN'][v] = T
    out['tests'] = [dict(venue=e['venue'], name=e['name'], status=e['status'], gt=e['gt']) for e in tests]
    json.dump(out, open('data.json', 'w'), default=str, indent=0)
    print('test records skipped', len(tests))


if __name__ == '__main__':
    main()


def quotes(E, L):
    Q = {}
    for v in ('astorian', 'lt'):
        Q[v] = {}
        for y in LEAD_YEARS:
            yi = int(y)
            leads, props = [0] * 12, [0] * 12
            src = {k: {'leads': 0, 'props': 0} for k in ('google', 'meta', 'untagged', 'other')}
            for x in L[v]:
                s = pdate(x['Submitted'])
                if not s or s.year != yi: continue
                leads[s.month - 1] += 1
                cs, med = x['Campaign Source'].strip(), x['Campaign Medium'].strip()
                if cs == 'Tulen Agency' and 'Google' in med: k = 'google'
                elif cs == 'Tulen Agency' and med in ('Facebook Ads', 'Meta Ads', 'Meta Ads - Instagram', 'Meta Ads - Facebook'): k = 'meta'
                elif cs == 'Tulen Agency' and not med and v == 'astorian': k = 'untagged'
                else: k = 'other'
                src[k]['leads'] += 1; src[k]['props'] += bool(x['Converted'].strip())
            for e in E:
                d = e['P2'] or e['created']
                if e['venue'] == v and d and d.year == yi: props[d.month - 1] += 1
            Q[v][y] = {'leads': leads, 'props': props, 'by_src': src}
    return Q


if __name__ == '__main__':
    f_, E_, L_ = load_all()
    d = json.load(open('data.json')); d['QUOTES'] = quotes(E_, L_); json.dump(d, open('data.json', 'w'), default=str)
