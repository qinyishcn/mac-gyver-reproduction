"""Create per-cell local records and a separate, allowlisted public package."""
from pathlib import Path
from freq_stats import save,read
from process_results import rows
import re,json,sys,shutil,hashlib,os
B=Path(__file__).resolve().parents[1]
os.chdir(B)
P=Path('processed_data');X=Path('experiments');public=Path(sys.argv[1]).resolve()
mapping={'rr':'request_response','edge':'edge_inference','periodic':'periodic_reporting'}
def link(p,t):
 if p.is_symlink():p.unlink()
 if not p.exists():p.symlink_to(os.path.relpath(t,p.parent))
def writejson(p,obj):p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
index=[];proof=[];man=[];rejected=[]
for d in sorted(Path('raw_data').iterdir()):
 if not (d/'PASS').is_file() or d.name.startswith('smoke'):
  if d.name.startswith(('failed-','smoke')):
   info='failed attempt'
   if 'before-guard' in d.name:info='regression learner reset'
   if 'cold' in d.name:info='SR starvation and RLF'
   if 'smoke-' in d.name:info='no readiness'
   if (d/'start.log').exists() and 'not free for SRS' in (d/'start.log').read_text(errors='ignore'):info='SRS collision during attach'
   rejected.append(dict(run=d.name,status='SUCCESS' if d.name=='smoke' else 'FAILED',detail='ICMP 120/120 and learner ready' if d.name=='smoke' else info))
  continue
 c=read(d/'scenario.json');n=c['n'];rep=c['rep'];p=c['profile'];pro=p=='pro'
 ws=read(d/'windows.json');controls=[z.strip() for z in (d/'events').open() if z.startswith('C ')]
 log=(d/'gnb.log').read_text(errors='ignore')
 pub=public/'runs'/d.name;pub.mkdir(exist_ok=True,parents=True)
 for f in ['channel.yaml','gnb.yaml','scenario.json','windows.json','command.txt','routes.log']:
  shutil.copy2(d/f,pub/f)
 filtered=[z for z in log.splitlines() if re.search(r'(MGSTAT [0-9]|learner ready|trained size model|\[WARP\] ue=|mapped to UE |Received NGSetupResponse|ul_rb_alloc policy:|ul_candidate_request policy:)',z)]
 (pub/'mac.log').write_text('\n'.join(controls+filtered)+'\n')
 for f in sorted(d.iterdir()):
  if f.is_file() and f.suffix!='.csv' and f.name!='PASS':
   man.append(dict(run=d.name,file=f.name,bytes=f.stat().st_size,sha256=sha(f)))
 if not pro:
  seen=set();snaps=[]
  for l in (d/'events').open():
   if not l.startswith('S '):continue
   r=l.split(' ',4)[2]
   if r not in seen:
    snaps.append(l);seen.add(r)
  (pub/'srs_first.log').write_text(''.join(snaps))
 for row in rows(d/('proactive.csv' if pro else 'frequency.csv')):
  alg=row['policy'];group=row['mode'] if pro else p
  if pro:
   base=X/'proactive_ul'/mapping[group]/f'ue_{n:02}'
   chosen=[w for w in ws if w['mode']==group and w['alg']==alg]
   chart=group+'_scaling'
  else:
   chart='levy_mcs' if p=='levy' else 'mobility' if p.startswith('v') else 'groups' if p.startswith('paper') else 'mixed'
   base=X/'frequency_selective_ul'/('levy_walk' if p=='levy' else 'mobility' if p.startswith('v') else 'mixed_mobility')/p
   chosen=[w for w in ws if ['PF','Fixed','Refined'][w['pol']]==alg]
  out=base/alg/f'seed_{rep}';out.mkdir(parents=True,exist_ok=True)
  assert chosen
  writejson(out/'config.yaml',dict(**c,algorithm=alg,group=group,windows=chosen,control_records=[controls[w['seq']] for w in chosen],channel='channel.yaml',gnb='gnb.yaml',workload={'rr':'ICMP 300B every 53ms','periodic':'MGEN 300B 97pps','edge':'UDP 50..100 words; 384 float32 CLS'}.get(group,'UDP 1000B 234pps per UE')))
  for f in ['channel.yaml','gnb.yaml','command.txt','start.log','gnb.log','stop.log','events','scenario.json','windows.json']:link(out/f,d/f)
  link(out/'raw_data',d)
  for ext in ('png','pdf'):link(out/('comparison.'+ext),Path('figures')/base.parts[1]/(chart+'.'+ext))
  save(out/'metrics.csv',[row])
  status=dict(group=group,ues=n,policy=alg,rep=rep,seed=c['seed'],run=d.name,status='SUCCESS',command=(d/'command.txt').read_text().strip())
  index.append(dict(**status,config=str((B/out/'config.yaml')),raw=str(B/d),plot=str((out/'comparison.png').resolve()),stats=str(B/out/'metrics.csv')))
  proof.append(status)
save(P/'acceptance.csv',proof);save(P/'diagnostics.csv',rejected);save(P/'raw_sha256.csv',man)
save(Path('LOCAL_INDEX.csv'),index)
for name in ['processed_data','figures','reports']:
 shutil.copytree(name,public/name,dirs_exist_ok=True)
for f in ['RESULTS.md','README.md']:shutil.copyfile(f,public/f)
paths=[str(p.absolute()) for root in ('experiments','raw_data','logs','figures','reports','processed_data','scripts') for p in sorted(Path(root).rglob('*')) if p.is_file() and '__pycache__' not in p.parts]
paths.extend(str(B/f) for f in ['LOCAL_INDEX.csv','PATHS.txt','RESULTS.md','README.md','model/xs.onnx','model/tokenizer.json..','MAC-Gyver/cmake_targets/ran_build/build/nr-softmodem'])
Path('PATHS.txt').write_text('\n'.join(paths)+'\n')
print('accepted cells',len(index),'files indexed',len(paths),'failed attempts',len(rejected)-1)
