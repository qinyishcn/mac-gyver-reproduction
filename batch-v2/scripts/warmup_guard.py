"""Rotate cold learner requests in groups of at most three during calibration.
No gating on the reactive route or once an AUGUSTE learner is confident.
"""
from pathlib import Path
p=Path('MAC-Gyver/openair2/LAYER2/NR_MAC_gNB/gNB_scheduler_auguste.c')
assert Path('.batch-copy').is_file()
s=p.read_text()
start='''  if (ue->phase == AUGUSTE_LEARNING)
    return true;'''
assert s.count(start)==1
p.write_text(s.replace(start,'''  if (ue->phase == AUGUSTE_LEARNING) {
    static int total;
    if (!total) {
      FILE *num = fopen("/oai-ran/mg-lab/usercount","r");
      if (!num || fscanf(num,"%d",&total)!=1 || total<1) total=1;
      if(num) fclose(num);
    }
    if(total<=3) return true;
    const int index = (int)(ue-auguste_get_state(mac)->ues);
    const unsigned groups=(total+2)/3;
    const unsigned pos=(now/10 + now%10) % groups;
    return (index % groups)==pos;
  }'''))
