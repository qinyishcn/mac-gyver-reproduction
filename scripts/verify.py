"""Check published evidence, per-run validity and compressed logs."""
from pathlib import Path
import csv,tarfile,re
root=Path(__file__).resolve().parents[1]
def check(cond,msg):
    if not cond: raise ValueError(str(msg))
rows=list(csv.DictReader((root/'data/metrics.csv').open()))
check(rows,'empty metrics')
for r in rows:
    d=root/'evidence'/r['run']
    n=int(r['ues'])
    check((d/'status.txt').read_text().strip()=='valid',d)
    check((d/'git_commit.txt').read_text().strip()=='f8fb5e3e435c42bd4a2938981fdf12a415ff0d85',d)
    check(int(r['new_grants'])>0 and int(r['with_srs'])>0,d)
    check(int(r['rlf_window'])==int(r['ul_failures_window'])==0,d)
    log=(d/'scheduler.log').read_text()
    check('hybrid slot pacing:' in log and 'Received NGSetupResponse' in log,d)
    if r['kind']=='udp':
        check(int(r['dl_active'])==int(r['ul_active'])==n,d)
        for side in ('ul','dl'):
            with tarfile.open(d/(side+'.tgz')) as f:
                count=0
                for e in f:
                    if e.isdir():continue
                    check(e.isfile() and re.fullmatch(r'\./(?:dl_send|ue_\d+_(?:ul|dl)_(?:send|recv))\.(?:mgn|log)',e.name),e.name)
                    if e.name.endswith('_recv.log'): count+=1
                    for line in f.extractfile(e):
                        check(not re.search(rb'(?i)(password|secret|token|/home/|@users\.|private key|github_pat_|ghp_)',line),e.name)
                check(count==n,d)
    else:
        check(0<int(r['received'])<=int(r['sent']),d)
        check('dev oaitun_ue1' in (d/'route.txt').read_text(),d)
    print(r['run'],'checked',r['ul_failures_log'],'UL failure lines,',r['rlf_log'],'RLF lines')
for f in root.rglob('*'):
    if not f.is_file() or '.git' in f.parts or f.suffix not in ['.log','.txt','.yaml','.csv','.mgn']:continue
    check(not re.search(rb'(?i)(password|secret|token|/home/|@users\.|private key|github_pat_|ghp_)',f.read_bytes()),f)
print('Checked',len(rows),'runs')
