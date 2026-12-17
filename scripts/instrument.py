"""Apply narrow measurement edits to a clean, pinned MAC-Gyver tree."""
from pathlib import Path
import subprocess,os
root=Path("openair2/LAYER2/NR_MAC_gNB")
def edit(file, changes):
    p=root/("gNB_scheduler"+file+".c")
    s=subprocess.check_output(["git","show","HEAD:"+str(p)]).decode()
    before=p.read_text()
    for src,dest in changes:
        assert s.count(src)==1,src
        s=s.replace(src,dest)
    prev=Path(".git/mg-measurement-"+p.name)
    if before not in (s,subprocess.check_output(["git","show","HEAD:"+str(p)]).decode()) and (not prev.exists() or before!=prev.read_text()):
        raise SystemExit(f"Refusing to overwrite local edits in {p}")
    prev.write_text(s)
    if s!=before:
        p.write_text(s)
tw,n=int(os.getenv("TW",1)),int(os.getenv("N",2))
assert 0<=tw<=3 and 1<=n<=3
edit("_auguste",[("#define AUGUSTE_ENABLE_FALLBACK 1","#define AUGUSTE_ENABLE_FALLBACK 0"),
 ("#define AUGUSTE_TOLERANCE_PERIODS 1",f"#define AUGUSTE_TOLERANCE_PERIODS {tw}"),
 ("#define AUGUSTE_LAST_N_SLOTS 2",f"#define AUGUSTE_LAST_N_SLOTS {n}")])
edit("",[('#include "assertions.h"', '''#include "assertions.h"
#include <time.h>
// One gNB, single MAC scheduler thread. Cumulative counts for offline differencing.
unsigned long long mg_grants, mg_requested, mg_symbols, mg_fixed, mg_refined, mg_srs;'''),
('  gNB->frame = frame;',r'''  gNB->frame = frame;
  if (slot == 0 && frame % 10 == 0) {
    struct timespec t;
    clock_gettime(CLOCK_REALTIME, &t);
    LOG_I(NR_MAC,"MGSTAT %lld.%09ld %llu %llu %llu %llu %llu %llu %llu %llu\n",
          (long long)t.tv_sec,t.tv_nsec,mg_grants,mg_requested,mg_symbols,mg_fixed,
          mg_refined,mg_srs,(unsigned long long)gNB->mac_stats.ul.used_prb_aggregate,
          (unsigned long long)gNB->mac_stats.dl.used_prb_aggregate);
  }''')])
edit("_ulsch",[('  post_process_ulsch(nrmac, pp_pusch, UE, &sched, cand->sched_srs);','''  post_process_ulsch(nrmac, pp_pusch, UE, &sched, cand->sched_srs);
  extern unsigned long long mg_grants,mg_requested,mg_symbols,mg_srs;
  mg_grants++;
  mg_requested += cand->requested_by_dapp;
  mg_symbols += sched.rbSize * sched.tda_info.nrOfSymbols;
  mg_srs += (cand->srs_rb_h_re && cand->srs_rb_h_im && cand->srs_num_rbs > 0);''')])
edit("_ulsch_freqsel_policies",[
 ('    COMMIT_UL_ALLOC(params, cand, intervals[i].start,', '''    extern unsigned long long mg_fixed;
    mg_fixed++;
    COMMIT_UL_ALLOC(params, cand, intervals[i].start,'''),
 ('      COMMIT_UL_ALLOC(params, cand, bwp_rel_start,','''      extern unsigned long long mg_refined;
      mg_refined++;
      COMMIT_UL_ALLOC(params, cand, bwp_rel_start,''')])
# 7D+S+2U, two full UL slots per ten slots, 32 disjoint SRS offsets in 160 slots.
p=root/'nr_radio_config.c'
s=subprocess.check_output(['git','show','HEAD:'+str(p)]).decode()
a='const int ideal_period = set_ideal_period(false);'
assert s.count(a)==1
s=s.replace(a,'const int ideal_period = offset < 160 ? 160 : set_ideal_period(false);')
if s!=p.read_text():
    assert p.read_text()==subprocess.check_output(['git','show','HEAD:'+str(p)]).decode(),p
    p.write_text(s)
