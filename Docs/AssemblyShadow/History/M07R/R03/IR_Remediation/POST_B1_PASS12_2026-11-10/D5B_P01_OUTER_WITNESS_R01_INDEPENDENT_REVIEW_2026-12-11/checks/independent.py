"""Bounded, synthetic source-host review. No original test imports or target I/O."""
import sys
import json
from collections import Counter
from dataclasses import replace
from hashlib import sha256
from itertools import permutations, product

sys.path.append(".")
import outer_witness as w

MISSING = ("IndependentOriginAndCustody", "ActualLiveWait",
           "InternalDecisionAndTiming", "FinalRetentionAndClose")
ZERO = bytes(32)
MAX = (1 << 64) - 1
MODES = (1, 2, 3)
SLOTS = ("Stdin", "Request", "Stdout", "Stderr", "Input")
PIN_NAMES = ("controller", "platform", "channel_plan", "interval", "session",
             "stable_scope", "approval", "bootstrap", "release", "invocation",
             "image", "request", "input_pin")
COUNTS = Counter()


def require(cond, diagnostic):
    if not cond:
        raise RuntimeError(diagnostic)


def digest(data):
    return sha256(data).digest()


def lab(i):
    return bytes([i]) * 32


def little(n, width):
    return n.to_bytes(width, "little")


def ordinary(mode):
    return [1, 4, 2, 3, 5, 6] + ([7, 8] if mode == 3 else []) + [9, 10, 11, 17]


def make(mode, out=b"", err=b"", wait=2, status=0, all_events=False, wide=False):
    # Construct fields by name, independent of the codec's positional constructors.
    call = mode == 3
    req = b"R" * 524288 if wide else b"fabricated"
    inp = (b"I" * 4096 if wide else b"x") if call else b""
    refs = {k: lab(i + 1) for i, k in enumerate(PIN_NAMES[:11])}
    refs.update(request=digest(req), input_pin=digest(inp) if call else ZERO)
    b = w.Binding(mode=mode, limit_ns=(810 if mode == 1 else 490) * 10**9,
                  request_bytes=len(req), input_bytes=len(inp), **refs)
    payloads = [b"", req, out, err] + ([inp] if call else [])
    channels = tuple(w.Channel(state=3, local_close=2, peer_copy_close=2, blocked=1,
                               count=len(data), digest=digest(data) if data else ZERO,
                               pipe=lab(30 + i)) for i, data in enumerate(payloads))
    order = ordinary(mode)
    if all_events:
        order[-1:] = [12, 13, 14, 15, 16, 17]
    return w.Snapshot(binding=b, creation=3, wait=wait, status=status, instance=lab(16),
                      waited_instance=lab(16), observed_image=lab(11), channels=channels,
                      events=tuple(w.Event(tag=t, ns=i) for i, t in enumerate(order)),
                      stdout=out, stderr=err)


def wire(s):
    # Independent little-endian layout, also used to make noncanonical inputs.
    b = s.binding
    fields = [b"P01OWR1\n", bytes([0, b.mode, s.creation, s.wait, s.status, len(s.events)]),
              little(b.request_bytes, 4), little(b.input_bytes, 4), little(b.limit_ns, 8)]
    fields.extend(getattr(b, n) for n in PIN_NAMES)
    fields.extend([s.instance, s.waited_instance, s.observed_image])
    for ch in s.channels:
        fields.extend([bytes([ch.state, ch.local_close, ch.peer_copy_close, ch.blocked]),
                       little(ch.count, 4), ch.digest, ch.pipe])
    for e in s.events:
        fields.extend([bytes([e.tag, int(e.ns is not None)]), little(e.ns or 0, 8)])
    fields.extend([little(len(s.stdout), 2), little(len(s.stderr), 2), s.stdout, s.stderr])
    return b"".join(fields)


def evidence(raw, b):
    result = w.decode(raw, digest(raw), b)
    require((result.disposition, result.authority, result.unresolved) ==
            ("Unadjudicated", "EvidenceOnly", MISSING), "authority changed")
    require(result.snapshot.binding == b and wire(result.snapshot) == raw and
            w.encode(result.snapshot) == raw, "canonical or binding mismatch")
    require(len(result.discrepancies) == len(set(result.discrepancies)), "duplicate issue")
    COUNTS["verifiedDecodes"] += 1
    if not result.discrepancies:
        COUNTS["noListedDiscrepancy"] += 1
    return result


def check(s, *issues, exact=True):
    raw = wire(s)
    result = evidence(raw, s.binding)
    require(s == result.snapshot and w.encode(s) == raw, "field mismatch")
    actual = set(result.discrepancies)
    require(set(issues) == actual if exact else set(issues) <= actual, (issues, actual))
    return raw


