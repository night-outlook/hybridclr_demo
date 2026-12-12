"""Compare synthetic claims of continuous custody for one reviewed build pair."""
from hashlib import sha256
from typing import NamedTuple

from build_comparison import (Basis, Build, Delivery, File, Node, Product, U64,
                              compare, number, require)

# The first eight subjects come from T-04. Clock and revocation coverage are
# independent F05 questions. No subject can fill a gap for another one.
SUBJECTS = ("selection", "mounts", "ancestry", "toolchain", "configuration",
            "image", "writer", "wait", "clock", "revocation")
FAULTS = ("intervention", "mountChange", "replacement", "relocation",
          "concurrentMutation", "rollback", "drift", "clockBreak",
          "stop", "revoked", "unknown")
MAX_SPANS = 256
MAX_FAULTS = 64


class Inputs(NamedTuple):
    build_raw: bytes
    effects_raw: bytes
    origin: tuple
    basis: tuple
    directories: tuple
    checkpoints: tuple
    builds: tuple
    deployed: tuple


class Times(NamedTuple):
    preflight: int
    arrival: int
    before_a: int
    after_a: int
    before_b: int
    after_b: int
    delivery_start: int
    delivered: int
    retrieved: int


class Scope(NamedTuple):
    plan: str
    change_owner: str
    stop_owner: str
    witness: str
    clock: str
    valid_from: int
    expires: int


class Span(NamedTuple):
    subject: str
    begin: int
    end: int
    reference: str


class Fault(NamedTuple):
    kind: str
    effective: int
    reference: str


def window(start, end):
    number(start, 0, U64, "start")
    number(end, start+1, U64, "end")


def first_gap(start, end, spans):
    """Earliest uncovered tick of [start,end), independent of input order."""
    window(start, end)
    require(type(spans) is tuple and len(spans) <= MAX_SPANS, "spans")
    for pair in spans:
        require(type(pair) is tuple and len(pair) == 2, "span pair")
        window(*pair)
    cursor = start
    for lo, hi in sorted(spans):
        if lo > cursor:
            break
        cursor = max(cursor, hi)
        if cursor >= end:
            return None
    return cursor


def check_pin(value):
    require(type(value) is str and len(value) == 64 and value != "0"*64 and
            all(ch in "0123456789abcdef" for ch in value), "pin")


def _digest(records):
    # Private to this in-memory model. Include type and length, without
    # serializing source bytes or witnesses to a log. All values have already
    # passed the comparison and exact record/field checks.
    h = sha256(b"G1 synthetic custody R01\0")

    def add(value):
        if type(value) is int:
            h.update(b"i"+value.to_bytes(8, "big"))
        elif isinstance(value, tuple):
            h.update(b"t"+len(value).to_bytes(8, "big"))
            for item in value:
                add(item)
        else:
            if type(value) is str:
                tag, data = b"s", value.encode("ascii")
            else:
                require(type(value) is bytes, "field")
                tag, data = b"b", value
            h.update(tag+len(data).to_bytes(8, "big"))
            h.update(data)

    add(records)
    return h.hexdigest()


def record(value, cls):
    require(type(value) is cls and len(value) == len(cls._fields), "record shape")


def _shapes(inputs):
    # Reject truncated or extended tuple records before accessing fields.
    # Leave membership, scalar checks and invalid container lengths to compare.
    def rows(values, size):
        return values if type(values) is tuple and len(values) == size else ()

    def regular(item):
        record(item, File)
        record(item.node, Node)

    record(inputs, Inputs)
    record(inputs.basis, Basis)
    for node in rows(inputs.directories, 11):
        record(node, Node)
    for point in rows(inputs.checkpoints, 5):
        if rows(point, 2):
            for item in rows(point[1], 27):
                regular(item)
    for build in rows(inputs.builds, 2):
        record(build, Build)
        record(build.basis, Basis)
        record(build.product, Product)
        regular(build.product.file)
        regular(build.witness)
    record(inputs.deployed, Delivery)
    record(inputs.deployed.product, Product)
    regular(inputs.deployed.product.file)
    regular(inputs.deployed.witness)


def reference(inputs, times, scope):
    """Post hoc grouping key for the exact proposed scope and compared records."""
    _shapes(inputs)
    match = compare(*inputs)
    require(match["comparison"] == "MatchedUnderAssumptions" and
            match["authority"] == "None", "comparison")
    record(times, Times)
    record(scope, Scope)
    for value in scope[:5]:
        check_pin(value)
    window(scope.valid_from, scope.expires)
    require(scope.witness not in (scope.change_owner, scope.stop_owner), "witness role")
    a, b = inputs.builds
    timeline = (times.preflight, times.arrival, times.before_a, a.start_ns, a.retained_ns,
                times.after_a, times.before_b, b.start_ns, b.retained_ns, times.after_b,
                times.delivery_start, times.delivered, times.retrieved)
    prior = 0
    for tick in timeline:
        number(tick, prior, U64, "timeline")
        prior = tick
    # The retrieval tick must itself be covered by a representable half-open span.
    require(times.retrieved < U64, "retrieval boundary")
    return _digest((inputs, times, scope))


def assess(inputs, times, scope, spans, faults):
    """Find discrepancies in supplied evidence. No approval or live observation."""
    ref = reference(inputs, times, scope)
    require(type(spans) is tuple and len(spans) <= MAX_SPANS, "spans")
    require(type(faults) is tuple and len(faults) <= MAX_FAULTS, "faults")
    start, end = times.preflight, times.retrieved+1
    by_subject = {name: [] for name in SUBJECTS}
    for span in spans:
        record(span, Span)
        require(type(span.subject) is str and
                span.subject in SUBJECTS, "subject")
        check_pin(span.reference)
        require(span.reference == ref, "span reference")
        window(span.begin, span.end)
        by_subject[span.subject].append((span.begin, span.end))

    stops = []
    for fault in faults:
        record(fault, Fault)
        require(type(fault.kind) is str and
                fault.kind in FAULTS, "fault")
        check_pin(fault.reference)
        require(fault.reference == ref, "fault reference")
        # Includes unresolved prior events for this same scope. No resets.
        number(fault.effective, 0, times.retrieved, "fault time")
        stops.append((fault.effective, fault.kind))

    gaps = {}
    for subject, rows in by_subject.items():
        gap = first_gap(start, end, tuple(rows))
        if gap is not None:
            gaps[subject] = gap
    if scope.valid_from > start:
        stops.append((start, "notYetValid"))
    if scope.expires < end:
        stops.append((scope.expires, "expired"))
    stops.sort()
    issues = sorted([*stops, *((tick, key) for key, tick in gaps.items())])
    return dict(disposition="Discrepancy" if issues else "Unadjudicated",
                firstIssueTick=issues[0][0] if issues else None,
                firstGaps=gaps, stops=stops, actualCustody=None, authority="None",
                trustRootAdopted=False, operationalG2Started=False)
