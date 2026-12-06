"""What moved between two funnel_data snapshots: python3 weekdiff.py OLD.json NEW.json"""
import json,sys
a=json.load(open(sys.argv[1]));b=json.load(open(sys.argv[2]))
def recs(d): return [r for r in d['records']]+[r for r in d['offsite_records'] if not r.get('ord')]
A=recs(a);B=recs(b)
key=lambda r:(r['v'],(r['c'] or '').lower(),r['ed'],r['n'])
ia={key(r):r for r in A}; used=set(); pairs=[]
for r in B:
  k=key(r)
  if k in ia: pairs.append((ia[k],r)); used.add(k)
for r in [r for r in B if key(r) not in ia]:
  c=[k for k in ia if k not in used and k[0]==r['v'] and k[1]==(r['c'] or '').lower() and (k[3]==r['n'] or k[2]==r['ed'])]
  if c: used.add(c[0]); pairs.append((ia[c[0]],r))
  else: pairs.append((None,r))
gone=[ia[k] for k in ia if k not in used]
VN={'astorian':'Astorian','lt':'Le Tesserae','offsite':'Offsite'}
mv={}
for p,r in pairs:
  ps=p['s'] if p else None
  if ps==r['s']:
    if p and abs((p['gt'] or 0)-(r['gt'] or 0))>2000 and r['s']!='LOST': mv.setdefault('GT edit',[]).append((r,p['gt']))
    if p and p['ed']!=r['ed'] and r['s']!='LOST': mv.setdefault('re-dated',[]).append((r,p['ed']))
    continue
  if ps is None and r['s']=='LOST': continue
  mv.setdefault(f"{ps}->{r['s']}",[]).append((r,p['gt'] if p else None))
for k,l in sorted(mv.items()):
  print(f'== {k} {len(l)} ${sum(r["gt"] or 0 for r,_ in l):,.0f}')
  for r,pg in sorted(l,key=lambda x:-(x[0]['gt'] or 0)): print(f"  {VN.get(r['v'],r['v'])}|{r['n'][:45]}|{r['ed']}|{r['o']}|${r['gt'] or 0:,.0f}" + (f" (was {pg:,.0f})" if k=='GT edit' else f" (was {pg})" if k=='re-dated' else ''))
print('gone',[(g['v'],g['n'],g['s'],g['gt']) for g in gone if g['s']!='LOST'])
