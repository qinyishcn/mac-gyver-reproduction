"""Read real application traces, scheduler decisions and PUSCH reports from a single run."""
import os,sys,math,json,re,csv,gzip,bisect,collections,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.chdir(root)
sys.path.insert(0,str(root/'python'))
import numpy as np
def read(p):return json.loads(p.read_text())
def save(p,data):
 if not data:return
 with (gzip.open(p,'wt',newline='') if str(p).endswith('.gz') else open(p,'w',newline='')) as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
def avg(x):return float(np.mean(x)) if len(x) else np.nan
def pct(x,q):return float(np.percentile(x,q)) if len(x) else np.nan
def tod(v):
 h,m,s=v.split(':');return 3600*int(h)+60*int(m)+float(s)
def app(d,w,server):
 p=w['kind'];n=len(w['ids']);t=w['t'];m=w['warm'];k=w['qty'];key=w['key']
 raw=(d/(key+'.log')).read_text()
 z={};dt=dict(periodic=1/97,edge=.045,rr=.053,ai=.06).get(p,1/120)
 if p=='rr':
  assert raw.count(f'{m+k} packets transmitted')==n
  for i,r,j,l in re.findall(r'^(\d+) \[([\d.]+)\] \d+ bytes from .*?icmp_seq=(\d+) .*?time=([\d.]+) ms',raw,re.M):
   z[int(i),int(j)-1]=[float(r)-float(l)*.001,float(r),300,300,0,0]
 elif p=='periodic':
  assert (d/(key+'-send.log')).read_text().count(' STOP')==n
  for i,r,j,s in re.findall(r'^(\d+) ([\d.:]+) RECV .*?seq>(\d+).*?sent>([\d.:]+) size>300',raw,re.M):
   tx=t+(tod(s)-t%86400+43200)%86400-43200
   z[int(i),int(j)]=[tx,tx+(tod(r)-tod(s))%86400,300,300,0,0]
 elif p=='edge':
  assert len(raw.splitlines())==n*(m+k)
  for l in raw.splitlines():
   i,j,port,nw,dl,send,end,b,h=l.split()
   ar=server.get(port);compute=0
   if float(end)>0:
    assert ar and ar[0]==i and ar[-1]==h and ar[-2]==b=='1536'
    compute=(float(ar[4])-float(ar[3]))*1e3
   z[int(i),int(j)]=[float(send),float(end),1536,int(b),compute,int(nw)]
 else:
  assert 'END ' in raw
  chunks={}
  for l in (d/(key+'-send.log')).read_text().splitlines():
   i,j,B,nc,target,start,born,end,finish,nw,h=l.split()
   assert float(end)>float(born) and int(nc)>1
   idx=int(i),int(j)
   z[idx]=[float(born),-1,int(B),0,1000*(float(born)-float(start)),int(nw)]
   chunks[idx]=[int(nc),set()]
  assert len(z)==n*(m+k)
  for l in raw.splitlines():
   if l.startswith('END'):continue
   i,j,h,nc,b,born,arr=l.split();idx=int(i),int(j);a=z[idx];q,s=chunks[idx]
   assert q==int(nc) and 0<=int(h)<q and float(born)==a[0] and h not in s
   s.add(h);a[3]+=int(b)
   if len(s)==q:
    assert a[3]==a[2];a[1]=float(arr)
 out=[]
 for i in range(n):
  for j in range(m,m+k):
   a,b,B,got,c,nw=z.get((i,j),[t+dt*(j+i/n),-1,300,0,0,0])
   db=50 if p=='xr' and i%2 else w['db']
   ms=(b-a)*1000 if b>0 else np.nan
   assert b<0 or ms>=0
   out.append(dict(ue=i,j=j,cls=('CG' if i%2 else 'VR') if p=='xr' else p,tx=a,rx=b,ms=ms,bytes=B,got=got,db=db,ok=int(ms<=db),compute=c,words=nw))
 start=min(v['tx'] for v in out);stop=max(start+dt*k,max(v['tx']+v['db']*.001 for v in out))
 return out,start,stop
