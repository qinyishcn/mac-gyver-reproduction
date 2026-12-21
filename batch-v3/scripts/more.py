def extend(task,n,rep,add):
 import json
 def heat():add('prime','cap',420,60,50,algs='A',bytes=min(10000,round(33000/n)),flush=True)
 if task in ('xr','sweep','stress','ablate'):
  v=json.load(open('configs/scale.json'))['vr_bytes']
  heat()
  if task=='xr':
   # Fixed per-user rate across the UE sweep. 8 UEs at 80% capacity.
   add('xr80','xr',72,144,10,bytes=round(.8*v),flush=True)
   if n==8:
    for pct in (40,60,100,120):
     add(f'xr{pct}','xr',72,144,10,bytes=round(v*pct/100),flush=True)
  elif task=='sweep':
   for rb in (106,100,80,60,50,40,30,20,10):
    add(f'rb{rb}','xr',48,96,10,rb=rb,bytes=round(.6*v),flush=True)
  elif task=='stress':add('xrPaper','xr',36,60,10,bytes=46875,flush=True)
  else:
   def ab(key,**kwargs):add(key,'xr',60,120,10,bytes=round(.6*v),algs='E',flush=True,**kwargs)
   for m in [(i+rep)%6 for i in range(6)]:ab(f'u{m}',mode=m)
   for risk in [0,10000,1000000]:ab(f'lambda{risk}',risk=risk)
   ab('history',history=1)
   for s in (1000000,10000000):
    add('unit'+str(s),'xr',60,120,10,bytes=round(.6*v),algs='CDE',scale=s,flush=True,risk=0)
   for tw in ('01','11','12','21'):add('tw'+tw,'periodic',97,194,10,algs='BDE',tw=tw)
 elif task in ('ai','extra'):
  heat()
  def burst(key,kb=10,db=20,**kwargs):add(key,'ai',36,51,db,bytes=kb*1000,flush=True,**kwargs)
  if task=='ai':burst('ai10')
  else:
   for kb in (2,5,20,40):burst('ai'+str(kb),kb)
   for db in (10,30,50):burst('db'+str(db),db=db)
   for e in (0,1,2,5):burst('err'+str(e),mode=3,error=e,algs='E')
 else:raise ValueError(task)
