"""Adds the tour funnel to funnel_data.json. Run after funnel_prep.py.
Cohort = tour date. Venue = the venue toured (title), else the matched record's venue.
Only Addie's and Courtney's calendars are loaded so far."""
import json, statistics, collections
import funnel_prep as fp, tour_match as tm

def summ(v): return fp.summarise([x for x in v if x is not None and x >= 0])

def block(ms):
    ev = [m['event'] for m in ms if m['event']]
    b = {'tours': len(ms), 'estimates': len(ev),
         'contracts': sum(e['rt'] for e in ev), 'signed': sum(e['rd'] for e in ev),
         'open_prospect': sum(e['status'] == 'PROSPECT' for e in ev),
         'open_tentative': sum(e['status'] == 'TENTATIVE' for e in ev),
         'lost': sum(e['status'] == 'LOST' for e in ev),
         'no_estimate': len(ms) - len(ev),
         'with_lead': sum(1 for m in ms if m['lead'])}
    b['time'] = {
        'lead_to_tour': summ([(m['date'] - m['lead']['sub']).days for m in ms if m['lead']]),
        'tour_to_est': summ([(m['event']['P'] - m['date']).days for m in ms if m['event']]),
        'tour_to_contract': summ([(m['event']['T'] - m['date']).days for m in ms if m['event'] and m['event']['T']]),
        'tour_to_signed': summ([(m['event']['D'] - m['date']).days for m in ms if m['event'] and m['event']['D']]),
    }
    return b

def main():
    d = json.load(open('funnel_data.json'))
    M = [m for m in tm.match() if m['date'] <= fp.PULL]
    out = {}
    for v in ('astorian', 'lt', 'both'):
        out[v] = {}
        for p in fp.PERIODS:
            ms = [m for m in M if fp.in_period(m['date'], p) and (v == 'both' or m['mvenue'] == v)]
            out[v][p] = block(ms)
            out[v][p]['by_cal'] = {c: block([m for m in ms if c in m['cals']]) for c in ('addie', 'courtney')}
    # do toured estimates sign more often? estimate cohort, toured vs not
    ek = lambda e: (e['venue'], e['name'], e['P'])
    toured_ids = {ek(m['event']) for m in M if m['event']}
    ev_by_key, _, _ = tm.build()
    allev = {ek(e): e for es in ev_by_key.values() for e in es}.values()
    cmpx = {}
    for v in ('astorian', 'lt', 'both'):
        cmpx[v] = {}
        for p in fp.PERIODS:
            es = [e for e in allev if fp.in_period(e['P'], p) and (v == 'both' or e['venue'] == v)]
            t = [e for e in es if ek(e) in toured_ids]; n = [e for e in es if ek(e) not in toured_ids]
            cmpx[v][p] = {'toured': len(t), 'toured_signed': sum(e['rd'] for e in t),
                          'toured_open': sum(e['status'] == 'PROSPECT' for e in t),
                          'not': len(n), 'not_signed': sum(e['rd'] for e in n),
                          'not_open': sum(e['status'] == 'PROSPECT' for e in n)}
    # tour-level list for click-through, and a toured flag on each record
    fmt = lambda x: x.strftime('%Y-%m-%d') if x else None
    idx = {(r['v'], r['n'], r['p']): i for i, r in enumerate(d['records'])}
    tl = []
    for m in M:
        if m['date'].year < 2024: continue
        e = m['event']; rid = idx.get((e['venue'], e['name'].strip(), fmt(e['P']))) if e else None
        if rid is not None: d['records'][rid]['tour'] = 1
        tl.append({'n': m['name'], 'date': fmt(m['date']), 'v': m['mvenue'], 'cal': '/'.join(sorted(m['cals'])).title(), 'rid': rid})
    d['tour_records'] = tl
    d['tours'] = out; d['tour_cmp'] = cmpx
    d['tour_notes'] = {'calendars': sorted({c.title() for m in M for c in m['cals']}), 'total_tours': len(M),
                       'matched': sum(1 for m in M if m['event']),
                       'cross_venue': sum(1 for m in M if m['event'] and m['mvenue'] and m['event']['venue'] != m['mvenue']),
                       'venue_ai': sum(1 for m in M if m['venue_ai']), 'first_tour': min(m['date'] for m in M).strftime('%b %Y'),
                       'last30': {v: sum(1 for m in M if (fp.PULL - m['date']).days < 30 and (v == 'both' or m['mvenue'] == v)) for v in ('astorian', 'lt', 'both')}}
    json.dump(d, open('funnel_data.json', 'w'), indent=1)
    return d

if __name__ == '__main__':
    d = main()
    print(d['tour_notes'])
    for v in ('astorian', 'lt', 'both'):
        for p in ('2024', '2025', '2026', 't12'):
            b = d['tours'][v][p]; c = d['tour_cmp'][v][p]; t = b['time']
            print(f"{v:9}{p:5} tours {b['tours']:4} est {b['estimates']:4} ({b['estimates']/max(1,b['tours']):.0%}) contr {b['contracts']:3} signed {b['signed']:3} ({b['signed']/max(1,b['tours']):.0%}) open {b['open_prospect']} | L>T {t['lead_to_tour']['med']} T>E {t['tour_to_est']['med']} T>S {t['tour_to_signed']['med']} | toured est sign {c['toured_signed']}/{c['toured']} vs not {c['not_signed']}/{c['not']}")
