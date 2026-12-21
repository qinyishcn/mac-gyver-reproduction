"""Portable checks, including independent reconstruction from per-set records."""
from process_results import *
import pandas as pd
def check():
 z=pd.read_csv('processed_data/windows.csv');keys=['run','case','alg']
 assert not z.duplicated(keys).any()
 expect={}
 for job in read(Path('configs/plan.json')):
  name=f"{job['task']}-{job['n']}-{job['rep']}"
  for w in job['plan']:
   if w['key']=='prime-A':continue
   case=w['key'].rsplit('-',1)[0]
   expect[name,case,w['alg']]=job['n']*w['qty']
 assert expect==z.set_index(keys).generated.to_dict()
 assert z.groupby(['case','n','alg']).rep.nunique().eq(5).all()
 assert (z.success<=z.complete).all() and (z.complete<=z.generated).all()
 assert (z.empty<=z.crc_ok).all() and (z.tagged<=z.grants).all()
 assert (z[z.alg.isin(['C','D','E'])].decisions>0).all()
 assert (z[z.alg.isin(['A','C'])].tagged==0).all()
 assert (z[z.alg=='E'].over10.sum()>0)
 proof=pd.read_csv('processed_data/mac_evidence.csv')
 for tag in 'HGT':
  assert len(proof[proof.tag==tag])==len(z)
 assert (proof[proof.tag=='M']['count']>0).all()
 gt=pd.read_csv('processed_data/paired_ci.csv')
 checked=0
 for _,row in gt[(gt.metric=='tsr')&(gt.case!='sensitivity')].iterrows():
  x,y=row.pair.split('-')
  h=z[(z.case==row.case)&(z.n==row.n)].pivot(index='rep',columns='alg',values='tsr')
  delta=h[x]-h[y]
  assert abs(delta.mean()-row['mean'])<1e-6 and abs(row.sd-delta.std())<1e-6
  assert abs(row.hi-row['mean']-2.776445*delta.std()/math.sqrt(5))<1e-6
  checked+=1
 count=0
 for name,g in z.groupby('run'):
  s=pd.read_csv('experiments/'+name+'/sets.csv.gz',converters={'tx':float,'rx':float})
  s=s[s.case!='prime']
  assert not s.duplicated(['case','alg','ue','j']).any()
  for _,v in g.iterrows():
   q=s[(s.case==v.case)&(s.alg==v.alg)]
   done=(q.rx>=q.tx)&(q.got==q.bytes)
   ok=done & ((q.rx-q.tx)*1000<=q.db)
   assert (q.ok==ok).all() and ok.sum()==v.success and len(q)==v.generated and done.sum()==v.complete
   assert abs(ok.mean()*100-v.tsr)<1e-6
   assert q.ue.nunique()==v.n
   count+=len(q)
 for f in Path('figures').rglob('*.png'):
  assert f.read_bytes().startswith(b'\x89PNG') and f.with_suffix('.pdf').read_bytes().startswith(b'%PDF')
 assert len(list(Path('figures').rglob('*.png')))>=18
 print('Verified',len(z),'windows,',count,'sets,',checked,'TSR contrasts,',z.run.nunique(),'networks')
if __name__=='__main__':check()
