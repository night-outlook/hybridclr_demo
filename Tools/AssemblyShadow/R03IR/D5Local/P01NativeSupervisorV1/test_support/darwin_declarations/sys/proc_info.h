#include <stdint.h>
#define PROC_PIDLISTFDS 1
struct proc_fdinfo { int32_t proc_fd; uint32_t proc_fdtype; };
