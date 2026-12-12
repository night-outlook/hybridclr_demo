"""Web comparison of synthetic claims about ONE original P01 R05 Call.

No I/O, real key derivation, launch decision, retry, or eligibility result.
All integers in the input except checkpoint counts are opaque fixture labels.
"""
from hashlib import sha256
from json import dumps
from typing import NamedTuple


class Origin(NamedTuple):
    custodian: int
    channel: int
    authority: int
    entitlement: int
    original_session: int
    deployment: int
    admission: int
    approval: int
    verification: int
    archive: int
    index_digest: int
    admission_digest: int
    approval_digest: int
    original_count: int
    archive_total: int
    admission_length: int
    approval_length: int
    index_length: int | None


class Context(NamedTuple):
    session: int
    handover: int
    decision: int
    attempt: int
    private_input: int
    process: int
    release: int
    approval_encoding: int
    parent: int
    request: int
    nonce: int
    restart: int


class Binding(NamedTuple):
    origin: Origin
    key: str
    context: Context


class Other(NamedTuple):
    mode: str
    case: int
    key: str


class Mark(NamedTuple):
    count: int
    digest: str


class Event(NamedTuple):
    before: Mark
    from_session: int
    binding: Binding
    report: str


class Claims(NamedTuple):
    expected: Binding
    others: tuple[Other, ...]
    retained: Mark
    latest: Mark
    history: tuple[Event, ...]


class Result(NamedTuple):
    disposition: str
    issues: tuple[str, ...]
    first_stop: int | None
    attempts: int
    consumed: int
    resets: int
    eligibility: None = None
    authorized: bool = False
    retry: bool = False


# Each report summarizes a separate claim. Multiple reports about the same
# attempt must not be fed in as separate attempts or deduplicated by key.
UNCERTAIN = frozenset(("Lost", "Unreadable", "Corrupt", "AmbiguousAbsence",
                       "Rollback", "Reconstructed", "Concurrent", "Interrupted"))
PREPARE = frozenset(("PrepareFailed", "Partial", "SyncedOnly", "Collision"))
CONSUMED = frozenset(("Consumed", "BackendFailed", "SubmissionUnknown",
                      "CreationFailed", "LostReply", "CrashAfterPrepare",
                      "MissingReceipt", "FailedCommit", "CompleteStore"))
REPORTS = UNCERTAIN | PREPARE | CONSUMED | {"Link", "UnusedClaim"}
MAX_ROWS = 256  # Fixture bound for each list separately.


def _label(x):
    return type(x) is int and 1 <= x < 2**32


def _digest(x):
    return (type(x) is str and len(x) == 64 and x != '0' * 64
            and all(c in "0123456789abcdef" for c in x))


def _record(item, cls):
    return type(item) is cls and len(item) == len(cls._fields)


def _mark(x):
    return (_record(x, Mark) and type(x.count) is int and 0 <= x.count <= MAX_ROWS
            and _digest(x.digest))


def _binding(x):
    return (_record(x, Binding) and _digest(x.key)
            and _record(x.origin, Origin) and all(map(_label, x.origin[:-1]))
            and (x.origin.index_length is None or _label(x.origin.index_length))
            and _record(x.context, Context) and all(map(_label, x.context)))


def _valid(c):
    return (_record(c, Claims) and _binding(c.expected)
            and type(c.others) is tuple and len(c.others) <= MAX_ROWS
            and all(_record(o, Other) and type(o.mode) is str
                    and len(o.mode) <= 7 and o.mode in ("Observe", "Qualify") and _label(o.case)
                    and _digest(o.key) for o in c.others)
            and _mark(c.retained) and _mark(c.latest)
            and type(c.history) is tuple and 1 <= len(c.history) <= MAX_ROWS
            and all(_record(e, Event) and _mark(e.before) and _label(e.from_session)
                    and _binding(e.binding) and type(e.report) is str
                    and len(e.report) <= 32 and e.report in REPORTS for e in c.history))


def _hash(values):
    return sha256(dumps(values, separators=(',', ':')).encode('ascii')).hexdigest()


def start(binding):
    """History commitment only. Neither this nor extend derives a scope key."""
    return Mark(0, _hash(("P01-Call-origin-v1", binding.origin, binding.key)))


def extend(head, event):
    # Include the recomputed prefix as well as the asserted predecessor.
    return Mark(head.count + 1, _hash(("P01-Call-event-v1", head, event)))


def compare(c):
    """Compare with separately supplied reference claims, never infer freshness."""
    if not _valid(c):
        return Result("Refused", ("RecordShape",), None, 0, 0, 0)

    issues = set()
    ref = c.expected
    keys = {o.key for o in c.others}
    if len(keys) != len(c.others):
        issues.add("SharedOtherKey")
    if len({(o.mode, o.case) for o in c.others}) != len(c.others):
        issues.add("RepeatedPurpose")
    if ref.key in keys:
        issues.add("CrossModeKey")

    head = start(ref)
    session = ref.origin.original_session
    linked = None
    marks = [head]
    first = None
    attempts = consumed = resets = 0
    for i, row in enumerate(c.history):
        b, report = row.binding, row.report
        if row.before != head:
            issues.add("Predecessor")
        if row.from_session != session:
            issues.add("SessionChain")
        if report == "Link":
            linked = b.context
        elif linked is None and b.context.session == ref.origin.original_session:
            linked = b.context  # Same original session, no transition claimed.
        elif b.context != linked:
            issues.add("MissingHandover")
        if b.origin != ref.origin:
            issues.add("OriginDrift")
        if b.key != ref.key:
            issues.add("Rekey")
        if b.key in keys:
            issues.add("CrossModeKey")
        head = extend(head, row)
        marks.append(head)
        session = b.context.session

        if report == "Link":
            continue
        if report == "UnusedClaim":
            if first is not None:
                issues.add("ResetClaim")
                resets += 1
            continue
        if report in UNCERTAIN:
            issues.add("UncertainHistory")
        else:
            attempts += 1
            if first is not None:
                issues.add("AttemptAfterStop")
            if report in PREPARE:
                issues.add("PrepareUnconfirmed")
                if report != "PrepareFailed":
                    issues.add(report)
            else:
                consumed += 1
                issues.add("Consumed")
                if report != "Consumed":
                    issues.add(report)
        if first is None:
            first = i

    if attempts > 1:
        issues.add("MultipleAttempts")
    if c.retained not in marks:
        issues.add("RetainedPrefix")
    if c.latest != head:
        issues.add("LatestHead")
    if c.history[-1].binding.context != ref.context:
        issues.add("CurrentContext")
    if c.history[-1].report != "UnusedClaim":
        issues.add("NoCurrentUnusedClaim")
    return Result("Discrepancy" if issues else "Unadjudicated",
                  tuple(sorted(issues)), first, attempts, consumed, resets)
