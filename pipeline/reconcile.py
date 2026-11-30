import json,collections
from event_moves import *
E,B,moves,res,best=main()
P=json.load(open('prior.json')); N=json.load(open('data.json'))
ML='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
def implied(field):
  rec=collections.defaultdict(float)
  for e in E:
    for st,sign in ((status_at(e,B),-1),(e['status'],1)):
      if st in F and st!='LOST' and e['ed'] and str(e['ed'].year) in YEARS:
        rec[(e['bucket'],str(e['ed'].year),e['ed'].month-1,F[st])]+=sign*e[field]
  return rec
out={}
for K,field in (('SALES','vr'),('CATERING','cat'),('AVREV','av')):
  imp=implied(field); rows=[]
  for b in N[K]:
    for y in N[K][b]:
      for m in range(12):
        for t in ('closed','definite','tentative','prospect'):
          act=N[K][b][y][m][t+'_rev']-P[K][b][y][m][t+'_rev']
          r=act-imp[(b,y,m,t)]
          if abs(r)>1: rows.append((b,y,ML[m],t,round(act,2),round(imp[(b,y,m,t)],2),round(r,2)))
  out[K]=rows
  print(K,'residual buckets',len(rows),'net',round(sum(r[-1] for r in rows),2))
  for r in rows: print('  ',r)
json.dump(out,open('recon.json','w'))
