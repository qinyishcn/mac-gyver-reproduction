"""Check the portable report and actual per-run policy evidence."""
from pathlib import Path
import os,sys,csv,hashlib,re,json,collections,math
from statistics import mean
root=Path(sys.argv[1] if len(sys.argv)>1 else Path(__file__).resolve().parents[1]).resolve()
os.chdir(root)
def load(k):
 with open('processed_data/'+k+'.csv') as f:return list(csv.DictReader(f))
acc=load('acceptance')
assert set(r['status'] for r in acc)=={'SUCCESS'}
sets=collections.defaultdict(set)
for r in acc:
 key=(r['group'],int(r['ues']),r['policy'])
 assert int(r['rep']) not in sets[key]
 sets[key].add(int(r['rep']))
assert len(sets)==96 and len(set(tuple(sorted(s)) for s in sets.values()))==1
n=len(next(iter(sets.values())))
assert len(acc)==96*n
for a in ['proactive','frequency']:
 for r in load(a):
  assert int(r['seed'])==0xCD100001+1009*int(r['rep'])
  assert r['policy']=='PF' or int(r['flagged' if a=='proactive' else 'attempts'])>0
  if a=='frequency':assert int(r['active'])==32
  else:assert int(r['ready'])==(0 if r['policy']=='PF' else int(r['ues']))
 for r in load(a+'_ci'):
  assert int(r['n'])==n
  if n>1:assert float(r['low95'])<=float(r['mean'])<=float(r['high95'])
assert len(load('sizes'))==6*4*51*n
assert len(load('ue'))==32*30*n
assert len(load('prb'))==106*30*n
assert len(load("srs_state")) == 48*n
for run in {r['run'] for r in acc}:
 d=Path('runs')/run;log=(d/'mac.log').read_text()
 conf=json.loads((d/'scenario.json').read_text())
 assert len(json.loads((d/'windows.json').read_text()))>=6
 assert 'Received NGSetupResponse' in log and 'MGSTAT ' in log
 if run.startswith('p-'):
  assert log.count('trained size model:')>=conf['n']*3 and 'learner ready' in log
 else:
  assert all(x in log for x in ('proportional_fair','freqsel_dp','freqsel_refined'))
  assert len((d/'srs_first.log').read_text().splitlines())>=32
for p in [*Path('.').glob('*.md'),*Path('reports').glob('*.md')]:
 for link in re.findall(r'\]\(([^)]+)\)',p.read_text()):
  if not link.startswith('http'):assert (p.parent/link.split('#')[0]).exists(),(p,link)
for e in ['png','pdf']:
 files=list(Path('figures').glob('*/*.'+e));assert len(files)==19
 for f in files:
  assert f.stat().st_size>5000 and f.read_bytes().startswith(b'%PDF-' if e=='pdf' else b'\x89PNG')
for p in Path('runs').rglob('*'):
 if p.is_file():assert not re.search(rb'(?i)(password|imsi|supi|secret|private key|github_pat_|ghp_|/home/|/mnt/c/)',p.read_bytes()),p
print('PASS',len(acc),'policy/seed rows,',len(sets),'settings,',n,'replications, 19 PNG + PDF pairs')
