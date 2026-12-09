#ifndef P01_CONTROL_H
#define P01_CONTROL_H
#include <stdbool.h>
#include <stdint.h>
#define P01_NS UINT64_C(1000000000)
enum p01_phase { P01_SETUP, P01_ACTIVE, P01_RETAIN, P01_CLEANUP, P01_COMPLETE, P01_INVALID };
enum p01_action { P01_ACTION_NONE=0, P01_ACTION_TERM=1, P01_ACTION_KILL=2, P01_ACTION_STOP=4 };
enum p01_fault { P01_FAULT_NONE, P01_FAULT_CLOCK, P01_FAULT_SETUP, P01_FAULT_PROCESS,
 P01_FAULT_PACKET, P01_FAULT_STORAGE, P01_FAULT_DEADLINE, P01_FAULT_INTERRUPTED, P01_FAULT_PROTOCOL };
typedef struct {
 enum p01_phase phase; enum p01_fault reason;
 uint64_t last_ns,setup_end_ns,t0_ns,attempt_end_ns,first_fault_ns,kill_ns,cleanup_end_ns;
 unsigned attempts; bool term_issued,kill_issued,stop_issued;
} p01_control;
int p01_control_init(p01_control *s,uint64_t now_ns,unsigned setup_seconds);
int p01_control_submit(p01_control *s,uint64_t now_ns,bool durable_consumption);
void p01_control_fault(p01_control *s,enum p01_fault reason,uint64_t when_ns);
void p01_control_kill_started(p01_control *s,uint64_t when_ns);
unsigned p01_control_tick(p01_control *s,uint64_t now_ns);
int p01_control_process_complete(p01_control *s,uint64_t now_ns,bool exact_wait_and_capture,bool partial2);
int p01_control_retained(p01_control *s,uint64_t now_ns,bool complete_and_closed);
bool p01_control_accepted(const p01_control *s);
#endif
