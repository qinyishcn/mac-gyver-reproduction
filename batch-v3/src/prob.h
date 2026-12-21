#pragma once
#include <math.h>
static double debt(double z,double eta,int arrivals,int completed){
  return fmax(0,z+eta*arrivals-completed);
}
static double prob(double B,double L,double a,double r,double T,double share,double var){
  if(B<=0 || T<0)return 0;
  if(L<=0)return 1;
  double rho=(B-L+a*r+T*share*r)/B;
  double sigma=share*sqrt(T*fmax(0,var))/B;
  return sigma>1e-12 ? .5*erfc((1-rho)/(sqrt(2)*sigma)) : rho>=1-1e-12;
}
static double gain(double p0,double pm,int m){return m>0?(pm-p0)/m:0;}
static double metric(double z,double g,double Q,double r,double p,double risk,double scale){
  return z*p*g+.01*Q*r*p/scale-.01-risk*(1-p);
}
