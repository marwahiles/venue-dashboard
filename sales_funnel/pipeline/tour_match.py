"""Match calendar tours to Triple Seat events and leads by client name (email when the
client is on the invite). A tour attaches to the client's record at the toured venue
whose estimate date is nearest the tour, within WINDOW days either side."""
import re, csv, collections
import funnel_prep as fp, tours

WINDOW = (-120, 180)          # estimate may be up to 120 days before or 180 after the tour
NOISE = {'confirmed', 'tour', 'wedding', 'and', 'the', 'virtual', 'in', 'person', 'client', 'lt', 'ast'}

def toks(s):
    s = re.sub(r"[’'`.]", '', (s or '').lower())
    return [t for t in re.split(r'[^a-z]+', s) if t and t not in NOISE]

def key(name):
    t = toks(name)
    return (t[0], t[-1]) if len(t) >= 2 else None

def build():
    found = fp.identify()
    ev_by_key = collections.defaultdict(list)
    lead_by_key, lead_by_email = collections.defaultdict(list), {}
    for v in ('astorian', 'lt'):
        f, h, rows = found[(v, 'events')]
        c = lambda n: h.index(n)
        evs, _ = fp.event_records(h, rows)
        live = [x for x in rows if x[c('Status')] and not any(w in x[0].upper() for w in fp.TEST_WORDS)]
        for x, e in zip(live, evs):
            e['venue'] = v; e['name'] = x[0]; e['contact'] = x[c('Contact')]
            for k in {key(e['contact']), key(x[0])}:
                if k: ev_by_key[k].append(e)
        f, h, rows = found[(v, 'leads')]
        c = lambda n: h.index(n)
        for x in rows:
            L = dict(venue=v, sub=fp.pdate(x[c('Submitted')]), email=x[c('Email')].strip().lower(),
                     conv=bool(x[c('Converted')].strip()), id=x[c('Id')].strip())
            k = key(x[c('First Name')] + ' ' + x[c('Last Name')])
            if k: lead_by_key[k].append(L)
            if L['email']: lead_by_email.setdefault(L['email'], []).append(L)
    return ev_by_key, lead_by_key, lead_by_email

ALL_EVENTS = []

def match(T=None):
    ev_by_key, lead_by_key, lead_by_email = build()
    seen = {}
    for es in ev_by_key.values():
        for e in es: seen[(e['venue'], e['name'], e['P'])] = e
    ALL_EVENTS[:] = list(seen.values())
    T = T or tours.load_tours()
    out = []
    for t in T:
        k = key(t['name'])
        cands = [e for e in ev_by_key.get(k, []) if e['P']] if k else []
        if not cands:   # company-titled tours: every word of the tour name appears in the event name
            tw = toks(t['name'])
            if tw and sum(len(w) for w in tw) >= 6:
                cands = [e for e in ALL_EVENTS if e['P'] and set(tw) <= set(toks(e['name']))]
        cands = [e for e in cands if WINDOW[0] <= (e['P'] - t['date']).days <= WINDOW[1]]
        if t['venue'] in ('astorian', 'lt'):
            same = [e for e in cands if e['venue'] == t['venue']]
            cands = same or cands      # toured one venue, quoted at the other
        e = min(cands, key=lambda e: abs((e['P'] - t['date']).days)) if cands else None
        leads = [L for em in t['emails'] for L in lead_by_email.get(em, [])] or (lead_by_key.get(k, []) if k else [])
        leads = [L for L in leads if L['sub'] and L['sub'] <= t['date'] and (t['date'] - L['sub']).days <= 365
                 and (t['venue'] not in ('astorian', 'lt') or L['venue'] == t['venue'])]
        lead = max(leads, key=lambda L: L['sub']) if leads else None
        venue = t['venue'] if t['venue'] in ('astorian', 'lt') else (e['venue'] if e else lead['venue'] if lead else None)
        out.append(dict(t, event=e, lead=lead, mvenue=venue))
    return out
