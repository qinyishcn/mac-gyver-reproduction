#pragma once
#include <math.h>
#include <stdint.h>
static inline int ca_diff(int a,int b){return (a-b+30720)%20480-10240;}
static inline double ca_z(double z,double eta,int arrivals,int ok){return fmax(0,z+eta*arrivals-ok);}
static inline double ca_prob(double need,double now,double mean,double variance){
 if(need<=now)return 1;
 if(variance<=0)return now+mean>=need;
 return .5*erfc((need-now-mean)/sqrt(2*variance));
}
static inline double ca_score(double z,double delta,double queue_B,double bytes,int m){
 return z*delta/m+.01*(.008*queue_B)*(.008*bytes/m)-.01;
}
static inline int ca_mark(uint8_t *map,int lo,int hi,int size){
 int n=0;
 for(int k=lo<0?0:lo;k<hi&&k<size;k++)if(!map[k])map[k]=1,n++;
 return n;
}
static inline int ca_usable(int gap,int k2,double left_ms,int symbols){
 return gap>0 && symbols>0 && .5*(gap+k2)+.5<=left_ms;
}
static inline int ca_empty(int crc,int user){return crc==1&&user==0;}
static inline int ca_before(int tier1,double m1,int tier2,double m2){
 return tier1<tier2||(tier1==tier2&&m1>m2);
}
