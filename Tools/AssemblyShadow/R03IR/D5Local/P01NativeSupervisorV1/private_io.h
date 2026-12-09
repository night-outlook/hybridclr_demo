#ifndef P01_PRIVATE_IO_H
#define P01_PRIVATE_IO_H
#include "store.h"
#include "observer.h"
typedef int (*p01_io_guard)(void *,int cleanup);
#define P01_PRIVATE_IO_DIRS_MAX 33u
#define P01_PRIVATE_IO_SLOTS_MAX 34u
#define P01_PRIVATE_IO_OPERATIONS_MAX 2097280u
enum p01_private_io_reason {
 P01_PRIVATE_IO_OK=0, P01_PRIVATE_IO_ARGUMENT=1, P01_PRIVATE_IO_GUARD=2,
 P01_PRIVATE_IO_OPERATION_LIMIT=3, P01_PRIVATE_IO_SYSCALL=4,
 P01_PRIVATE_IO_IDENTITY=5, P01_PRIVATE_IO_POLICY=6,
 P01_PRIVATE_IO_DISJOINTNESS=7, P01_PRIVATE_IO_LENGTH=8,
 P01_PRIVATE_IO_DIGEST=9, P01_PRIVATE_IO_CLOSE_UNKNOWN=10
};
enum p01_private_io_operation {
 P01_PRIVATE_OP_NONE=0, P01_PRIVATE_OP_OPEN=1, P01_PRIVATE_OP_STAT=2,
 P01_PRIVATE_OP_FCNTL=3, P01_PRIVATE_OP_READ=4, P01_PRIVATE_OP_POLL=5,
 P01_PRIVATE_OP_WRITE=6, P01_PRIVATE_OP_FSYNC=7,
 P01_PRIVATE_OP_FULLFSYNC=8, P01_PRIVATE_OP_CLOSE=9
};
/* Immutable until this thread starts its next public private-I/O operation.
 * Call status_get immediately in the worker; never inspect another thread's TLS.
 * Directory slots are 0..32, object/pipe slot is 33. Unknown-close slots have
 * been discarded and must never be retried. Open slots were not closed.
 */
struct p01_private_io_status {
 uint32_t reason,failed_operation,native_errno,guard_before_failed,guard_after_failed;
 uint32_t operations,closed_count,close_unknown_count,open_count,close_not_attempted_count;
 uint64_t open_slots,close_unknown_slots,acquired_bytes,written_bytes;
};
void p01_private_io_status_get(struct p01_private_io_status *);
/* Worker-only operations. Failure can leave held descriptors unresolved;
 * caller invalidates and exits within its controller policy, never retries. */
int p01_pipe_read(int fd,void *,size_t capacity,size_t *length,p01_io_guard,void *);
int p01_private_result(const struct p01_store_scope *,const void *,size_t,
                       p01_io_guard,void *);
int p01_self_compare(const char *path,size_t expected_bytes,const char *sha,
                      uint64_t uid,void *scratch,size_t scratch_size,
                      p01_io_guard,void *);
#endif