def reject(raw, b, group, pin=None):
    try:
        w.decode(raw, digest(raw) if pin is None else pin, b)
    except ValueError as ex:
        require(ex.args == ("InvalidWitness",), "wrong refusal")
        COUNTS[group] += 1
        return
    raise RuntimeError(group)


def bad(s):
    reject(wire(s), s.binding, "noncanonicalWithNewPin")


def channel(s, index, **edits):
    cs = list(s.channels)
    cs[index] = replace(cs[index], **edits)
    return replace(s, channels=tuple(cs))


def schedule(s, tags):
    return replace(s, events=tuple(w.Event(tag=t, ns=i) for i, t in enumerate(tags)))


def outputs(out, err):
    return [k + suffix for k, stream in (("Stdout", out), ("Stderr", err))
            for suffix, yes in (("Nonempty", len(stream) > 0), ("Overflow", len(stream) == 4097)) if yes]


def matrix():
    baseline = {}
    maximum = {}
    ordered = {}
    for m in MODES:
        s = make(m)
        raw = check(s)
        require(len(raw) == (1026 if m == 3 else 934), "ordinary size")
        baseline[m] = dict(bytes=len(raw), sha256=digest(raw).hex())
        for n in range(len(raw)):
            reject(raw[:n], s.binding, "ordinaryPrefixes")
        for n in (len(raw)+1, 16384, 16385):
            reject(raw + bytes(n-len(raw)), s.binding, "paddedOrOversize")
        rows = []
        for (wait, status), x, y in product(((0, 0), (1, 0), (2, 0), (2, 2), (2, 70), (3, 15)),
                                           (0, 1, 4096, 4097), (0, 1, 4096, 4097)):
            out, err = b"A" * x, b"B" * y
            issues = outputs(out, err)
            if wait != 2:
                issues.append("SupervisorSignal" if wait == 3 else "WaitUnestablished")
            elif status:
                issues.append("SupervisorNonzero")
            row = check(make(m, out, err, wait, status), *issues)
            require(len(row) == len(raw)+x+y, "stream length")
            rows.append(digest(row))
        require(len(set(rows)) == 96, "matrix uniqueness")
        ordered[m] = dict(cases=len(rows), orderedDigest=digest(b"".join(rows)).hex())
        out = bytes(range(256)) * 16 + b"\0"
        err = out[::-1]
        full = make(m, out, err, all_events=True, wide=True)
        maximal = check(full, "Interrupted", "Cancelled", "ReportedExpiry", "ClockFault",
                        "OtherFault", *outputs(out, err))
        size = 9270 if m == 3 else 9178
        require(len(maximal) == size and maximal[-8194:] == out + err, "maximum")
        maximum[m] = dict(bytes=size, framing=size-8194, margin=16384-size, sha256=digest(maximal).hex())
        reject(maximal[:-8194] + err + out, full.binding, "streamOrder")
        for x, y in ((4098, 0), (0, 4098)):
            bad(make(m, b"x"*x, b"y"*y))
    return dict(emptyNormal=baseline, allEventsAndProbes=maximum, modes=ordered)


def bit_prediction(i, raw, byte):
    # Single-bit changes to the 1,026-byte Call baseline with binding fixed.
    # An event-count decrease either exceeds the tail via the misread lengths
    # or leaves bytes over. Increases run out of bytes.
    if i < 446:
        ok = (i == 10 and byte < 4) or (i == 11 and byte < 3) or i == 12
        return "headerAndContext", ok
    if i < 542:
        return "observations", True
    if i < 902:
        role, field = divmod(i-542, 72)
        if field < 4:
            ok = byte <= (2 if field == 3 else 3)
        elif field < 8:
            begin = i - field + 4
            value = int.from_bytes(raw[begin:begin+4], "little")
            ok = 0 < value <= {1: 524289, 4: 4097}.get(role, 0)
        elif field < 40:
            ok = role in (1, 4)
        else:
            ok = True
        return "channels", ok
    if i < 1022:
        event, offset = divmod(i-902, 10)
        ok = (offset >= 2 or (offset == 0 and byte in range(12, 17)) or
              (offset == 1 and byte == 0 and event == 0))
        return "events", ok
    return "lengths", False


def single_bits():
    s = make(3)
    original = wire(s)
    old = digest(original)
    counts = {}
    for i, v in enumerate(original):
        for bit in range(8):
            byte = v ^ (1 << bit)
            r = original[:i]+bytes([byte])+original[i+1:]
            reject(r, s.binding, "originalPinRefused", old)
            segment, valid = bit_prediction(i, r, byte)
            ctr = counts.setdefault(segment, dict(evidence=0, refused=0))
            if valid:
                evidence(r, s.binding)
                ctr["evidence"] += 1
            else:
                reject(r, s.binding, "newPinRefused")
                ctr["refused"] += 1
    return counts


