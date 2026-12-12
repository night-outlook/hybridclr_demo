"""Synthetic pointwise oracle for half-open intervals with integer endpoints."""

from itertools import combinations, permutations


def exercise(first_gap):
    """Compare each unit interval with the supplied coverage function."""
    counts = {"exhaustive": 0, "permutations": 0, "boundary": 0, "covered": 0, "gapped": 0}

    def check(group, start, end, spans):
        expected = next(
            (t for t in range(start, end) if not any(lo <= t < hi for lo, hi in spans)),
            None,
        )
        actual = first_gap(start, end, spans)
        if type(actual) is not type(expected) or actual != expected:
            raise AssertionError(
                f"first_gap({start}, {end}, {spans!r}) returned {actual!r}, expected {expected!r}"
            )
        counts[group] += 1
        counts["covered" if expected is None else "gapped"] += 1

    intervals = tuple(combinations(range(5), 2))
    for size in range(len(intervals) + 1):
        for spans in combinations(intervals, size):
            for start, end in intervals:
                check("exhaustive", start, end, spans)

    for bridge in ((3, 5), (4, 5)):
        for order in permutations(((0, 3), (1, 2), bridge, (5, 8))):
            check("permutations", 1, 7, order + (order[0],))

    for end in (2**63 + 2, 2**64 - 1):
        check("boundary", end - 4, end, ((0, end),))
        check("boundary", end - 4, end, ((end - 2, end), (0, end - 2)))
        check("boundary", end - 4, end, ((end - 2, end), (0, end - 3)))
        check("boundary", end - 4, end, ((0, end - 1),))
        check("boundary", end - 1, end, ((0, end - 1),))
    counts["total"] = counts["covered"] + counts["gapped"]
    return counts
