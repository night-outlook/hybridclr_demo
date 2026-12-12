"""Bounded synthetic histories for a one-use Call, independent of the evaluator."""

from itertools import product


_STOP_ISSUES = {
    "Lost": ("UncertainHistory",),
    "PrepareFailed": ("PrepareUnconfirmed",),
    "Consumed": ("Consumed",),
    "SubmissionUnknown": ("Consumed", "SubmissionUnknown"),
}
_EVENTS = ("Link", "UnusedClaim", *_STOP_ISSUES)
_ATTEMPTS = ("PrepareFailed", "Consumed", "SubmissionUnknown")


def _expected(events):
    # Derive the answer from positions in the whole history, without replaying it.
    stops = [i for i, event in enumerate(events) if event in _STOP_ISSUES]
    attempts = [i for i, event in enumerate(events) if event in _ATTEMPTS]
    confirmed = events.count("Consumed") + events.count("SubmissionUnknown")
    first = stops[0] if stops else None
    resets = events[first + 1:].count("UnusedClaim") if stops else 0
    issues = {issue for i in stops for issue in _STOP_ISSUES[events[i]]}
    if len(attempts) > 1:
        issues.add("MultipleAttempts")
    if attempts and attempts[-1] > first:
        issues.add("AttemptAfterStop")
    if resets:
        issues.add("ResetClaim")
    if events[-1] != "UnusedClaim":
        issues.add("NoCurrentUnusedClaim")
    return tuple(sorted(issues)), first, len(attempts), confirmed, resets


def exercise(evaluate):
    """Check every nonempty history of up to five events, shortest first."""
    counts = {"histories": 0, "with_stop": 0, "with_reset_claim": 0}
    for length in range(1, 6):
        for events in product(_EVENTS, repeat=length):
            expected = _expected(events)
            actual = evaluate(events)
            if actual != expected:
                raise AssertionError(
                    f"history {events!r} expected {expected!r}, got {actual!r}"
                )
            counts["histories"] += 1
            counts["with_stop"] += expected[1] is not None
            counts["with_reset_claim"] += expected[4] > 0
    return counts
