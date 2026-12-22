import sys,json
from pathlib import Path
for d in map(Path,sys.argv[1:]):
 a=json.loads((d/'validation.json').read_text())
 assert len(a)==12
 for x in a:
  print(d.name,x['mode'],x['alg'],x['warm_ready'],x['complete'],x['arrivals'],x['valid_P'],x['pro'],x['grants'])
 assert sum(x['valid_P'] for x in a)>0 and sum(x['predicted'] for x in a)>0
 totals={}
 for l in (d/'events').open():
  z=l.split()
  if not z:continue
  if z[0]=='C':k=int(z[3]);totals[k]=[0,0,0,0,0]
  if z[0]=='H':
   totals[k][0]+=int(z[7])*int(z[8])
   totals[k][3]+=int(z[11])*(int(z[6])==0)
  if z[0]=='K':totals[k][1]+=int(z[3])
  if z[0]=='J' and int(z[6])>=2:totals[k][2]+=1
  if z[0]=='G':totals[k][4]+=int(z[8])
 for k,(used,free,multi,h,g) in totals.items():
  if k:
   assert used>0 and free>0 and h==g,(k,used,free,h,g)
   print(k,'allocated %',round(100*used/(used+free),3),'multi-candidate rows',multi)

