from pathlib import Path
import csv,hashlib,shutil,sys,re,json,subprocess
B=Path(__file__).resolve().parents[1]
d=Path(sys.argv[1]).resolve()
assert d.name==B.name and d!=B and d.parent.name=='report'
def copy(f):
 g=d/f;g.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(B/f,g)
for sub in ['analysis','config','docs','scripts','source','tests','evidence','figures','provenance']:
 for f in (B/sub).rglob('*'):
  if f.is_file() and f.name!='math' and '__pycache__' not in str(f):
   copy(f.relative_to(B))
for f in ['README.md','RESULTS.md']:
 copy(f)
for f in 'audit edge_size effects metrics_ci per_ue performance retx_qa status summary'.split():copy('processed_data/'+f+'.csv')
files=sorted([p for p in d.rglob('*') if p.is_file() and p.name!='SHA256SUMS'])
for f in files:
 if f.suffix=='.md':
  for link in re.findall(r'\]\(([^ )]+)\)',f.read_text()):
   if not link.startswith('http'):assert (f.parent/link.split('#')[0]).exists(),(f,link)
 assert f.stat().st_size<50*1024*1024
(d/'SHA256SUMS').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+str(f.relative_to(d))+'\n' for f in files))
print(len(files),'files verified')
