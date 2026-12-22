"""Check measurement linkage, flag late learning and retain matched-window sensitivity."""
from aggregate import *
def audit(d):
 log=root/'raw_data'/d.name
 ws=json.loads((log/'windows.json').read_text())
 raw=(log/'events').open()
 byarm={(w['mode'],w['alg']):w for w in ws}
 ht=co.Counter()
 group={}
 arrivals=co.defaultdict(list);actual=co.defaultdict(list)
 bad=co.Counter()
 for line in raw:
  a=line.split()
  if not a:continue
  if a[0]=='C':
   idx=int(a[3])
   if idx:mode,arm=ws[idx-1]['mode'],ws[idx-1]['alg']
  elif idx and a[0]=='I' and a[7]=='0':arrivals[mode,arm,int(a[3])].append(float(a[1]))
  elif idx and a[0]=='F' and a[3]!=a[9]:ht[mode,arm]+=1
  elif idx and a[0]=='?':bad[mode,arm]+=1
 for x in csv.DictReader((d/'pdu_set_log.csv').open()):
  actual[x['mode'],x['policy']].append(x)
 reasons=co.defaultdict(co.Counter)
 for g in csv.DictReader((d/'grant_log.csv').open()):
  key=g['mode'],g['policy'];r=reasons[key]
  if int(g['effective']):assert int(g['crc'])==1 and not int(g['empty'])
  if int(g['crc'])!=1:assert int(g['empty'])==0
  if int(g['empty']):
   pts=arrivals[*key,int(g['ue'])];t=float(g['air']);f=float(g['forecast'])
   if not np.isfinite(t):r['no_tx_stamp']+=1;continue
   k=bisect.bisect_right(pts,t)
   if f and g['pro']=='1' and k<len(pts) and abs(pts[k]-f)<abs(pts[k-1]-f if k else math.inf) and 0<=pts[k]-t<=.010:r['before_nearest_arrival']+=1
   elif k==0 or t-pts[k-1]>.010:r['no_recent_arrival']+=1
   else:r['ambiguous']+=1
 for r in csv.DictReader((d/'summary.csv').open()):
  m,a=r['mode'],r['policy'];n=int(r['n']);w=byarm[m,a]
  def lag(b):
   z=byarm[m,b]
   if b not in 'BD':return 0.
   return max(z['ready'].values())-z['pre'] if len(z['ready'])==n else math.inf
  trim=max(lag(b) for b in arms)
  f=actual[m,a];z=[x for x in f if float(x['arrival'])>=w['pre']+trim]
  reason=reasons[m,a]
  assert len(f)==int(r['N']) and sum(reason.values())==int(r['empty_count'])
  assert sum(int(x['delivered'])==int(x['size']) for x in f)==int(r['completed'])
  assert all(0<=float(x['fraction'])<=100 and float(x['visible'])>=float(x['arrival']) for x in f)
  assert all(int(x['attempts'])>=1 for x in f if int(x['complete']))
  group[m,a]=dict(mode=m,n=n,rep=r['rep'],policy=a,ready=int(w['eligible']),delay_ms=1000*max(0,lag(a)),trim_ms=trim*1000,retained=len(z),on_raw=float(r['on_time']),on_steady=100*mean([int(x['ontime']) for x in z]),mean_raw=float(r['ul_mean']),mean_steady=mean([float(x['ul_ms']) for x in z if int(x['complete'])]),feedback_tag_difference_all=ht[m,a],other_drb_segments_all=bad[m,a],**{k:reason[k] for k in ['no_tx_stamp','before_nearest_arrival','no_recent_arrival','ambiguous']})
 return list(group.values())
if __name__=='__main__':
 data=[]
 for d in sorted((dest/'runs').glob('formal-*')):
  data+=audit(d)
 export(dest/'audit.csv',data)
 print('audited',len(data),flush=True)
