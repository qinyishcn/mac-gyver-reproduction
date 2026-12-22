#include <assert.h>
#include <stdio.h>
#include "../source/ca_math.h"
int main(void){
 // 2 future opportunities of 5 RB, E[r]=10, Var[r]=4. B=200, L=100.
 double mu=2*5*10,var=25*2*4;
 assert(ca_prob(100,0,mu,var)==.5);
 assert(fabs(ca_prob(100,sqrt(var),mu,var)-.841344746)<1e-8);
 assert(ca_prob(10,10,0,0)==1 && ca_prob(10,9,0,0)==0 && ca_prob(0,0,0,0)==1);
 for(int i=0;i<200;i++){double x=ca_prob(130,i,mu,var);assert(x>=0&&x<=1&&x<=ca_prob(130,i+1,mu,var));}
 assert(fabs(ca_z(ca_z(0,.95,1,0),.95,1,1)-.9)<1e-8&&ca_z(0,.95,0,1)==0);
 assert(ca_diff(2,20478)==4);
 // DDDDDDDSUU, dci=3, K2=4 reaches S at 7. Only 8,9 until 4 ms.
 int seen=0;
 for(int j=0;j<20;j++)seen+=ca_usable(j,4,4,(7+j)%10>=7?3:0);
 assert(seen==2&&!ca_usable(1,4,2.5,14)&&!ca_usable(1,4,-1,14));
 uint8_t map[1536]={0};
 assert(ca_mark(map,0,1472,1536)==1472&&ca_mark(map,0,1472,1536)==0&&ca_mark(map,1472,1540,1536)==64);
 assert(!ca_empty(0,0)&&ca_empty(1,0)&&!ca_empty(1,4));
 assert(fabs(ca_score(2,.5,125,125,10)-.091)<1e-8);
 // One 10-RB block, candidate 1 PF=5, candidate 2 PF=2, CA prioritizes 2.
 double pf[]={5,2},score[]={ca_score(1,.2,300,300,10),ca_score(2,.9,300,300,10)};
 int chosen=ca_before(1,score[1],1,score[0]);
 assert(pf[0]>pf[1]&&chosen==1&&ca_before(0,-1,1,score[1]));
 printf("PASS P,delta,units,Z,K2,TDD,SI,HARQ,empty. PF picks 0, CA picks %d (%.6f vs %.6f), 10/10 RB\n",chosen,score[0],score[1]);
}