def timing():
    orders = {}
    for mode in MODES:
        s = make(mode)
        tags = ordinary(mode)
        deliveries = [5, 6, 7, 8, 11] if mode == 3 else [5, 6, 11]
        legal = illegal = 0
        for middle in permutations(deliveries+[9, 10]):
            v = schedule(s, [1, 4, 2, 3, *middle, 17])
            if [t for t in middle if t not in (9, 10)] == deliveries:
                check(v)
                legal += 1
            else:
                check(v, "MilestoneOrder")
                illegal += 1
        require(legal == (42 if mode == 3 else 20), "permitted schedules")
        orders[mode] = dict(noOrderIssue=legal, orderIssue=illegal)
        for tag in tags:
            missing = schedule(s, [t for t in tags if t != tag])
            check(missing, "MissingMilestone", exact=False)
        for pos in (0, 1, 2, 3, len(tags)-2):
            perm = tags.copy()
            perm[pos], perm[pos+1] = perm[pos+1], perm[pos]
            check(schedule(s, perm), "MilestoneOrder")
        for out in (9, 10):
            check(schedule(s, [1, 4, 2, out]+[t for t in tags[3:] if t != out]), "MilestoneOrder")
        check(schedule(s, []), "MissingMilestone", "MilestoneOrder")
        for t, issue in zip(range(12, 17), ("Interrupted", "Cancelled", "ReportedExpiry",
                                             "ClockFault", "OtherFault")):
            check(schedule(s, tags[:-1]+[t, 17]), issue)
        for cap in (1, 31, s.binding.limit_ns):
            fresh = replace(s, binding=replace(s.binding, limit_ns=cap))
            def test(values, *issues):
                events = tuple(w.Event(tag=t, ns=n) for t, n in zip(tags, values, strict=True))
                check(replace(fresh, events=events), *issues)
            n = len(tags)
            start = 5001
            test([start]*(n-1)+[start+cap-1])
            test([start]*(n-1)+[start+cap], "ElapsedLimit")
            test([start]*(n-1)+[start+cap+1], "ElapsedLimit")
            test([start]*(n-3)+[start+cap, None, start], "ClockUnavailable", "ClockRegression", "ElapsedLimit")
            test([start]*(n-2)+[start+cap, start], "ClockRegression", "ElapsedLimit")
            test([None]+[start]*(n-1), "ClockUnavailable")
            test([0]*(n-1)+[None], "ClockUnavailable")
            test([MAX-cap]*n)
            test([MAX-cap]*(n-1)+[MAX], "ElapsedLimit")
            test([MAX-cap+1]*n, "DeadlineOutOfRange")
            test([MAX-cap+1]*(n-1)+[0], "DeadlineOutOfRange", "ClockRegression")
    return orders


def transfers():
    s = make(3)
    for i, name in enumerate(SLOTS):
        for key in ("local_close", "peer_copy_close"):
            for value in (0, 1, 3):
                check(channel(s, i, **{key: value}), name+"CloseUnestablished")
        for value in (1, 2):
            check(channel(s, i, state=value), name+"Incomplete")
        check(channel(s, i, blocked=0), name+"BackpressureUnknown")
        check(channel(s, i, blocked=2))
        check(channel(s, i, pipe=ZERO), name+"PipeUnknown")
        for j in range(i):
            check(channel(s, i, pipe=s.channels[j].pipe), name+"PipeReused")
        for key, value in (("state", 4), ("local_close", 4), ("peer_copy_close", 4), ("blocked", 3)):
            bad(channel(s, i, **{key: value}))
        bad(channel(s, i, digest=ZERO if i in (1, 4) else lab(21)))
    wide = make(3, wide=True)
    for i, name, maximum in ((1, "Request", 524288), (4, "Input", 4096)):
        check(channel(wide, i, count=maximum+1), name+"TransferMismatch", name+"Overflow")
        bad(channel(wide, i, count=maximum+2))
        check(channel(wide, i, count=maximum-1, state=1, digest=lab(67)),
              name+"Incomplete", name+"TransferMismatch")
        check(channel(s, i, state=0, count=0, digest=ZERO), name+"Incomplete", name+"TransferMismatch")
        bad(channel(s, i, state=0))
    bad(channel(s, 0, count=1, digest=lab(67)))
    partial = make(3, b"\x00\xff\n", b"\x02\x00")
    partial = channel(channel(partial, 2, state=1, local_close=3), 3, state=2, peer_copy_close=1)
    check(partial, "StdoutIncomplete", "StdoutCloseUnestablished", "StdoutNonempty",
          "StderrIncomplete", "StderrCloseUnestablished", "StderrNonempty")
    bad(channel(partial, 2, count=2))
    bad(channel(partial, 3, digest=digest(b"\x00\x02")))
    # Plausible but different identities cannot be authenticated from this record.
    check(replace(s, instance=lab(82), waited_instance=lab(82)))
    check(channel(s, 4, pipe=lab(83)))
    check(replace(s, instance=ZERO), "CreationUnestablished", "WaitIdentityUnmatched")
    for ident in (ZERO, lab(76)):
        check(replace(s, waited_instance=ident), "WaitIdentityUnmatched")
        check(replace(s, observed_image=ident), "ImageUnmatched")
    for state in range(3):
        check(replace(s, creation=state), "CreationUnestablished")
    for wait in (0, 1):
        check(replace(s, wait=wait), "WaitUnestablished")
        bad(replace(s, wait=wait, status=1))
    for status in (1, 2, 70, 255):
        check(replace(s, status=status), "SupervisorNonzero")
        check(replace(s, wait=3, status=status), "SupervisorSignal")
    bad(replace(s, wait=3))
    check(replace(s, wait=1, waited_instance=ZERO, creation=2, instance=ZERO, observed_image=ZERO),
          "CreationUnestablished", "WaitUnestablished", "WaitIdentityUnmatched", "ImageUnmatched")


