def build(task,n,rep):
 rows=[]
 def add(label,p,warm,qty,db,rb=106,algs='ABCDE',**kw):
  off=rep%len(algs)
  for a in algs[off:]+algs[:off]:
   rows.append(dict(key=label+'-'+a,kind=p,alg=a,warm=warm,qty=qty,db=db,rb=rb,**kw))
 if task=='smoke':add('smoke','periodic',97,60,10)
 elif task=='base':
  add('rr','rr',55,100,15)
  add('periodic','periodic',97,194,10)
  add('edge','edge',102,51,30)
 elif task=='steady':add('steady','cap',480,360,50,algs='A',bytes=12000,tail=.5)
 elif task=='cap':add('cap','cap',60,300,50,algs='A',bytes=8000,tail=1)
 elif task=='pilot':
  add('xr','xr',40,90,10,bytes=3200)
  add('oracle','xr',40,90,10,bytes=3200,mode=5,algs='E')
  add('assist','xr',40,90,10,bytes=3200,mode=4,algs='E')
  add('ai','ai',30,25,20,bytes=10000,algs='E',mode=3)
 else:
  from more import extend
  extend(task,n,rep,add)
 return rows
