"""Real UDP over oaitun. All times are CLOCK_REALTIME on the same host."""
import time,sys,os,random,mmap,struct,select,socket,json,math,hashlib,statistics,threading
role,ips,w=sys.argv[1:];ips=ips.split(',');w=json.loads(w);n=len(ips)
tx=role=='tx';ai=w['kind']=='ai'
t0=w['t'];dt=.06 if ai else 1/120
count=w['warm']+w['qty'];code=w['seq'];mode=w.get('mode',0);dst=('10.72.0.135',6100+code)
if mode:
 folder='/assist' if not tx or ai else '/oai-ran/mg-lab/assist'
 with open(folder+'/state','r+b') as f:state=mmap.mmap(f.fileno(),0)
fmt=struct.Struct('!HHHHIdd')
def wait(t):time.sleep(max(0,t-time.time()))
def size(i):return int(w['bytes'] if ai or w['kind']=='cap' or i%2==0 else round(w['bytes']*2/3))
def life(i):return .05 if w['kind']=='xr' and i%2 else .001*w['db']
print_lock=threading.Lock()
def sender(i):
 sk=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);sk.bind((ips[i],0))
 B=size(i);nc=max(2,math.ceil(B/1200));assert B//nc>=fmt.size
 rng=random.Random(w['seed']*101+i);words='island water tree morning station paper network river summer student winter technology mountain earth city'.split()
 rng2=random.Random(910*w['seed']+i)
 hist=[];scales=list(range(50,101));rng.shuffle(scales)
 for j in range(count):
  target=t0+dt*(j+i/n)
  k=scales[j%51];text=' '.join(rng.choices(words,k=k)).encode() if ai else b''
  wait(target);start=time.time()
  vec=embed(text) if ai else b'\0'
  digest=hashlib.sha256(vec).hexdigest()[:12] if ai else '-'
  body=(vec*((B//len(vec))+1))[:B];born=time.time();end=born+life(i)
  if mode:
   q=w.get('quant',.5)/1000;offset=(512*i+j)*64
   hist.append(born-target)
   # Only past execution samples and known periodicity. Noise sign fixed per paired seed.
   est=target+dt+statistics.mean(hist[-16:])+rng2.choice([-1,1])*w.get('error',0)*.001
   sd=statistics.pstdev(hist[-16:])*1000 if len(hist)>1 else 1.
   refresh=j%w.get('update',1)==0
   if refresh:hint=(round(est/q)*q,round(B/64)*64,max(.25,sd))
   struct.pack_into('4d',state,offset+8,hint[0] if mode!=5 else 0,hint[1] if mode in (2,3,4) else 0,hint[2] if mode in (3,4) else 0,B if mode>=4 else 0)
   struct.pack_into('d',state,offset,born)
  for h in range(nc):
   a=B*h//nc;b=B*(h+1)//nc
   pkt=fmt.pack(i,j,h,nc,B,born,end)+body[a+fmt.size:b]
   sk.sendto(pkt,dst)
  with print_lock:print(i,j,B,nc,target,start,born,end,time.time(),k if ai else 0,digest)
if tx:
 if ai:
  exec(open('/code/edge.py').read().split('def process')[0])
  assert len(embed(b'hello world'))==1536
 from concurrent.futures import ThreadPoolExecutor
 with ThreadPoolExecutor(n) as pool:list(pool.map(sender,range(n)))
else:
 sk=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
 sk.setsockopt(socket.SOL_SOCKET,socket.SO_RCVBUF,4194304)
 sk.bind(dst);sk.settimeout(.025)
 seen={};stop=t0+dt*count+w.get('tail',.35)
 while time.time()<stop:
  try:p,peer=sk.recvfrom(1500)
  except socket.timeout:continue
  now=time.time();i,j,h,nc,B,born,end=fmt.unpack_from(p)
  assert peer[0]==ips[i] and B==size(i) and j<count and h<nc
  s=seen.setdefault((i,j),{})
  if h in s:continue
  s[h]=len(p)
  if mode>=4:
   offset=(512*i+j)*64
   struct.pack_into('d',state,offset+56,now)
   struct.pack_into('d',state,offset+40,sum(s.values()))
   if len(s)==nc:struct.pack_into('d',state,offset+48,now)
  print(i,j,h,nc,len(p),born,now)
 print('END',time.time())
