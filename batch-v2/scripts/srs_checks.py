"""Match the PRBs of an actual grant to the previous and following measured SRS.
This is an out-of-time proxy, not truth at the scheduled PUSCH instant.
"""
import numpy as np, re, math, os, statistics as st
from collections import defaultdict
from pathlib import Path
from freq_stats import read,save,track
from process_results import rows,aggregate
os.chdir(Path(__file__).resolve().parents[1])
out=[]
for d in sorted(Path('raw_data').glob('f-*')):
 if not (d/'PASS').exists():continue
 c=read(d/'scenario.json');w=read(d/'windows.json')
 ids={r:int(i) for r,i in re.findall(r'RNTI 0x([a-f0-9]+) mapped to UE (\d+)',(d/'gnb.log').read_text(errors='ignore'))}
 profile=c['profile'];rep=c['rep']
 begin=w[0]['start']-.2;end=w[-1]['end']+.2
 sts=defaultdict(list);gs=defaultdict(list)
 with (d/'events').open() as stream:
  for line in stream:
   if line[0] not in 'GS':continue
   kind,t,r,rest=line.split(' ',3);t=float(t)
   if not begin<t<end:continue
   uid=ids[r]
   if kind=='S':
    offset,vec=rest.split(' ',1);assert int(offset)==0
    sts[uid].append((t,np.fromstring(vec,sep=' ')))
   else:
    _,_,rb,n,_,_,clk=rest.split()
    gs[uid].append((t,int(rb),int(n),float(clk)))
 starts=np.array([x['start'] for x in w]);ends=np.array([x['end'] for x in w]);policies=np.array([x['pol'] for x in w])
 for uid in range(32):
  stimes=np.array([v[0] for v in sts[uid]]);v=np.array([v[1] for v in sts[uid]])
  v/=np.maximum(v.mean(axis=1,keepdims=True),1)
  z=v-1;norm=np.linalg.norm(z,axis=1)
  cc=(z[:-1]*z[1:]).sum(1)/np.maximum(norm[:-1]*norm[1:],1e-9)
  cumul=np.pad(np.cumsum(v,axis=1),((0,0),(1,0)))
  g=np.array(gs[uid]);t=g[:,0];a=g[:,1].astype(int);b=np.minimum(a+g[:,2].astype(int),v.shape[1])
  wi=starts.searchsorted(t,side='right')-1;idx=stimes.searchsorted(t,side='right')
  ok=(wi>=0)&(t<ends[wi])&(idx>0)&(idx<len(stimes))&(b>a)
  i,wi,a,b,t,clk=[y[ok] for y in [idx,wi,a,b,t,g[:,3]]]
  gap=stimes[i]-stimes[i-1];valid=(gap>.045)&(gap<.115)
  def scores(ix):return (cumul[ix,b]-cumul[ix,a])/(b-a)
  before=scores(i-1);after=scores(i)
  if profile=='levy':
   tr=track(uid);state=np.asarray((np.searchsorted(tr,clk,side='right')-1)%2)
  else:state=np.full(len(i),int(c['hz'][uid]>.5))
  for p,pol in enumerate(['PF','Fixed','Refined']):
   for mv in [0,1]:
    sel=valid&(state==mv)&(policies[wi]==p)
    if not sel.any():continue
    out.append(dict(profile=profile,rep=rep,seed=c['seed'],policy=pol,ue=uid,moving=mv,grants=int(sel.sum()),age_ms=float(np.mean((t-stimes[i-1])[sel])*1e3),srs_corr=float(np.mean(cc[i[sel]-1])),before_ratio=float(before[sel].mean()),next_ratio=float(after[sel].mean())))
 print(d.name,flush=True)
dest=Path('processed_data');save(dest/'srs_match.csv',out)
groups=defaultdict(list)
for r in out:groups[(r['profile'],r['policy'],r['rep'],r['moving'])].append(r)
avg=[]
for (profile,pol,rep,moving),rr in groups.items():
 count=sum(x['grants'] for x in rr)
 avg.append(dict(profile=profile,policy=pol,rep=rep,moving=moving,grants=count,**{k:sum(x[k]*x['grants'] for x in rr)/count for k in ['age_ms','srs_corr','before_ratio','next_ratio']}))
save(dest/'srs_state.csv',avg)
save(dest/'srs_state_ci.csv',aggregate(avg,['grants','age_ms','srs_corr','before_ratio','next_ratio'],['profile','policy','moving']))
data=rows(dest/'frequency.csv');sensitivity=[]
for pr in sorted(set(r['profile'] for r in data)):
 subset=[x for x in data if x['profile']==pr]
 flagged={r['rep'] for r in subset if float(r['late_pct'])>50}
 for pol in ['Fixed','Refined']:
  x=[r for r in subset if r['policy']==pol];y=[r for r in x if r['rep'] not in flagged]
  sensitivity.append(dict(profile=pr,policy=pol,all_n=len(x),paired_n=len(y),flagged_rep=' '.join(sorted(flagged)),all_gain_pct=st.mean(float(r['gain_pct']) for r in x),sensitivity_gain_pct=st.mean(float(r['gain_pct']) for r in y) if y else ''))
save(dest/'late_sensitivity.csv',sensitivity)

