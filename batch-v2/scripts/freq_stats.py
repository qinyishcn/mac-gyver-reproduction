import numpy as np,os,math,re,sys,json,csv,bisect,collections
from pathlib import Path
def save(p,rows):
 if len(rows):
  with p.open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def read(p):return json.loads(p.read_text())
def track(i,T=2000):
 rng=(0xA5C3D700^(2654435761*(i+1)))&0xffffffff
 ts=[];t=0
 while len(ts)<64 and t<T:
  ts.append(t)
  rng^=(rng<<13)&0xffffffff;rng^=rng>>17;rng^=(rng<<5)&0xffffffff
  u=((rng&0xffffff)+1)/16777218.
  if len(ts)%2==1:t+=30*(1-u*(1-0.1**.8))**(-1/.8)
  else:t+=min(600,max(5,-60*math.log(u)))
 return ts
def meta(d):
 c=read(d/'scenario.json');n=c['n']
 log=(d/'gnb.log').read_text(errors='replace')
 assert (d/'stopped').exists() and 'Received NGSetupResponse' in log and (d/'routes.log').read_text().count('dev oaitun_ue')==n,d
 ids={r:int(i) for r,i in re.findall(r'RNTI 0x([a-f0-9]+) mapped to UE (\d+)',log)}
 assert len(set(ids.values()))==n,(d,len(ids))
 matches=list(re.finditer(r'MGSTAT (\d+\.\d+(?: \d+){8})',log))
 stats=np.array([m[1].split() for m in matches],float)
 def counters(a,b):
  i,j=np.searchsorted(stats[:,0],a+.012),np.searchsorted(stats[:,0],b-.012)-1
  assert max(abs(stats[i,0]-a),abs(stats[j,0]-b))<.24,(a,b,stats[-1,0])
  frag=log[matches[i].start():matches[j].start()]
  dif=stats[j]-stats[i]
  return dict(fixed=int(dif[4]),refined=int(dif[5]),late=frag.count('freeze: slot'),fail=frag.count('Detected UL Failure')+frag.count('RLF detected'),mac_s=float(dif[0]),used=int(dif[7]))
 return c,log,ids,counters
