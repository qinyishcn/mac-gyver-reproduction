from aggregate import *
exceptions=[];retx=co.Counter()
for d in sorted((dest/'runs').glob('formal-*')):
 grants={}
 for g in csv.DictReader((d/'grant_log.csv').open()):
  rid=g['mode'],g['policy'],g['gid']
  grants[rid]=int(g['tbs'])
  if g['crc']!='1':continue
  current=int(g['tbs']); decoded=int(g['mac'])+int(g['pad'])
  first=grants.get((rid[0],rid[1],g['chain'].split('|')[0]))
  if decoded>current:
   exceptions.append({k:g[k] for k in ['mode','n','rep','policy','gid','rnti','pid','target','round','tbs','mac','pad','empty','effective','sets','chain']}|dict(first_tbs=first,exceeds_first=int(decoded>first) if first else nan))
  if g['round']!='0' and first!=None and current!=first:retx['changed']+=1
if exceptions:export(dest/'retx_qa.csv',exceptions)
print(len(exceptions),sum(x['exceeds_first'] for x in exceptions),sum(int(x['effective'])>0 for x in exceptions),retx)
