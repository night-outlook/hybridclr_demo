"""P01 outer witness v1. Web-only reference. Pure, bounded, private data.

A wire record is an unadjudicated snapshot before its own persistence.
There is no admission, acceptance, launch or retry result in this interface.
"""
from dataclasses import dataclass
from hashlib import sha256
from struct import Struct
from typing import Optional

MAX_BYTES = 16384
PROBE = 4097
REQUEST = 524288
NS = 1_000_000_000
MAGIC = b"P01OWR1\n"
ZERO = bytes(32)
OBSERVE, QUALIFY, CALL = 1, 2, 3
# Creation. The outer subject is the supervisor, never its child.
NO_SUBMISSION, CREATE_FAILED, CREATE_UNKNOWN, CREATED = range(4)
NO_WAIT, WAIT_UNKNOWN, EXIT, SIGNAL = range(4)
# Channel terminal states and closure of the parent's two endpoint copies.
IDLE, PARTIAL, IO_ERROR, FINISHED = range(4)
UNOPENED, OPEN, CLOSED, UNCERTAIN = range(4)
# First occurrence of each coarse event in observation order.
(START, SUBMIT, CREATION, STDIN_END, REQUEST_BEGIN, REQUEST_END,
 INPUT_BEGIN, INPUT_END, OUT_END, ERR_END, WAIT, INTERRUPT, CANCEL,
 EXPIRED, CLOCK_FAULT, OTHER_FAULT, SNAPSHOT) = range(1, 18)

# Magic, authority (always zero), mode, creation, wait, status, event count,
# request bytes, input bytes, elapsed limit in ns. All numbers little-endian.
_HEADER = Struct("<8s6BIIQ")
_CHANNEL = Struct("<4BI32s32s")
_EVENT = Struct("<BBQ")
_LENGTHS = Struct("<HH")


@dataclass(frozen=True, repr=False)
class Binding:
    mode: int
    limit_ns: int
    request_bytes: int
    input_bytes: int
    controller: bytes
    platform: bytes
    channel_plan: bytes
    interval: bytes
    session: bytes
    stable_scope: bytes
    approval: bytes
    bootstrap: bytes
    release: bytes
    invocation: bytes
    image: bytes
    request: bytes
    input_pin: bytes  # absent outside Call


@dataclass(frozen=True, repr=False)
class Channel:
    state: int
    local_close: int
    peer_copy_close: int
    blocked: int  # 0 unknown, 1 none reported, 2 backpressure observed
    count: int
    digest: bytes  # prefix only, ZERO iff count is zero
    pipe: bytes  # observed pipe instance identity or ZERO if unknown


@dataclass(frozen=True, repr=False)
class Event:
    tag: int
    ns: Optional[int]  # None = unavailable clock sample


@dataclass(frozen=True, repr=False)
class Snapshot:
    binding: Binding
    creation: int
    wait: int
    status: int
    instance: bytes
    waited_instance: bytes
    observed_image: bytes
    channels: tuple  # stdin, FD3, stdout, stderr, then Call-only FD4
    events: tuple
    stdout: bytes
    stderr: bytes


@dataclass(frozen=True, repr=False)
class Evidence:
    snapshot: Snapshot
    discrepancies: tuple
    disposition = "Unadjudicated"
    authority = "EvidenceOnly"
    unresolved = ("IndependentOriginAndCustody", "ActualLiveWait",
                  "InternalDecisionAndTiming", "FinalRetentionAndClose")


def _require(condition):
    if not condition:
        raise ValueError("InvalidWitness")


def _integer(value, maximum, minimum=0):
    _require(type(value) is int and minimum <= value <= maximum)


def _pin(value, absent=False):
    _require(type(value) is bytes and len(value) == 32 and (absent or value != ZERO))


def _binding(b):
    _require(type(b) is Binding)
    _integer(b.mode, CALL, OBSERVE)
    _integer(b.limit_ns, (810 if b.mode == OBSERVE else 490) * NS, 1)
    _integer(b.request_bytes, REQUEST, 1)
    _integer(b.input_bytes, 4096 if b.mode == CALL else 0, int(b.mode == CALL))
    pins = (b.controller, b.platform, b.channel_plan, b.interval, b.session,
            b.stable_scope, b.approval, b.bootstrap, b.release, b.invocation,
            b.image, b.request, b.input_pin)
    for value in pins[:-1]:
        _pin(value)
    _pin(b.input_pin, b.mode != CALL)
    _require((b.input_pin == ZERO) == (b.mode != CALL))
    return b"".join(pins)


