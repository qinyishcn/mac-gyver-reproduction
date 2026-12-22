"""Single-pass event correlation. No online process imports this module."""
import csv,sys,json,re,bisect,math,itertools,collections as co
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
cfg=json.loads((root/'config/design.json').read_text())
nan=float('nan')
def mean(v):return float(np.mean(v)) if len(v) else nan
def pct(x,n):return 100*x/n if n else nan
def stats(v,prefix):
 a=np.asarray([x for x in v if np.isfinite(x)],float)
 return dict(zip([prefix+'_'+s for s in ('mean','sd','p5','p50','p95','p99')],[mean(a),a.std() if len(a) else nan,*(np.percentile(a,[5,50,95,99]) if len(a) else [nan]*4)]))
def tod(s):
 h,m,t=s.split(':');return 3600*int(h)+60*int(m)+float(t)
def transact(d,w,n,server):
 mode=w['mode'];a=w['epoch'];warm=w['warm'];count=w['count']
 raw=(d/(mode+'-'+w['alg']+'.log')).read_text()
 result={}
 def add(i,j,key,tx,ms,words=0,compute=nan,queue=nan):
  result[i,key]=dict(ue=i,set_id=key,index=j,planned=int(warm<=j<warm+count),sent=tx,e2e_ms=ms,words=words,compute_ms=compute,queue_ms=queue)
 if mode=='rr':
  assert raw.count('packets transmitted')==n
  for i,t,s,ms in re.findall(r'^(\d+) \[([\d.]+)\] \d+ bytes from .*?icmp_seq=(\d+) .*?time=([\d.]+) ms',raw,re.M):
   add(int(i),int(s)-1,int(s),float(t)-float(ms)*.001,float(ms))
 elif mode=='periodic':
  for i,r,s,t in re.findall(r'^(\d+) ([\d.:]+) RECV .*?seq>(\d+).*?sent>([\d.:]+) size>300',raw,re.M):
   add(int(i),int(s),int(s),a+(tod(t)-a%86400+43200)%86400-43200,(tod(r)-tod(t))%86400*1000)
 else:
  for l in raw.splitlines():
   i,j,port,k,size,t,end,resp,h=l.split();p=int(port)
   compute=queue=ms=nan
   if p in server:
    idx,ar,start,fin,ln,out,hsh=server[p]
    compute=1000*(float(fin)-float(start));queue=1000*(float(start)-float(ar))
    assert i==idx and ln==size and out=='1536'
    if int(resp):
     assert hsh==h and resp==out
     ms=1000*(float(end)-float(t))
   add(int(i),int(j),p,float(t),ms,int(k),compute,queue)
  assert len(result)==n*(warm+count)
 return result
J='decision rnti dci target ca candidates demand dci_limit pf_rank ca_rank pf_plan ca_plan actual_rb kind set_id remaining_after_held pf_metric score budget_ms p0 pm z occasions future_rb mu_bytes var_bytes2 forecast pro normal held cap_rb eval_rb symbols eval_tbs Qm R dmrs bsr tier mcs layers'.split()
class Store:
 def __init__(self,d):self.d=d;self.stream={}
 def put(self,table,row):
  if table not in self.stream:
   f=(self.d/(table+'.csv')).open('w')
   w=csv.DictWriter(f,list(row));w.writeheader();self.stream[table]=f,w
  self.stream[table][1].writerow(row)
 def close(self):
  for f,w in self.stream.values():f.close()
def windows(d):
 seq=0;data=[]
 for l in (d/'events').open():
  if l.startswith('C '):
   if seq:yield seq,data
   seq=int(l.split()[3]);data=[]
  elif seq and l[0] in 'IJXHTFK?':data.append(l)
 if seq:yield seq,data