def framing():
    s = make(3)
    for m in MODES:
        current = make(m)
        raw = wire(current)
        b = current.binding
        for k in PIN_NAMES:
            if m != 3 and k == "input_pin":
                continue
            changed = replace(b, **{k: lab(84)})
            reject(raw, changed, "validBindingSubstitution")
            reject(wire(replace(current, binding=changed)), b, "changedRecordFreshPin")
            bad(replace(current, binding=replace(b, **{k: ZERO})))
        for k in ("request_bytes", "limit_ns") + (("input_bytes",) if m == 3 else ()):
            v = getattr(b, k)
            changed = replace(b, **{k: v+1 if k != "limit_ns" else v-1})
            reject(raw, changed, "validBindingSubstitution")
        for other in MODES:
            if other != m:
                reject(raw, make(other).binding, "differentMode")
        for k, n in (("limit_ns", 0), ("limit_ns", b.limit_ns+1),
                     ("request_bytes", 0), ("request_bytes", 524289), ("input_bytes", 4097)):
            bad(replace(current, binding=replace(b, **{k: n})))
        if m != 3:
            bad(replace(current, binding=replace(b, input_pin=lab(91))))
            bad(replace(current, binding=replace(b, input_bytes=1)))
            bad(replace(current, channels=s.channels))
            for t in (7, 8):
                bad(schedule(current, ordinary(m)[:-1]+[t, 17]))
        else:
            bad(replace(s, binding=replace(b, input_bytes=0)))
            bad(replace(s, channels=s.channels[:-1]))
        event = 542+72*len(current.channels)
        for i, val in ((0, 0), (8, 1), (9, 0), (9, 4), (10, 4), (11, 4),
                       (13, 18), (event, 0), (event, 18), (event+1, 2),
                       (event+10, 1), (event+11, 0), (len(raw)-1, 1)):
            reject(raw[:i]+bytes([val])+raw[i+1:], b, "malformedField")
        reject(raw, b, "wrongRecordPin", lab(98))
        reject(raw, b, "wrongRecordPin", ZERO)
        reject(raw, b, "wrongRecordPin", bytearray(digest(raw)))
        reject(bytearray(raw), b, "wrongInputType")
        reject(memoryview(raw), b, "wrongInputType")
    # Mode-only substitution with every other field unchanged and both limits valid.
    q = make(2)
    reject(wire(q), replace(q.binding, mode=1), "validBindingSubstitution")
    for variant in (replace(s, status=True), replace(s, events=list(s.events)),
                    replace(s, channels=list(s.channels)), replace(s, stdout=bytearray()),
                    replace(s, binding=replace(s.binding, request_bytes=True)),
                    replace(s, events=(w.Event(1, True),)), channel(s, 0, count=False)):
        try:
            w.encode(variant)
        except ValueError as exc:
            require(exc.args == ("InvalidWitness",), "type error")
            COUNTS["wrongEncodeType"] += 1
        else:
            raise RuntimeError("unexpected coercion")


def main():
    m = matrix()
    bits = single_bits()
    order = timing()
    transfers()
    framing()
    print(json.dumps(dict(layout=m, newPinBySegment=bits, postCreationOrders=order,
                          counts=dict(COUNTS), unresolved=MISSING), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
