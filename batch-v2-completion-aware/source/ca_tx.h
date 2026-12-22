#include <stdlib.h>
#include "ca_wire.h"
#include <ifaddrs.h>
static unsigned ca_be(const unsigned char*p){return 256*p[0]+p[1];}
static void ca_notice(const unsigned char*ip,int len,int ue_head,char*enc,int pdcp,unsigned count){
 static int fd=-1,ue=-1;
 if(len<28||ip[0]!=0x45||ca_be(ip+2)!=len||ip[16]!=10||ip[17]!=72||ip[19]!=135)return;
 int frag=8*(ca_be(ip+6)&8191);
 int mode=ip[9]==1&&ip[20]==0&&len==328?1:ip[9]==17?(frag||ca_be(ip+20)==5500?3:len==328?2:0):0;
 if(!mode)return;
 struct timespec ts;
 clock_gettime(CLOCK_REALTIME,&ts);
 if(ue<0&&getenv("NODE_NUMBER"))ue=atoi(getenv("NODE_NUMBER"));
 if(ue<0){
  struct ifaddrs *list=NULL;
  if(!getifaddrs(&list)){
   for(struct ifaddrs *p=list;p;p=p->ifa_next){
    int n;
    if(p->ifa_addr&&p->ifa_addr->sa_family==AF_INET&&sscanf(p->ifa_name,"oaitun_ue%d",&n)==1&&
       !memcmp(ip+12,&((struct sockaddr_in*)p->ifa_addr)->sin_addr,4))ue=n-1;
   }
   freeifaddrs(list);
  }
 }
 if(fd<0)fd=socket(AF_INET,SOCK_DGRAM|SOCK_NONBLOCK,0);
 int hdr=frag?20:28;
 CaNotice n={.at=ts.tv_sec+1e-9*ts.tv_nsec,.ue=ue,.mode=mode,.ip_id=ca_be(ip+4),
   .id=frag?-1:mode==1?(int)ca_be(ip+26):mode==3?(int)ca_be(ip+22):(int)ca_be(ip+38),
   .offset=frag?frag-8:0,.size=len-hdr,.head=pdcp+ue_head+hdr,.total=mode==3?1536:300,.count=count};
 memcpy(n.key,enc,6);
 struct sockaddr_in dst=ca_endpoint();
 sendto(fd,&n,sizeof n,MSG_DONTWAIT,(void*)&dst,sizeof dst);
}
