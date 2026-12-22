#pragma once
#include <arpa/inet.h>
#include <time.h>
#include <string.h>
typedef struct {
 double at;
 int ue,mode,id,ip_id,offset,size,head,total;
 unsigned count;
 unsigned char key[6];
} CaNotice;
static inline struct sockaddr_in ca_endpoint(void){
 return (struct sockaddr_in){.sin_family=AF_INET,.sin_port=htons(38472),.sin_addr.s_addr=htonl(INADDR_LOOPBACK)};
}
