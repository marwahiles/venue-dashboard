"""Weekly list for Jackson & Company operations (Tuan): signed venue contracts that carry
Jackson catering on the same contract, so he can pull the event in Triple Seat and staff it.

Same rule as the dashboard's catering split (common.events): catering quoted on or after
2026-08-01, rooms not Aperitivo-only, Catering line above $0. Booked = Definite or Closed.
Pending holds are applied, so a stacked proposal shows the signed contract's catering.
"New" = on this week's list but not last week's (data/baseline), keyed on contact + event date.

Writes to <OUT>:
  tuan_email_<DATE_TAG>.txt   subject on line 1, then the plain-text body
  tuan_email_<DATE_TAG>.html  the HTML body (what gets sent)
  jackson_catering_events_<DATE_TAG>.xlsx  attachment: one sortable sheet with a Staffing notes column
Set TUAN_FIRST=1 for an introductory send with no "new" section.
"""
import html
import os
import re
from datetime import timedelta

import config
from common import load_all
from prior_load import load_prior

VENUE = {'astorian': 'The Astorian', 'lt': 'Le Tesserae'}
BOOKED = ('DEFINITE', 'CLOSED')
FIRST = os.environ.get('TUAN_FIRST') == '1'


def clean_name(n):
    return re.sub(r'\s*[-,]?\s*P\.?O\.?\s*(NUMBER|NO\.?|#)?\s*#?\s*\d+\s*$', '', n, flags=re.I).strip()


def row(e):
    d = e['raw']
    signed = e['D'] or e['C']
    return dict(
        date=e['ed'], date_s=f"{e['ed']:%a %b} {e['ed'].day}, {e['ed'].year}",
        start=(d.get('Start Time') or '').strip(), event=clean_name(e['name']), venue=VENUE[e['venue']],
        guests=(d.get('Guests') or '').strip(), catering=e['cat_raw'], sales=e['owner'] or 'Unassigned',
        signed=signed, signed_s=f'{signed:%b} {signed.day}' if signed else '', status=e['status'].title())


def collect():
    _, E, _ = load_all()
    today = config.REFRESH.replace(hour=0, minute=0, second=0, microsecond=0)
    ok = lambda e: (e['status'].upper() in BOOKED and not e['test'] and e['cat'] > 0
                    and 'CANCEL' not in e['name'].upper())
    live = sorted([e for e in E if ok(e) and e['ed'] and e['ed'] >= today], key=lambda e: e['ed'])
    key = lambda e: (e['venue'], e['contact'].lower(), e['ed'])
    prior = {key(e) for e in load_prior() if ok(e)}
    new = [] if FIRST else [e for e in live if key(e) not in prior]
    soon = [e for e in live if e['ed'] <= today + timedelta(days=30)]
    return today, [row(e) for e in new], [row(e) for e in soon], [row(e) for e in live]


def subject(today):
    return f'Venue events with Jackson catering, as of {today:%b} {today.day}'


INTRO_FIRST = ("Starting this week I'll send you this list every week, with anything new flagged at the top. ")
INTRO = ('Below are the signed venue contracts that include Jackson catering on the same contract. '
         'These do not show up in the Jackson portal, so please pull each one in Triple Seat '
         '(search the event name at The Astorian or Le Tesserae) for the menu, timeline and final count, and staff accordingly. '
         'The same list is attached as a spreadsheet you can sort and keep staffing notes in.')


def foot(today):
    return (f'Catering is the Triple Seat Catering line before service charge and tax. '
            f'This list reflects Triple Seat as of {today:%A, %b} {today.day}; guest counts may change before the event.')


def text(today, new, soon, live):
    L = lambda r: (f"- {r['date_s']}{', ' + r['start'] if r['start'] else ''} | {r['event']} | {r['venue']} | "
                   f"{r['guests'] or '?'} guests | catering ${r['catering']:,.0f} | {r['sales']}")
    out = [subject(today), '', 'Hi Tuan,', '', (INTRO_FIRST if FIRST else '') + INTRO, '']
    if not FIRST:
        out += [f'NEW SINCE LAST WEEK ({len(new)})'] + ([L(r) for r in new] or ['- Nothing new this week.']) + ['']
    out += [f'NEXT 30 DAYS ({len(soon)})'] + ([L(r) for r in soon] or ['- Nothing in the next 30 days.']) + ['']
    out += [f'ALL UPCOMING ({len(live)})'] + ([L(r) for r in live] or ['- None.']) + ['']
    out += [foot(today), '', 'Thanks,', 'Marwah']
    return '\n'.join(out)


# ---------- HTML (inline styles only: Gmail strips <style>) ----------
INK, MUTED, LINE, HEAD, ACCENT, TINT = '#1f2a2a', '#5f6b6b', '#e3e6e3', '#24413d', '#24413d', '#f6f7f4'
FONT = "font-family:Arial,Helvetica,sans-serif;"


