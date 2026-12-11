"""Closed-form expectations, using no project or probe imports and no captured rows."""
import sys

OBJECT = 1 << 33
N = 1 << 20
W = 1 << 16


def mask(count):
    return (1 << count) - 1


def blocks(n, size):
    return (n + size - 1) // size


def row(name, operations, *, error=0, failed=0, reads=0, polls=0, writes=0,
        syncs=0, acquired=0, written=0, returned=0, closed=0, held=0,
        uncertain=0, hashed=False, before=0, after=0):
    guards = 2 * operations + 2 * int(hashed) + before
    print(name, -int(bool(error)), error, failed, operations, reads, polls, writes,
          syncs, acquired, written, returned, closed, held, uncertain, guards,
          before, after, sep="\t")


def fifo(name, size, retries=0, chunk=4096, overflow=False, eof=True, uncertain=False):
    reads = retries + blocks(size, chunk) + int(eof)
    operations = 3 + reads + retries + int(eof)
    reason = 10 if uncertain else 8 if overflow else 0 if eof else 3
    row(name, operations, error=reason, failed=9 if uncertain else 0 if eof else 4,
        reads=reads, polls=retries, acquired=size, returned=0 if reason else size,
        closed=int(not reason), held=0 if eof else OBJECT, uncertain=OBJECT if uncertain else 0)


def image(name, depth, size, chunk=65536):
    reads = blocks(size, chunk) + 1
    row(name, 7 * depth + 5 + reads, reads=reads, acquired=size, closed=depth + 1, hashed=True)


def result(name, depth, size, attempts=None):
    writes = attempts if attempts is not None else blocks(size, 4096)
    row(name, 7 * depth + 7 + writes, writes=writes, syncs=2, written=size, closed=depth + 1)


def close_failure(name, depth, slot):
    # One successful write. Before close: 4D-1 open chain, 3 object,
    # 1 write, 2 syncs, 2 metadata rechecks, 2D directory rechecks.
    prior = 0 if slot == 33 else depth - slot
    row(name, 6 * depth + 7 + prior + 1, error=10, failed=9, writes=1,
        syncs=2, written=1, closed=prior, held=mask(min(slot, depth)), uncertain=1 << slot)


def cases():
    fifo("request_full", 524288)
    fifo("input_full", 4096)
    fifo("request_over", 524289, overflow=True, eof=False)
    fifo("input_over", 4097, overflow=True, eof=False)
    fifo("request_unit", 524288, chunk=1)
    fifo("retry_then_eof", 0, N - 1)
    fifo("retry_exhausted", 0, N, eof=False)
    fifo("last_positive", 1, N - 1, eof=False)
    fifo("latest_nonempty", 1, N - 2)
    fifo("late_full_request", 524288, N - 129)
    fifo("interrupted_poll", 7, 3)
    fifo("would_block", 7, 1)
    row("stop_before_read", 3, error=2, failed=4, held=OBJECT, before=1)
    row("stop_after_read", 4, error=2, failed=4, held=OBJECT, after=1, reads=1, acquired=7)
    fifo("uncertain_pipe", 7, uncertain=True)

    image("image_root", 1, 1)
    image("image_nominal", 5, N)
    image("image_max_ops", 33, N - 1, 1)
    row("image_missing_eof", 4 * 33 + 2 + N, error=8, failed=4,
        reads=N, acquired=N, held=mask(34))
    held = mask(5) | OBJECT
    row("image_interrupted", 23, error=4, failed=4, reads=1, held=held)
    row("image_post_open_stop", 21, error=2, failed=1, after=1, held=held)
    row("image_post_hash_stop", 24, error=2, reads=2, acquired=8, after=1, hashed=True, held=held)

    result("result_root", 1, 1)
    result("result_nominal", 5, 37124)
    result("result_full", 5, W)
    result("result_max_ops", 33, W, W)
    result("result_last_write", 5, 1, W)
    row("result_no_progress", 22 + W, error=3, failed=6, writes=W, held=held)
    row("result_one_short", 22 + W, error=3, failed=6, writes=W, written=W - 1, held=held)
    row("result_zero", 23, error=4, failed=6, writes=1, held=held)
    row("result_oversize", 0, error=1)
    close_failure("result_uncertain_object", 5, 33)
    close_failure("result_uncertain_dir", 5, 2)
    row("result_before_close", 37, error=2, failed=9, writes=1, syncs=2,
        written=1, held=held, before=1)
    row("result_after_close", 38, error=2, failed=9, writes=1, syncs=2,
        written=1, held=mask(5), closed=1, after=1)
    row("too_deep", 4 * 33 - 1, error=1, held=mask(33))
    for depth in range(1, 34):
        image(f"image_depth_{depth}", depth, 65537)
        result(f"result_depth_{depth}", depth, 4097)
    for slot in reversed(range(34)):
        close_failure(f"uncertain_slot_{slot}", 33, slot)


def bounds():
    # Widths in request.c. Ordinary wire bytes omit NUL and the runtime-only pin.
    common = 8 + 5 * 4 + 19 * 2 + 3 * 8 + 3 * 4 + 2 * 4095 + 17 * 64 + 64 * 16
    call = common - 4095 - 64
    observe = call - 64
    fixed = 3 * 4 + 14 * 66 + 5 * 2 + 6 * 4 + 2 * 2
    tables = 64 * 1128 + 128 * (402 + 1054 + 1026 + 72)
    suffix = fixed + tables + (2 + 4) * 512
    fifo_max = 3 + 2 * N
    self_max = 7 * 33 + 5 + N
    linux = 7 * 33 + 7 + W
    return dict(outerMax=common, callMax=call, observeCommonMax=observe,
                profileFixed=fixed, profileMax=suffix, observeMax=observe + suffix,
                shapeOnlyMax=common + fixed + tables + 6 * 2048,
                fifoMax=fifo_max, privateMargin=2097280 - fifo_max,
                nonemptyFifoMax=fifo_max - 1, selfMax=self_max,
                linuxResultMax=linux, darwinResultMax=linux + 1,
                observePrivateDarwin=fifo_max - 1 + linux + 1,
                qualifyPrivate=fifo_max - 1 + self_max, callPrivate=2 * fifo_max - 1)


if __name__ == "__main__":
    if sys.argv[1:] == ["bounds"]:
        for key, value in bounds().items():
            print(key, value, sep="\t")
    elif not sys.argv[1:]:
        cases()
    else:
        raise SystemExit(2)
