#ifndef P01_PACKET_H
#define P01_PACKET_H
#include "json.h"
enum p01_packet { P01_PACKET_INVALID=0, P01_PACKET_REFUSAL=1, P01_PACKET_PARTIAL2=2 };
/* Envelope classification only. It never authenticates a producer or repeats
 * the pinned reader's archived-record validation. Actual wait/capture is input. */
enum p01_packet p01_packet_classify(p01_json *,const void *,size_t,
                                  int normal_exit,int exit_code);
#endif
