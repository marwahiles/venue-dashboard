from common import load_all
from datetime import datetime, timedelta
import config
import json
_,E,_=load_all()
def signed(e): return e['D'] or (e['C'] if e['status']=='CLOSED' else None)
conf=lambda e: e['status'] in ('CLOSED','DEFINITE')
O={}
for label,f in (('all',lambda e:True),('astorian',lambda e:e['bucket']=='astorian'),('lt',lambda e:e['bucket']=='lt')):
  y26=[e for e in E if conf(e) and e['ed'] and e['ed'].year==2026 and f(e)]
  y27=[e for e in E if conf(e) and e['ed'] and e['ed'].year==2027 and f(e)]
  t26=sum(e['vr'] for e in y26); t27=sum(e['vr'] for e in y27)
  s=sum(e['vr'] for e in y26 if signed(e) and signed(e)<=config.LAST_YEAR)
  O[label]=dict(t26=t26,t27=t27,cover=t27/t26,ly=s/t26)
  print(label,round(t26),round(t27),f'{t27/t26:.1%}',f'{s/t26:.1%}')
json.dump(O,open('pace.json','w'))
past=[e for e in E if e['status']=='DEFINITE' and e['ed'] and e['ed']<config.REFRESH]
print('past-date Definite',[(e['venue'],e['name'],e['ed'].strftime('%m/%d'),round(e['gt'])) for e in past])
print('past-date open',[(e['venue'],e['name'],e['ed'].strftime('%m/%d/%y'),e['status'],round(e['gt'])) for e in E if e['status'] in('PROSPECT','TENTATIVE') and e['ed'] and e['ed']<config.REFRESH])
print('AV signed',[(e['venue'],e['name'],e['ed'].strftime('%m/%d/%y'),e['status'],round(e['av'],2),e['av_raw'],e['owner'],e['contact'],e['phone'],e['email'],e['lead_id']) for e in E if e['av']>0.005 and e['status'] in('DEFINITE','CLOSED')])
print('mis',{(v,):sum(1 for e in E if e['venue']==v and e['phone']) for v in('astorian','lt')}, [k for k in E[0]['raw'] if 'Contact' in k], [k for k in E[-1]['raw'] if 'Contact' in k])
lost=[e for e in E if e['status']=='LOST' and e['L'] and e['L']>(config.REFRESH-timedelta(days=9))]
print(len(lost),round(sum(e['gt'] for e in lost)),round(sum(e['vr'] for e in lost)))
import collections;print(collections.Counter(e['raw'].get('Lost Reason','') for e in lost))
for y,m,v in [(2026,10,'astorian'),(2026,10,'lt')]:
    pass
