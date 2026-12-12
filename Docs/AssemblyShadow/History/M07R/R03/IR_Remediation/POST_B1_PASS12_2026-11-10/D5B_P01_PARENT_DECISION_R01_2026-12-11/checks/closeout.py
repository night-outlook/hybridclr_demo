"""Web design model only. Operates on synthetic claims and the frozen v1 codec.

Independent inputs below are assumed for comparison, never authenticated here.
No clock, durable storage, launch, reservation or authorization implementation.
"""
from dataclasses import dataclass
from hashlib import sha256
from struct import Struct
import outer_witness as w

U64 = (1 << 64) - 1
BEGIN = Struct("<8s" + "32s" * 7 + "QQQ")
END = Struct("<8s" + "32s" * 6 + "IHH6Q")
STEPS = ("Write", "FileSync", "FileClose", "DirectorySync", "DirectoryClose", "Ready")
ALL = (1 << len(STEPS)) - 1
ZERO = bytes(32)


@dataclass(frozen=True)
class Expected:
    custodian: bytes
    clock: bytes
    slot: bytes
    generation: int
    parent: bytes
    destination: bytes
    binding: w.Binding
    opened: int
    expires: int


@dataclass(frozen=True)
class Live:
    # Synthetic report from a separate live channel. No disk-only substitute.
    custodian: bytes
    clock: bytes
    slot: bytes
    generation: int
    begin_hash: bytes
    end_hash: bytes
    parent: bytes
    supervisor: bytes
    file: bytes
    snapshot_hash: bytes
    reserved: int
    received: int
    committed: int
    decision: int
    exclusive: bool
    single_end: bool
    current: bool
    fault_free: bool
    settled: bool


@dataclass(frozen=True)
class Comparison:
    issues: tuple
    disposition = "Unadjudicated"
    authority = "EvidenceOnly"
    retry = False
    unresolved = ("OriginAndCustody", "ActualLiveWait", "InternalDecisionAndTiming",
                  "ActualRetentionAndClose", "JournalAndClockGuarantees")


def need(ok):
    if not ok:
        raise ValueError("InvalidCloseout")


def positive(n):
    need(type(n) is int and 0 < n <= U64)


def pin(value):
    need(type(value) is bytes and len(value) == 32 and value != ZERO)


def digest(raw):
    return sha256(raw).digest()


def commitment(b):
    # Called only after validation of the supplied expected binding by v1.
    return digest(b"P01ParentBindingV1\n" +
                  Struct("<BQII").pack(b.mode, b.limit_ns, b.request_bytes, b.input_bytes) +
                  b"".join((b.controller, b.platform, b.channel_plan, b.interval, b.session,
                            b.stable_scope, b.approval, b.bootstrap, b.release, b.invocation,
                            b.image, b.request, b.input_pin)))


def compare(ref, snapshot, begin, end, live):
    """Reject malformed frames. Keep every detected gap in well-shaped claims."""
    need(type(ref) is Expected and type(snapshot) is bytes)
    need(type(begin) is bytes and len(begin) == BEGIN.size)
    need(type(end) is bytes and len(end) == END.size)
    for p in (ref.custodian, ref.clock, ref.slot, ref.parent, ref.destination):
        pin(p)
    for n in (ref.generation, ref.opened, ref.expires):
        positive(n)
    bm, owner, clock, slot, parent, destination, key, bound, gen, opened, expires = BEGIN.unpack(begin)
    em, ticket, terminal_parent, subject, terminal_slot, file, witness, length, yes, no, *ticks = END.unpack(end)
    need(bm == b"P01BEG1\n" and em == b"P01END1\n")
    for p in (owner, clock, slot, parent, destination, key, bound, ticket, terminal_parent,
              subject, terminal_slot, file, witness):
        pin(p)
    for n in (gen, opened, expires):
        positive(n)
    need(0 < length <= w.MAX_BYTES and not (yes & no) and (yes | no) <= ALL)
    # The frozen decoder also checks exact binding, pins, mode constraints,
    # channel lengths, prefix digests, event structure and re-encoding.
    evidence = w.decode(snapshot, witness, ref.binding)
    b, s = ref.binding, evidence.snapshot
    issues = {"Snapshot." + label for label in evidence.discrepancies}

    if (owner, clock, slot, parent, destination, key, bound, gen, opened, expires) != (
            ref.custodian, ref.clock, ref.slot, ref.parent, ref.destination,
            b.stable_scope, commitment(b), ref.generation, ref.opened, ref.expires):
        issues.add("ReservationMismatch")
    if ticket != digest(begin) or terminal_slot != ref.slot or terminal_parent != ref.parent:
        issues.add("TerminalMismatch")
    if subject != s.instance or subject != s.waited_instance:
        issues.add("SupervisorMismatch")
    if len({ref.custodian, ref.parent, subject}) != 3:
        issues.add("InstanceReuse")
    if length != len(snapshot):
        issues.add("LengthMismatch")
    for i, label in enumerate(STEPS):
        if no & (1 << i):
            issues.add(label + "Failed")
        elif not yes & (1 << i):
            issues.add(label + "Unknown")

    if live is None:
        issues.add("LiveMissing")
        before, after = [], []
    else:
        need(type(live) is Live)
        for p in (live.custodian, live.clock, live.slot, live.begin_hash, live.end_hash,
                  live.parent, live.supervisor, live.file, live.snapshot_hash):
            pin(p)
        positive(live.generation)
        if (live.custodian, live.clock, live.slot, live.generation, live.parent,
                live.supervisor, live.file) != (ref.custodian, ref.clock, ref.slot, ref.generation,
                                              ref.parent, subject, file):
            issues.add("LiveIdentity")
        if (live.begin_hash, live.end_hash, live.snapshot_hash) != (
                digest(begin), digest(end), witness):
            issues.add("LiveCommitment")
        for flag in ("exclusive", "single_end", "current", "fault_free", "settled"):
            value = getattr(live, flag)
            need(type(value) is bool)
            if not value:
                issues.add("Live." + flag)
        before, after = [live.reserved], [live.received, live.committed, live.decision]
        for t in before + after:
            need(type(t) is int and 0 <= t <= U64)

    # One earlier start for this route. Equality at either cutoff is late.
    deadline = ref.opened + b.limit_ns
    if deadline > U64:
        issues.add("DeadlineOverflow")
    if ref.expires <= ref.opened:
        issues.add("ExpiredAtOpen")
    # V1 distinguishes a known zero from an unavailable sample. In the new
    # fields only, zero denotes an unobserved boundary. A v1 zero after a
    # positive opening time is a regression.
    if any(t == 0 for t in before + ticks + after) or any(ev.ns is None for ev in s.events):
        issues.add("ClockMissing")
    known = ([ref.opened] + [t for t in before if t] +
             [ev.ns for ev in s.events if ev.ns is not None] +
             [t for t in ticks + after if t])
    if any(x > y for x, y in zip(known, known[1:])):
        issues.add("ClockRegression")
    if any(t >= min(deadline, ref.expires) for t in known):
        issues.add("Late")
    return Comparison(tuple(sorted(issues)))