def table(rows, empty):
    if not rows:
        return f'<p style="{FONT}font-size:14px;color:{MUTED};margin:4px 0 18px 0;">{empty}</p>'
    th = lambda t, a='left': (f'<th align="{a}" style="{FONT}font-size:11px;font-weight:bold;letter-spacing:.5px;'
                              f'text-transform:uppercase;color:#ffffff;background:{HEAD};padding:8px 10px;">{t}</th>')
    h = ('<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%" '
         f'style="border-collapse:collapse;margin:4px 0 22px 0;border:1px solid {LINE};">'
         '<tr>' + th('Event date') + th('Event') + th('Venue') + th('Guests', 'right') + th('Catering', 'right') + th('Sales') + '</tr>')
    for i, r in enumerate(rows):
        bg = TINT if i % 2 else '#ffffff'
        td = lambda t, a='left', extra='': (f'<td align="{a}" valign="top" style="{FONT}font-size:13px;color:{INK};'
                                            f'background:{bg};padding:8px 10px;border-top:1px solid {LINE};{extra}">{t}</td>')
        when = html.escape(r['date_s']) + (f'<br><span style="color:{MUTED};font-size:12px;">{html.escape(r["start"])}</span>' if r['start'] else '')
        h += ('<tr>' + td(when, extra='white-space:nowrap;') + td(f'<b>{html.escape(r["event"])}</b>')
              + td(html.escape(r['venue']), extra='white-space:nowrap;') + td(html.escape(r['guests'] or '?'), 'right')
              + td(f"${r['catering']:,.0f}", 'right') + td(html.escape(r['sales']), extra='white-space:nowrap;') + '</tr>')
    return h + '</table>'


def section(title, n, accent=False):
    color = ACCENT if accent else INK
    return (f'<p style="{FONT}font-size:15px;font-weight:bold;color:{color};margin:18px 0 6px 0;">'
            f'{html.escape(title)} <span style="color:{MUTED};font-weight:normal;">({n})</span></p>')


def html_body(today, new, soon, live):
    p = lambda t: f'<p style="{FONT}font-size:14px;line-height:21px;color:{INK};margin:0 0 12px 0;">{t}</p>'
    out = [f'<div style="max-width:760px;">', p('Hi Tuan,'), p(html.escape((INTRO_FIRST if FIRST else '') + INTRO))]
    if not FIRST:
        out += [section('New since last week', len(new), True), table(new, 'Nothing new this week.')]
    out += [section('Next 30 days', len(soon)), table(soon, 'Nothing in the next 30 days.')]
    out += [section('All upcoming', len(live)), table(live, 'None.')]
    out += [f'<p style="{FONT}font-size:12px;line-height:18px;color:{MUTED};margin:0 0 16px 0;">{html.escape(foot(today))}</p>',
            p('Thanks,<br>Marwah'), '</div>']
    return ''.join(out)


def xlsx(path, today, new, live):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    wb = Workbook(); ws = wb.active; ws.title = 'Upcoming'
    ws['A1'] = subject(today); ws['A1'].font = Font(name='Arial', bold=True, size=13)
    ws['A2'] = foot(today); ws['A2'].font = Font(name='Arial', italic=True, size=9, color='5F6B6B')
    cols = ['Event date', 'Start', 'Event', 'Venue', 'Guests', 'Catering', 'Sales', 'Signed', 'Status', 'New this week', 'Staffing notes']
    widths = [13, 10, 44, 14, 8, 12, 22, 11, 10, 13, 40]
    for i, c in enumerate(cols, 1):
        cell = ws.cell(row=4, column=i, value=c)
        cell.font = Font(name='Arial', bold=True, color='FFFFFF'); cell.fill = PatternFill('solid', fgColor='24413D')
        cell.alignment = Alignment(vertical='center')
        ws.column_dimensions[get_column_letter(i)].width = widths[i - 1]
    new_keys = {(r['event'], r['date']) for r in new}
    for j, r in enumerate(live, 5):
        g = int(r['guests']) if r['guests'].isdigit() else r['guests']
        vals = [r['date'], r['start'], r['event'], r['venue'], g, r['catering'], r['sales'], r['signed'], r['status'],
                'Yes' if (r['event'], r['date']) in new_keys else '', '']
        for i, v in enumerate(vals, 1):
            c = ws.cell(row=j, column=i, value=v); c.font = Font(name='Arial', size=10)
        ws.cell(row=j, column=1).number_format = 'ddd mmm d, yyyy'
        ws.cell(row=j, column=8).number_format = 'mmm d'
        ws.cell(row=j, column=6).number_format = '$#,##0'
        if j % 2 == 0:
            for i in range(1, len(cols) + 1):
                ws.cell(row=j, column=i).fill = PatternFill('solid', fgColor='F6F7F4')
    ws.freeze_panes = 'A5'
    ws.auto_filter.ref = f'A4:{get_column_letter(len(cols))}{max(4, 4 + len(live))}'
    wb.save(path)


if __name__ == '__main__':
    today, new, soon, live = collect()
    os.makedirs(config.OUT, exist_ok=True)
    base = os.path.join(config.OUT, f'tuan_email_{config.DATE_TAG}')
    open(base + '.txt', 'w').write(text(today, new, soon, live))
    open(base + '.html', 'w').write(html_body(today, new, soon, live))
    xp = os.path.join(config.OUT, f'jackson_catering_events_{config.DATE_TAG}.xlsx')
    xlsx(xp, today, new, live)
    print(text(today, new, soon, live))
    print('\n#', dict(new=len(new), soon=len(soon), total=len(live)), '->', base + '.txt/.html', xp)
