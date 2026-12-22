#include "ca_state.h"
int ca_shadow,ca_source;
typedef struct {
 int eval_rb,i,tier,rb,mcs,kind,id,need,held,limit,occasions,forecast_rb,sy,tbs,normal,qm,rate,dmrs;
 double pf,score,left,z,p0,p1,mu,var,pred;
} Bid;
static Bid bids[MAX_MOBILES_PER_GNB];
static int cmp(const void*a,const void*b){
 const Bid*x=a,*y=b;
 if(ca_before(x->tier,x->score,y->tier,y->score))return -1;
 if(ca_before(y->tier,y->score,x->tier,x->score))return 1;
 return x->i-y->i;
}
static int kbytes(const Bid*b,int rb,int layers){
 return nr_compute_tbs(b->qm,b->rate,rb,b->sy,b->dmrs,0,0,layers)>>3;
}
static Bid make_bid(const nr_ul_sched_params_t*p,nr_ul_candidate_t*c,int index,int active,double now){
 Uplink*u=mobile(c->rnti);
 int target=p->frame*20+p->slot,k2=ca_diff(target,p->dci_frame*20+p->dci_slot);
 int layers=c->sched_pusch.nrOfLayers;
 Bid b={.i=index,.tier=2,.rb=p->min_rb,.mcs=c->sched_pusch.mcs,.id=-1,.normal=u->normal,
        .z=u->z,.sy=c->sched_pusch.tda_info.nrOfSymbols};
 b.pf=c->is_retx?1e30:ul_pf_weight(b.mcs,c->mcs_table,layers,c->avg_throughput);
 if(c->is_retx){b.tier=0;b.rb=c->retx_rbSize;b.kind=4;return b;}
 int start;
 b.limit=find_largest_free_block(p->vrb_map_UL[c->alloc_beam_idx],c->alloc_slbitmap,c->bwp_start,c->bwp_size,&start);
 if(b.limit<p->min_rb){b.tier=5;return b;}
 if(c->pcmax||c->ph){
  nr_ul_phr_advice_t advise;
  if(!nr_ul_check_phr(p,c,b.limit,b.mcs,&advise)){
   b.limit=max(p->min_rb,advise.max_mcs_min_rb.rbSize);
   if(advise.max_mcs_min_rb.valid)b.mcs=advise.max_mcs_min_rb.mcs;
  }
 }
 NR_UE_UL_BWP_t*w=&c->UE->current_UL_BWP;
 NR_pusch_dmrs_t dm=get_ul_dmrs_params(p->scc,w,&c->sched_pusch.tda_info,layers);
 uint16_t R;uint8_t Q;
 update_ul_ue_R_Qm(b.mcs,w->mcs_table,w->pusch_Config,&R,&Q);
 b.qm=Q;b.rate=R;b.dmrs=dm.N_PRB_DMRS*dm.num_dmrs_symb;
 int dc=20*p->dci_frame+p->dci_slot;
 for(int j=0;j<32;j++)if(ca_diff(u->issued[j],dc)>=-4)b.held+=u->flight[j];
 int held=b.held,backlog=0,any=0;
 for(int j=min(u->w,DEPTH)-1;j>=0;j--){
  Flow*f=u->set+(u->w-j)%DEPTH;
  if(f->total==f->done||now<f->at||now-f->at>.5)continue;
  int rem=f->total-f->done;
  backlog+=rem;any++;
  if(held>=rem){held-=rem;continue;}
  if(b.kind)continue;
  b.need=rem-held;held=0;b.id=f->id;b.kind=1;
  b.left=CA_MS-1000*(now-f->at);
 }
 if(c->requested_by_dapp&&u->pred>=0&&u->target==target){
  int distance=ca_diff((int)u->pred,target);
  b.pred=now+.0005*(k2+distance+u->pred-floor(u->pred));
  if(!any&&u->last_size&&distance<=0&&held==0){
   b.kind=2;b.need=backlog=u->last_size;b.left=CA_MS+1000*(b.pred-now);
  }
 }
 int overhead=b.need>1450?88:52;
 int demand=b.need?b.need+overhead:(any?0:c->pending_bytes);
 if(demand){
  uint32_t size;uint16_t rb;
  nr_find_nb_rb(Q,R,w->transform_precoding,layers,b.sy,b.dmrs,demand,p->min_rb,b.limit,&size,&rb);
  b.rb=rb;
 }
 b.eval_rb=b.rb;b.tbs=kbytes(&b,b.rb,layers);
 if(!b.kind||b.left<.5*(k2+1)){
  if(b.kind)b.kind=3;
  b.tier=any&&b.need==0?4:3;
  b.score=-1;
  return b;
 }
 // EMA of past payload capacity per PRB-symbol. No samples from future grants.
 double unit=u->rate>0?u->rate:(double)b.tbs/b.rb/b.sy;
 for(int j=1;ca_usable(j,k2,b.left,1);j++){
  int a=(target+j)%20480,free,sy;
  if(!is_ul_slot(a%20,&p->mac->frame_structure))continue;
  geometry(p->mac,a/20,a%20,&free,&sy);
  int share=min(b.limit,free/active);
  if(share<p->min_rb||!sy)continue;
  b.occasions++;b.forecast_rb+=share;
  b.mu+=unit*share*sy;b.var+=u->var*share*share*sy*sy;
 }
 double cap=fmax(0,b.tbs-overhead);
 b.p0=ca_prob(b.need,0,b.mu,b.var);
 b.p1=ca_prob(b.need,cap,b.mu,b.var);
 b.score=ca_score(b.z,b.p1-b.p0,backlog,cap,b.rb);
 b.tier=b.score>0?1:2;
 if(b.tier==2)b.rb=p->min_rb;
 return b;
}
static int allocate_ca(const nr_ul_sched_params_t*p,nr_ul_candidate_t*c,int n){
 int scheduled=0;
 for(int j=0;j<n;j++){
  Bid*b=bids+j;
  nr_ul_candidate_t*x=c+b->i;
  if(x->skipped||b->tier>=4)continue;
  int start,free=find_largest_free_block(p->vrb_map_UL[x->alloc_beam_idx],x->alloc_slbitmap,x->bwp_start,x->bwp_size,&start);
  if(free<(x->is_retx?b->rb:p->min_rb))continue;
  COMMIT_UL_ALLOC(p,x,start,min(b->rb,free),b->mcs,scheduled);
 }
 return scheduled;
}
SCHED_REGISTRY_ADD(ul_rb_alloc, completion_aware, allocate_ca);
static int shadow_rb[2][MAX_MOBILES_PER_GNB];
static void plan(const nr_ul_sched_params_t*p,nr_ul_candidate_t*c,int n,int alg){
 static nr_ul_candidate_t copy[MAX_MOBILES_PER_GNB];
 memcpy(copy,c,n*sizeof *c);
 nr_ul_sched_params_t tmp=*p;
 uint16_t map[MAX_BWP_SIZE];
 memcpy(map,p->vrb_map_UL[0],sizeof map);tmp.vrb_map_UL[0]=map;
 ca_shadow=1;
 if(alg)allocate_ca(&tmp,copy,n);else nr_ul_proportional_fair(&tmp,copy,n);
 ca_shadow=0;
 for(int i=0;i<n;i++)shadow_rb[alg][i]=copy[i].scheduled?copy[i].sched_pusch.rbSize:0;
}
void ca_dispatch(const nr_ul_sched_params_t*p,nr_ul_candidate_t*c,int n){
 if(!bf||bseq<=0){p->mac->ul_rb_alloc(p,c,n);return;}
 ca_drain();double now=bwall();
 int active=0,rank[MAX_MOBILES_PER_GNB]={0},request=0;
 nr_ul_candidate_t*pf[MAX_MOBILES_PER_GNB];
 for(int i=0;i<n;i++)if(!c[i].skipped)pf[active++]=c+i;
 if(!active)return;
 qsort(pf,active,sizeof *pf,compare_ul_pf_rb_ptrs);
 int r=0;
 for(int j=0;j<3;j++)for(int i=0;i<active;i++){
  nr_ul_candidate_t*x=pf[i];
  int phase=x->is_retx?0:!x->pending_bytes&&(x->sched_inactive||x->requested_by_dapp)?1:2;
  if(j==phase)rank[x-c]=++r;
 }
 for(int i=0;i<n;i++){
  bids[i]=c[i].skipped?(Bid){.i=i,.tier=5}:make_bid(p,c+i,i,active,now);
  request+=bids[i].rb;
 }
 qsort(bids,n,sizeof *bids,cmp);
 plan(p,c,n,0);plan(p,c,n,1);
 int algo=p->mac->ul_rb_alloc==allocate_ca;
 p->mac->ul_rb_alloc(p,c,n);
 for(int j=0;j<n;j++){
  Bid*b=bids+j;int i=b->i;nr_ul_candidate_t*x=c+i;
  if(x->skipped)continue;
  fprintf(bf,"J %.9f %d %d %d %d %d %d %d %d %d %d %d %d %d %d %d %.7g %.7g %.6f %.7g %.7g %.7g %d %d %.3f %.3f %.9f %d %d %d %d %d %d %d %d %d %d %d %d %d %d\n",
    now,x->rnti,20*p->dci_frame+p->dci_slot,20*p->frame+p->slot,algo,active,request,p->max_num_ue,rank[i],j+1,shadow_rb[0][i],shadow_rb[1][i],x->scheduled?x->sched_pusch.rbSize:0,b->kind,b->id,b->need,b->pf,b->score,b->left,b->p0,b->p1,b->z,b->occasions,b->forecast_rb,b->mu,b->var,b->pred,x->requested_by_dapp,b->normal,b->held,b->limit,b->eval_rb,b->sy,b->tbs,b->qm,b->rate,b->dmrs,x->pending_bytes,b->tier,b->mcs,x->sched_pusch.nrOfLayers);
 }
}
