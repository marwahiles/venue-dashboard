"""Weekly list for the lost-prospect satisfaction survey (added Dec 2 2026).

Who: proposals lost without ever reaching Tentative, at The Astorian, Le Tesserae, Aperitivo
(venue events exports) and Jackson & Company (the Jackson events export), lost since the last run.
Excluded: lost as "Booking LT"/"Booking AST" (chose our other venue), anyone with a live or booked
record anywhere (Prospect/Tentative/Definite/Closed, matched on email), no email, TEST records,
duplicate emails, and anyone already surveyed (data/survey_sent.csv).

Usage (from pipeline/, same REFRESH_DATE): python3 survey_list.py [jackson_events.csv]
Writes <OUT>/survey_list_<DATE_TAG>.csv. After Marwah confirms the send, run with --log to append
the emails to data/survey_sent.csv so nobody is surveyed twice.
"""
import csv, os, sys
from datetime import timedelta

import config
from common import load_all, pdate, read, TEST_WORDS

SENT = os.path.join(config.ROOT, 'data', 'survey_sent.csv')
EXCLUDE = os.path.join(config.ROOT, 'data', 'survey_exclude.csv')  # planners and other partners: personal follow-up, never surveyed
LIVE = ('PROSPECT', 'TENTATIVE', 'DEFINITE', 'CLOSED')
VENUE = {'astorian': 'The Astorian', 'lt': 'Le Tesserae'}
em = lambda s: (s or '').strip().lower()


def jackson(path):
    h, rows = read(path)
    out = []
    for x in rows:
        d = {}
        for i, k in enumerate(h):
            d[k + '#2' if k in d else k] = x[i] if i < len(x) else ''
        out.append(d)
    return out


def build(jpath=None):
    _, E, _ = load_all()
    J = jackson(jpath) if jpath else []
    sent = {em(r['Email']) for r in csv.DictReader(open(SENT))} if os.path.exists(SENT) else set()
    last = max([pdate(r['Sent']) for r in csv.DictReader(open(SENT))], default=None) if os.path.exists(SENT) else None
    today = config.REFRESH.replace(hour=0, minute=0, second=0, microsecond=0)
    start = (last + timedelta(days=1)) if last else today - timedelta(days=30)
    active = {em(e['email']) for e in E if e['email'] and e['status'].upper() in LIVE}
    active |= {em(d['Contact Email']) for d in J if d['Contact Email'] and d['Status'].upper() in LIVE}
    cand = []
    for e in E:
        if e['status'].upper() == 'LOST' and e['L'] and start <= e['L'] <= today and not e['T']:
            d = e['raw']; nm = e['contact'].split(' ', 1)
            cand.append(dict(first=d.get('Contact First Name') or nm[0], last=d.get('Contact Last Name') or (nm[1] if len(nm) > 1 else ''),
                             email=e['email'], venue='Aperitivo' if e['apo'] else VENUE[e['venue']], event=e['name'],
                             date=f"{e['ed']:%m/%d/%Y}" if e['ed'] else '', lost=e['L'], reason=d.get('Lost Reason', '').strip(), owner=e['owner']))
    for d in J:
        L = pdate(d['Lost Date'])
        if d['Status'].upper() == 'LOST' and L and start <= L <= today and not pdate(d['Tentative Date']):
            cand.append(dict(first=d['Contact First Name'], last=d['Contact Last Name'], email=d['Contact Email'].strip(),
                             venue='Jackson & Company', event=d['Name'], date=d['Date'], lost=L,
                             reason=d['Lost Reason'].strip(), owner=d['Owner']))
    excl = {em(r['Email']) for r in csv.DictReader(open(EXCLUDE))} if os.path.exists(EXCLUDE) else set()
    chose_us = {em(c['email']) for c in cand if c['reason'].startswith(('Booking LT', 'Booking AST'))}
    out, skipped = {}, {}
    for c in sorted(cand, key=lambda c: c['lost']):
        e = em(c['email'])
        why = ('no email' if not e else
               'test record' if any(w in c['event'].upper() for w in TEST_WORDS) else
               'planner or partner (personal follow-up)' if e in excl else
               'chose our other venue' if e in chose_us else
               'live or booked record' if e in active else
               'already surveyed' if e in sent else
               'duplicate email' if e in out else None)
        if why:
            skipped.setdefault(why, []).append(c['event'])
        else:
            out[e] = c
    return start, today, list(out.values()), skipped


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    start, today, rows, skipped = build(args[0] if args else None)
    os.makedirs(config.OUT, exist_ok=True)
    p = os.path.join(config.OUT, f'survey_list_{config.DATE_TAG}.csv')
    with open(p, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['First name', 'Last name', 'Email', 'Venue', 'Event', 'Event date', 'Lost date', 'Lost reason', 'Salesperson'])
        for c in rows:
            w.writerow([c['first'], c['last'], c['email'], c['venue'], c['event'], c['date'], f"{c['lost']:%m/%d/%Y}", c['reason'], c['owner']])
    print(f'lost {start:%b %d} to {today:%b %d}: {len(rows)} to survey ->', p)
    for k, v in skipped.items():
        print(f'  skipped, {k}: {len(v)}')
    if '--log' in sys.argv:
        new = not os.path.exists(SENT)
        with open(SENT, 'a', newline='') as f:
            w = csv.writer(f)
            if new: w.writerow(['Email', 'Sent'])
            for c in rows: w.writerow([em(c['email']), f'{today:%m/%d/%Y}'])
        print('logged', len(rows), 'to', SENT)
