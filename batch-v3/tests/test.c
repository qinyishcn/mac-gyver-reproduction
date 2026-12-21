#include "../src/prob.h"
#include <assert.h>
int main(void){
 assert(debt(0,.98,0,1)==0 && fabs(debt(1,.98,1,1)-.98)<1e-9);
 assert(prob(100,100,5,10,1,5,0)==1);
 assert(prob(100,100,4,10,1,5,0)==0);
 assert(prob(100,100,5,10,1,5,1)==.5);
 assert(fabs(prob(100,100,6,10,1,5,4)-.841344746)<1e-8);
 assert(prob(100,0,0,0,0,0,0)==1 && prob(100,1,1,10,-1,1,1)==0);
 assert(gain(.2,.5,0)==0 && fabs(gain(.1,.7,3)-.2)<1e-8);
 assert(metric(1,1,4,6,0,.1,1)<0 && fabs(metric(1,.2,4,6,1,.1,1)-.43)<1e-8);
}
