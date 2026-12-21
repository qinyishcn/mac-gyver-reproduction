// Single cell, one independent application flow per RNTI. Included by the UL policy TU.
#include "prob.h"
#include <sys/mman.h>
#include <fcntl.h>
#include <unistd.h>
extern double bwall(void);
extern FILE *bf;
typedef struct {
 int id,idx,serial,open,miss,samples;
 double wait_since,eta,db,z,B,L,start,end,size,rx,last,err2,pred,rate,var,hist;
 int cursor,done;
} flow;
static flow users[32];
static int budget=106,mode,history,num;
static double risk,scale,lag,quant;
static volatile double *info;
static flow *getflow(int rnti){
 for(int i=0;i<num;i++)if(users[i].id==rnti)return users+i;
 return NULL;
}
void ca_reset(FILE *f){
 memset(users,0,sizeof(users));num=0;budget=106;mode=0;
 if(info){munmap((void*)info,32*512*64);info=NULL;}
 int count;
 if(fscanf(f,"%d%d%d%lf%lf%lf%lf%d",&budget,&mode,&history,&risk,&scale,&lag,&quant,&count)!=8)return;
 AssertFatal(count<=32 && budget>=10 && budget<=106,"Invalid experiment\n");
 for(int i=0;i<count;i++){
   flow *u=users+i;
   int ok=fscanf(f,"%d%lf%lf",&u->id,&u->db,&u->eta);
   AssertFatal(ok==3,"Bad flow"); u->idx=i;u->err2=4;
 }
 num=count;
 if(mode){
  int fd=open("/oai-ran/mg-lab/assist/state",O_RDONLY);
  info=mmap(NULL,32*512*64,PROT_READ,MAP_SHARED,fd,0);
  AssertFatal(info!=MAP_FAILED,"No state\n");close(fd);
 }
}
void ca_time(int id,double delta){
 flow *u=getflow(id);
 if(u)u->pred=delta;
}
// One causal HOL estimate based on positive backlog. A grant never retires bytes.
static void begin_set(flow *u,double now,double size){
 u->serial++;u->open=1;u->start=now;u->end=now+.001*u->db;
 u->B=u->L=size;u->z=debt(u->z,u->eta,1,0);
}
void ca_rx(const nr_ul_grant_result_t *x){
 flow *u=getflow(x->rnti);if(!u)return;
 double now=bwall();
 fprintf(bf,"R %.6f %04x %d %d %d %d %d %d %d\n",now,x->rnti,x->harq_pid,x->round,x->crc_ok,x->user_bytes,x->rb_size,x->requested_by_dapp,x->frame*20+x->slot);
 if(!x->crc_ok || x->user_bytes<=0)return;
 if(u->last && fabs(now-u->last)<.1){
  double err=(now-u->last)*1000;
  u->err2=.85*u->err2+.15*err*err;
 }
 u->last=0;
 if(now-u->rx>.003){
  if(u->samples)u->size=u->size?.7*u->size+.3*u->samples:u->samples;
  u->samples=0;
 }
 u->rx=now;u->samples+=x->user_bytes;
 if(mode<4){
  if(!u->open)begin_set(u,now,x->user_bytes);
  u->L=fmax(0,u->L-x->user_bytes);
  if(!u->L || now>u->end){
   u->z=debt(u->z,u->eta,0,!u->L && now<=u->end);
   u->open=0;
  }
 }
}
// Each 64-byte record has distinct producer and receiver fields. Time gates precede use.
static void assist(flow *u,double now,double *pred,double *size,double *sd){
 double limit=mode==5?now:now-lag*.001;
 volatile double *base=info+4096*u->idx;
 while(u->cursor<512){
  volatile double *a=base+8*u->cursor;
  if(!a[0] || a[0]>limit)break;
  if(mode>=4)u->z=debt(u->z,u->eta,1,0);
  u->cursor++;
 }
 if(!u->cursor)return;
 volatile double *a=base+8*(u->cursor-1);
 if(a[1]>0 && mode!=5){
  *pred=a[1];if(mode>=2)*size=a[2];if(mode>=3)*sd=a[3];
 }
 if(mode<4)return;
 u->open=0;
 for(int i=u->done;i<u->cursor;i++){
  a=base+8*i;
  double end=a[0]+.001*u->db;
  if(a[6] && a[6]<=limit){
    u->z=debt(u->z,u->eta,0,a[6]<=end);u->done++;continue;
  }
  if(end<limit){u->done++;continue;}
  u->open=1;u->serial=i+1;u->start=a[0];u->end=end;u->B=a[4];
  u->L=fmax(0,u->B-(a[7]<=limit?a[5]:0));
  if(mode==4){u->L=ceil(u->L/64)*64;u->end=ceil(end*1000/quant)*quant*.001;}
  break;
 }
}
static int ca_block(const uint16_t *map,uint16_t mask,int start,int size,int *at,nr_ul_candidate_t **order,int n){
 int left=budget;
 for(int j=0;j<n;j++)if(order[j]->scheduled)left-=order[j]->sched_pusch.rbSize;
 int len=find_largest_free_block(map,mask,start,size,at);
 return min(left,len);
}
typedef struct{nr_ul_candidate_t *c;double score;int bytes,mcs,limit;} bid;
static int compare_bids(const void *x,const void *y){
 double a=((bid*)x)->score,b=((bid*)y)->score;
 return (a<b)-(a>b);
}
static int allocate_ca(const nr_ul_sched_params_t *p,nr_ul_candidate_t *cs,int n,int predictive){
 bid offers[MAX_MOBILES_PER_GNB];
 int count=0,used=0,grants=0,active=0;
 double now=bwall();
 int slot=p->frame*20+p->slot,k2=(slot-p->dci_frame*20-p->dci_slot+20480)%20480;
 double target=now+.0005*k2;
 for(int j=0;j<n;j++)active+=!cs[j].skipped && cs[j].pending_bytes>0;
 for(int pass=0;pass<2;pass++)for(int j=0;j<n;j++){
  nr_ul_candidate_t *c=cs+j;
  if(c->skipped || c->is_retx!=(pass==0))continue;
  uint16_t *map=p->vrb_map_UL[c->alloc_beam_idx];
  int at,left=find_largest_free_block(map,c->alloc_slbitmap,c->bwp_start,c->bwp_size,&at);
  left=min(left,budget-used);
  if(!pass){
    if(left<c->retx_rbSize)continue;
    c->sched_pusch.rbStart=at;c->sched_pusch.rbSize=c->retx_rbSize;
    if(commit_ul_alloc(p,c)){
      c->scheduled=true;used+=c->retx_rbSize;if(++grants>=p->max_num_ue)return grants;
    }
    continue;
  }
  if(left<p->min_rb)continue;
  flow *u=getflow(c->UE->rnti);if(!u)continue;
  NR_sched_pusch_t *s=&c->sched_pusch;
  int mcs=s->mcs;
  nr_ul_phr_advice_t adv;
  if((c->pcmax || c->ph) && !nr_ul_check_phr(p,c,left,mcs,&adv)){
    left=adv.max_mcs_min_rb.rbSize;if(adv.max_mcs_min_rb.valid)mcs=adv.max_mcs_min_rb.mcs;
  }
  if(left<p->min_rb)continue;
  NR_UE_UL_BWP_t *bwp=&c->UE->current_UL_BWP;
  NR_pusch_dmrs_t dm=get_ul_dmrs_params(p->scc,bwp,&s->tda_info,s->nrOfLayers);
  uint16_t R;uint8_t Qm;
  update_ul_ue_R_Qm(mcs,bwp->mcs_table,bwp->pusch_Config,&R,&Qm);
  int sy=s->tda_info.nrOfSymbols,dr=dm.N_PRB_DMRS*dm.num_dmrs_symb;
  double r=nr_compute_tbs(Qm,R,left,sy,dr,0,0,s->nrOfLayers)/(8.*left);
  if(r<=0)continue;
  if(!u->rate)u->rate=r;
  u->var=.9*u->var+.09*pow(r-u->rate,2);u->rate=.9*u->rate+.1*r;
  double pred=target+.0005*u->pred,size=u->size,sd=sqrt(u->err2);
  if(mode)assist(u,now,&pred,&size,&sd);
  int pending=c->pending_bytes;
  if(mode<4){
    if(u->open && now>u->end)u->open=0;
    if(!u->open && pending)begin_set(u,now,pending);
  }
  int known=pending || (mode>=4 && u->open);
  int probe=!known && (!c->requested_by_dapp || size<1 || c->sched_inactive);
  double ready=known?1:.5*erfc((pred-target+.00025)*1000/(sqrt(2)*fmax(.25,sd)));
  if(!known && c->requested_by_dapp)u->last=pred;
  double B=known && u->open?u->B:fmax(1,size),L=known && u->open?u->L:B;
  int flight=c->UE->UE_sched_ctrl.sched_ul_bytes;
  double Q=known?fmax(pending,L-fmax(0,flight)):L;
  double end=known && u->open?u->end:pred+.001*u->db;
  if(mode>=4 && !u->open && pending){B=L=Q=pending;end=now;}
  double T=0;
  // DD DD DD D S U U. Convert the four UL symbols of S into full-slot equivalents.
  for(int d=1;d<=120 && target+.0005*d<=end;d++){
    int h=(slot+d)%10;T+=(h==7?4.:h>=8?14.:0)/sy;
  }
  if(end<target)T=-1;
  double share=history && u->hist?u->hist:left/(double)max(1,active);
  int m=min((int)ceil(L/r),left);
  double p0=prob(B,L,0,r,T,share,u->var),pm=prob(B,L,m,r,T,share,u->var);
  double pR=predictive?ready:1;
  double zterm=u->z*pR*gain(p0,pm,m),qterm=.01*Q*r*64*pR/scale;
  double score=metric(u->z,gain(p0,pm,m),8*Q,8*r,pR,risk,scale);
  int bytes=ceil(fmin(Q,L)+12);
  if(probe || (score<=0 && known && u->miss>=3)){
    score=.00001+u->miss*.000001;bytes=1;
  }
  // Prevent an unserved SR/BSR from escalating to random access.
  if(pending || c->UE->UE_sched_ctrl.SR){
    if(!u->wait_since)u->wait_since=now;
    if(now-u->wait_since>=.018){
      score=1e12+(now-u->wait_since)*1e6;
      bytes=1;
    }
  }else u->wait_since=0;
  fprintf(bf,"M %.6f %04x %d %d %d %d %.3f %.3f %.3f %.5g %.5g %.5g %.5g %.5g %.5g %.5g %.5g %.5g %.6f %.1f %.3f %.3f %d %d %d %.3f %.3f %.3f %d\n",
    now,c->UE->rnti,slot,u->serial,known,probe,B,L,Q,u->z,r,p0,pm,ready,zterm,qterm,.01+risk*(1-pR),score,pred,size,T,share,m,flight,c->requested_by_dapp,u->var,sd,(end-target)*1000,k2);
  u->miss++;
  if(score>0)offers[count++]=(bid){c,score,bytes,mcs,left};
 }
 qsort(offers,count,sizeof(*offers),compare_bids);
 for(int j=0;j<count && grants<p->max_num_ue;j++){
  bid b=offers[j];nr_ul_candidate_t *c=b.c;
  int at,left=find_largest_free_block(p->vrb_map_UL[c->alloc_beam_idx],c->alloc_slbitmap,c->bwp_start,c->bwp_size,&at);
  left=min(left,min(b.limit,budget-used));if(left<p->min_rb)continue;
  NR_sched_pusch_t *s=&c->sched_pusch;
  NR_UE_UL_BWP_t *bw=&c->UE->current_UL_BWP;
  NR_pusch_dmrs_t dm=get_ul_dmrs_params(p->scc,bw,&s->tda_info,s->nrOfLayers);
  uint16_t R,rb;uint8_t Qm;uint32_t tb;
  update_ul_ue_R_Qm(b.mcs,bw->mcs_table,bw->pusch_Config,&R,&Qm);
  nr_find_nb_rb(Qm,R,bw->transform_precoding,s->nrOfLayers,s->tda_info.nrOfSymbols,
    dm.N_PRB_DMRS*dm.num_dmrs_symb,b.bytes,p->min_rb,left,&tb,&rb);
  if(rb<p->min_rb || rb>left)continue;
  s->rbStart=at;s->rbSize=rb;s->mcs=b.mcs;
  if(commit_ul_alloc(p,c)){
    grants++;used+=rb;c->scheduled=true;
    flow *u=getflow(c->UE->rnti);u->miss=0;u->wait_since=0;u->hist=u->hist?.8*u->hist+.2*rb:rb;
  }
 }
 return grants;
}
static int ca_policy(const nr_ul_sched_params_t*p,nr_ul_candidate_t*c,int n){return allocate_ca(p,c,n,0);}
static int pca_policy(const nr_ul_sched_params_t*p,nr_ul_candidate_t*c,int n){return allocate_ca(p,c,n,1);}
SCHED_REGISTRY_ADD(ul_rb_alloc, completion_aware, ca_policy);
SCHED_REGISTRY_ADD(ul_rb_alloc, predictive_completion_aware, pca_policy);
