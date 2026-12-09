#include "control.h"
#include <limits.h>
#include <string.h>
static uint64_t minimum(uint64_t a,uint64_t b){return a<b?a:b;}
static uint64_t plus(uint64_t a,uint64_t b){return UINT64_MAX-a<b?UINT64_MAX:a+b;}
int p01_control_init(p01_control *s,uint64_t now,unsigned setup_seconds) {
 memset(s,0,sizeof *s);s->phase=P01_SETUP;s->last_ns=now;
 if(!now||!setup_seconds||setup_seconds>120||UINT64_MAX-now<310*P01_NS){s->phase=P01_INVALID;s->reason=P01_FAULT_CLOCK;return -1;}
 s->setup_end_ns=now+setup_seconds*P01_NS;return 0;
}
void p01_control_fault(p01_control *s,enum p01_fault reason,uint64_t when) {
 if(s->phase==P01_COMPLETE||s->phase==P01_INVALID)return;
 if(!when)when=s->last_ns?s->last_ns:1;
 if(s->phase==P01_SETUP&&when>=s->setup_end_ns){when=s->setup_end_ns;reason=P01_FAULT_SETUP;}
 if((s->phase==P01_ACTIVE||s->phase==P01_RETAIN)&&when>=s->attempt_end_ns){when=s->attempt_end_ns;reason=P01_FAULT_DEADLINE;}
 if(!s->first_fault_ns||when<s->first_fault_ns){s->first_fault_ns=when;s->reason=reason;}
 s->cleanup_end_ns=plus(s->first_fault_ns,10*P01_NS);
 if(s->kill_ns)s->cleanup_end_ns=minimum(s->cleanup_end_ns,plus(s->kill_ns,5*P01_NS));
 s->phase=P01_CLEANUP;
}
void p01_control_kill_started(p01_control *s,uint64_t when) {
 if(!s->first_fault_ns||!when||when<s->first_fault_ns)return;
 if(!s->kill_ns||when<s->kill_ns)s->kill_ns=when;
 s->cleanup_end_ns=minimum(s->cleanup_end_ns,plus(s->kill_ns,5*P01_NS));
 s->kill_issued=true;
}
static void check_time(p01_control *s,uint64_t now) {
 if(s->phase==P01_COMPLETE||s->phase==P01_INVALID)return;
 if(!now||now<s->last_ns){p01_control_fault(s,P01_FAULT_CLOCK,s->last_ns);s->phase=P01_INVALID;return;}
 else s->last_ns=now;
 if(s->phase==P01_SETUP&&now>=s->setup_end_ns)p01_control_fault(s,P01_FAULT_SETUP,s->setup_end_ns);
 if((s->phase==P01_ACTIVE||s->phase==P01_RETAIN)&&now>=s->attempt_end_ns)p01_control_fault(s,P01_FAULT_DEADLINE,s->attempt_end_ns);
}
unsigned p01_control_tick(p01_control *s,uint64_t now) {
 unsigned a=0;check_time(s,now);
 if(s->phase==P01_INVALID&&!s->stop_issued){s->stop_issued=true;return P01_ACTION_STOP;}
 if(s->phase==P01_CLEANUP){
  if(now>=s->cleanup_end_ns){s->phase=P01_INVALID;if(!s->stop_issued){s->stop_issued=true;return P01_ACTION_STOP;}return 0;}
  if(!s->term_issued&&!s->kill_issued){s->term_issued=true;a|=P01_ACTION_TERM;}
  if(!s->kill_issued&&now>=plus(s->first_fault_ns,5*P01_NS)){p01_control_kill_started(s,now);a|=P01_ACTION_KILL;}
 }
 return a;
}
int p01_control_submit(p01_control *s,uint64_t now,bool consumed) {
 check_time(s,now);
 if(s->phase!=P01_SETUP||s->attempts||!consumed){p01_control_fault(s,P01_FAULT_PROTOCOL,now);return -1;}
 if(UINT64_MAX-now<310*P01_NS){p01_control_fault(s,P01_FAULT_CLOCK,now);s->phase=P01_INVALID;return -1;}
 s->attempts=1;s->t0_ns=now;s->attempt_end_ns=now+300*P01_NS;s->phase=P01_ACTIVE;return 0;
}
int p01_control_process_complete(p01_control *s,uint64_t now,bool clean,bool packet) {
 check_time(s,now);
 if(s->phase!=P01_ACTIVE)return -1;
 if(!clean||!packet){p01_control_fault(s,clean?P01_FAULT_PACKET:P01_FAULT_PROCESS,now);return -1;}
 s->phase=P01_RETAIN;return 0;
}
int p01_control_retained(p01_control *s,uint64_t now,bool complete) {
 check_time(s,now);
 if(s->phase!=P01_RETAIN||s->first_fault_ns)return -1;
 if(!complete){p01_control_fault(s,P01_FAULT_STORAGE,now);return -1;}
 s->phase=P01_COMPLETE;return 0;
}
bool p01_control_accepted(const p01_control *s) {
 return s->phase==P01_COMPLETE&&s->attempts==1&&!s->first_fault_ns&&s->last_ns<s->attempt_end_ns;
}
