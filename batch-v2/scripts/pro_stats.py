from freq_stats import *
def tod(v):
 h,m,s=v.split(':');return 3600*int(h)+60*int(m)+float(s)
def analyze(d):
 c,log,ids,counters=meta(d)
 n,rep=c['n'],c['rep']
 sch=read(d/'windows.json')
 assert len(sch)==11
 server={}
 for l in (d/'server.log').read_text().splitlines()[1:]:
  i,port,ar,begin,finish,ln,resp,h=l.split()
  server[int(port)]=(int(i),float(ar),float(begin),float(finish),int(ln),int(resp),h)
 events=(d/'events').read_text().splitlines()
 controls={};g=[];u=[];ls=[];skew=[]
 for l in events:
  x=l.split()
  if not x:continue
  if x[0]=='C':controls[int(x[3])]=(float(x[1]),int(x[4]),int(x[5]),int(x[6]))
  elif x[0]=='G':g.append((float(x[1]),ids[x[2]],int(x[6]),int(x[8]),int(x[3])*20+int(x[4])))
  elif x[0]=='U':u.append((float(x[1]),ids[x[2]],int(x[3]),int(x[4]),int(x[5])))
  elif x[0]=='L':ls.append((float(x[1]),ids[x[2]],int(x[3])))
  elif x[0]=='A':skew.append(int(x[5])-20480)
 g=np.array(g);u=np.array(u).reshape((-1,5))
 totals=[];packets=[];per=[];sizes=[];status=[]
 for w in sch:
  mode=w['mode'];alg=w['alg'];pre=w['warm'];qty=w['count'];ct,pred,tw,k=controls[w['seq']]
  prefix=w['prefix'];raw=(d/(prefix+'.log')).read_text()
  head=dict(mode=mode,ues=n,rep=rep,seed=c['seed'],policy=alg)
  try:
   assert w['eligible'] and ct<w['epoch'] and pred==(-1 if alg=='PF' else {'rr':0,'periodic':1,'edge':2}[mode]),'learner or predictor'
   assert alg=='PF' or alg==str(tw)+str(k)
   assert (d/(prefix+'.err')).stat().st_size==0,'traffic process error'
   data=[]
   if mode=='rr':
    assert raw.count(f'{pre+qty} packets transmitted')==n
    for i,stamp,seq,ms in re.findall(r'^(\d+) \[([\d.]+)\] \d+ bytes from .*?icmp_seq=(\d+) .*?time=([\d.]+) ms',raw,re.M):
     j=int(seq)-1-pre
     if 0<=j<qty:data.append((int(i),j,float(stamp)-float(ms)*.001,float(ms),0,0.,0.,float(ms),300))
   elif mode=='periodic':
    sent=(d/(prefix+'-send.log')).read_text()
    assert sent.count(' ON flow>')==n and sent.count(' STOP')==n
    for i,r,seq,s in re.findall(r'^(\d+) ([\d.:]+) RECV .*?seq>(\d+).*?sent>([\d.:]+) size>300',raw,re.M):
     j=int(seq)-pre
     if 0<=j<qty:
      dur=((tod(r)-tod(s))%86400)*1e3
      tx=w['epoch']+(tod(s)-w['epoch']%86400+43200)%86400-43200
      data.append((int(i),j,tx,dur,0,0.,0.,dur,300))
   else:
    assert len(raw.splitlines())==n*(pre+qty)
    for line in raw.splitlines():
     i,j,port,length,dl,ts,end,bs,h=line.split()
     j=int(j)-pre
     if j<0 or float(end)<0:continue
     ii,ar,begin,finish,payload,resp,he=server[int(port)]
     assert (ii,payload,resp,he)==(int(i),int(dl),int(bs),h) and resp==1536
     dur=1000*(float(end)-float(ts));compute=1000*(finish-begin);queue=1000*(begin-ar)
     data.append((ii,j,float(ts),dur,int(length),compute,queue,dur-compute-queue,payload))
    assert len(set(x[4] for x in data))==51,'incomplete size grid'
   assert len(set((x[0],x[1]) for x in data))==len(data) and len(set(x[0] for x in data))==n,'UE participation'
   data.sort();z=np.array(data)
   a=min(z[:,2]);b=max(z[:,2]+z[:,3]/1000)
   if mode=='periodic':b=a+qty/97
   assert max(z[:,3])<3000 and min(z[:,7])>=0
   if pred>=0:
    states={i:v for t,i,v in ls if ct<=t<a}
    assert len(states)==n and set(states.values())=={1} and not any(a<=t<=b and v!=1 for t,i,v in ls),'learner not stable'
   q=counters(a,b);assert q['fail']==0,'UL Failure or RLF'
   gg=g[(g[:,0]>=a)&(g[:,0]<b)];uu=u[(u[:,0]>=a)&(u[:,0]<b)]
   empty=uu[(uu[:,2]==1)&(uu[:,3]==0)]
   grant=int(sum(gg[:,3]))
   assert (grant>0)==(alg!='PF'),'request flag mismatch'
   assert len(set(gg[:,1]))==n,'grant coverage'
   assert pred<0 or len(set(gg[gg[:,3]==1,1]))==n,'missing proactive grant'
   jit=[];user=[]
   for i in range(n):
    zi=z[z[:,0]==i];gi=gg[gg[:,1]==i];dt=zi[:,3];ji=abs(np.diff(dt));jit.extend(ji)
    user.append(dict(**head,ue=i,samples=len(zi),avg_ms=dt.mean(),p50_ms=np.median(dt),p95_ms=np.percentile(dt,95),grant_new=len(gi),proactive=int(sum(gi[:,3])),empty=len(empty[empty[:,1]==i]),prbs=int(sum(gi[:,2]))))
   per+=user
   for i,j,t,dur,words,compute,queue,net,dl in data:packets.append(dict(**head,ue=i,seq=j,word_count=words,latency_ms=dur,compute_ms=compute,server_queue_ms=queue,network_ms=net,dl_or_periodic_bytes=dl))
   if mode=='edge':
    for num in range(50,101):
     zz=z[z[:,4]==num]
     sizes.append(dict(**head,words=num,avg_ms=zz[:,3].mean(),compute_ms=zz[:,5].mean(),queue_ms=zz[:,6].mean(),network_ms=zz[:,7].mean(),dl_bytes=zz[:,8].mean(),samples=len(zz)))
   dur=b-a
   totals.append(dict(**head,start=a,end=b,delivered=len(data),sent=n*qty,pdr=100*len(data)/(n*qty),mean_ms=z[:,3].mean(),p50_ms=np.median(z[:,3]),p95_ms=np.percentile(z[:,3],95),p99_ms=np.percentile(z[:,3],99),jitter_ms=np.mean(jit),compute_ms=z[:,5].mean(),queue_ms=z[:,6].mean(),network_ms=z[:,7].mean(),goodput_mbps=len(data)*(1536 if mode=='edge' else 300)*8e-6/dur,grants=len(gg),flagged=grant,empty=len(empty),flagged_prbs=int(gg[gg[:,3]==1,2].sum()),empty_prbs=int(sum(empty[:,4])),grant_s=grant/dur,slot_pct=100*len(gg)/(600*dur*n),prb_pct=100*q['used']/(q['mac_s']*106*600),late_pct=100*q['late']/(2000*q['mac_s']),ready=int(alg!='PF')*n,shared_slot_pct=100*np.mean(np.unique(gg[:,4],return_counts=True)[1]>1)))
   status.append(dict(**head,status='SUCCESS',detail=''))
  except Exception as e:
   status.append(dict(**head,status='FAILED',detail=str(e)))
   print(d.name,prefix,'failed',type(e).__name__,e,flush=True)
 for r in totals:
  ref=next((x for x in totals if x['mode']==r['mode'] and x['policy']=='PF'),None)
  for metric in ('p50_ms','mean_ms'):
   r[metric+'_gain_pct']=100*(1-r[metric]/ref[metric]) if ref else ''
 for key,rows in dict(proactive=totals,packets=packets,sizes=sizes,pro_ue=per,check=status).items():save(d/(key+'.csv'),rows)
 print(d.name,'valid',len(totals),'wrapped ages',len(skew),sorted(set(skew))[:8],flush=True)
 if len(totals)==11:(d/'PASS').touch()
if __name__=='__main__':
 for d in sorted(Path('raw_data').glob('p-*')):
  if (d/'CAPTURED').exists():
   try:analyze(d)
   except Exception:
    import traceback;traceback.print_exc()
