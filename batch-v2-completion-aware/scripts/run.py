from common import *
import math,argparse
cfg=json.loads(Path('config/design.json').read_text())
p=argparse.ArgumentParser()
p.add_argument('phase',choices=['pilot','formal','smoke'])
p.add_argument('--ue',type=int)
p.add_argument('--rep',type=int)
p.add_argument('--trigger',choices=['reactive','auguste'])
p.add_argument('--scheduler',choices=['pf','completion_aware'])
a=p.parse_args()
def run(n,rep):
 label=f'{a.phase}-{n}-{rep}'
 if a.trigger or a.scheduler:
  assert a.phase=='smoke'
  label+=f'-{a.trigger}-{a.scheduler}'
 out=directory(label)
 if not out:return
 windows=[]
 with network(n,'pro',rep,out) as ips:
  (out/'command.txt').write_text('python3 '+shlex.join(sys.argv)+'\n')
  for host in ['mg-gnb','mg-ext-dn']:cmd('docker','cp',str(B/'scripts/workloads.py'),host+':/tmp/work.py')
  server=None
  addr=','.join(ips)
  try:
   for mi,mode in enumerate(['rr','periodic','edge']):
    if mode=='edge':
     server=sp.Popen(['docker','run','--rm','--network','container:mg-gnb','--name','ca-check-edge','--cpuset-cpus','0-5','-v',str(B/'model')+':/model:ro','-v',str(B/'scripts')+':/code:ro','-e','PYTHONPATH=/model/lib','-e','OPENBLAS_NUM_THREADS=1','mg-local:ran','python3','/code/edge.py',addr],stdout=(out/'server.log').open('w'),stderr=(out/'server.err').open('w'))
     for _ in range(250):
      if 'READY' in (out/'server.log').read_text():break
      time.sleep(.1)
     else:raise RuntimeError('model load')
    order=cfg['order'];z=(rep+mi)%4
    for ix,alg in enumerate(order[z:]+order[:z]):
     pro=alg in 'BD';ca=alg in 'CD'
     if a.trigger and pro!=(a.trigger=='auguste') or a.scheduler and ca!=(a.scheduler=='completion_aware'):continue
     code=1+4*mi+ix
     pred={'rr':0,'periodic':1,'edge':2}[mode] if pro else -1
     offset=(E/"events").stat().st_size
     control(code,pred,int(pro),1+int(pro),3*int(ca))
     time.sleep(.16)
     warm=cfg['warm'][mode]
     count=math.ceil(cfg['target_per_repeat']/n) if a.phase=='formal' else 51
     if mode=='edge':count=51*math.ceil(count/51)
     dt=cfg['period'][mode];seed=46000+rep
     prefix=f'{mode}-{alg}'
     def work(host,m,suf=''):
      return sp.Popen(['docker','exec',host,'python3','/tmp/work.py',m,addr,str(t0),str(warm+count),str(seed),str(code)],stdout=(out/(prefix+suf+'.log')).open('w'),stderr=(out/(prefix+suf+'.err')).open('w'))
     t0=time.time()+.55
     timeout=(warm+count)*dt+20
     if mode=='periodic':
      rx=work('mg-ext-dn','rx');tx=work('mg-gnb','tx','-send');check(tx,timeout);check(rx,10)
     else:check(work('mg-ext-dn',mode),timeout)
     time.sleep(cfg['drain_s'])
     with (E/'events').open() as f:
      f.seek(offset)
      ev=('\n'+f.read()).split('\nC ')[-1]
     assert ev.splitlines()[0].split()[2:4]==[str(code),str(pred)],ev[:100]
     ready={x[1]:float(x[0]) for x in re.findall(r'^L ([\d.]+) (\w+) 1$',ev,re.M)}
     pre=t0+dt*warm
     ok=not pro or len(ready)==n and max(ready.values())<=pre
     ints=ev.count('\nI ');dec=ev.count('\nX ')
     print(time.ctime(),label,prefix,'ready',len(ready),ok,'notices',ints,'segments',dec,flush=True)
     windows.append(dict(mode=mode,alg=alg,seq=code,warm=warm,count=count,epoch=t0,pre=pre,end=pre+count*dt,ready=ready,eligible=ok,traffic_seed=seed))
     save(out/'windows.json',windows)
     assert ints>0 and dec>0 and 'BAD ' not in ev,ev[-200:]
     assert not (out/(prefix+'.err')).stat().st_size
  finally:
   if server and server.poll() is None:
    cmd('docker','stop','-t','1','ca-check-edge');server.wait(timeout=10)
 if not (a.trigger or a.scheduler):assert len(windows)==12
 (out/'CAPTURED').touch()
 if a.phase!='smoke':sp.run(['python3','tests/check.py',str(out)],check=True)
 (out/'PASS').touch()
for rep in ([a.rep] if a.rep!=None else cfg['rep'] if a.phase=='formal' else [0]):
 for n in ([a.ue] if a.ue else cfg['ue'] if a.phase=='formal' else [1,10]):
  for attempt in range(3):
   if (B/'STOP').exists():sys.exit(2)
   try:run(n,rep);break
   except Exception:
    traceback.print_exc()
    if a.phase=='smoke':raise
    time.sleep(2)
  else:print('FAILED',n,rep,flush=True)
