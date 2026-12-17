import sys,time,os,socket,select,struct,random,subprocess as sp,threading
from pathlib import Path
def wait(t):time.sleep(max(0,t-time.time()))
def udp(ip,port):
 s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
 s.setsockopt(socket.SOL_SOCKET,socket.SO_RCVBUF,4194304)
 s.bind((ip,port));return s
mode=sys.argv[1]
ips=sys.argv[2].split(',')
a=float(sys.argv[3]);b=float(sys.argv[4]);dn="10.72.0.135"
if mode=='receive':
 s=udp(dn,5100);s.settimeout(.1)
 while time.time()<b+.25:
  try:d,src=s.recvfrom(2048)
  except socket.timeout:continue
  t=time.time();i,j,start=struct.unpack_from('!IId',d)
  assert src[0]==ips[i] and len(d)==1000
  print(f'{t:.6f} {i} {j} {start:.6f}')
elif mode=='send':
 socks=[udp(x,0) for x in ips];seq=0
 while True:
  t=a+seq/234
  if t>=b:break
  wait(t)
  for i,s in enumerate(socks):
   s.sendto(struct.pack('!IId',i,seq,time.time())+bytes(984),(dn,5100))
  seq+=1
 print(seq,len(socks),time.time())