def encode(s):
    """Encode a representable snapshot, including failure and uncertain outcomes."""
    _require(type(s) is Snapshot)
    b = s.binding
    pins = _binding(b)
    _integer(s.creation, CREATED)
    _integer(s.wait, SIGNAL)
    _integer(s.status, 255 if s.wait in (EXIT, SIGNAL) else 0, int(s.wait == SIGNAL))
    for value in (s.instance, s.waited_instance, s.observed_image):
        _pin(value, True)
    for data in (s.stdout, s.stderr):
        _require(type(data) is bytes and len(data) <= PROBE)
    _require(type(s.channels) is tuple and len(s.channels) == 4 + (b.mode == CALL))
    _require(type(s.events) is tuple and len(s.events) <= SNAPSHOT)
    buf = bytearray(_HEADER.pack(MAGIC, 0, b.mode, s.creation, s.wait, s.status,
                                 len(s.events), b.request_bytes, b.input_bytes, b.limit_ns))
    buf.extend(pins + s.instance + s.waited_instance + s.observed_image)
    for i, ch in enumerate(s.channels):
        _require(type(ch) is Channel)
        _integer(ch.state, FINISHED)
        _integer(ch.local_close, UNCERTAIN)
        _integer(ch.peer_copy_close, UNCERTAIN)
        _integer(ch.blocked, 2)
        _integer(ch.count, (0, REQUEST + 1, PROBE, PROBE, PROBE)[i])
        _pin(ch.digest, True)
        _pin(ch.pipe, True)
        _require((ch.count == 0) == (ch.digest == ZERO))
        _require(ch.state != IDLE or ch.count == 0)
        if i in (2, 3):
            data = s.stdout if i == 2 else s.stderr
            _require(ch.count == len(data))
            _require(ch.digest == (sha256(data).digest() if data else ZERO))
        buf.extend(_CHANNEL.pack(ch.state, ch.local_close, ch.peer_copy_close,
                                 ch.blocked, ch.count, ch.digest, ch.pipe))
    seen = set()
    for ev in s.events:
        _require(type(ev) is Event)
        _integer(ev.tag, SNAPSHOT, START)
        _require(ev.tag not in seen)
        _require(b.mode == CALL or ev.tag not in (INPUT_BEGIN, INPUT_END))
        seen.add(ev.tag)
        if ev.ns is not None:
            _integer(ev.ns, 2**64 - 1)
        buf.extend(_EVENT.pack(ev.tag, int(ev.ns is not None), ev.ns or 0))
    buf.extend(_LENGTHS.pack(len(s.stdout), len(s.stderr)))
    _require(len(buf) <= MAX_BYTES - 2 * PROBE)
    return bytes(buf) + s.stdout + s.stderr


