"""Extract tour appointments from Google Calendar .ics exports. Only events whose
title contains 'tour' are read; nothing else on the calendar is kept."""
import glob, os, re

PEOPLE_CAL = ('addie', 'courtney', 'mallory', 'emily')

def person_of(f):
    """Whose calendar a .ics export is, from its file name (Google names it after the account)."""
    n = os.path.basename(f).lower()
    p = next((p for p in PEOPLE_CAL if p in n), None)
    if p: return p
    # Downloads saved as "invite.ics" etc.: fall back to the calendar name inside the file.
    try:
        with open(f, encoding='utf-8', errors='ignore') as fh: head = fh.read(4000).lower()
        m = re.search(r'x-wr-calname:([^\r\n]+)', head)
        if m: return next((p for p in PEOPLE_CAL if p in m.group(1)), os.path.basename(f))
    except OSError: pass
    return os.path.basename(f)
from datetime import datetime

SKIP = re.compile(r'no tours?|planner|cancel|resched|block|hold|open house|vendor|walkthrough|walk through|tour guide|^tours?$'
                  r'|follow ?up|check in|drop off|send |coming to drop|reminder|hotel|tours? today|tours? this|team tour|staff|late tours?', re.I)

def parse(f):
    txt = open(f, encoding='utf-8', errors='replace').read().replace('\r\n', '\n')
    txt = re.sub(r'\n[ \t]', '', txt)
    out = []
    for blk in txt.split('BEGIN:VEVENT')[1:]:
        blk = blk.split('END:VEVENT')[0]
        d = {'att': []}
        for line in blk.split('\n'):
            if ':' not in line: continue
            k, v = line.split(':', 1); kk = k.split(';')[0]
            if kk == 'ATTENDEE': d['att'].append(v.replace('mailto:', '').strip().lower())
            elif kk not in d: d[kk] = v.strip()
        out.append(d)
    return out

def dt(v):
    m = re.match(r'(\d{8})', v or '')
    return datetime.strptime(m.group(1), '%Y%m%d') if m else None

def clean(s):
    return s.replace('\\,', ',').replace('\\;', ';').replace('\\n', ' ').strip()

def client_name(title):
    t = clean(title)
    t = re.sub(r'(?i)\s*[-|:]?\s*(confirmed|unconfirmed)\s*$', '', t)
    m = re.search(r'(?i)tour\s+(?:at|@)\s+(?:the\s+)?(?:astorian|le tesserae|aperitivo)\s+with\s+(.+)$', t)
    if m:   # Venue AI booking format
        return ' '.join(m.group(1).split()).strip(' -|,')
    t = re.split(r'\||:|\s-\s|–', t)[0]
    t = re.sub(r"(?i)\b(first|second|in person|virtual|client|emily[’']?s|lt|ast|astorian|le tesserae|aperitivo|tour|confirmed|both|venues?|and|&)\b.*$", '', t) if re.search(r'(?i)\btour\b', t) else t
    t = re.sub(r'(?i)\btour\b.*$', '', t)
    return ' '.join(t.split()).strip(' -|,')

def venue_of(title):
    t = title.lower()
    lt = bool(re.search(r'\blt\b|tesserae|aperitivo', t)); ast = bool(re.search(r'\bast\b|astorian', t))
    return 'both' if lt and ast else 'lt' if lt else 'astorian' if ast else None

def load_tours(paths=None):
    rows = []
    for f in paths or sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cal', '*.ics'))):
        cal = person_of(f)
        for e in parse(f):
            s = clean(e.get('SUMMARY', ''))
            if not re.search(r'(?i)\btours?\b', s): continue
            if SKIP.search(s) or e.get('STATUS', '').upper() == 'CANCELLED': continue
            d = dt(e.get('DTSTART'))
            if not d: continue
            rows.append(dict(cal=cal, date=d, title=s, virtual=bool(re.search(r'(?i)virtual', s)),
                             venue_ai=bool(re.search(r'(?i)tour\s+(?:at|@)\s+(?:the\s+)?(?:astorian|le tesserae|aperitivo)\s+with', s)), name=client_name(s), venue=venue_of(s),
                             emails=[a for a in e['att'] if 'astorianevents' not in a and 'letesserae' not in a and 'calendar.google' not in a],
                             recurring='RRULE' in e))
    # same tour on both calendars: keep one, by name + date
    seen, uniq = {}, []
    for r in sorted(rows, key=lambda r: (r['date'], r['name'].lower())):
        k = (r['name'].lower(), r['date'].date())
        if k in seen: seen[k]['cals'].add(r['cal']); continue
        r['cals'] = {r['cal']}; seen[k] = r; uniq.append(r)
    keep = [r for r in uniq if not r['recurring'] and len(r['name']) >= 3 and len(r['name'].split()) >= 2]
    # a client touring twice counts once, at the first tour, unless a year apart
    first, out = {}, []
    for r in keep:
        k = ' '.join(re.findall(r'[a-z]+', r['name'].lower())[:1] + re.findall(r'[a-z]+', r['name'].lower())[-1:])
        p = first.get(k)
        if p and (r['date'] - p['date']).days <= 365:
            p['repeat'] = p.get('repeat', 0) + 1
            continue
        first[k] = r; out.append(r)
    return out