def analyze(d):
 windows=read(d/'windows.json');n=read(d/'scenario.json')['n'];rep=read(d/'scenario.json')['rep']
 out=root/'experiments'/d.name;out.mkdir(parents=True,exist_ok=True)
 ev=(d/'events').read_text().rsplit('\n',1)[0].split('\nC ')[1:]
 ev=[v for v in ev if int(v.split(None,3)[2])>0]
 assert len(ev)==len(windows)
 log=(d/'gnb.log').read_text(errors='replace')
 stats=[(float(m[1]),m.start()) for m in re.finditer(r'MGSTAT ([\d.]+)',log)]
 cpu=np.loadtxt(d/'cpu',ndmin=2)
 server={l.split()[1]:l.split() for l in (d/'server.log').read_text().splitlines()[1:]} if (d/'server.log').exists() else {}
 totals=[];sets=[];users=[];traces=[];cal=[]
 for w,seg in zip(windows,ev):
  lines=seg.splitlines();ct=lines[0].split();key=w['key'];case,alg=key.rsplit('-',1)
  assert int(ct[2])==w['seq'] and float(ct[0])<w['t'] and list(map(int,ct[3:6]))==w['control'][1:4]
  assert ct[-1]==dict(A='proportional_fair',B='proportional_fair',C='completion_aware',D='completion_aware',E='predictive_completion_aware')[alg]
  assert w['control'][6]==w.get('mode',0)
  ids={r:i for i,r in enumerate(w['ids'])}
  head=dict(run=d.name,case=case,n=n,rep=rep,alg=alg)
  data,a,b=app(d,w,server);sec=b-a
  i0=bisect.bisect_left(stats,(a,));i1=bisect.bisect_left(stats,(b,))
  frag=log[stats[i0][1]:stats[i1][1] if i1<len(stats) else None]
  cp=cpu[(cpu[:,0]>=a)&(cpu[:,0]<b)]
  late=100*frag.count('freeze: slot')/(2000*sec)
  by=[[] for _ in ids];delays=[];jit=[];rate=[];targets=[];failed=[];trace={}
  for v in data:
   by[v['ue']].append(v)
   if v['rx']>0:delays.append(v['ms'])
  sets.extend(dict(**head,**v) for v in data)
  for i,arr in enumerate(by):
   eta=.95 if arr[0]['cls']=='CG' else .98
   tsr=100*avg([v['ok'] for v in arr]);rate.append(tsr);targets.append(tsr>=100*eta)
   good=[x['ms'] for x in arr if x['rx']>0];jit.extend(abs(np.diff(good)))
   users.append(dict(**head,ue=i,cls=arr[0]['cls'],tsr=tsr,mean_ms=avg(good),target=eta))
   q=0
   for j,(t,amount) in enumerate(sorted([(x['tx'],eta) for x in arr]+[(x['rx'],-1) for x in arr if x['ok']])):
    q=max(0,q+amount)
    if i<2 and case in ('xr80','periodic','ai10','xrPaper','rb60'):traces.append(dict(**head,ue=i,step=j,ms=(t-a)*1000,z=q))
   trace[i]=[v['tx'] for v in arr]
  grants=[];tagged=empty=emptyrb=retx=rb=syms=0;times=[];counts=[];ready=set();decisions=[];sched=collections.defaultdict(int)
  actual=collections.defaultdict(list);waste=0;minpro=large=0;matched=0;unknown=0;latebytes=0;hits=0
  for l in lines[1:]:
   x=l.split();t=float(x[1]);tag=x[0]
   if tag=='L' and x[-1]=='1' and t<a:ready.add(x[2])
   if tag=='T' and a<=t<b:
    times.append(float(x[4]));counts.append(int(x[2]))
   if tag not in 'HMRG':continue
   i=ids.get(int(x[2],16))
   if i is None:continue
   if tag=='H':
    rr=int(x[4]);r=int(x[5])
    if a<=t<b:
     rb+=r;syms+=r*int(x[8]);retx+=rr>0;actual[i].append((t,r))
     sched[int(x[7])]+=r
     j=bisect.bisect_right(trace[i],t)-1
     if j>=0 and not by[i][j]['ok']:waste+=r
   if not a<=t<b:continue
   if tag=='G':
    grants.append(int(x[6]));tagged+=int(x[8])
    if int(x[8]):large+=int(x[6])>10
   if tag=='R' and int(x[4])==0 and int(x[5])==1:
    hits+=1
    if int(x[6])==0:
     empty+=1;emptyrb+=int(x[7])
   if tag=='M':decisions.append([t,i]+list(map(float,x[3:]))+([4] if len(x)==29 else []))
  assert len(times) and grants and (alg in 'AB' or decisions),(d,key)
  assert max(sched.values())<=w['rb'],(d,key,max(sched.values()),w['rb'])
  mat=np.array(decisions).reshape((-1,29))
  errors=[];sizes=[];pr=[];pm=[];rf=[];bins=collections.defaultdict(list)
  lookup={i:[v[0] for v in vals] for i,vals in actual.items()}
  for row in mat:
   t,i,slot,sid,known,probe,B,L,Q,Z,r,p0,p1,readyp,zt,qt,cost,score,pred,size,T,share,m,flight,request,var,sd,left,k2=row
   i=int(i)
   if probe:continue
   j=bisect.bisect_right(trace[i],t)-(1 if known else 0)
   if not 0<=j<len(by[i]):continue
   v=by[i][j]
   if abs(v['tx']-t)>.09:continue
   if not known and request:
    errors.append((pred-v['tx'])*1000);sizes.append(abs(size-v['bytes']))
    truth=int(v['tx']<=t+.0005*k2-.00025);pr.append((readyp-truth)**2)
    bins[min(9,int(readyp*10))].append((readyp,truth))
   if i in lookup:
    lo=bisect.bisect_left(lookup[i],t)
    alloc=lo<len(lookup[i]) and lookup[i][lo]-t<.0004
    pm.append(((p1 if alloc else p0)-v['ok'])**2)
    if 0<left<(b-t)*1000:
     hi=bisect.bisect_right(lookup[i],t+left*.001)
     rf.append(abs(sum(vv[1] for vv in actual[i][lo+int(alloc):hi])-T*share))
  for bi,vs in bins.items():
   cal.append(dict(**head,bin=bi,count=len(vs),p=avg([v[0] for v in vs]),actual=avg([v[1] for v in vs])))
  success=sum(x['ok'] for x in data)
  row=dict(**head,generated=len(data),complete=len(delays),success=success,seconds=sec,tsr=100*success/len(data),miss=100*(1-success/len(data)),
    vr=avg(rate[::2]) if w['kind']=='xr' else np.nan,cg=avg(rate[1::2]) if w['kind']=='xr' else np.nan,
    p5=pct(rate,5),target_pct=100*avg(targets),mean_ms=avg(delays),jitter=avg(jit),compute_ms=avg([v['compute'] for v in data]),
    goodput=sum(v['bytes']*v['ok'] for v in data)*8e-6/sec,mbps=sum(v['got'] for v in data)*8e-6/sec,
    prbs=rb,prb_pct=100*rb/(sec*600*106),budget_pct=100*rb/(sec*600*w['rb']),symbol_pct=100*syms/(sec*200*32*w['rb']),
    grants=len(grants),tagged=tagged,over10=large,empty=empty,empty_pct=100*empty/hits if hits else np.nan,empty_prbs=emptyrb,crc_ok=hits,harq=retx,
    prb_success=rb/success if success else np.nan,failed_prb_proxy=waste,
    learned=len(ready),decisions=len(mat),candidates=avg(counts),guard=int(sum(mat[:,17]>=1e12)),mean_us=avg(times),p99_us=pct(times,99),late_pct=late,
    failures=frag.count('Detected UL Failure')+frag.count('RLF detected'),ra=frag.count('initiating RA procedure'),
    cpu_pct=100*(cp[-1,1]-cp[0,1])/(cp[-1,0]-cp[0,0]) if len(cp)>1 else np.nan,rss_mb=avg(cp[:,2])/1048576,
    pred_n=len(errors),mae=avg(abs(np.array(errors))),rmse=math.sqrt(avg(np.square(errors))),size_mae=avg(sizes),ready_brier=avg(pr),completion_brier=avg(pm),future_mae=avg(rf))
  for q in [50,90,95,99]:row['p'+str(q)]=pct(delays,q)
  for col,k in [('debt',14),('queue',15),('penalty',16)]:
   for q in [50,95,99,100]:row[col+str(q)]=pct(mat[:,k],q)
  totals.append(row)
 for f,z in [('ue',users),('calibration',cal),('debt',traces),('sets',sets),('windows',totals)]:save(out/(f+'.csv.gz'),z)
 print(d.name,len(totals),len(sets),flush=True)
if __name__=='__main__':
 for d in sorted(Path('raw_data').glob('*/PASS')):
  if d.parent.name.startswith("failed-"):continue
  if len(sys.argv)>1 and sys.argv[1]!='all' and not d.parent.name.startswith(sys.argv[1]):continue
  if len(sys.argv)==1 and (Path('experiments')/d.parent.name/'windows.csv.gz').exists():continue
  analyze(d.parent)
