from common import *
import random,hashlib,threading
def toggle(out,ids,seq,w):
 a=w['alg'];p=w['kind']
 pred=-1 if a in 'AC' else dict(rr=0,edge=2).get(p,1)
 pol=dict(A=0,B=0,C=3,D=3,E=4)[a]
 mode=w.get('mode',0)
 if mode:
  with (E/'assist/state').open('wb') as f:f.truncate(32*512*64)
 tw,k=map(int,w.get('tw','12'))
 fields=[seq,pred,tw,k,pol,w['rb'],mode,w.get('history',0),w.get('risk',100000 if a=='E' else 0),w.get('scale',1),w.get('lag',1),w.get('quant',.5),len(ids)]
 for i,rnti in enumerate(ids):
  fields.extend([rnti,50 if p=='xr' and i%2 else w['db'],.95 if p=='xr' and i%2 else .98])
 w.update(seq=seq,control=fields)
 tmp=E/'control.tmp';tmp.write_text(' '.join(map(str,fields))+'\n');tmp.replace(E/'control')
def execute(name,n,rep,plan):
 out=directory(name)
 if not out:return
 save(out/'plan.json',plan)
 with network(n,'pro',rep,out) as ips:
  monitor=sp.Popen(['docker','exec','mg-gnb','python3','-u','-c',"""import time,os
while True:
 s=open('/proc/1/stat').read().split()
 print(time.time(),(int(s[13])+int(s[14]))/os.sysconf('SC_CLK_TCK'),int(s[23])*4096)
 time.sleep(.1)"""],stdout=(out/'cpu').open('w'),stderr=(out/'cpu.err').open('w'))
  log=cmd('docker','logs','mg-gnb')
  ids={int(i):int(r,16) for r,i in re.findall(r'RNTI 0x([a-fA-F0-9]+) mapped to UE (\d+)',log)}
  ids=[ids[i] for i in range(n)]
  (out/'command.txt').write_text('python3 scripts/run.py '+' '.join(sys.argv[1:])+'\n')
  for host in ['mg-gnb','mg-ext-dn']:
   for script in ('workloads','sets'):
    if Path('scripts/'+script+'.py').exists():cmd('docker','cp','scripts/'+script+'.py',host+':/tmp/'+script+'.py')
  server=None;addr=','.join(ips);done=[]
  try:
   for seq,w in enumerate(plan,1):
    p=w['kind'];key=w['key'];print(time.strftime('%H:%M:%S'),name,key,flush=True)
    if p=='edge' and not server:
     server=sp.Popen(['docker','run','--rm','--network','container:mg-gnb','--name','mg-v3-edge','--cpuset-cpus','0-5','-v',str(B/'model')+':/model:ro','-v',str(B/'scripts')+':/code:ro','-e','PYTHONPATH=/model/lib','-e','OPENBLAS_NUM_THREADS=1','mg-local:ran','python3','/code/edge.py',addr],stdout=(out/'server.log').open('w'),stderr=(out/'server.err').open('w'))
     for _ in range(200):
      if 'READY' in (out/'server.log').read_text():break
      time.sleep(.1)
     else:raise RuntimeError('model load')
    toggle(out,ids,seq,w)
    warm,qty=w['warm'],w['qty'];seed=46000+rep
    t=time.time()+(.42 if p!='ai' else 1.25)
    w.update(t=t,seed=seed,ids=ids)
    def work(host,m,suffix):
     args=['docker','exec',host,'python3','/tmp/workloads.py',m,addr,str(t),str(warm+qty),str(seed),str(seq%20)]
     if p in ('xr','ai','cap'):
      args=['docker','exec',host,'python3','/tmp/sets.py',m,addr,json.dumps(w)]
      if p=='ai' and m=='tx':
       args=['docker','run','--rm','--network','container:mg-gnb','--cpuset-cpus','0-5','-v',str(B/'model')+':/model:ro','-v',str(B/'scripts')+':/code:ro','-v',str(E/'assist')+':/assist','-e','PYTHONPATH=/model/lib','-e','OPENBLAS_NUM_THREADS=1','mg-local:ran','python3','/code/sets.py',m,addr,json.dumps(w)]
     return sp.Popen(args,stdout=(out/(key+suffix+'.log')).open('w'),stderr=(out/(key+suffix+'.err')).open('w'))
    if p in ('rr','edge'):check(work('mg-ext-dn',p,''),60)
    else:
     rx=work('mg-ext-dn','rx','');tx=work('mg-gnb','tx','-send');check(tx,35);check(rx,35)
    time.sleep(.11)
    w['finish']=time.time()
    done.append(w);save(out/'windows.json',done)
    if not (out/(key+'.log')).stat().st_size:raise RuntimeError('no receive log')
    if (out/(key+'.err')).stat().st_size:raise RuntimeError('traffic error')
    if w.get('flush'):
     toggle(out,ids,-1000-seq,dict(kind='cap',alg='A',db=50,rb=106))
     time.sleep(.21)
     until=time.time()+12
     while True:
      with (E/'events').open('rb') as log:
       log.seek(max(0,os.fstat(log.fileno()).st_size-300000))
       recent=log.read().decode(errors='ignore')
      if not any(float(t)>time.time()-.17 and int(q)>100 for t,q in re.findall(r'^R ([0-9.]+) [0-9a-f]+ \d+ \d+ 1 (\d+) ',recent,re.M)):break
      if time.time()>until:raise RuntimeError('backlog did not drain')
      time.sleep(.15)
     w['drained']=time.time();save(out/'windows.json',done)
    if w.get('drain'):time.sleep(w['drain'])
  finally:
   if server and server.poll()==None:
    cmd('docker','stop','-t','1','mg-v3-edge');server.wait(timeout=8)
 assert len(done)==len(plan)
 ev=(out/'events').read_text()
 sections={int(z.split(None,3)[2]):z for z in ev.split('\nC ')[1:]}
 for w in plan:
  segment=sections[w['seq']]
  assert '\nH ' in segment and ('\nM ' in segment or w['alg'] in 'AB'),w['key']
 (out/'PASS').touch()
if __name__=='__main__':
 from matrix import build
 task,n,rep=sys.argv[1:4];n=int(n);rep=int(rep)
 for attempt in range(3):
  try:execute(f'{task}-{n}-{rep}',n,rep,build(task,n,rep));break
  except Exception:
   traceback.print_exc()
   if attempt==2:raise
   time.sleep(1)
