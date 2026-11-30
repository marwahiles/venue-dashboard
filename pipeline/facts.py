import config
import json,collections,re,subprocess
from event_moves import *
E,B,moves,res,best=main()
P=json.load(open('prior.json')); N=json.load(open('new.json'))
VN={'astorian':'The Astorian','lt':'Le Tesserae','aperitivo':'Aperitivo'}
fmt=lambda d:d.strftime('%-m/%-d/%Y') if d else ''
def rec(e,**k): return dict(venue=VN[e['bucket']],bucket=e['bucket'],name=e['name'],contact=e['contact'],ed=fmt(e['ed']),year=e['ed'].year if e['ed'] else None,
   gt=round(e['gt'],2),vr=round(e['vr'],2),cat=round(e['cat'],2),av=round(e['av'],2),status=e['status'],**k)
F={}
kind=lambda m:('created_lost' if m['prior'] is None and m['now']=='LOST' else 'new_definite' if m['prior'] is None and m['now'] in('DEFINITE','CLOSED') else 'new_tentative' if m['prior'] is None and m['now']=='TENTATIVE'
 else 'new_prospect' if m['prior'] is None else 'signed' if m['now']=='DEFINITE' else 'completed' if m['now']=='CLOSED' else 'sent' if m['now']=='TENTATIVE' else 'lost' if m['now']=='LOST' else 'other')
F['moves']=[rec(m['e'],prior=m['prior'] or 'New',kind=kind(m),lost_reason=m['e']['raw'].get('Lost Reason','').strip(),path=' → '.join(s for s in ['New' if m['prior'] is None else m['prior'].title()]+(['Prospect'] if m['prior'] is None and m['now']!='PROSPECT' else [])+(['Tentative'] if m['now']=='DEFINITE' and m['prior'] in (None,) and m['e']['T'] else [])+[m['now'].title()])) for m in moves]
F['redate']=[]
# hygiene
live=[e for e in E if e['status'] in ('PROSPECT','TENTATIVE','DEFINITE','CLOSED')]
intentional={'CANCELLED- Jennifer Viana + Alec Folk Wedding C+R'}
F['cancel']=[rec(e) for e in E if re.search('CANCEL',e['name'].upper()) and e['status']!='LOST']
F['zero']=[rec(e) for e in E if e['status'] in ('PROSPECT','TENTATIVE','DEFINITE') and e['gt']==0]
F['tests']=[rec(e) for e in E if e['test']]
fut=[e for e in live if e['status']!='CLOSED' and e['ed'] and e['ed']>=config.REFRESH]
F['nofb']=[rec(e,fb=e['fb']) for e in fut if e['gt']>75000 and e['fb']==0]
sib=collections.defaultdict(list)
for e in fut: sib[(e['contact'].lower(),round(e['gt'],2),round(e['cat_raw'],2),round(e['av_raw'],2))].append(e)
F['siblings']=[[rec(e) for e in v] for k,v in sib.items() if len(v)>1 and k[1]>0]
# dual venue: same contact, live prospect at both venues
byc=collections.defaultdict(list)
for e in E:
  if e['status']=='PROSPECT' and e['ed'] and e['ed']>=config.REFRESH: byc[e['contact'].lower()].append(e)
dual=[]
for c,v in byc.items():
  a=[e for e in v if e['venue']=='astorian']; l=[e for e in v if e['venue']=='lt']
  if a and l:
    x,y=max(a,key=lambda e:e['gt']),max(l,key=lambda e:e['gt'])
    if x['gt']==0 or y['gt']==0: continue
    small=min(x,y,key=lambda e:e['gt'])
    dual.append(dict(contact=small['contact'],ast=x['name'],ast_ed=fmt(x['ed']),ast_gt=x['gt'],lt=y['name'],lt_ed=fmt(y['ed']),lt_gt=y['gt'],over=small['gt'],days=abs((x['ed']-y['ed']).days)))
F['dual']=sorted(dual,key=lambda d:-d['over'])
F['dual_gross']=round(sum(d['over'] for d in dual)); F['dual_wtd']=round(sum(d['over'] for d in dual)*0.125)
# rosters
F['owners']={v:collections.Counter(e['owner'] for e in E if e['venue']==v and e['status'] in('PROSPECT','TENTATIVE','DEFINITE')) for v in ('astorian','lt')}
F['pastdef']=[rec(e) for e in E if e['status']=='DEFINITE' and e['ed'] and e['ed']<config.REFRESH]
F['recon']=json.load(open('recon.json')); F['pace']=json.load(open('pace.json'))
for m in F['moves']:
  if m['kind'] in ('new_definite','signed') and m['gt']==0: m['kind']='zero_definite'
json.dump(F,open('facts.json','w'),indent=1,default=str)
c=collections.Counter((m['kind'],m['bucket']) for m in F['moves']); print(c)
print('cancel',[ (x['name'],x['status'],x['gt']) for x in F['cancel']])
print('zero',[(x['name'],x['status']) for x in F['zero']]); print('nofb',[(x['venue'],x['name'],x['gt'],x['status']) for x in F['nofb']])
print('siblings',[[ (s['name'],s['gt']) for s in g] for g in F['siblings']])
print('dual',len(dual),F['dual_gross'],F['dual_wtd']); [print('  ',d) for d in F['dual']]
print(F['owners'])
