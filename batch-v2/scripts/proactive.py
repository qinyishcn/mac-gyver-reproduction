from common import *
n,rep=map(int,sys.argv[1:3])
out=directory(f'p-{n}-{rep}')
if not out:sys.exit()
with network(n,'pro',rep,out) as ips:
 for host in ['mg-gnb','mg-ext-dn']:cmd('docker','cp',str(B/'scripts/workloads.py'),host+':/tmp/work.py')
 server=None
 addr=','.join(ips)
 try:
  sched=[];ix=0
  for mode,variants in [('rr',['PF','01','12']),('periodic',['PF','01','11','12']),('edge',['PF','21','01','12'])]:
   if mode=='edge':
    server=sp.Popen(['docker','run','--rm','--network','container:mg-gnb','--name','mg-v2-edge','--cpuset-cpus','0-5','-v',str(B/'model')+':/model:ro','-v',str(B/'scripts')+':/code:ro','-e','PYTHONPATH=/model/lib','-e','OPENBLAS_NUM_THREADS=1','mg-local:ran','python3','/code/edge.py',addr],stdout=(out/'server.log').open('w'),stderr=(out/'server.err').open('w'))
    for _ in range(200):
     if 'READY' in (out/'server.log').read_text():break
     time.sleep(.1)
    else:raise RuntimeError('model load')
   z=rep%len(variants)
   for alg in variants[z:]+variants[:z]:
    ix+=1
    pred=-1 if alg=='PF' else {'rr':0,'periodic':1,'edge':2}[mode]
    tw,k=(0,1) if alg=='PF' else map(int,alg)
    control(ix,pred,tw,k,0)
    time.sleep(.12)
    warm,count={'rr':(55,100),'periodic':(97,194),'edge':(102,51)}[mode]
    for attempt in range(2):
     code=ix+attempt*11
     prefix=f'{mode}-{alg}-{attempt}'
     def work(host,m,suf):
      return sp.Popen(['docker','exec',host,'python3','/tmp/work.py',m,addr,str(a),str(warm+count),str(46000+rep),str(code)],stdout=(out/(prefix+suf+'.log')).open('w'),stderr=(out/(prefix+suf+'.err')).open('w'))
     a=time.time()+.42
     if mode=='periodic':
      rx=work('mg-ext-dn','rx','');tx=work('mg-gnb','tx','-send');check(tx,12);check(rx,10)
     else:check(work('mg-ext-dn',mode,''),40)
     time.sleep(.09)
     ev=(E/'events').read_text().split('\nC ')[-1]
     ready={x[1]:float(x[0]) for x in re.findall(r'^L ([\d.]+) (\w+) 1$',ev,re.M)}
     pre=a+warm*dict(rr=.053,periodic=1/97,edge=.045)[mode]
     ok=pred<0 or (len(ready)==n and max(ready.values())<=pre)
     print(out.name,prefix,'ready:',len(ready),'ok:',ok,flush=True)
     if ok:break
    sched.append(dict(mode=mode,alg=alg,prefix=prefix,seq=ix,code=code,warm=warm,count=count,epoch=a,pre=pre,ready=ready,eligible=ok,traffic_seed=46000+rep))
    save(out/'windows.json',sched)
 finally:
  if server is not None and server.poll() is None:
   cmd('docker','stop','-t','1','mg-v2-edge');server.wait(timeout=8)
assert len(sched)==11
(out/'CAPTURED').touch()

