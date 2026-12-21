from common import *
import statistics,csv
rows=[]
for rep in range(5):
 d=Path(f'raw_data/steady-8-{rep}')
 assert (d/'PASS').exists()
 w=json.loads((d/'windows.json').read_text())[0]
 t=w['t']
 rx=[l.split() for l in (d/'steady-A.log').read_text().splitlines() if not l.startswith('END')]
 for j in range(7):
  bits=sum(8*int(x[4]) for x in rx if j<=float(x[6])-t<j+1)
  rows.append(dict(rep=rep,second=j,mbps=bits/1e6))
with open('configs/capacity.csv','w') as f:
 writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
c=statistics.mean(x['mbps'] for x in rows if x['second']>=4)
print('Steady UDP Rx capacity (Mbps)',c)
save('configs/scale.json',dict(mbps=c,vr_bytes=round(c*1e6/6400)))
