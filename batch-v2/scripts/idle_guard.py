"""Ignore wrapped negative ages on the experiment copy only. Track the rejected gaps."""
from pathlib import Path
p=Path('MAC-Gyver/openair2/LAYER2/NR_MAC_gNB/gNB_scheduler_auguste.c')
assert Path('.batch-copy').is_file()
s=p.read_text()
old='''  if (ue->phase == AUGUSTE_LEARNING && ue->last_reception_valid
      && auguste_slot_distance(now, ue->last_reception_abs, cycle) > AUGUSTE_IDLE_TIMEOUT_SLOTS)
    auguste_transition(ue, AUGUSTE_IDLE, "UL inactivity");'''
new=r'''  if (ue->phase == AUGUSTE_LEARNING && ue->last_reception_valid) {
    const uint32_t age = auguste_slot_distance(now, ue->last_reception_abs, cycle);
    if (age > AUGUSTE_IDLE_TIMEOUT_SLOTS && age <= cycle / 2)
      auguste_transition(ue, AUGUSTE_IDLE, "UL inactivity");
    if (age > cycle/2 && bf)
      fprintf(bf,"A %.6f %04x %u %u %u\n",bwall(),ue->rnti,now,ue->last_reception_abs,age);
  }'''
assert old in s
p.write_text(s.replace(old,new))
