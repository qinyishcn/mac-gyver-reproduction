#include "ca_wire.h"
static void ca_air(int r,int target,int pid,int ack){
 static int fd=-1;
 if(fd<0)fd=socket(AF_INET,SOCK_DGRAM|SOCK_NONBLOCK,0);
 struct timespec t;clock_gettime(CLOCK_REALTIME,&t);
 CaNotice n={.at=t.tv_sec+1e-9*t.tv_nsec,.mode=0,.id=r,.offset=target,.size=pid,.head=ack};
 struct sockaddr_in dest=ca_endpoint();
 sendto(fd,&n,sizeof n,MSG_DONTWAIT,(void*)&dest,sizeof dest);
}
