import json, config
from common import load_all
N=json.load(open('new.json'))
_,E,_=load_all()
ev=[dict(venue=e['venue'],bucket=e['bucket'],name=e['name'],contact=e['contact'],date=e['raw']['Date'],created=e['raw']['Date Created'],status=e['status'],gt=round(e['gt'],2),fb=e['fb'],cat_raw=e['cat_raw'],av_raw=e['av_raw'],vr=round(e['vr'],2),cat=round(e['cat'],2),av=round(e['av'],2),rooms=e['rooms'],owner=e['owner']) for e in E]
json.dump(dict(refresh=config.DATE_TAG,pending_edits=__import__('common').PENDING_EDITS,SALES=N['SALES'],TEAM=N['TEAM'],CATERING=N['CATERING'],AV=N['AVREV'],LEADS=N['LEADS'],TULEN=N['TULEN'],QUOTES=N['QUOTES'],events=ev),open(config.OUT+'/events_snapshot_'+config.DATE_TAG+'.json','w'))
print(len(ev))