def freq(d):
 c,log,ids,counters=meta(d)
 sch=read(d/'windows.json');profile=c['profile'];rep=c['rep']
 hdr=dict(profile=profile,rep=rep,seed=c['seed']);pols=['PF','Fixed','Refined']
 st=[x['start'] for x in sch];en=[x['end'] for x in sch]
 rx=np.loadtxt(d/'recv.log',usecols=(0,1));times=rx[:,0]
 assert len(sch)==(18 if profile=='levy' else 6)
 seq=int((d/'send.log').read_text().split()[0])
 assert seq==round((4+len(sch)*4+.1)*234+.4999)
 regs={};gr=[];ss=collections.defaultdict(list)
 for l in (d/'events').open():
  if l[0]=='C':
   x=l.split();regs[int(x[3])]=(float(x[1]),x[-1]);continue
  if l[0] not in 'GS':continue
  t=float(l.split(' ',2)[1])
  if t<st[0]-.25 or t>=en[-1]:continue
  if l[0]=='G':
   v=l.split();gr.append([t,ids[v[2]],int(v[5]),int(v[6]),int(v[7]),float(v[9])])
  else:
   _,_,r,offset,vec=l.split(' ',4)
   ss[ids[r]].append((t,np.fromstring(vec,sep=' ')))
 gr=np.array(gr);sl=[];samples=[];mcs=[];paths=[];per=[];tot=[];rb=[];detail=[]
 tracks=[track(i) for i in range(32)]
 if profile=='levy':
  first={int(i):float(t) for i,t in re.findall(r'\[WARP\] ue=(\d+) epochs=\d+ first: pause 0-(\d+)s',log)}
  assert len(first)==32 and all(abs(first[i]-tracks[i][1])<=.501 for i in first)
  for i in range(32):
   tmax=gr[-1,5];dist=0
   for j,u in enumerate(tracks[i]):
    if u>tmax:break
    v=min(tmax,tracks[i][j+1])
    paths.append(dict(**hdr,ue=i,start_s=u,end_s=v,speed_kmh=5*(j%2),start_m=dist,end_m=dist+(v-u)*5*(j%2)/3.6))
    dist+=(v-u)*5*(j%2)/3.6
 for i in range(32):
  assert len(ss[i])>2,(d,i)
  ts=np.array([t for t,_ in ss[i]])
  mat=np.array([x for _,x in ss[i]])
  mat-=mat.mean(axis=1,keepdims=True)
  corr=(mat[:-1]*mat[1:]).sum(1)/np.maximum(1,np.linalg.norm(mat[1:],axis=1)*np.linalg.norm(mat[:-1],axis=1))
  for j in range(1,len(ts)):
   if .045<ts[j]-ts[j-1]<.115:
    samples.append([ts[j],i,corr[j-1],np.std(ss[i][j][1])/max(1,np.mean(ss[i][j][1]))])
 samples=np.array(samples)
 for p,pol in enumerate(pols):
  flags=[x for x in sch if x['pol']==p]
  nsec=0;cnt=np.zeros(32);parts=[];srs=[];diff=collections.Counter()
  for x in flags:
   a,b=x['start'],x['end'];at,actual=regs[x['seq']]
   assert at<a and actual==['proportional_fair','freqsel_dp','freqsel_refined'][p]
   k=counters(a,b)
   assert k['fail']==0 and (k['fixed']>0)==(p==1) and (k['refined']>0)==(p==2),(d,p,k)
   h=np.bincount(rx[(times>=a)&(times<b),1].astype(int),minlength=32)
   diff.update(k);cnt+=h;nsec+=b-a
   parts.append(gr[(gr[:,0]>=a)&(gr[:,0]<b)])
   srs.append(samples[(samples[:,0]>=a)&(samples[:,0]<b)])
   detail.append(dict(**hdr,policy=pol,seq=x['seq'],start=a,end=b,mbps=h.sum()*.008/(b-a),active=int(sum(h>0)),**k))
  assert min(cnt)>0,(d,p,cnt)
  z=np.vstack(parts);m=np.vstack(srs)
  loads=np.zeros(107)
  np.add.at(loads,z[:,2].astype(int),1);np.add.at(loads,(z[:,2]+z[:,3]).astype(int),-1)
  allocated=loads.cumsum()[:-1]
  assert allocated.sum()==z[:,3].sum()
  head=dict(**hdr,policy=pol)
  for j,v in enumerate(allocated):rb.append(dict(**head,prb=j,new_grants=int(v),share_pct=100*v/allocated.sum()))
  for i in range(32):
   sub=m[m[:,1]==i];gz=z[z[:,1]==i];assert len(sub)>0 and len(gz)>0
   per.append(dict(**head,ue=i,hz=c['hz'][i],ul_mbps=cnt[i]*.008/nsec,grants=len(gz),prbs=int(gz[:,3].sum()),mcs=gz[:,4].mean(),srs_corr=sub[:,2].mean(),srs_cv=sub[:,3].mean()))
   if profile=='levy':
    state=(np.searchsorted(tracks[i],gz[:,5],side='right')-1)%2
    for j in [0,1]:
     for k,v in enumerate(np.bincount(gz[state==j,4].astype(int))):
      if v:mcs.append(dict(**head,ue=i,moving=j,mcs=k,grants=v))
  tot.append(dict(**head,ul_mbps=cnt.sum()*.008/nsec,jain=cnt.sum()**2/(32*sum(cnt**2)),active=int(sum(cnt>0)),srs_corr=m[:,2].mean(),srs_cv=m[:,3].mean(),srs_pairs=len(m),grant_rate=len(z)/nsec,prb_pct=100*diff['used']/(diff['mac_s']*106*600),late_pct=100*diff['late']/(2000*diff['mac_s']),attempts=diff['fixed']+diff['refined'],seconds=nsec))
 for r in tot:r['gain_pct']=100*(r['ul_mbps']/tot[0]['ul_mbps']-1)
 for key,rows in dict(frequency=tot,ue=per,windows=detail,prb=rb,tracks=paths,mcs=mcs).items():save(d/(key+'.csv'),rows)
 print(d.name,[(r['policy'],round(r['ul_mbps'],3),round(r['srs_corr'],3)) for r in tot],flush=True)
 (d/'PASS').touch()
if __name__=='__main__':
 for d in sorted(Path('raw_data').glob('f-*')):
  if (d/'CAPTURED').is_file():
   try:freq(d)
   except Exception:
    import traceback;traceback.print_exc()
