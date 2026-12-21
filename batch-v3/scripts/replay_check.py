"""Compare separately parsed, uncompressed tables. Gzip timestamp is irrelevant."""
from process_results import *
jobs=read(Path('configs/plan.json'))
counts=0
for g in jobs:
 name=f"{g['task']}-{g['n']}-{g['rep']}"
 a=Path('experiments')/name;b=Path('recheck/experiments')/name
 assert (a/'windows.csv.gz').exists()
 assert sorted(p.name for p in a.glob('*.gz'))==sorted(p.name for p in b.glob('*.gz'))
 for p in a.glob('*.gz'):
  assert gzip.decompress(p.read_bytes())==gzip.decompress((b/p.name).read_bytes()),p
  counts+=1
print('Raw reparse verified:',len(jobs),'networks,',counts,'identical uncompressed CSV files.')
