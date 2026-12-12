"""Reconstruct synthetic rows and test separate coverage assumptions."""
import json
import sys
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import compare, population_bounds

MODES = ("Observe", "Qualify", "Call")
EXACT = 2**53-1
U64 = 2**64-1
WALK = ((1, 10), (1, 11), (1, 12))
CREATED = tuple((1, i) for i in range(50, 57))


def check(ok, why):
    if not ok:
        raise RuntimeError(why)


def tsv(rows):
    return "".join("\t".join(map(str, row)) + "\n" for row in rows)


def storage():
    for mode in MODES:
        observe = mode == "Observe"
        start = 100 if observe else 10
        for depth in (2, 4, 32):
            walk = tuple((1, start+i) for i in range(depth+1))
            created = ((1, 133),) if observe else CREATED
            hits = dict(root=walk[0], interior=walk[depth//2], parent=walk[-1])
            if not observe:
                hits["new_dir"] = created[0]
            for i, identity in enumerate(created if observe else created[1:]):
                hits["file"+str(i)] = identity
            controls = ["empty", "full", "duplicate", "other_device", "other_inode"]
            for case in [*controls, *hits]:
                for pos in ((-1,) if case in controls else (0, 31, 63)):
                    offered = [(2, 1000+i) for i in range(64)]
                    if case == "empty":
                        offered = []
                    elif case == "duplicate":
                        offered = offered[:1]*64
                    elif case == "other_device":
                        offered[-1] = (2, walk[-1][1])
                    elif case == "other_inode":
                        offered[-1] = (1, 1063)
                    elif pos >= 0:
                        offered[pos] = hits[case]
                    # No claims here. Exercise only the supplied side.
                    result = compare(mode, (), tuple(offered), walk, created)
                    conflict = int(result["firstSuppliedMatch"] != "NoMatch")
                    check(conflict == int(pos >= 0), (case, pos))
                    payload = {"Observe": 1, "Qualify": 1224, "Call": 1221}[mode]
                    yield [mode, depth, case, pos, result["suppliedRows"], result["suppliedPairs"],
                           conflict, result["creationsThroughCheck"], int(not observe and not conflict),
                           0 if conflict else payload]


def wire():
    # Magic, five u32s, nineteen string lengths, nine store digests,
    # parent spelling, three u64s, mode, fresh flag and roster count.
    common = 8+5*4+19*2+9*64+len("/synthetic/private")+3*8+3*4
    width = dict(Observe=common+3*64+3531, Qualify=common+6*64+len("/synthetic/image"),
                 Call=common+7*64)
    for mode in MODES:
        for case, count in (("empty", 0), ("zero", 1), ("almost", 63), ("full", 64),
                            ("duplicate", 64), ("reordered", 64), ("over", 65)):
            valid = int(count <= 64)
            yield [mode, case, count, count-int(case == "duplicate"), 4+16*count,
                   width[mode]+16*count, valid, valid, 1 if case == "reordered" else -1]


def adjacent():
    records = []
    for a, b in product((0, 1, 2, 33, 63, 64, 65, 70, 88, 119), repeat=2):
        # Count distinct labels directly for every possible overlap.
        counts = []
        for n in range(min(a, b)+1):
            left, right = set(range(a)), set(range(a-n, a-n+b))
            total = len(left | right)
            short = max(0, total-64)
            row = population_bounds(a, b, n)
            check(len(left & right) == n and row["requiredRange"] == [total]*2 and
                  row["shortageRange"] == [short]*2 and
                  row["disposition"] == ("Unresolved" if not short else "ConflictUnderAssumptions")
                  and row["actualFit"] is None and row["authority"] == "None", (a, b, n))
            counts.append(total)
        bounds = population_bounds(a, b)
        check(bounds["requiredRange"] == [min(counts), max(counts)] and
              bounds["shortageRange"] == [max(0, min(counts)-64), max(0, max(counts)-64)] and
              bounds["disposition"] == ("Unresolved" if min(counts) <= 64 else "ConflictUnderAssumptions")
              and bounds == population_bounds(b, a), (a, b))
        records.append(len(counts))
    check(population_bounds(EXACT, EXACT, EXACT)["requiredRange"] == [EXACT]*2, "high overlap")
    return dict(unknownOverlap=len(records), explicitOverlap=sum(records), highOverlap=1)


def examples():
    pairs = tuple((2, i) for i in range(1, 66))
    out = {}

    def trial(key, claims, supplied, expect, created=CREATED):
        r = compare("Call", claims, supplied, WALK, created)
        check(r["conflicts"] == expect and r["authority"] == "None" and r["actualFit"] is None and
              r["disposition"] == ("ConflictUnderAssumptions" if expect else "Unresolved"), key)
        out[key] = r
        return r

    all64 = tuple(enumerate(pairs[:64]))
    trial("sixtyFour", all64, pairs[:64], [])
    r = trial("repeatedReference", all64+all64[:1], pairs[:64], [])
    check(r["repeatedReferences"] == [64] and r["requiredObjects"] == 64, "same label")
    r = trial("duplicateDisplacesOne", all64, pairs[:63]+pairs[:1], ["RequiredPairMissing"])
    check(r["missingReferences"] == [63] and r["duplicateSlots"] == r["missingPairs"] == 1, "missing")
    r = trial("distinctLabelsAlias", all64+((64, pairs[0]),), pairs[:64],
              ["DistinctObjectsSharePair", "RequiredObjectsExceedSlots"])
    check(r["aliasedLabels"] == [0, 64] and r["objectShortfall"] == 1 and r["pairShortfall"] == 0,
          "distinctness")
    r = trial("oneLabelTwoPairs", ((0, pairs[0]), (0, pairs[1])), pairs[:2],
              ["ObjectHasMultiplePairs"])
    check(r["inconsistentLabels"] == [0], "interval")
    r = trial("omittedRootAndOverflow", all64+((64, WALK[0]),), pairs[:64],
              ["RequiredObjectsExceedSlots", "RequiredPairsExceedSlots", "RequiredPairMissing",
               "RequiredOnWalk"])
    check(r["requiredWalk"] == [0] and not r["suppliedWalk"] and
          r["firstSuppliedMatch"] == "NoMatch", "omission")
    r = trial("extraParent", (), WALK[-1:], ["SuppliedOnWalk"])
    check(r["extraSlots"] == [0] and r["creationsThroughCheck"] == 0, "extra")
    r = trial("multipleHits", ((7, CREATED[4]),), (CREATED[4], WALK[1], CREATED[0]),
              ["SuppliedOnWalk", "RequiredAtCreation", "SuppliedAtCreation"])
    check(r["suppliedCreated"] == [0, 4] and r["requiredCreated"] == [4] and
          r["firstSuppliedMatch"] == "Walk", "order")
    r = trial("beforePayload", ((1, CREATED[-1]),), CREATED[-1:],
              ["RequiredAtCreation", "SuppliedAtCreation"])
    check(r["creationsThroughCheck"] == 7, "last file")
    r = trial("countOver", all64, pairs, ["SuppliedRowsExceedSlots"])
    check(r["rosterFieldBytes"] is None and r["creationsThroughCheck"] is None, "over")
    trial("newAliases", (), (), ["CreationReusesDirectory", "CreationReusesObject"], (WALK[0],)*7)
    wide = ((0, 0), (U64, U64), (U64, U64-1), (U64-1, U64))
    trial("uint64Pairs", tuple(enumerate(wide)), wide[::-1], [])
    repeated = compare("Observe", (), (), WALK+WALK[:1], CREATED[:1])
    check(repeated["repeatedWalkPositions"] == [3] and repeated["disposition"] == "Unresolved",
          "repeated walk")
    out["repeatedWalk"] = repeated
    return out


def small_sets():
    # Exhaust every subset of claims and every ordered supplied sequence of
    # up to three slots from four symbols. Derive matches with list scans.
    n = 0
    for mode in MODES:
        created = CREATED[:1] if mode == "Observe" else CREATED
        symbols = (WALK[0], WALK[-1], created[-1], (2, 99))
        for mask in range(16):
            claims = tuple((i, p) for i, p in enumerate(symbols) if mask & (1 << i))
            for length in range(4):
                for offered in product(symbols, repeat=length):
                    r = compare(mode, claims, offered, WALK, created)
                    required = [p for i, p in claims]
                    missing = [i for i, p in enumerate(required) if p not in offered]
                    extra = [i for i, p in enumerate(offered) if p not in required]
                    dup = sum(x in offered[:i] for i, x in enumerate(offered))
                    bad = bool(missing)
                    for k, path in [("Walk", WALK), ("Created", created)]:
                        for side, seq in [("required", required), ("supplied", offered)]:
                            expected = [i for i, p in enumerate(path) if p in seq]
                            check(r[side+k] == expected, (k, side))
                            bad |= bool(expected)
                    position = next((i for i, p in enumerate(created) if p in offered), None)
                    if any(p in offered for p in WALK):
                        expected_stop = ("Walk", 0)
                    elif position is not None:
                        expected_stop = ("Created", position+1)
                    else:
                        expected_stop = ("NoMatch", len(created))
                    check((r["firstSuppliedMatch"], r["creationsThroughCheck"]) == expected_stop, "order")
                    check(r["missingReferences"] == missing and r["extraSlots"] == extra and
                          r["duplicateSlots"] == dup and r["rosterFieldBytes"] == 4+16*length and
                          r["disposition"] == ("ConflictUnderAssumptions" if bad else "Unresolved")
                          and r["authority"] == "None" and r["actualFit"] is None, "coverage")
                    n += 1
    return n


def negatives():
    refused = 0

    def reject(fn, *args):
        nonlocal refused
        try:
            fn(*args)
        except ValueError:
            refused += 1
            return
        raise RuntimeError("invalid input accepted")

    class Int(int):
        pass

    for bad in (True, False, -1, 1.0, "1", None, Int(1), U64+1):
        reject(compare, "Call", ((bad, (1, 2)),), (), WALK, CREATED)
        for p in ((bad, 0), (0, bad)):
            reject(compare, "Call", ((0, p),), (), WALK, CREATED)
            reject(compare, "Call", (), (p,), WALK, CREATED)
            reject(compare, "Call", (), (), (p, WALK[0]), CREATED)
            reject(compare, "Call", (), (), WALK, CREATED[:-1]+(p,))
        reject(population_bounds, bad, 1)
        reject(population_bounds, 1, bad)
        if bad is not None:
            reject(population_bounds, 1, 1, bad)
    for bad in ([], (), (1,), (1, 2, 3), {}, None):
        reject(compare, "Observe", (), (bad,), WALK, CREATED[:1])
        reject(compare, "Observe", (bad,), (), WALK, CREATED[:1])
    for args in ((1, 1, 2), (EXACT, 1), (EXACT, EXACT, EXACT-1)):
        reject(population_bounds, *args)
    for args in (("call", (), (), WALK, CREATED), ("Call", (), (), WALK[:1], CREATED),
                 ("Observe", (), (), (), CREATED[:1]), ("Observe", (), (), WALK, CREATED),
                 ("Qualify", (), (), WALK*12, CREATED), ("Call", (), (), WALK, CREATED[:-1]),
                 ("Call", (), WALK*342, WALK, CREATED), ("Call", [], (), WALK, CREATED),
                 ("Call", (), [], WALK, CREATED), ("Call", ((0, WALK[0]),)*1025, (), WALK, CREATED)):
        reject(compare, *args)
    reject(compare, "Call", ((EXACT+1, WALK[0]),), (), WALK, CREATED)
    boundary = compare("Observe", ((EXACT, (0, 0)),)*1024, ((0, 0),)*1024, WALK[:1], CREATED[:1])
    check(boundary["conflicts"] == ["SuppliedRowsExceedSlots"] and
          len(boundary["repeatedReferences"]) == boundary["duplicateSlots"] == 1023, "workspace bound")
    return refused


def main():
    if sys.argv[1:] == ["storage"]:
        sys.stdout.write(tsv(storage()))
    elif sys.argv[1:] == ["wire"]:
        sys.stdout.write(tsv(wire()))
    elif len(sys.argv) == 1:
        report = dict(syntheticOnly=True, actualRosterFit=None, authority="None",
                      examples=examples(), smallSetCases=small_sets(),
                      invalidInputsRefused=negatives(), populationTests=adjacent(),
                      twoMoreFilesUnspecifiedOverlap=population_bounds(63, 2),
                      twoDistinctDirectories=population_bounds(63, 2, 0),
                      historicalOnly=population_bounds(88, 0))
        print(json.dumps(report, sort_keys=True, indent=2))
    else:
        raise SystemExit("Use no arguments, storage or wire")


if __name__ == "__main__":
    main()
