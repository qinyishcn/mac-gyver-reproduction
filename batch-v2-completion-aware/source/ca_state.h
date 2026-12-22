#include "ca_wire.h"
#include "ca_math.h"
#include "ca_api.h"
#include "ca_settings.h"
extern FILE *bf;
extern double bwall(void);
extern int bseq;
extern int macemu_gnb_get_ue_id(uint16_t r);
enum { NUSER=16, DEPTH=64 };
typedef struct {
 int id,ip_id,total,done,mode;
 double at;
 uint8_t seen[1536];
} Flow;
typedef struct {CaNotice f; int idx,sn;} Frag;
typedef struct {
 Flow set[DEPTH];
 Frag frag[2*DEPTH];
 int w,v,normal,target,flight[32],issued[32],last_size;
 double z,pred,rate,var;
} Uplink;
static Uplink users[NUSER];
static int sock=-1;
static Uplink* mobile(int r){
 int u=macemu_gnb_get_ue_id(r);
 return &users[u>=0&&u<15?u:15];
}
void ca_reset(void){
 if(sock<0){
  sock=socket(AF_INET,SOCK_DGRAM|SOCK_NONBLOCK,0);
  struct sockaddr_in addr=ca_endpoint();
  AssertFatal(bind(sock,(void*)&addr,sizeof addr)==0,"notice bind failed\n");
 }
 memset(users,0,sizeof users);
}
void ca_drain(void){
 CaNotice a;
 while(sock>=0&&recv(sock,&a,sizeof a,MSG_DONTWAIT)==sizeof a){
  if(a.mode==0){fprintf(bf,"T %.9f %d %d %d %d\n",a.at,a.id,a.offset,a.size,a.head);continue;}
  if(a.ue<0||a.ue>=15||a.offset<0||a.offset+a.size>a.total){fprintf(bf,"BAD notice %d\n",a.ue);continue;}
  Uplink*u=users+a.ue;
  int idx=u->w%DEPTH;
  if(a.offset==0){
   idx=++u->w%DEPTH;
   u->set[idx]=(Flow){.id=a.id,.ip_id=a.ip_id,.total=a.total,.at=a.at,.mode=a.mode};
   u->last_size=a.total;
   u->z=ca_z(u->z,CA_ETA,1,0);
  }else if(u->set[idx].ip_id!=a.ip_id){fprintf(bf,"BAD frag %d\n",a.ue);continue;}
  u->frag[++u->v%(2*DEPTH)]=(Frag){.idx=idx,.sn=-1,.f=a};
  fprintf(bf,"I %.9f %.9f %d %d %d %u %d %d %d %.4f\n",a.at,bwall(),a.ue,a.mode,u->set[idx].id,a.count,a.offset,a.size,a.head,u->z);
 }
}
void ca_predict(int r,int target,double pred,int normal){
 Uplink*u=mobile(r);
 u->target=target;u->pred=pred;u->normal=normal;
}
void ca_segment(int r,int pid,const unsigned char*b,int length){
 if(pid<0||length<3||!(b[0]&128))return;
 int t=mobile(r)->issued[pid];
 ca_drain();
 int sn=((b[0]&3)<<16)|(b[1]<<8)|b[2], off=(b[0]&32)!=0;
 int so=off&&length>=5?256*b[3]+b[4]:0,h=off?5:3;
 Uplink*u=mobile(r);
 for(int j=0;j<2*DEPTH&&j<u->v;j++){
  Frag*g=u->frag+(u->v-j)%(2*DEPTH);
  if(off?sn!=g->sn&&sn!=(g->f.count&262143):(length<=h||memcmp(g->f.key,b+h,min(6,length-h))||(length<h+6&&sn!=(g->f.count&262143))))continue;
  g->sn=sn;
  Flow*f=u->set+g->idx;
  if(f->ip_id!=g->f.ip_id)break;
  int lo=so-g->f.head,hi=lo+length-h;
  int count=ca_mark(f->seen,g->f.offset+max(0,lo),g->f.offset+min(g->f.size,hi),f->total);
  f->done+=count;
  double now=bwall();
  if(count&&f->done==f->total&&now-f->at<=CA_MS/1000.)u->z=ca_z(u->z,CA_ETA,0,1);
  fprintf(bf,"X %.9f %d %d %d %d %d %d %d %d %d %.4f\n",now,r,t,f->id,sn,so,length,count,f->done,g->f.count,u->z);
  return;
 }
 fprintf(bf,"? %.9f %d %d %d %d %d %02x%02x%02x\n",bwall(),r,t,sn,so,length,b[0],b[1],b[2]);
}
void ca_grant(int r,int dci,int target,int pid,int round,int rb,int sy,int mcs,int tbs,int pro){
 Uplink*u=mobile(r);
 u->issued[pid]=target;
 u->flight[pid]=max(0,tbs-52);
 double rate=(double)u->flight[pid]/rb/sy, d=rate-u->rate;
 if(!u->rate)u->rate=rate;
 else u->rate+=.15*d,u->var=.85*(u->var+.15*d*d);
 fprintf(bf,"H %.9f %d %d %d %d %d %d %d %d %d %d\n",bwall(),r,dci,target,pid,round,rb,sy,mcs,tbs,pro);
}
void ca_feedback(int r,int slot,int pid,int ok,int user,int pad){
 Uplink*u=mobile(r);
 u->flight[pid]=0;
 fprintf(bf,"F %.9f %d %d %d %d %d %d %d %d\n",bwall(),r,u->issued[pid],pid,ok,user,pad,ca_empty(ok,user),slot);
}
// Largest reachable PUSCH symbol mask. The physical slot map already includes issued grants.
static int geometry(gNB_MAC_INST*m,int frame,int slot,int*free_rb,int*symbols){
 int index=ul_buffer_index(frame,slot,20,m->vrb_map_UL_size);
 uint16_t*map=&m->common_channels[0].vrb_map_UL[0][index*MAX_BWP_SIZE];
 int best=0;
 *symbols=*free_rb=0;
 for(int k=4;k<=13;k++){
  if(!is_dl_slot((slot+20-k)%20,&m->frame_structure))continue;
  const NR_tda_info_t*list=NULL;
  int n=get_num_ul_tda(m,slot,k,&list);
  for(int j=0;j<n;j++){
   const NR_tda_info_t*t=list+j;
   int mask=SL_to_bitmap(t->startSymbolIndex,t->nrOfSymbols),free=0;
   for(int i=0;i<106;i++)free+=!(map[i]&mask);
   int score=free*t->nrOfSymbols;
   if(score>best)best=score,*free_rb=free,*symbols=t->nrOfSymbols;
  }
 }
 return best;
}
void ca_capacity(gNB_MAC_INST*m,int frame,int slot){
 if(bf&&bseq>0&&is_ul_slot(slot,&m->frame_structure)){
  int free,sy;
  int avail=geometry(m,frame,slot,&free,&sy);
  fprintf(bf,"K %.9f %d %d %d %d\n",bwall(),20*frame+slot,avail,free,sy);
 }
}
