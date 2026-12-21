from common import *
from matrix import build
cases=dict(base=[1,10,5,3,7,9],xr=[8,2,4,6,10,12,14],ai=[1,3,5,7,9,10],stress=[8],sweep=[8],ablate=[8],extra=[5])
tasks=sys.argv[1:] or list(cases)
jobs=[(s,n,r) for r in range(5) for j in range(7) for s in tasks for n in cases[s][j:j+1]]
if set(tasks)==set(cases):
 save('configs/plan.json',[dict(task=s,n=n,rep=r,plan=build(s,n,r)) for s,n,r in jobs])
for s,n,r in jobs:
 p=B/'raw_data'/f'{s}-{n}-{r}'
 if not (p/'PASS').is_file():
  if (B/'.pause').exists():break
  code=sp.call(['python3','scripts/run.py',s,str(n),str(r)])
  if code:print('FAILED',p.name,flush=True);continue
 if not (B/'experiments'/p.name/'windows.csv.gz').exists():
  sp.check_call([os.environ.get('PLOT_PY',str(B/'analysis/bin/python' if (B/'analysis/bin/python').exists() else B.parent/'plots/bin/python')),'scripts/process_results.py',p.name])
