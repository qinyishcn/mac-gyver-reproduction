from parse import *
import shutil
dest=root/'processed_data'
modes=['rr','edge','periodic']
Ns=cfg['ue'];arms='ABCD'
def rows(name):return list(csv.DictReader((dest/(name+'.csv')).open()))
def export(path,data):
 with path.open('w') as f:
  w=csv.DictWriter(f,data[0].keys());w.writeheader();w.writerows(data)
def ci(v):
 v=np.array(v,float);v=v[np.isfinite(v)];n=len(v)
 if not n:return nan,nan,nan,0
 m=v.mean();h=v.std(ddof=1)/np.sqrt(n)*[0,0,12.7062,4.30265,3.18245,2.77645][n] if n>1 else nan
 return m,m-h,m+h,n
def merge():
 runs=[dest/'runs'/f'formal-{n}-{r}' for n in Ns for r in cfg['rep']]
 for t in ('summary','per_ue','pdu_set_log','grant_log','scheduler_log','prediction_log','edge_size','transactions'):
  with (dest/(t+'.csv')).open('wb') as out:
   for i,run in enumerate(runs):
    with (run/(t+'.csv')).open('rb') as f:
     if i:f.readline()
     shutil.copyfileobj(f,out)
 data=rows('summary')
 assert len(data)==360
 stats_out=[];perf=[];state=[];effects=[]
 contrasts={'B-A':[ -1,1,0,0],'D-C':[0,0,-1,1],'C-A':[-1,0,1,0],'D-B':[0,-1,0,1],'D-A':[-1,0,0,1],'interaction':[1,-1,-1,1]}
 cols=list(data[0])[12:]
 for mode,n in itertools.product(modes,Ns):
  block=[d for d in data if d['mode']==mode and int(d['n'])==n]
  byarm={a:sorted([d for d in block if d['policy']==a],key=lambda d:int(d['rep'])) for a in arms}
  for a,v in byarm.items():
   assert [int(x['rep']) for x in v]==cfg['rep']
   count=sum(int(x['N']) for x in v);done=sum(int(x['completed']) for x in v)
   k=dict(mode=mode,n=n,policy=a)
   state.append(dict(**k,instances=len(v),seeds='|'.join(x['seed'] for x in v),traffic_seeds='|'.join(x['traffic_seed'] for x in v),order='|'.join(x['order'] for x in v),ready=sum(int(x['ready']) for x in v),generated=count,completed=done,target=int(count>=10000),status='PASS'))
   p=dict(**k)
   for metric in cols:
    m,l,h,num=ci([x[metric] for x in v]);p[metric]=m
    stats_out.append(dict(**k,metric=metric,mean=m,lower=l,upper=h,valid=num))
   perf.append(p)
  for i in cfg['rep']:
   for name in ('seed','traffic_seed','scheduled'):
    assert len(set(byarm[a][i][name] for a in arms))==1
  for metric in cols:
   for name,vec in contrasts.items():
    dif=[sum(c*float(byarm[a][i][metric]) for c,a in zip(vec,arms) if c) for i in cfg['rep']]
    m,l,h,num=ci(dif)
    effects.append(dict(mode=mode,n=n,comparison=name,metric=metric,delta=m,lower=l,upper=h,valid=num,**dict(zip(['s0','s1','s2','s3','s4'],dif))))
 export(dest/'effects.csv',effects);export(dest/'metrics_ci.csv',stats_out);export(dest/'performance.csv',perf);export(dest/'status.csv',state)
 print('matrix',len(data),'groups',len(state),'minN',min(x['generated'] for x in state))
if __name__=='__main__':merge()
