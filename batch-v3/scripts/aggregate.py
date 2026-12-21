"""Build portable seed-level tables and paired contrasts. No packet pseudoreplication."""
from process_results import *
import pandas as pd
out=Path('processed_data');out.mkdir(exist_ok=True)
def store(df,key):df.to_csv(out/(key+'.csv'),index=False,float_format='%.10g')
def load(file):
 fs=sorted(Path('experiments').glob('*/'+file+'.csv.gz'))
 z=pd.concat([pd.read_csv(p) for p in fs],ignore_index=True)
 return z[~z.run.str.startswith(('smoke','cap','pilot','steady','custom')) & (z.case!='prime')].reset_index(drop=True)
def ci(df,keys,metrics):
 g=df.groupby(keys,sort=True)[metrics]
 a=g.mean();sd=g.std();n=g.count()
 tc=n.replace({2:12.706205,3:4.302653,4:3.182446,5:2.776445})
 half=sd*tc/np.sqrt(n)
 pieces=[]
 for m in metrics:
  pieces.append(pd.DataFrame(dict(metric=m,seeds=n[m],mean=a[m],sd=sd[m],lo=a[m]-half[m],hi=a[m]+half[m])).reset_index())
 return pd.concat(pieces,ignore_index=True)
def generate():
 z=load('windows')
 assert not z.duplicated(['case','n','rep','alg']).any()
 keys=['case','n','alg'];metrics=z.columns[5:].tolist()
 store(z,'windows');store(ci(z,keys,metrics),'confidence')
 for k in ['ue','debt','calibration']:store(load(k),k)
 pairs=[]
 for label,g in z.groupby(['case','n']):
  for x,y in [('B','A'),('C','A'),('D','B'),('D','C'),('E','D'),('E','A'),('E','B'),('E','C')]:
   if not {x,y}<=set(g.alg):continue
   a=g[g.alg==x].set_index('rep');b=g[g.alg==y].set_index('rep')
   delta=(a[metrics]-b[metrics]).reset_index()
   pairs.append(delta.assign(case=label[0],n=label[1],pair=x+'-'+y))
 for x,y in [('u1','u0'),('u2','u1'),('u3','u2'),('u4','u3'),('u5','u0'),('u4','u0'),('history','u0'),('lambda0','u0'),('lambda10000','u0'),('lambda1000000','u0'),('err1','err0'),('err2','err0'),('err5','err0')]:
  a=z[z.case==x].set_index('rep');b=z[z.case==y].set_index('rep')
  if len(a) and len(b):pairs.append((a[metrics]-b[metrics]).reset_index().assign(case='sensitivity',n=a.n.iloc[0],pair=x+'-'+y))
 pairs=pd.concat(pairs,ignore_index=True)
 store(pairs,'paired');store(ci(pairs,['case','n','pair'],metrics),'paired_ci')
 # Per-seed deadline-truncated empirical CDF. Each missing set stays in the denominator.
 cdfs=[];evidence=[]
 for p in sorted(Path('experiments').glob('*/sets.csv.gz')):
  run=p.parent.name
  if run not in set(z.run):continue
  q=pd.read_csv(p)
  for (case,n,r,alg,cls),g in q.groupby(['case','n','rep','alg','cls']):
   if case not in ['rr','periodic','ai10','edge','xr80','rb60']:continue
   for timely in [0,1]:
    ms=np.sort(g.ms[(g.ok==1) if timely else g.ms.notna()].values)
    for ms0 in np.arange(0,60.1,.5):
     cdfs.append((case,n,r,alg,cls,timely,ms0,np.searchsorted(ms,ms0,side='right')/len(g)))
  d=Path('raw_data')/run
  if not d.is_dir():continue
  ev=(d/'events').read_text().split('\nC ')[1:]
  seg={int(v.split(None,3)[2]):v for v in ev}
  for w in read(d/'windows.json'):
   if w['key'].startswith('prime-'):continue
   s=seg[w['seq']];m=s.splitlines()[0]
   for tag in ['G','M','H','R','T']:
    ex=re.search('^'+tag+' .*$',s,re.M)
    if ex:evidence.append((run,w['key'],m,tag,s.count('\n'+tag+' '),ex[0]))
 store(pd.DataFrame(cdfs,columns='case n rep alg cls timely ms fraction'.split()),'cdf')
 if evidence:store(pd.DataFrame(evidence,columns=['run','key','control','tag','count','first_record']),'mac_evidence')
 print(len(z),'policy windows,',z.run.nunique(),'network groups,',z.generated.sum(),'sets')
if __name__=='__main__':generate()