def analyze(d,store,s,w,lines,ids,server,log):
 n=s['n'];mode=w['mode'];alg=w['alg'];warm=w['warm'];rep=s['rep']
 lo,hi=w['pre'],w['end']
 head=dict(mode=mode,n=n,rep=rep,policy=alg)
 trans=transact(d,w,n,server)
 total=1536 if mode=='edge' else 300
 arrivals=co.defaultdict(list);flows={};grants=[];js=[];recent={};schedules={};slots={}
 pending={};flights=co.defaultdict(list);unknown=0;errors=0;airmiss=0
 for raw in lines:
  a=raw.split();ev=a[0];t=float(a[1])
  if ev=='K':slots[int(a[2]),round(t,6)]=int(a[3]);continue
  if ev=='I':
   if int(a[7]):continue
   i=int(a[3]);sid=int(a[5]);assert (i,sid) not in flows
   flows[i,sid]=dict(ue=i,set_id=sid,arrival=t,visible=float(a[2]),size=total,deadline=t+.001*cfg['ul_ms'],delivered=0,timely=0,rx=nan,gids=[],successful=[])
   arrivals[i].append((t,sid));continue
  r=int(a[2]);i=ids[r]
  if ev=='J':
   j=dict(zip(J,[float(v) if k in (0,16,17,18,19,20,21,26,24,25) else int(v) for k,v in enumerate(a[1:])]))
   j.update(ue=i,gid=0)
   js.append(j)
   if j['actual_rb']:schedules[r,j['target']]=j
  elif ev=='H':
   dc,target,pid,rd,rb,sy,mcs,tbs,pro=map(int,a[3:])
   gid=len(grants)+1
   j=schedules.pop((r,target),None)
   if j:j['gid']=gid
   g=dict(gid=gid,rnti=r,ue=i,grant=t,dci=dc,target=target,k2=(target-dc)%20480,pid=pid,round=rd,prb=rb,symbols=sy,mcs=mcs,tbs=tbs,pro=pro,normal=j['normal'] if j else -1,kind=j['kind'] if j else -1,decision=j['decision'] if j else nan,air=nan,uci=-1,feedback=nan,observed=-1,crc=-1,mac=-1,pad=-1,empty=0,effective=0,sets=[],forecast=j['forecast'] if j else 0)
   if not rd:flights[r,pid]=[]
   flights[r,pid].append(gid);g['chain']=flights[r,pid][:]
   grants.append(g);recent[r,target]=g;pending[r,target,pid]=g
  elif ev=='T':
   g=pending.get((r,int(a[3]),int(a[4])))
   if g:g.update(air=t,uci=int(a[5]))
   else:airmiss+=1
  elif ev=='F':
   slot,pid,ok,user,pad,empty,observed=map(int,a[3:])
   g=pending.get((r,slot,pid))
   if g:g.update(feedback=t,observed=observed,crc=ok,mac=user,pad=pad,empty=empty)
   else:errors+=1
  elif ev=='X':
   slot,sid,sn,so,length,delta,done,count=map(int,a[3:11])
   f=flows[i,sid];g=recent.get((r,slot))
   assert f['delivered']+delta==done and done<=total
   f['delivered']=done
   if t<=f['deadline']:f['timely']+=delta
   if not delta:continue
   if done==total:f['rx']=t
   if not g:errors+=1;continue
   if g['gid'] not in f['successful']:
    f['successful'].append(g['gid']);f['gids'].extend(g['chain']);g['sets'].append(sid)
   g['effective']+=delta
  elif ev=='?' and lo<=t<hi:unknown+=1
 def write(tab,row):store.put(tab,{**head,**row})
 sets=[];end=[];words=co.defaultdict(list);delays=co.defaultdict(list)
 for key,v in trans.items():
  if not v['planned']:continue
  if np.isfinite(v['e2e_ms']):end.append(v['e2e_ms'])
  write('transactions',v)
  if mode=='edge':words[v['words']].append((v['e2e_ms'],v['compute_ms'],v['queue_ms']))
 for key,f in flows.items():
  i,sid=key
  if not lo<=f['arrival']<hi:continue
  v=trans.get(key,{})
  gg=[grants[g-1] for g in f.pop('gids')];ok=f.pop('successful')
  f.update(rnti=next(r for r,vv in ids.items() if vv==i),remaining=total-f['delivered'],complete=int(f['delivered']==total),ontime=int(f['timely']==total),fraction=100*f['timely']/total,ul_ms=(f['rx']-f['arrival'])*1000,interface_ms=(f['visible']-f['arrival'])*1000,attempts=len(gg),successful=len(ok),grant_ids='|'.join(str(g['gid']) for g in gg),e2e_ms=v.get('e2e_ms',nan),words=v.get('words',0),compute_ms=v.get('compute_ms',nan),queue_ms=v.get('queue_ms',nan))
  f['expired']=1-f['ontime']
  f['wait_ms']=f['grant_air_ms']=f['tail_ms']=f['retry_ms']=nan
  if gg and f['complete']:
   gg.sort(key=lambda g:g['grant'])
   a=f['arrival'];b=max(gg[0]['grant'],a)
   c=gg[0]['air'];rx=f['rx']
   if b<=c<=rx:
    # Partition elapsed time. Only observed retry intervals are attributed.
    retry=0.;cursor=c
    for g in gg:
     if g['round'] and math.isfinite(g['air']):
      start=max(g['grant'],cursor);stop=min(rx,g['air'])
      retry+=max(0,stop-start);cursor=max(cursor,stop)
    f.update(wait_ms=(b-a)*1000,grant_air_ms=(c-b)*1000,tail_ms=(rx-c-retry)*1000,retry_ms=retry*1000)
  write('pdu_set_log',f);sets.append(f)
  if f['complete']:delays[f['words']].append(f['ul_ms'])
 for k,v in words.items():
  write('edge_size',dict(words=k,count=len(v),**stats([a[0] for a in v],'e2e'),**stats([a[1] for a in v],'compute'),**stats([a[2] for a in v],'queue'),**stats(delays[k],'ul')))
 groups=co.defaultdict(list);fresh=[];linear=[];different=[];shortage=[];conflict=[];ranks=[];ties=[];pd=[];sched=[];shadow_exact=[]
 for j in js:
  if not lo<=j['decision']<hi:continue
  j['delta']=j['pm']-j['p0'];j['gain_per_rb']=j['delta']/max(1,j['eval_rb'])
  j['linear_bytes']=min(156,12*j['symbols']-j['dmrs'])*j['Qm']*j['R']/10240*j['eval_rb']*j['layers']/8
  if j['eval_tbs']:linear.append(abs(j['linear_bytes']-j['eval_tbs']))
  if j['kind'] in [1,2]:pd.append(j['delta'])
  write('scheduler_log',j);sched.append(j)
  groups[j['decision'],j['dci'],j['target']].append(j)
 for cluster in groups.values():
  nc=len(cluster);x=cluster[0];fresh.append(nc)
  # Two allocator passes on the same VRB mask, with CCE commits disabled.
  diff=any(y['pf_plan']!=y['ca_plan'] for y in cluster)
  different.append(diff)
  shadow_exact.append(all(y['actual_rb']==y['ca_plan' if y['ca'] else 'pf_plan'] for y in cluster))
  if nc>1:
   ranks.append(any(y['pf_rank']!=y['ca_rank'] for y in cluster));ties.append(diff)
  shortage.append(x['demand']>106 or nc>x['dci_limit'])
  conflict.append(x['demand']>106)
 used=[];reasons=co.Counter();pred_err=[];fallback=preds=hits=0
 for g in grants:
  # DCI time plus physical K2, also for grants with no UE trace.
  g['target_wall']=g['grant']+.0005*g['k2']
  if not lo<=g['target_wall']<hi:continue
  used.append(g);g['area']=g['prb']*g['symbols']
  g['source']='HARQ' if g['round'] else ('both' if g['normal'] else 'auguste') if g['pro'] else 'native'
  if g['empty']:
   why='UCI' if g['uci']>0 else 'padding' if g['pad']==g['tbs'] else 'CE_or_mixed'
  elif g['crc']==0:why='crc_fail' if np.isfinite(g['air']) else 'DTX_or_unobserved'
  elif g['crc']<0:why='unknown'
  elif g['effective']:why='payload'
  else:why='other_or_duplicate'
  g['reason']=why;reasons[why]+=1
  g['sets']='|'.join(map(str,g['sets']));g['chain']='|'.join(map(str,g['chain']))
  if g['pro'] and not g['round']:
   i=g['ue'];t=g['forecast'];pts=arrivals[i]
   ready=sid=err=nan
   if t and pts:
    k=bisect.bisect_left(pts,(t,-1))
    ready,sid=min(pts[max(0,k-1):k+1],key=lambda x:abs(x[0]-t))
    err=1000*(ready-t);pred_err.append(abs(err))
   fallback+=g['kind']==0;preds+=1;hits+=g['effective']>0
   write('prediction_log',dict(gid=g['gid'],ue=i,rnti=g['rnti'],target=g['target'],forecast=t or nan,actual=ready,nearest_id=sid,error_ms=err,forecast_B=total if t else nan,actual_B=total if t and pts else nan,kind=g['kind'],hit=int(g['effective']>0),empty=g['empty'],fallback=int(g['kind']==0),nearest_after_tx=int(g['air']<ready) if t and pts else -1))
  write('grant_log',g)

 def values(field,source=sets):return [v[field] for v in source if math.isfinite(v[field])]
 N=len(sets);complete=[x for x in sets if x['complete']];M=len(complete);on=sum(values('ontime'))
 U=[]
 for i in range(n):
  uu=[x for x in sets if x['ue']==i];ratio=pct(sum(values('ontime',uu)),len(uu))
  write('per_ue',dict(ue=i,N=len(uu),complete=sum(values('complete',uu)),on_time=ratio,**stats(values('ul_ms',uu),'ul')));U.append(ratio)
 allocated=sum(values('area',used));available=allocated+sum(v for (_,t),v in slots.items() if lo<=t<hi)
 G=len(used);empty=sum(values('empty',used));pro=[g for g in used if g['pro'] and not g['round']]
 scheduled=n*w['count']
 matches=list(re.finditer(r'MGSTAT ([\d.]+)',log));ts=[float(m[1]) for m in matches]
 left=bisect.bisect_left(ts,lo);right=bisect.bisect_left(ts,hi)
 frag=log[matches[left].start():matches[min(right,len(ts)-1)].start()]
 assert 0<M<=N and G>0 and allocated>0 and available>=allocated
 metrics=dict(seed=s['seed'],traffic_seed=w['traffic_seed'],order=w['seq'],ready=int(w['eligible']),start=lo,end=hi,seconds=hi-lo,
  scheduled=scheduled,end_received=len(end),end_on_time=pct(sum(x<=cfg['end_ms'][mode] for x in end),scheduled),
  N=N,completed=M,on_count=on,incomplete=N-M,late=M-on,completion=pct(M,N),on_time=pct(on,N),miss=pct(N-on,N),fraction=mean(values('fraction')),
  **stats(values('ul_ms'),'ul'),**stats(end,'end'),**stats(U,'ue'),**stats(values('compute_ms'),'inference'),
  **{field:mean(values(field)) for field in ['wait_ms','grant_air_ms','tail_ms','retry_ms','queue_ms','interface_ms']},
  split_n=len(values('wait_ms')),grants=G,pro=preds,pro_hits=hits,pro_empty_count=sum(values('empty',pro)),empty_count=empty,fallback=fallback,predictions=len(pred_err),pred_mae=mean(pred_err),
  prbsym=allocated,available=available,util=pct(allocated,available),empty=pct(empty,G),pro_empty=pct(sum(values('empty',pro)),preds),
  empty_share=pct(sum(g['area'] for g in used if g['empty']),allocated),efficiency=sum(values('delivered'))*8/allocated,cost=allocated/on if on else nan,
  throughput_mbps=M*total*8e-6/(hi-lo),legacy_flagged_per_s=preds/(hi-lo),legacy_empty_per_s=empty/(hi-lo),legacy_prb=pct(sum(values('prb',used)),106*600*(hi-lo)),
  **{'g_'+k:reasons[k] for k in ('padding','CE_or_mixed','UCI','crc_fail','DTX_or_unobserved','unknown','payload','other_or_duplicate')},
  retx=sum(g['round']>0 for g in used),unlinked_segments=unknown,missing_join=errors,missing_tx_link=airmiss,freezes=frag.count('freeze: slot'),rlf=frag.count('Detected UL Failure')+frag.count('RLF detected'),
  decisions=len(fresh),candidates=mean(fresh),multi=pct(len(ranks),len(fresh)),competition=100*mean(shortage),rb_short=100*mean(conflict),rank_change_multi=100*mean(ranks),allocation_change_multi=100*mean(ties),
  allocation_change=100*mean(different),shadow_matches=100*mean(shadow_exact),one=pct(values('attempts',complete).count(1),M),many=pct(sum(x>1 for x in values('attempts',complete)),M),
  attempts=mean(values('attempts',complete)),success_pusch=mean(values('successful',complete)),linear_mae=mean(linear),probability_rows=len(pd),nonzero_gain=pct(sum(x>0 for x in pd),len(pd)),
  **{'kind_'+str(k):sum(j['kind']==k for j in sched) for k in range(5)},positives=sum(j['tier']==1 for j in sched))
 write('summary',metrics)
def process(d):
 dst=root/('processed_data' if d.name.startswith('formal-') else 'checks')/'runs'/d.name
 dst.mkdir(parents=True,exist_ok=True)
 store=Store(dst)
 log=(d/'gnb.log').read_text(errors='replace')
 ids={int(r,16):int(i) for r,i in re.findall('RNTI 0x([0-9a-f]+) mapped to UE ([0-9]+)',log)}
 server={int(x[1]):[x[0],*x[2:]] for x in (l.split() for l in (d/'server.log').read_text().splitlines() if not l.startswith('READY'))}
 s=json.loads((d/'scenario.json').read_text())
 ws={w['seq']:w for w in json.loads((d/'windows.json').read_text())}
 for seq,lines in windows(d):
  analyze(d,store,s,ws[seq],lines,ids,server,log)
 store.close()
 print(d.name,flush=True)
if __name__=='__main__':
 for d in map(Path,sys.argv[1:]):process(d)
