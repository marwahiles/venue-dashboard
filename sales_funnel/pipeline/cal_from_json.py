"""Write tour events pulled through the Google Calendar connector (list_events, fullText "tour")
into .ics files the funnel reads. Input: JSON {person: [[start_iso, summary, status, [attendee emails]], ...]}.
Merges with what is already in data/cal_extra/<person>.ics, keyed on start + summary."""
import json, sys, os, re
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'cal_extra')
os.makedirs(D, exist_ok=True)
src = json.load(open(sys.argv[1]))
esc = lambda s: s.replace('\\', '\\\\').replace(',', '\\,').replace(';', '\\;')
for person, evs in src.items():
    f = os.path.join(D, f'{person}.ics'); have = {}
    if os.path.exists(f):
        for b in open(f).read().split('BEGIN:VEVENT')[1:]:
            k = re.search(r'DTSTART:(\S+)', b).group(1) + '|' + re.search(r'SUMMARY:(.*)', b).group(1)
            have[k] = 'BEGIN:VEVENT' + b.split('END:VEVENT')[0] + 'END:VEVENT\n'
    for ev in evs:
        start, summ, status, att = ev[:4]; recurring = len(ev) > 4 and ev[4]
        ds = re.sub(r'[-:]', '', start[:19])
        blk = (f'BEGIN:VEVENT\nDTSTART:{ds}\nSUMMARY:{esc(summ)}\nSTATUS:{status.upper()}\n' + ('RRULE:FREQ=WEEKLY\n' if recurring else '')
               + ''.join(f'ATTENDEE:mailto:{a}\n' for a in att) + 'END:VEVENT\n')
        have[ds + '|' + esc(summ)] = blk
    open(f, 'w').write(f'BEGIN:VCALENDAR\nX-WR-CALNAME:{person}\n' + ''.join(have[k] for k in sorted(have)) + 'END:VCALENDAR\n')
    print(person, len(have))