def _discrepancies(s):
    """Selected contradictions and gaps. An empty list establishes no validity."""
    b = s.binding
    if s.creation != CREATED or s.instance == ZERO:
        yield "CreationUnestablished"
    if s.observed_image != b.image:
        yield "ImageUnmatched"
    if s.wait not in (EXIT, SIGNAL):
        yield "WaitUnestablished"
    if s.waited_instance == ZERO or s.waited_instance != s.instance:
        yield "WaitIdentityUnmatched"
    if s.wait == SIGNAL:
        yield "SupervisorSignal"
    if s.wait == EXIT and s.status:
        yield "SupervisorNonzero"
    for i, ch in enumerate(s.channels):
        name = ("Stdin", "Request", "Stdout", "Stderr", "Input")[i]
        if ch.pipe == ZERO:
            yield name + "PipeUnknown"
        elif any(prev.pipe == ch.pipe for prev in s.channels[:i]):
            yield name + "PipeReused"
        if ch.state != FINISHED:
            yield name + "Incomplete"
        if ch.local_close != CLOSED or ch.peer_copy_close != CLOSED:
            yield name + "CloseUnestablished"
        if ch.blocked == 0:
            yield name + "BackpressureUnknown"
        if i in (1, 4):
            wanted = (b.request_bytes, b.request) if i == 1 else (b.input_bytes, b.input_pin)
            if (ch.count, ch.digest) != wanted:
                yield name + "TransferMismatch"
        if i in (2, 3) and ch.count:
            yield name + "Nonempty"
        if ch.count == (REQUEST + 1 if i == 1 else PROBE):
            yield name + "Overflow"

    pos = {ev.tag: i for i, ev in enumerate(s.events)}
    for tag, label in ((INTERRUPT, "Interrupted"), (CANCEL, "Cancelled"),
                       (EXPIRED, "ReportedExpiry"), (CLOCK_FAULT, "ClockFault"),
                       (OTHER_FAULT, "OtherFault")):
        if tag in pos:
            yield label
    delivery = (REQUEST_BEGIN, REQUEST_END)
    if b.mode == CALL:
        delivery += (INPUT_BEGIN, INPUT_END)
    required = (START, SUBMIT, CREATION, STDIN_END, *delivery, OUT_END, ERR_END, WAIT, SNAPSHOT)
    if any(tag not in pos for tag in required):
        yield "MissingMilestone"
    # Only enforce partial orders. Both output EOFs may precede or follow wait.
    chains = ((START, STDIN_END, SUBMIT, CREATION, WAIT, SNAPSHOT),
              (CREATION, *delivery, WAIT, SNAPSHOT), (CREATION, OUT_END), (CREATION, ERR_END))
    if (pos.get(START) != 0 or pos.get(SNAPSHOT) != len(s.events) - 1 or
            any(pos[a] >= pos[z] for chain in chains for a, z in zip(chain, chain[1:])
                if a in pos and z in pos)):
        yield "MilestoneOrder"
    if any(ev.ns is None for ev in s.events):
        yield "ClockUnavailable"
    times = [ev.ns for ev in s.events if ev.ns is not None]
    if any(a > z for a, z in zip(times, times[1:])):
        yield "ClockRegression"
    if START in pos and s.events[pos[START]].ns is not None:
        start = s.events[pos[START]].ns
        if start + b.limit_ns > 2**64 - 1:
            yield "DeadlineOutOfRange"
        if any(ev.ns is not None and ev.ns - start >= b.limit_ns
               for ev in s.events[pos[START]:]):
            yield "ElapsedLimit"


def decode(data, expected_sha256, expected_binding):
    """Check exact bytes and context against supplied references, then report gaps."""
    _require(type(data) is bytes and _HEADER.size <= len(data) <= MAX_BYTES)
    _pin(expected_sha256)
    expected_pins = _binding(expected_binding)
    _require(sha256(data).digest() == expected_sha256)
    offset = 0

    def take(n):
        nonlocal offset
        _require(n <= len(data) - offset)
        offset += n
        return data[offset - n:offset]

    magic, flags, mode, creation, wait, status, count, req, inp, limit = _HEADER.unpack(take(_HEADER.size))
    _require(magic == MAGIC and flags == 0 and mode in (OBSERVE, QUALIFY, CALL) and count <= SNAPSHOT)
    b = Binding(mode, limit, req, inp, *(take(32) for _ in range(13)))
    _require(_binding(b) == expected_pins and b == expected_binding)
    subject, waited, image = take(32), take(32), take(32)
    channels = tuple(Channel(*_CHANNEL.unpack(take(_CHANNEL.size))) for _ in range(4 + (mode == CALL)))
    events = []
    for _ in range(count):
        tag, known, ns = _EVENT.unpack(take(_EVENT.size))
        _require(known == 1 or (known == 0 and ns == 0))
        events.append(Event(tag, ns if known else None))
    out, err = _LENGTHS.unpack(take(_LENGTHS.size))
    _require(out <= PROBE and err <= PROBE and out + err == len(data) - offset)
    s = Snapshot(b, creation, wait, status, subject, waited, image,
                 channels, tuple(events), take(out), take(err))
    _require(encode(s) == data)
    return Evidence(s, tuple(_discrepancies(s)))
