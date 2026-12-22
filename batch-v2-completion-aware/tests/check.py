import json,sys,re,collections
from pathlib import Path
d=Path(sys.argv[1])
cfg=json.loads((d/'scenario.json').read_text())
n=cfg['n']
ids={int(r,16):int(i) for r,i in re.findall('RNTI 0x([0-9a-f]+) mapped to UE ([0-9]+)',(d/'gnb.log').read_text())}
assert len(set(ids.values()))==n,ids
w={x['seq']:x for x in json.loads((d/'windows.json').read_text())}
assert len(w)==12
report=[]
k=0
def finish():
 if not k:return
 assert total>0 and air>0 and rx>0 and jn>0 and actual>0,(k,total,air,rx,jn,actual)
 assert pro>0 if aug else pro==0
 assert max(blocks.values())<=106,max(blocks.values())
 assert sum(counts.values())>=n*x['count']*.96 and len(counts)==n,(counts,k)
 assert all(i>0 for i in counts.values())
 assert len(modes)==1 and (mode,alg) not in {(r['mode'],r['alg']) for r in report}
 report.append(dict(mode=mode,alg=alg,grants=total,transmitted=air,feedback=rx,pro=pro,decisions=jn,real=actual,predicted=predict,valid_P=p,arrivals=sum(counts.values()),complete=done,unmatched=unknown,max_rb=max(blocks.values()),warm_ready=x['eligible']))
for l in (d/'events').open():
 a=l.split()
 if not a:continue
 if a[0]=='C':
  finish()
  k=int(a[3])
  if not k:continue
  x=w[k];alg=x['alg'];mode=x['mode'];aug=alg in 'BD';ca=alg in 'CD'
  assert a[-1]==('completion_aware' if ca else 'proportional_fair')
  assert int(a[4])==({'rr':0,'edge':2,'periodic':1}[mode] if aug else -1)
  assert a[5:7]==(['1','2'] if aug else ['0','1'])
  counts=collections.Counter();blocks=collections.Counter();modes=set();visible={}
  total=pro=air=rx=actual=predict=jn=done=unknown=p=0
 if not k:continue
 if a[0]=='I':
  assert float(a[1])<=float(a[2]) and int(a[8]) in (300,64,1472,1536)
  modes.add(a[4]);i=int(a[3])
  if int(a[7])==0:counts[i]+=1;visible[i,a[5]]=float(a[1])
 if a[0]=='X':
  assert int(a[9])<=(1536 if mode=='edge' else 300)
  done+=int(a[8])>0 and int(a[9])==(1536 if mode=='edge' else 300)
 if a[0]=='?':unknown+=1
 if a[0]=='J':
  assert len(a)==42 and int(a[5])==ca and 0<=float(a[20])<=float(a[21])<=1
  jn+=1
  if a[14] in ('1','3') and a[15]!='-1':
   assert visible[ids[int(a[2])],a[15]]<=float(a[1]);actual+=1
  if a[14]=='2':assert aug;predict+=1
  if a[14] in ('1','2'):p+=1
 if a[0]=='G':pro+=int(a[8])
 if a[0]=='H':
  total+=1
  blocks[(round(float(a[1])/10.24),a[4])]+=int(a[7])
  assert 4<=(int(a[4])-int(a[3]))%20480<=13
 if a[0]=='T':air+=1
 if a[0]=='F':
  rx+=1
  assert int(a[8])==(int(a[5])==1 and int(a[6])==0)
finish()
assert len(report)==12
(d/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
print('PASS',d.name,len(report),'windows',sum(r['grants'] for r in report),'grants,',sum(r['unmatched'] for r in report),'unmatched')
