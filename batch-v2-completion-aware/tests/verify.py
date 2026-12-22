from pathlib import Path
import csv,math,gzip,subprocess
from PIL import Image
p=Path(__file__).resolve().parents[1]
def table(name):
 with (p/'processed_data'/(name+'.csv')).open() as f:return list(csv.DictReader(f))
s=table('summary'); groups=table('status');audit=table('audit')
assert len(s)==len(audit)==360 and len(groups)==72 and min(int(x['generated']) for x in groups)>=10000
assert len(set((x['n'],x['mode'],x['rep'],x['policy']) for x in s))==360
for x in s:
 assert int(x['completed'])+int(x['incomplete'])==int(x['N'])
 assert int(x['on_count'])+int(x['late'])==int(x['completed'])
 assert int(x['missing_join'])==0 and int(x['missing_tx_link'])==0
 assert int(x['empty_count'])+int(x['g_crc_fail'])+int(x['g_DTX_or_unobserved'])<=int(x['grants'])
 assert 0<int(x['prbsym'])<=int(x['available'])
for m in ('rr','edge','periodic'):
 folder=p/'figures'/m
 assert len(list(folder.glob('*.png')))==26
 for f in folder.glob('*.png'):
  with Image.open(f) as im:
   assert round(im.info['dpi'][0])==300
   im.verify()
  assert f.with_suffix('.pdf').read_bytes().startswith(b'%PDF')
  with f.with_suffix('.csv').open() as fd:
   pairs=set((r['policy'],int(r['n'])) for r in csv.DictReader(fd))
   assert len(pairs)==24 and pairs==set((a,n) for a in 'ABCD' for n in [1,3,5,7,9,10])
 if (p/'evidence'/(m+'-pdu_set_log.csv.gz')).exists():
  with gzip.open(p/'evidence'/(m+'-pdu_set_log.csv.gz')) as g:
   assert sum(1 for l in g)-1==sum(int(x['N']) for x in s if x['mode']==m)
with gzip.open(p/'evidence'/'formal-10-0-scheduler_log.csv.gz','rt') as f:
 row=next(x for x in csv.DictReader(f) if x['mode']=='periodic' and x['policy']=='D' and x['gid']=='2972')
 assert row['pf_plan']=='0' and row['actual_rb']=='10' and row['ca_rank']=='1'
 assert abs(float(row['score'])-(float(row['z'])*float(row['delta'])/10+.01*2.4*(1761-52)*.008/10-.01))<1e-5
print('PASS real decision, 360 windows, 72 groups, 78 chart triples. UL',sum(int(x['N']) for x in s))
