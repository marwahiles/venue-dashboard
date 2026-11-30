import json
from common import load_all
_,E,_=load_all();VN={'astorian':'The Astorian','lt':'Le Tesserae','aperitivo':'Aperitivo'}
r=[e for e in E if e['av']>0.005 and e['status'] in('CLOSED','DEFINITE','TENTATIVE','PROSPECT')];r.sort(key=lambda e:e['ed'])
json.dump([dict(venue=VN[e['bucket']],name=e['name'],ed=e['ed'].strftime('%-m/%-d/%Y'),status=e['status'].title(),owner=e['owner'],contact=e['contact'],phone=e['phone'],email=e['email'],billed=round(e['av'],2),raw=round(e['av_raw'],2)) for e in r],open('av.json','w'),indent=1)
