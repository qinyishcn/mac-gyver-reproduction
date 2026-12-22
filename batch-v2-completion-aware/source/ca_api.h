#pragma once
void ca_reset(void);
void ca_drain(void);
void ca_predict(int r,int target,double pred,int normal);
void ca_segment(int r,int pid,const unsigned char*b,int length);
void ca_grant(int r,int dci,int target,int pid,int round,int rb,int sy,int mcs,int tbs,int pro);
void ca_feedback(int r,int slot,int pid,int ok,int user,int pad);
void ca_capacity(gNB_MAC_INST *mac,int frame,int slot);
void ca_dispatch(const nr_ul_sched_params_t*p,nr_ul_candidate_t*c,int n);
extern int ca_shadow;
extern int ca_source;
