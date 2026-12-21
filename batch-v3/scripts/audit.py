"""Independent MAC audit against real logs. Only redacted numeric summaries leave the lab."""
from process_results import *
def audit(d):
 ev=(d/'events').read_text().rsplit('\n',1)[0].split('\nC ')[1:]
 sections={int(z.split(None,3)[2]):z for z in ev}
 counts=[]
 for w in read(d/'windows.json'):
  if w['key']=='prime-A':continue
  case,alg=w['key'].rsplit('-',1)
  c=w['control']
  assert c[6]==w.get('mode',0) and (c[6]==0 or case.startswith(('u','err')))
  assert c[1]==(-1 if alg in 'AC' else {'rr':0,'edge':2}.get(case,1))
  seg=sections[w['seq']];n=len(w['ids'])
  alloc=collections.defaultdict(list);new=[];gs=[];retx=0
  for l in seg.splitlines()[1:]:
   if l.startswith('H '):
    _,time,rnti,pid,rd,rb,tbs,slot,sy,start,mcs=l.split()
    lo=int(start);hi=lo+int(rb);assert hi<=106 and lo>=0
    assert all(hi<=a or lo>=b for a,b in alloc[slot]),(d,case,slot)
    alloc[slot].append((lo,hi))
    if int(rd)==0:new.append((rnti,int(slot),lo,int(rb)))
    else:retx+=1
   elif l.startswith('G '):
    x=l.split();gs.append((x[2],20*int(x[3])+int(x[4]),int(x[5]),int(x[6])))
  assert new==gs,(d,w['key'],len(new),len(gs))
  peak=max(sum(b-a for a,b in blocks) for blocks in alloc.values())
  assert peak<=w['rb'],(d,w['key'],peak)
  counts.append(dict(run=d.name,case=case,alg=alg,mode=c[6],predictor=c[1],tw=c[2],N=c[3],policy=c[4],budget=c[5],peak=peak,initial=len(new),retx=retx,ues=n))
 return counts
if __name__=='__main__':
 rows=[]
 for g in read(Path('configs/plan.json')):
  d=Path('raw_data')/f"{g['task']}-{g['n']}-{g['rep']}"
  if (d/'PASS').exists():rows.extend(audit(d))
 save('processed_data/audit.csv',rows);print('Audited',len(rows),'policy windows')
