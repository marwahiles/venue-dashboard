"""Weekly list for Jackson & Company operations (Tuan): signed venue contracts that carry
Jackson catering on the same contract, so he can pull the event in Triple Seat and staff it.

Same rule as the dashboard's catering split (common.events): catering quoted on or after
2026-08-01, rooms not Aperitivo-only, Catering line above $0. Booked = Definite or Closed.
Pending holds are applied, so a stacked proposal shows the signed contract's catering.

Writes <OUT>/tuan_email_<DATE_TAG>.txt (subject on line 1) and prints it.
"""
import os
import re
from datetime import timedelta

import config
from common import load_all
from prior_load import load_prior

VENUE = {'astorian': 'The Astorian', 'lt': 'Le Tesserae'}
BOOKED = ('DEFINITE', 'CLOSED')


def fmt_d(d):
    return f'{d:%a %b} {d.day}, {d.year}' if d else 'date not set'


def money(x):
    return f'${x:,.0f}'


def line(e):
    d = e['raw']
    guests = (d.get('Guests') or '').strip() or '?'
    start = (d.get('Start Time') or '').strip()
    when = fmt_d(e['ed']) + (f', {start}' if start else '')
    signed = e['D'] or e['C']
    name = re.sub(r'\s*[-,]?\s*P\.?O\.?\s*(NUMBER|NO\.?|#)?\s*#?\s*\d+\s*$', '', e['name'], flags=re.I).strip()
    bits = [name, f"{VENUE[e['venue']]}, {when}", f"{guests} guests",
            f"catering line {money(e['cat_raw'])}", f"sales: {e['owner'] or 'unassigned'}"]
    if signed:
        bits.append(f'signed {signed:%b} {signed.day}')
    return '- ' + ' | '.join(bits)


def build():
    _, E, _ = load_all()
    today = config.REFRESH.replace(hour=0, minute=0, second=0, microsecond=0)
    rows = [e for e in E
            if e['status'].upper() in BOOKED and not e['test'] and e['cat'] > 0
            and e['ed'] and e['ed'] >= today
            and 'CANCEL' not in e['name'].upper()]
    rows.sort(key=lambda e: e['ed'])
    # New = on this week's list but not on last week's (baseline exports, last week's holds applied).
    # Catches new signings and contracts that gained catering; keyed on contact + event date.
    key = lambda e: (e['venue'], e['contact'].lower(), e['ed'])
    prior = {key(e) for e in load_prior()
             if e['status'].upper() in BOOKED and not e['test'] and e['cat'] > 0}
    new = [e for e in rows if key(e) not in prior]
    soon = [e for e in rows if e['ed'] <= today + timedelta(days=30)]

    out = []
    out.append(f'Venue events with Jackson catering, week ending {today:%b} {today.day}')
    out.append('')
    out.append('Hi Tuan,')
    out.append('')
    out.append('Here are the signed venue contracts that include Jackson catering on the same contract. '
               'These will not show up in the Jackson portal, so please pull each one in Triple Seat '
               '(search the event name at The Astorian or Le Tesserae) for the menu, timeline and final count, and staff accordingly.')
    out.append('')
    out.append(f'NEW SINCE LAST WEEK\'S LIST ({len(new)})')
    out += [line(e) for e in new] or ['- Nothing new this week.']
    out.append('')
    out.append(f'NEXT 30 DAYS ({len(soon)})')
    out += [line(e) for e in soon] or ['- Nothing in the next 30 days.']
    out.append('')
    out.append(f'ALL UPCOMING ({len(rows)})')
    out += [line(e) for e in rows] or ['- None.']
    out.append('')
    out.append('The catering line is the Triple Seat Catering amount before service charge and tax. '
               'Guest counts are as they stand in Triple Seat today and may change before the event.')
    out.append('')
    out.append('Thanks,')
    out.append('Marwah')
    return '\n'.join(out), dict(new=len(new), soon=len(soon), total=len(rows))


if __name__ == '__main__':
    text, n = build()
    os.makedirs(config.OUT, exist_ok=True)
    p = os.path.join(config.OUT, f'tuan_email_{config.DATE_TAG}.txt')
    open(p, 'w').write(text)
    print(text)
    print('\n#', n, '->', p)
