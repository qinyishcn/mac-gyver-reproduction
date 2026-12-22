from pathlib import Path
import shutil, json,os
B=Path(__file__).resolve().parents[1]
os.chdir(B)
pre=B.parent/'batch-v2/MAC-Gyver'
m=B/'MAC-Gyver'
nr=Path('openair2/LAYER2/NR_MAC_gNB')
pd=nr.parent/'nr_pdcp'
cfg=json.loads(Path('config/design.json').read_text())
for f in Path('source').glob('*.h'):
 for d in ([pd,nr] if f.name=='ca_wire.h' else [pd] if f.name=='ca_tx.h' else [nr]):
  shutil.copyfile(f,m/d/f.name)
(m/nr/'ca_settings.h').write_text('#define CA_MS %f\n#define CA_ETA %f\n'%(cfg['ul_ms'],cfg['eta']))
def edit(d,f,reps):
 p=d/f
 s=(pre/p).read_text()
 for a,b in reps:
  assert s.count(a)==1,(f,a,s.count(a))
  s=s.replace(a,b)
 (m/p).write_text(s)
edit(pd,'nr_pdcp_oai_api.c',[('  deliver_pdu deliver_pdu_cb = rb->deliver_pdu;\n\n  nr_pdcp_manager_unlock(nr_pdcp_ue_manager);\n\n  deliver_pdu_cb(NULL, ue_id, rb_id, pdu_buf, pdu_size, muiP);','''  if(!rb->is_gnb&&pdu_size>=6){
    int sd=rb->has_sdap_tx?1:0;
    ca_notice(sdu_buffer+sd,sdu_buffer_size-sd,sd,pdu_buf,rb->sn_size==12?2:3,rb->tx_next-1);
  }
  deliver_pdu deliver_pdu_cb = rb->deliver_pdu;

  nr_pdcp_manager_unlock(nr_pdcp_ue_manager);

  deliver_pdu_cb(NULL, ue_id, rb_id, pdu_buf, pdu_size, muiP);''')])
f=m/pd/'nr_pdcp_oai_api.c'
f.write_text('#ifndef _GNU_SOURCE\n#define _GNU_SOURCE\n#endif\n#include <stdio.h>\n#include "ca_tx.h"\n'+f.read_text())
edit(nr,'gNB_scheduler.c',[('#include "NR_MAC_gNB/mac_proto.h"','#include "NR_MAC_gNB/mac_proto.h"\n#include "ca_api.h"'),('"freqsel_refined"};','''"freqsel_refined","completion_aware"};
      ca_reset();
      UE_iterator(gNB->UE_info.connected_ue_list,x){x->ul_thr_ue=0;x->mac_stats.ul.current_bytes=0;}'''),('  nr_measgap_scheduling(','''  ca_drain();
  ca_capacity(gNB,frame,slot);
  nr_measgap_scheduling(''')])
edit(nr,'gNB_scheduler_auguste.c',[('  const uint32_t predicted_period =','  ca_predict(context->rnti,now,predicted_abs,context->normally_required);\n  const uint32_t predicted_period ='),('extern int bpred,btw,bn;','#include "ca_api.h"\nextern int bpred,btw,bn;')])
edit(nr,'gNB_scheduler_ulsch.c',[('#define MAX_NUM_DATA_IND 1024','#include "ca_api.h"\n#define MAX_NUM_DATA_IND 1024'),('          /* Updated estimated buffer when receiving data */','''          if(lcid>=4)ca_segment(UE->rnti,harq_pid,(void*)ind.buf,mac_len);
          /* Updated estimated buffer when receiving data */'''),('      for (int oi = 0; oi < gNB_mac->n_ul_grant_result_observers;', '''      if(bf_dummy_placeholder)ca_feedback(result.rnti,20*frameP+slotP,harq_pid,result.crc_ok,result.user_bytes,result.padding_bytes);
      for (int oi = 0; oi < gNB_mac->n_ul_grant_result_observers;'''.replace('if(bf_dummy_placeholder)','')),('    nrmac->ul_rb_alloc(&params,','    ca_dispatch(&params,'),('  cur_harq->sched_pusch = *sched_pusch;', '''  cur_harq->sched_pusch = *sched_pusch;
  ca_grant(UE->rnti,20*frame+slot,20*sched_pusch->frame+sched_pusch->slot,harq_id,cur_harq->round,sched_pusch->rbSize,sched_pusch->tda_info.nrOfSymbols,sched_pusch->mcs,sched_pusch->tb_size,cur_harq->requested_by_dapp);'''),('    const bool requested_by_dapp = mac->ul_candidate_request','    ca_predict(UE->rnti,20*sched_frame+sched_slot,-1,normally_required);\n    const bool requested_by_dapp = mac->ul_candidate_request'),('  if (!nr_ul_validate_cce(params, cand))','  if (!ca_shadow && !nr_ul_validate_cce(params, cand))'),('  fill_pdcch_vrb_map(params->mac,','  if(!ca_shadow)fill_pdcch_vrb_map(params->mac,')])
f='gNB_scheduler_ulsch_default_policies.c'
(m/nr/f).write_text((pre/nr/f).read_text()+'\n#include "ca_policy.h"\n')
air=Path('openair2/MAC_EMULATOR')
for hdr in ['ca_air.h','ca_wire.h']:shutil.copyfile(B/'source'/hdr,m/air/hdr)
edit(air,'macemu_ue.c',[('#define _GNU_SOURCE','#define _GNU_SOURCE\n#include "ca_air.h"'),*[(x+'++;','ca_air(msg->rnti,20*ul_config->frame+ul_config->slot,harq_id,pusch->pusch_uci.harq_ack_bit_length);\n            '+x+'++;') for x in ['ue_pusch_tx','ue_pusch_retx']]])
p=m/nr/'gNB_scheduler_ulsch.c'
s=p.read_text().replace('  post_process_ulsch(nrmac, pp_pusch, UE, &sched, cand->sched_srs);','  ca_source=cand->requested_by_dapp;\n  post_process_ulsch(nrmac, pp_pusch, UE, &sched, cand->sched_srs);').replace('sched_pusch->tb_size,cur_harq->requested_by_dapp);','sched_pusch->tb_size,cur_harq->round?cur_harq->requested_by_dapp:ca_source);')
p.write_text(s)
