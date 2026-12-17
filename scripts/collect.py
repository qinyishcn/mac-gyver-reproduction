"""Export allowlisted experimental evidence. Never copy core-network credentials or full control-plane dumps."""
import re,sys,shutil
from pathlib import Path
base=Path(sys.argv[1]).resolve()
out=Path(sys.argv[2]).resolve()
for d in sorted(base.iterdir()):
    if not d.is_dir() or not (d/'status.txt').exists() or (d/'status.txt').read_text().strip()!='valid':continue
    if not (d/'interfaces.txt').exists():continue
    dest=out/d.name
    dest.mkdir(parents=True,exist_ok=True)
    for fname in ('channel.yaml','gnb.yaml','git_commit.txt','ping.log','warmup.log','window.txt','status.txt','per_ue.csv','summary.csv','ul.tgz','dl.tgz','route.txt','auguste.txt'):
        if (d/fname).exists():shutil.copyfile(d/fname,dest/fname)
    keep=r'MGSTAT |AUGUSTE UE |ul_rb_alloc policy:|ul_mcs_select policy:|ul_candidate_request policy:|observer attached:|hybrid slot pacing:|gNB slot thread started:|MIMO: DL ports=|Detected UL Failure|freeze: slot|RLF detected|Received NGSetupResponse'
    with (dest/'scheduler.log').open('w') as f:
        for line in (d/'gnb.log').read_text(errors='replace').splitlines():
            if re.search(keep,line):print(line,file=f)
    print(dest.name)
