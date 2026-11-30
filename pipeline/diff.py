import json,collections
from prior_load import load_prior
from common import *
OLD=load_prior(); _,NEW,_=load_all()
P=json.load(open('prior.json'))
ST={'CLOSED':'closed','DEFINITE':'definite','PROSPECT':'prospect','TENTATIVE':'tentative','LOST':'lost'}
# 1. does last week's export reproduce the published Oct 26 dashboard
for K,fld in (('SALES','vr'),('CATERING','cat'),('AVREV','av')):
    g=collections.defaultdict(float)
    for e in OLD:
        if e['ed'] and str(e['ed'].year) in YEARS and e['status'] in ST:
            s=ST[e['status']]; g[(e['bucket'],str(e['ed'].year),e['ed'].month-1,s)]+=1
            if s!='lost': g[(e['bucket'],str(e['ed'].year),e['ed'].month-1,s+'_rev')]+=e[fld]
    bad=0
    for b in P[K]:
        for y in P[K][b]:
            for m,r in enumerate(P[K][b][y]):
                for k in ['closed','definite','prospect','tentative','lost','closed_rev','definite_rev','prospect_rev','tentative_rev']:
                    if abs((r.get(k) or 0)-g[(b,y,m,k)])>0.02:
                        bad+=1; print(' MISMATCH',K,b,y,m,k,r.get(k),round(g[(b,y,m,k)],2))
    print(K,'mismatches',bad)
print('records old',len(OLD),'new',len(NEW))
# 2. pair records
key1=lambda e:(e['venue'],e['contact'].lower(),e['raw']['Date'])
key2=lambda e:(e['venue'],e['contact'].lower(),e['raw']['Date Created'])
key3=lambda e:(e['venue'],e['name'].lower(),e['raw']['Date Created'])
pairs=[];oldL=list(OLD);newL=list(NEW)
key4=lambda e:(e['venue'],e['raw']['Date'],e['raw']['Date Created'])
for key in (key1,key2,key3,key4):
    idx=collections.defaultdict(list)
    for n in newL: idx[key(n)].append(n)
    rest=[]
    for o in oldL:
        c=idx.get(key(o))
        if c:
            c.sort(key=lambda n:(n['name']!=o['name'],abs(n['gt']-o['gt'])))
            n=c.pop(0); pairs.append((o,n)); newL.remove(n)
        else: rest.append(o)
    oldL=rest
print('paired',len(pairs),'old unmatched',len(oldL),'new unmatched',len(newL))
for e in oldL: print(' LEFT EXPORT',e['venue'],e['name'],e['raw']['Date'],e['status'],e['gt'],e['contact'])
print(' new rec',collections.Counter(e['status'] for e in newL))
out=dict(status=[],edits=[],redate=[],rename=[],rooms=[],owner=[])
d=lambda x:round(x,2)
for o,n in pairs:
    base=dict(venue=n['venue'],bucket=n['bucket'],name=n['name'],ed=n['raw']['Date'],status=n['status'],contact=n['contact'])
    if o['status']!=n['status']: out['status'].append(dict(base,was=o['status'],gt0=d(o['gt']),gt1=d(n['gt'])))
    if o['raw']['Date']!=n['raw']['Date']: out['redate'].append(dict(base,was=o['raw']['Date'],gt0=d(o['gt']),gt1=d(n['gt']),prior=o['status']))
    if o['name']!=n['name']: out['rename'].append(dict(base,was=o['name']))
    if o['bucket']!=n['bucket']: out['rooms'].append(dict(base,was=o['bucket'],rooms0=o['rooms'],rooms1=n['rooms']))
    if o['owner']!=n['owner']: out['owner'].append(dict(base,was=o['owner'],now=n['owner']))
    if abs(o['gt']-n['gt'])>0.005 or abs(o['vr']-n['vr'])>0.005:
        out['edits'].append(dict(base,prior=o['status'],gt0=d(o['gt']),gt1=d(n['gt']),dv=d(n['vr']-o['vr']),dcat=d(n['cat']-o['cat']),dav=d(n['av']-o['av']),fb0=o['fb'],fb1=n['fb'],moved=o['status']!=n['status'],catraw0=o['cat_raw'],catraw1=n['cat_raw'],avraw0=o['av_raw'],avraw1=n['av_raw']))
out['left']=[dict(venue=e['venue'],name=e['name'],ed=e['raw']['Date'],status=e['status'],gt=e['gt'],contact=e['contact']) for e in oldL]
out['added']=[dict(venue=e['venue'],name=e['name'],ed=e['raw']['Date'],status=e['status'],gt=e['gt'],created=e['raw']['Date Created'],contact=e['contact']) for e in newL]
json.dump(out,open('diff.json','w'),indent=1)
print('status moves',len(out['status']),collections.Counter((x['was'],x['status']) for x in out['status']))
print('redates');[print(' ',x['venue'],x['name'],x['was'],'->',x['ed'],x['prior'],'->',x['status'],x['gt0'],x['gt1']) for x in out['redate']]
print('renames');[print(' ',x['was'],'=>',x['name']) for x in out['rename']]
print('rooms',out['rooms']);print('owner');[print(' ',x['name'],x['was'],'->',x['now'],x['status']) for x in out['owner']]
print('added');[print(' ',x['venue'],x['name'],x['ed'],x['status'],x['gt'],x['created']) for x in out['added']]
print('edits',len(out['edits']),'net venue',round(sum(x['dv'] for x in out['edits'] if not x['moved']),2))
for x in sorted(out['edits'],key=lambda x:-abs(x['dv'])): print(f" {x['venue'][:3]} {x['name'][:42]:42} {x['ed']:10} {x['prior'][:4]}>{x['status'][:4]} gt {x['gt0']:.0f}>{x['gt1']:.0f} dv {x['dv']:.0f} dcat {x['dcat']:.0f} dav {x['dav']:.0f} fb {x['fb0']:.0f}>{x['fb1']:.0f}")
