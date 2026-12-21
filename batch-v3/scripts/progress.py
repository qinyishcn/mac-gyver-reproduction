from process_results import *
# Fixed case selected by index, not outcome. Inspect reception of the first formal set.
d=Path('raw_data/xr-8-0')
rows=[]
for alg in 'ABCDE':
 name='xr60-'+alg
 sends={(int(x[0]),int(x[1])):(int(x[2]),float(x[6])) for x in (l.split() for l in (d/(name+'-send.log')).read_text().splitlines())}
 count=collections.Counter()
 for l in (d/(name+'.log')).read_text().splitlines():
  if l.startswith('END'):continue
  i,j,h,nc,b,tx,rx=l.split();i=int(i);j=int(j)
  if j!=72 or i>2:continue
  B,t=sends[i,j];count[i]+=int(b)
  rows.append(dict(alg=alg,ue=i,ms=1000*(float(rx)-t),fraction=count[i]/B))
save('processed_data/progress.csv',rows)
