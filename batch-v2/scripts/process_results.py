"""Recompute each captured run and aggregate independent replications."""
import os,sys,csv,math,statistics as st,itertools,shutil,json,traceback
from pathlib import Path
from freq_stats import freq,save,read
from pro_stats import analyze
root=Path(__file__).resolve().parents[1]
os.chdir(root)
dest=root/'processed_data';dest.mkdir(exist_ok=True)
def rows(p):
 with p.open() as f:return list(csv.DictReader(f))
def aggregate(data,cols,keys):
 buckets={}
 for r in data:buckets.setdefault(tuple(r[k] for k in keys),[]).append(r)
 out=[]
 for group,rr in sorted(buckets.items()):
  head=dict(zip(keys,group))
  for k in cols:
   values=[float(r[k]) for r in rr if r[k]!='']
   if not values:continue
   n=len(values);std=st.stdev(values) if n>1 else None
   half={2:12.7062,3:4.30265,4:3.18245,5:2.77645}.get(n,1.96)*std/n**.5 if std!=None else None
   m=st.mean(values)
   out.append(dict(**head,metric=k,n=n,mean=m,sd=std,low95=m-half if half!=None else '',high95=m+half if half!=None else ''))
 return out
def main():
 table={};issues=[]
 for d in sorted((root/'raw_data').iterdir()):
  if not d.name.startswith(('f-','p-')) or not (d/'CAPTURED').exists():continue
  pro=d.name.startswith('p-')
  try:
   if '--rebuild' in sys.argv or not (d/'PASS').exists():
    (analyze if pro else freq)(d)
   if not (d/'PASS').is_file():raise ValueError('not all checks passed')
   keys=['proactive','packets','sizes','pro_ue','check'] if pro else ['frequency','ue','windows','prb']+(['mcs','tracks'] if 'levy' in d.name else [])
   for key in keys:table.setdefault(key,[]).extend(rows(d/(key+'.csv')))
  except Exception as e:
   traceback.print_exc();issues.append(d.name)
 for key,data in table.items():save(dest/(key+'.csv'),data)
 for key,keys,skip in [('proactive',['mode','ues','policy'],['rep','seed','start','end']),('frequency',['profile','policy'],['seed','rep']),('sizes',['ues','words','policy'],['rep','seed','mode'])]:
  if key in table:
   cols=[k for k in table[key][0] if k not in keys+skip]
   save(dest/(key+'_ci.csv'),aggregate(table[key],cols,keys))
 print('Validated rows', {k:len(t) for k,t in table.items()},'rejected',issues,flush=True)
 if issues:sys.exit(1)
if __name__=='__main__':main()
