"""Run synthetic checks only. The only data file is the pinned Web store table."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import eligibility as model
from eligibility import Binding, Claims, Context, Event, Mark, Origin, Other
import history_cases

TABLE = HERE.parents[1] / "D5B_P01_ATTEMPT_STORE_R01_2026-12-11" / "STORE.tsv"
TABLE_SHA = "fa3febcf4c0b55e64220cf0e6b2e1f9844fc1ebe37eb10f455b4c49ff66bbf72"
ORIGIN = Origin(*range(1, 18), None)
CTX = Context(*range(21, 33))
REF = Binding(ORIGIN, "1" * 64, CTX)
OTHERS = (Other("Observe", 1, "2" * 64), Other("Qualify", 1, "3" * 64))
U = "UnusedClaim"


def need(condition, detail):
    if not condition:
        raise AssertionError(detail)


def digest(values):
    return sha256(json.dumps(values, separators=(",", ":")).encode("ascii")).hexdigest()


def bundle(reports=("Link", U), ref=REF, changes=None, retained=0):
    """Construct fixture commitments separately, without model hashing helpers."""
    head = Mark(0, digest(["P01-Call-origin-v1", list(ref.origin), ref.key]))
    session = ref.origin.original_session
    history, marks = [], [head]
    for i, report in enumerate(reports):
        binding = (changes or {}).get(i, ref)
        row = Event(head, session, binding, report)
        body = [list(head), session, [list(binding.origin), binding.key,
                                      list(binding.context)], report]
        head = Mark(i + 1, digest(["P01-Call-event-v1", list(head), body]))
        marks.append(head)
        history.append(row)
        session = binding.context.session
    return Claims(ref, OTHERS, marks[retained], head, tuple(history))


def evaluate(c):
    r = model.compare(c)
    need(r.eligibility is None and r.authorized is False and r.retry is False, r)
    return r


def exhaustive(events):
    fixed = REF._replace(context=CTX._replace(session=ORIGIN.original_session))
    r = evaluate(bundle(events, fixed))
    need(r.disposition == ("Discrepancy" if r.issues else "Unadjudicated"), events)
    return r.issues, r.first_stop, r.attempts, r.consumed, r.resets


def run():
    results = {}

    def case(name, claim, *issues, first=None, attempts=0, consumed=0, resets=0):
        r = evaluate(claim)
        status = ("Refused" if issues == ("RecordShape",) else
                  "Discrepancy" if issues else "Unadjudicated")
        expected = (status, tuple(sorted(issues)), first, attempts, consumed, resets)
        need(name not in results and r[:6] == expected, (name, expected, r))
        results[name] = r

    base = bundle(retained=1)
    link, last = base.history
    case("link/current", base)
    case("link/latest-retained", bundle(retained=2))
    case("link/index-length", bundle(ref=REF._replace(origin=ORIGIN._replace(index_length=51))))
    case("link/without-claim", bundle(("Link",)), "NoCurrentUnusedClaim")
    case("link/missing", bundle((U,)), "MissingHandover")
    case("link/from", base._replace(history=(link._replace(from_session=900), last)),
         "SessionChain", "RetainedPrefix", "Predecessor", "LatestHead")
    case("link/handover", bundle(changes={0: REF._replace(context=CTX._replace(handover=71))}),
         "MissingHandover")
    case("link/old-head", base._replace(latest=link.before), "LatestHead")
    case("link/false-count", base._replace(latest=base.latest._replace(count=3)), "LatestHead")
    case("link/omitted", base._replace(history=(link,)), "LatestHead", "NoCurrentUnusedClaim")
    case("link/reordered", base._replace(history=(last, link)), "Predecessor", "SessionChain",
         "MissingHandover", "LatestHead", "RetainedPrefix", "NoCurrentUnusedClaim")
    case("link/duplicate", base._replace(history=(link, last, last)), "Predecessor", "LatestHead")
    fork = bundle(("Link", "Lost", U), retained=2)
    case("link/truncated", base._replace(retained=fork.retained, latest=fork.latest),
         "RetainedPrefix", "LatestHead")
    case("link/rewritten", bundle(("Link", "Link", U))._replace(retained=fork.retained),
         "RetainedPrefix")
    case("link/rewritten-all-references", bundle(("Link", "Link", U), retained=2))
    case("link/other-key", base._replace(others=OTHERS + (Other("Qualify", 2, REF.key),)),
         "CrossModeKey")
    case("link/same-other", base._replace(others=(OTHERS[0], OTHERS[0])),
         "SharedOtherKey", "RepeatedPurpose")
    case("link/shared", base._replace(others=(OTHERS[0], OTHERS[1]._replace(key=OTHERS[0].key))),
         "SharedOtherKey")
    case("link/fork-purpose", base._replace(others=(OTHERS[0], OTHERS[0]._replace(key="4"*64))),
         "RepeatedPurpose")
    case("link/stale-reference", bundle(("Link", U, U), changes={1: REF._replace(
        context=CTX._replace(attempt=92))}), "MissingHandover")
    case("link/key-moved", bundle(changes={0: REF._replace(key=OTHERS[0].key)}),
         "CrossModeKey", "Rekey")
    case("link/key-replaced", bundle(changes={1: REF._replace(key="e"*64)}), "Rekey")
    for field in Origin._fields:
        altered = REF._replace(origin=ORIGIN._replace(**{field: 70}))
        for i in (0, 1):
            case(f"origin/{field}/{i}", bundle(changes={i: altered}), "OriginDrift")
    for field in Context._fields:
        altered = REF._replace(context=CTX._replace(**{field: 70}))
        case("unlinked/" + field, bundle(changes={0: altered}), "MissingHandover")
        case("current/" + field, base._replace(expected=altered), "CurrentContext")
        case("move/" + field, bundle(("Link", "Link", U), altered, {0: REF}))
        for key in (REF.key, "f" * 64):
            later = altered._replace(key=key)
            changes = {2: later, 3: later, 4: later}
            more = ["Rekey"] if key != REF.key else []
            case(f"restart/{field}/{key[0]}",
                 bundle(("Link", "Consumed", "Link", "PrepareFailed", U), altered, changes),
                 "Consumed", "AttemptAfterStop", "MultipleAttempts", "PrepareUnconfirmed",
                 "ResetClaim", *more, first=1, attempts=2, consumed=1, resets=1)

    uncertain = "Lost Unreadable Corrupt AmbiguousAbsence Rollback Reconstructed Concurrent Interrupted"
    prepare = "PrepareFailed Partial SyncedOnly Collision"
    used = ("Consumed BackendFailed SubmissionUnknown CreationFailed LostReply CrashAfterPrepare "
            "MissingReceipt FailedCommit CompleteStore")
    for words, reason, count, confirmed in ((uncertain, "UncertainHistory", 0, 0),
                                             (prepare, "PrepareUnconfirmed", 1, 0),
                                             (used, "Consumed", 1, 1)):
        for report in words.split():
            extra = [report] if count and report not in ("PrepareFailed", "Consumed") else []
            case("reset/" + report, bundle(("Link", report, "Link", U, U)),
                 reason, "ResetClaim", *extra, first=1, attempts=count, consumed=confirmed, resets=2)

    divergent = Binding(ORIGIN._replace(archive=73), OTHERS[0].key, CTX._replace(session=89))
    many = bundle(("Link", "Lost", "Partial", "Consumed", U), changes={2: divergent})
    case("combined", many._replace(latest=base.latest, retained=fork.latest),
         "UncertainHistory", "AttemptAfterStop", "PrepareUnconfirmed", "Partial", "Consumed",
         "MultipleAttempts", "ResetClaim", "MissingHandover", "OriginDrift", "Rekey",
         "CrossModeKey", "RetainedPrefix", "LatestHead", first=1, attempts=2, consumed=1, resets=1)

    def refuse(name, c):
        case("shape/" + name, c, "RecordShape")

    refuse("tuple", tuple(base))
    refuse("empty", base._replace(history=()))
    refuse("list", base._replace(history=list(base.history)))
    refuse("short-row", base._replace(history=(tuple.__new__(Event, ()),)))
    refuse("unmarked", base._replace(retained=None))
    refuse("count", base._replace(latest=Mark(True, base.latest.digest)))
    refuse("hash", base._replace(retained=Mark(0, "0"*64)))
    refuse("label", base._replace(history=(last._replace(from_session=False),)))
    refuse("current", base._replace(expected=REF._replace(context=tuple(CTX))))
    for i, key in enumerate(["", "a"*63, "b"*65, "0"*64, "A"*64, "g"*64, "１"*64, 1, None]):
        refuse(f"key-{i}", base._replace(history=(link._replace(binding=REF._replace(key=key)), last)))
    for i, value in enumerate([0, -1, True, 1.0, "1", 2**32, [], None]):
        refuse(f"context-{i}", base._replace(expected=REF._replace(context=CTX._replace(session=value))))
    for field in Origin._fields:
        invalid = ORIGIN._replace(**{field: None if field != "index_length" else False})
        refuse(field, base._replace(expected=REF._replace(origin=invalid)))
    for i, report in enumerate(["Fresh", "unusedclaim", "Observe", "Retry", [], 0, None]):
        refuse(f"report-{i}", base._replace(history=(link, last._replace(report=report))))
    for i, other in enumerate([Other("Call", 1, REF.key), Other("Observe", True, REF.key),
                               Other("Qualify", 1, "x"), ([], 1, REF.key)]):
        refuse(f"other-{i}", base._replace(others=(other,)))
    case("bound/rows", bundle(("Link",)*255 + (U,), retained=256))
    refuse("rows", bundle(("Link",)*256 + (U,))._replace(latest=base.latest))
    others = tuple(Other("Qualify", i, f"{i:064x}") for i in range(1, 258))
    case("bound/others", base._replace(others=others[:256]))
    refuse("others", base._replace(others=others))

    data = TABLE.read_bytes()
    need(len(data) == 65070 and sha256(data).hexdigest() == TABLE_SHA, "historical table")
    categories = Counter()
    for line in data.decode("ascii").splitlines():
        fields = line.split("\t")
        need(len(fields) == 24, line)
        name, stage = fields[:2]
        code, created, sync, consumed, complete = map(int, (fields[i] for i in (2, 7, 8, 12, 13)))
        if name in ("qualify", "full_qualify"):
            # Both historical fixture modes used the same placeholder key.
            # Show the conflict if submitted together, without counting another Call.
            case("store/" + name, base._replace(others=(Other("Qualify", 1, REF.key),)),
                 "CrossModeKey")
            categories["SeparateQualify"] += 1
            continue
        if name == "idle":
            need(stage == "F" and not (created or consumed or complete), name)
            case("store/idle", bundle(("Link", "Interrupted", U)),
                 "UncertainHistory", "ResetClaim", first=1, resets=1)
            categories["Idle"] += 1
            continue
        if consumed:
            need(stage == "F" and created == 127 and sync & 1, name)
            report = "CompleteStore" if complete else "Consumed"
            reason = "Consumed"
        else:
            need(stage == "P" and not complete, name)
            report = ("Collision" if code == 5 else "SyncedOnly" if sync & 1 else
                      "Partial" if created else "PrepareFailed")
            reason = "PrepareUnconfirmed"
        categories[report] += 1
        extra = [] if report in ("PrepareFailed", "Consumed") else [report]
        case("store/" + name, bundle(("Link", report, U)), reason, "ResetClaim", *extra,
             first=1, attempts=1, consumed=consumed, resets=1)
    need(categories == dict(SeparateQualify=2, Idle=1, CompleteStore=37, Consumed=230,
                            Collision=2, SyncedOnly=22, Partial=113, PrepareFailed=77), categories)

    lines = []
    for name, r in sorted(results.items()):
        lines.append("\t".join([name, r.disposition, ",".join(r.issues) or "-",
                                "-" if r.first_stop is None else str(r.first_stop),
                                str(r.attempts), str(r.consumed), str(r.resets)]) + "\n")
    matrix = "".join(lines).encode("ascii")
    summary = dict(cases=len(results), counts=Counter(r.disposition for r in results.values()),
                   storeProjections=categories, storeTableSHA256=TABLE_SHA,
                   matrixBytes=len(matrix), matrixSHA256=sha256(matrix).hexdigest(),
                   exhaustive=history_cases.exercise(exhaustive),
                   actualEligibility=None, authority=False, retry=False)
    return matrix, summary


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["matrix"]):
        raise SystemExit(2)
    table, metrics = run()
    if sys.argv[1:]:
        sys.stdout.buffer.write(table)
    else:
        print(json.dumps(metrics, indent=2, sort_keys=True))
