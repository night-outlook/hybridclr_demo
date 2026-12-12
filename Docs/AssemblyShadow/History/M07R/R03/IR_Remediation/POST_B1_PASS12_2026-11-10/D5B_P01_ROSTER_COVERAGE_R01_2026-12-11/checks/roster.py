"""Conditional G1 storage accounting. Synthetic tuples only, no I/O or roster builder."""

SLOTS = 64
# Workspace limit for explicit examples only. Population bounds use scalar arithmetic.
MAX_ROWS = 1024
EXACT = (1 << 53) - 1
U64 = (1 << 64) - 1


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def integer(value, limit):
    require(type(value) is int and 0 <= value <= limit, "integer range")
    return value


def rows(values, maximum=MAX_ROWS):
    require(type(values) is tuple and len(values) <= maximum, "tuple size")
    return values


def pair(value):
    require(len(rows(value, 2)) == 2, "identity shape")
    for part in value:
        integer(part, U64)
    return value


def population_bounds(left, right, shared=None):
    """Two internally distinct, individually required populations, in one interval.

    None gives the full range of possible overlaps. Pass zero only when the
    populations are assumed disjoint. No independence or historical fit inferred.
    """
    left, right = integer(left, EXACT), integer(right, EXACT)
    if shared is None:
        lo, hi = max(left, right), left + right
    else:
        lo = hi = left + right - integer(shared, min(left, right))
    integer(hi, EXACT)
    return dict(requiredRange=[lo, hi], shortageRange=[max(0, n-SLOTS) for n in (lo, hi)],
                disposition="ConflictUnderAssumptions" if lo > SLOTS else "Unresolved",
                actualFit=None, authority="None")


def compare(mode, claims, supplied, walk, created):
    """Check one hypothesized storage operation using unsigned synthetic numbers.

    Each claim is (object label, (device, inode)). A label may recur across
    groups. Different labels explicitly require distinct objects in this model.
    All other tuples hold pairs in order. Walk includes root and final parent.
    Created is a what-if sequence, even for a case that stops before creation.
    """
    require(type(mode) is str and mode in ("Observe", "Qualify", "Call"), "mode")
    observe = mode == "Observe"
    require(len(rows(walk, 33)) >= (1 if observe else 2), "directory count")
    require(len(rows(created)) == (1 if observe else 7), "creation count")
    for group in (rows(supplied), walk, created):
        for identity in group:
            pair(identity)

    by_label, by_pair = {}, {}
    repeated = set()
    for i, claim in enumerate(rows(claims)):
        require(len(rows(claim, 2)) == 2, "claim shape")
        label, identity = integer(claim[0], EXACT), pair(claim[1])
        known = by_label.setdefault(label, set())
        if identity in known:
            repeated.add(i)
        known.add(identity)
        by_pair.setdefault(identity, set()).add(label)

    required, offered = set(by_pair), set(supplied)
    unstable = sorted(k for k, identities in by_label.items() if len(identities) != 1)
    aliases = sorted(k for k, identities in by_label.items()
                     if any(len(by_pair[p]) > 1 for p in identities))
    missing = [i for i, (_, p) in enumerate(claims) if p not in offered]
    surplus = [i for i, p in enumerate(supplied) if p not in required]
    # An omitted required ancestor is still a conflict. An extra supplied
    # ancestor can separately stop the native walk. Do not conflate the two.
    def hits(seq, population):
        return [i for i, p in enumerate(seq) if p in population]

    rw, sw = hits(walk, required), hits(walk, offered)
    rc, sc = hits(created, required), hits(created, offered)
    flags = [
        ("DistinctObjectsSharePair", aliases),
        ("ObjectHasMultiplePairs", unstable),
        ("RequiredObjectsExceedSlots", len(by_label) > SLOTS),
        ("RequiredPairsExceedSlots", len(required) > SLOTS),
        ("SuppliedRowsExceedSlots", len(supplied) > SLOTS),
        ("RequiredPairMissing", missing),
        ("RequiredOnWalk", rw),
        ("SuppliedOnWalk", sw),
        ("RequiredAtCreation", rc),
        ("SuppliedAtCreation", sc),
        ("CreationReusesDirectory", set(walk).intersection(created)),
        ("CreationReusesObject", len(set(created)) != len(created)),
    ]
    conflicts = [name for name, present in flags if present]
    # Predict only the first supplied-pair match assuming all other operations
    # succeed. A newly created object is checked after exclusive creation.
    if len(supplied) > SLOTS:
        first, count = "CountRefusal", None
    elif sw:
        first, count = "Walk", 0
    elif sc:
        first, count = "Created", sc[0] + 1
    else:
        first, count = "NoMatch", len(created)
    return dict(mode=mode, requiredReferences=len(claims), requiredObjects=len(by_label),
                requiredPairs=len(required), repeatedReferences=sorted(repeated),
                aliasedLabels=aliases, inconsistentLabels=unstable,
                objectShortfall=max(0, len(by_label)-SLOTS),
                pairShortfall=max(0, len(required)-SLOTS),
                suppliedRows=len(supplied), suppliedPairs=len(offered),
                duplicateSlots=len(supplied)-len(offered),
                rosterFieldBytes=4+16*len(supplied) if len(supplied) <= SLOTS else None,
                repeatedWalkPositions=[i for i, p in enumerate(walk) if p in walk[:i]],
                missingReferences=missing, missingPairs=len(required-offered),
                extraSlots=surplus, requiredWalk=rw, suppliedWalk=sw,
                requiredCreated=rc, suppliedCreated=sc,
                firstSuppliedMatch=first, creationsThroughCheck=count, conflicts=conflicts,
                disposition="ConflictUnderAssumptions" if conflicts else "Unresolved",
                actualFit=None, authority="None")
