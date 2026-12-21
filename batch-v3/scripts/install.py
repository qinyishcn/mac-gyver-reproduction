from pathlib import Path
import shutil
d=Path('MAC-Gyver/openair2/LAYER2/NR_MAC_gNB')
for h in Path('src').glob('*.h'):shutil.copy(h,d/h.name)
def patch(s,pairs):
 f=d/('gNB_scheduler'+s+'.c')
 t=f.read_text()
 for x,y in pairs:
  assert t.count(x)==1,x
  t=t.replace(x,y)
 f.write_text(t)
patch('',[('"freqsel_refined"}','"freqsel_refined","completion_aware","predictive_completion_aware"}'),('      bseq=seq;', '      extern void ca_reset(FILE*); ca_reset(f);\n      bseq=seq;')])
patch('_auguste',[('  const uint32_t period = mac->frame_structure.numb_slots_period;', '''  extern void ca_time(int,double);
  ca_time(ue->rnti,fmod(predicted_abs-now+cycle*1.5,cycle)-cycle*.5);
  const uint32_t period = mac->frame_structure.numb_slots_period;''')])
patch('_ulsch',[('      for (int oi = 0; oi < gNB_mac->n_ul_grant_result_observers;', '''      extern void ca_rx(const nr_ul_grant_result_t *);
      ca_rx(&result);
      for (int oi = 0; oi < gNB_mac->n_ul_grant_result_observers;'''),
('    nrmac->ul_rb_alloc(&params, candidates + start, count);',r'''    extern double bwall(void); extern FILE *bf;
    double t0=bwall();
    int got=nrmac->ul_rb_alloc(&params, candidates + start, count);
    if(bf)fprintf(bf,"T %.6f %d %d %.3f %d %d\n",t0,count,got,(bwall()-t0)*1e6,sched_frame*20+sched_slot,n_rb_sched[beam]);'''),
('  cur_harq->sched_pusch = *sched_pusch;',r'''  extern double bwall(void); extern FILE *bf;
  if(bf)fprintf(bf,"H %.6f %04x %d %d %d %d %d %d %d %d\n",bwall(),UE->rnti,harq_id,cur_harq->round,sched_pusch->rbSize,sched_pusch->tb_size,sched_pusch->frame*20+sched_pusch->slot,sched_pusch->tda_info.nrOfSymbols,sched_pusch->rbStart,sched_pusch->mcs);
  cur_harq->sched_pusch = *sched_pusch;''')])
p=d/'gNB_scheduler_ulsch_default_policies.c'
t=p.read_text().replace('int nr_ul_proportional_fair(', '#include "completion.h"\nint nr_ul_proportional_fair(')
assert t.count('int block_len = find_largest_free_block')==3
t=t.replace('int block_len = find_largest_free_block','int block_len = ca_block').replace('cand->bwp_size, &rbStart);','cand->bwp_size, &rbStart,order,n_active);').replace('cand->bwp_size, &block_start);','cand->bwp_size, &block_start,order,n_active);')
p.write_text(t)
p=Path('MAC-Gyver/mg-lab/compose.yaml')
p.write_text(p.read_text().replace('    container_name: mg-ext-dn','    container_name: mg-ext-dn\n    volumes:\n      - ./assist:/assist'))
