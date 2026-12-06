"""Every figure in the weekly email text, computed from build/ outputs (run from build/ after rebuild, facts.py).
Writes email_numbers.json and prints a readable summary. Added Dec 6 2026 so no email figure is hand-typed."""
import json, collections
from datetime import datetime
import config
P = json.load(open('prior.json')); N = json.load(open('new.json'))
F = json.load(open('facts.json')); D = json.load(open('diff.json'))
TW, PW = 0.9, 0.125
CONF = ('CLOSED', 'DEFINITE')

def yr(S, v, y):
    r = S[v].get(y)
    if not r: return dict(conf=0, wtd=0)
    c = sum(m['closed_rev'] + m['definite_rev'] for m in r)
    w = c + sum(round(m['tentative_rev'] * TW) + round(m['prospect_rev'] * PW) for m in r)
    return dict(conf=c, wtd=w)

out = {}
# 1. 2025-2026 comparison: 2026 weighted total minus full-year 2025 confirmed, per venue and All
cmp_ = {}
for v in ('astorian', 'lt', 'aperitivo'):
    cmp_[v] = yr(N['SALES'], v, '2026')['wtd'] - yr(N['SALES'], v, '2025')['conf']
cmp_['all'] = sum(yr(N['SALES'], v, '2026')['wtd'] for v in ('astorian', 'lt', 'aperitivo')) - sum(yr(N['SALES'], v, '2025')['conf'] for v in ('astorian', 'lt', 'aperitivo'))
out['cmp'] = cmp_
out['cmp_prior'] = {v: yr(P['SALES'], v, '2026')['wtd'] - yr(P['SALES'], v, '2025')['conf'] for v in ('astorian', 'lt', 'aperitivo')}
out['cmp_prior']['all'] = sum(out['cmp_prior'].values())

# 2. Venue side
mv = F['moves']
signed = [m for m in mv if m['kind'] in ('signed', 'new_definite') and m['vr'] > 0.005]
sent = [m for m in mv if m['kind'] in ('sent', 'new_tentative')]
newp = [m for m in mv if m['kind'] == 'new_prospect' and 'TEST' not in m['name'].upper() and m['gt'] > 0]
by = collections.defaultdict(lambda: [0, 0.0])
for m in signed: by[m['year']][0] += 1; by[m['year']][1] += m['vr']
out['signed'] = dict(n=len(signed), by_year={str(k): v for k, v in sorted(by.items())}, total=sum(m['vr'] for m in signed),
                     names=[(m['name'], m['bucket'], m['year'], round(m['vr'], 2)) for m in signed])
out['sent'] = dict(n=len(sent), total=sum(m['vr'] for m in sent), names=[(m['name'], m['bucket'], round(m['vr'], 2)) for m in sent])
big = max(newp, key=lambda m: m['vr'])
out['new_prospects'] = dict(n=len(newp), total=sum(m['vr'] for m in newp), largest=(big['name'], big['venue'], round(big['vr'], 2)),
                            by_bucket=dict(collections.Counter(m['bucket'] for m in newp)))

# 3. 2027: net change in confirmed venue revenue, split signings vs edits
def c27(S): return sum(yr(S, v, '2027')['conf'] for v in ('astorian', 'lt', 'aperitivo'))
net = c27(N['SALES']) - c27(P['SALES'])
sig27 = sum(m['vr'] for m in signed if m['year'] == 2027)
ed27 = [(e['name'], round(e['dv'], 2)) for e in D['edits'] if e['ed'].endswith('2027') and e['prior'] in CONF and e['status'] in CONF and abs(e['dv']) > 0.005]
out['y2027'] = dict(prior=c27(P['SALES']), now=c27(N['SALES']), net=net, signings=sig27, edits=sum(d for _, d in ed27), edit_list=ed27,
                    residual=round(net - sig27 - sum(d for _, d in ed27), 2))
pc = json.load(open('pace.json'))
out['pace'] = {k: dict(cover=round(v['cover'] * 100, 1), ly=round(v['ly'] * 100, 1)) for k, v in pc.items()}
pa = yr(P['SALES'], 'astorian', '2027')['conf'] / yr(P['SALES'], 'astorian', '2026')['conf']
out['pace']['astorian']['last_week'] = round(pa * 100, 1)
out['pace']['all']['gap'] = round(out['pace']['all']['cover'] - out['pace']['all']['ly'], 1)
json.dump(out, open('email_numbers.json', 'w'), indent=1)
print(json.dumps(out, indent=1))

# 4. Holds: CRM value vs held value and venue/catering impact, from this week's exports
import common
from common import load_all
_, held, _ = load_all()
keep = list(common.PENDING_EDITS); common.PENDING_EDITS[:] = []
try:
    _, raw, _ = load_all()
finally:
    common.PENDING_EDITS[:] = keep
holds = []
for e in keep:
    k = lambda r: r['venue'] == e['venue'] and r['name'] == e['name'] and r['raw']['Date'] == e['date']
    h = next(r for r in held if k(r)); c = next(r for r in raw if k(r))
    holds.append(dict(name=e['name'], venue=e['venue'], date=e['date'], held=round(h['gt'], 2), crm=round(c['gt'], 2), fb_held=h['fb'], fb_crm=c['fb'],
                      dv=round(c['vr'] - h['vr'], 2), dcat=round(c['cat'] - h['cat'], 2)))
out['holds'] = holds
json.dump(out, open('email_numbers.json', 'w'), indent=1)
print(json.dumps(holds, indent=1))
