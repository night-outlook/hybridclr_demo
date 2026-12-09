#include <stdint.h>
#include <time.h>
struct kevent { uintptr_t ident; int16_t filter; uint16_t flags; uint32_t fflags; intptr_t data; void *udata; };
#define EVFILT_READ (-1)
#define EVFILT_WRITE (-2)
#define EVFILT_PROC (-5)
#define EV_ADD 1
#define EV_CLEAR 32
#define EV_RECEIPT 64
#define EV_ERROR 16384
#define NOTE_EXEC 0x20000000
#define NOTE_EXIT 0x80000000
#define EV_SET(k,a,b,c,d,e,f) do { (k)->ident=(a);(k)->filter=(b);(k)->flags=(c);(k)->fflags=(d);(k)->data=(e);(k)->udata=(f); } while(0)
int kqueue(void);
int kevent(int,const struct kevent *,int,struct kevent *,int,const struct timespec *);
