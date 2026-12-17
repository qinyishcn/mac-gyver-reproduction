"""Apply only to the instrumented copy made by setup.sh."""
from pathlib import Path
p=Path("openair2/LAYER2/NR_MAC_gNB")
assert Path("../.batch-copy").exists()
def patch(suf,edits):
 f=p/("gNB_scheduler"+suf+".c")
 s=f.read_text()
 for a,b in edits:
  assert s.count(a)==1,a
  s=s.replace(a,b)
 f.write_text(s)
patch("",[("#include <time.h>",r'''#include <time.h>
#include "nr_sched_registries.h"
#include <stdio.h>
int bpred=-1, btw=0,bn=1,bseq=-1;
FILE *bf;
extern double macemu_gnb_get_time_s(void);
double bwall(void) {
 struct timespec t; clock_gettime(CLOCK_REALTIME,&t); return t.tv_sec+1e-9*t.tv_nsec;
}'''),('  gNB->frame = frame;',r'''  gNB->frame = frame;
  if (slot==0) {
    if(!bf) { bf=fopen("/oai-ran/mg-lab/events","w"); setvbuf(bf, NULL, _IOFBF, 262144); }
    FILE *f=fopen("/oai-ran/mg-lab/control","r");
    int seq,pred,tw,n,pol;
    if(f && fscanf(f,"%d %d %d %d %d",&seq,&pred,&tw,&n,&pol)==5 && seq!=bseq) {
      bseq=seq; bpred=pred; btw=tw; bn=n;
      const char *names[]={"proportional_fair","freqsel_dp","freqsel_refined"};
      gNB->ul_rb_alloc=ul_rb_alloc_lookup(names[pol]);
      AssertFatal(gNB->ul_rb_alloc,"no policy\n");
      if (gNB->sched_stateful_data && pred>=-1) { free(gNB->sched_stateful_data); gNB->sched_stateful_data=NULL; }
      fprintf(bf,"C %.6f %.4f %d %d %d %d %s\n",bwall(),macemu_gnb_get_time_s(),seq,pred,tw,n,names[pol]);
    }
    if(f)fclose(f);
    if(frame%5==0) fflush(bf);
  }''')])
patch("_auguste",[("#define AUGUSTE_PREDICTOR AUGUSTE_PREDICTOR_RTT_EWMA",'''extern int bpred,btw,bn;
extern FILE *bf;
extern double bwall(void);
#define AUGUSTE_PREDICTOR bpred'''),("#define AUGUSTE_TOLERANCE_PERIODS 1","#define AUGUSTE_TOLERANCE_PERIODS btw"),("#define AUGUSTE_LAST_N_SLOTS 2","#define AUGUSTE_LAST_N_SLOTS bn"),
("  ue->phase = phase;",r'''  ue->phase = phase;
  if(bf) fprintf(bf,"L %.6f %04x %d\n",bwall(),ue->rnti,phase);'''),
("  if (event->is_retx", "  if (bpred<0) return;\n  if (event->is_retx"),
("  NR_UE_info_t *UE = find_nr_UE(&mac->UE_info, result->rnti);",r'''  if (bpred<0) return;
  if (bf && result->round==0 && result->requested_by_dapp)
    fprintf(bf,"U %.6f %04x %d %d %d\n",bwall(),result->rnti,result->crc_ok,result->user_bytes,result->rb_size);
  NR_UE_info_t *UE = find_nr_UE(&mac->UE_info, result->rnti);'''),
("  const uint32_t now = auguste_abs_slot(mac, context->frame","  if(bpred<0) return false;\n  const uint32_t now = auguste_abs_slot(mac, context->frame")])
patch("_ulsch",[('        nr_srs_extract_rb_channel_energy(&sched_ctrl->srs_feedback, &nr_srs_channel_iq_matrix, start_rb);',r'''        nr_srs_extract_rb_channel_energy(&sched_ctrl->srs_feedback, &nr_srs_channel_iq_matrix, start_rb);
        extern FILE *bf; extern int bpred; extern double bwall(void);
        if (bf && bpred==-2) {
          fprintf(bf,"S %.6f %04x %d",bwall(),srs_ind->rnti,start_rb);
          for(int q=0;q<sched_ctrl->srs_feedback.srs_num_rbs;q++)
            fprintf(bf," %u",(unsigned)sched_ctrl->srs_feedback.rb_channel_energy[q]);
          fputc('\n',bf);
        }'''),('  mg_grants++;',r'''  mg_grants++;
  extern FILE *bf; extern double bwall(void); extern double macemu_gnb_get_time_s(void);
  if(bf)fprintf(bf,"G %.6f %04x %d %d %d %d %d %d %.4f\n",bwall(),UE->rnti,sched.frame,sched.slot,sched.rbStart,sched.rbSize,sched.mcs,cand->requested_by_dapp,macemu_gnb_get_time_s());''')])
