import json
P=json.load(open('prior.json')); N=json.load(open('data.json'))
ML='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
for K in ['SALES','CATERING','AVREV']:
    tot=0
    for v in N[K]:
        for y in N[K][v]:
            for m in range(12):
                a=P[K][v][y][m]; b=N[K][v][y][m]
                d={k:(a.get(k),round(b[k],2)) for k in b if abs((a.get(k) or 0)-(b[k] or 0))>0.02}
                if d:
                    tot+=1
                    if y<'2026' or (y=='2026' and m<9): print('SETTLED' ,K,v,y,ML[m],d)
    print(K,'buckets changed',tot)
print('LEADS',P['LEADS'],N['LEADS'])
for v in ('astorian','lt'):
    for k in ('summary','organic','unknown','other'): print(v,k,P['TULEN'][v][k],N['TULEN'][v][k])
    for y in ('2024','2025','2026'):
        if P['QUOTES'][v][y]!=N['QUOTES'][v][y]: print(v,y,'Q',P['QUOTES'][v][y],N['QUOTES'][v][y])
for v in N['TEAM']:
  for y in N['TEAM'][v]:
    a={p['name']:p for p in P['TEAM'][v][y]}; b={p['name']:p for p in N['TEAM'][v][y]}
    for n in set(a)|set(b):
      pa,pb=a.get(n,{}),b.get(n,{})
      d={k:(pa.get(k),round(pb.get(k,0),2)) for k in ['total','closed','definite','lost','rev'] if abs((pa.get(k) or 0)-(pb.get(k) or 0))>0.02}
      if d and y in('2024','2025'): print('TEAM',v,y,repr(n),d)
