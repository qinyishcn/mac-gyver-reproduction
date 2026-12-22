import sys,time,os,random,subprocess as sp,signal,socket,threading,hashlib
import builtins, threading
stdout_lock=threading.Lock()
def print(*args,**kw):
 with stdout_lock:builtins.print(*args,**kw)
from pathlib import Path
mode,addresses,t0,count,seed,code=sys.argv[1:]
ips=addresses.split(',');a=float(t0);num=int(count);seed=int(seed);code=int(code)
def wait(t):time.sleep(max(0,t-time.time()))
def req(i,ip):
 wait(a+.053*i/len(ips))
 proc=sp.Popen(['ping','-n','-D','-W','1','-s','300','-i','.053','-c',str(num),ip],stdout=sp.PIPE,text=True)
 for l in proc.stdout:print(i,l.rstrip(),flush=True)
 assert proc.wait()==0
words='river mountain forest island garden autumn cloud distant yellow morning harbor planet network memory ocean water market school tree stone castle animal office bridge sunlight village quiet music train blue flower coffee window table travel silver home patient human station science red green model book paper answer data traffic student orange sunset city earth summer public worker apple museum history'.split()
def edge(i,ip):
 rng=random.Random(seed*101+i)
 sizes=list(range(50,101))
 seq=[]
 while len(seq)<num:rng.shuffle(sizes);seq+=sizes
 for j,k in enumerate(seq[:num]):
  text=' '.join(rng.choices(words,k=k)).encode()
  with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
   port=11000+(code-9)*9000+i*num+j if code>=9 else 11000+code*1800+i*170+j
   s.bind(('10.72.0.135',port));s.settimeout(.23)
   wait(a+.045*(j+i/len(ips)))
   start=time.time();s.sendto(text,(ip,5500))
   try:
    data,peer=s.recvfrom(4096);end=time.time()
    assert peer[0]==ip and len(data)==1536
    print(i,j,port,k,len(text),start,end,len(data),hashlib.sha256(data).hexdigest()[:16],flush=True)
   except socket.timeout:print(i,j,port,k,len(text),start,-1,0,'lost',flush=True)
def mgen(i,ip):
 rx=mode=='rx';port=5900+i
 path=Path(f'/tmp/batch-{code}-{i}')
 spec=f'LISTEN UDP {port}' if rx else f'0.0 ON {i+1} UDP DST 10.72.0.135/{port} PERIODIC [97 300]'
 path.write_text(spec+'\n')
 env=dict(os.environ,TZ='UTC')
 if not rx:env.update(MGEN_BIND_IP=ip,LD_PRELOAD='/opt/libmgen_bind.so')
 if not rx:wait(a+.010*i/len(ips))
 proc=sp.Popen(['mgen','ipv4','input',str(path),'output',str(path)+'.out'],env=env,stdout=sp.DEVNULL,stderr=sp.DEVNULL)
 wait(a+num/97+(.38 if rx else .038))
 proc.send_signal(signal.SIGINT);proc.wait(timeout=3)
 for l in Path(str(path)+'.out').read_text().splitlines():print(i,l)
threads=[threading.Thread(target={'rr':req,'edge':edge}.get(mode,mgen),args=(i,ip)) for i,ip in enumerate(ips)]
for t in threads:t.start()
for t in threads:t.join()
