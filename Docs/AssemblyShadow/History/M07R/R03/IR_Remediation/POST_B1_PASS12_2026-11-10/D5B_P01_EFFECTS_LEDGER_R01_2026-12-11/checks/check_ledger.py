"""Bounded second calculation. No filesystem effect outside reading Web source inputs."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledger


def check(condition, label):
    if not condition:
        raise RuntimeError(label)


def refused(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return 1
    raise RuntimeError("expected refusal: " + fn.__name__)


def example(o, q, c):
    """Enumerate anonymous file slots for small examples, without stable keys."""
    files = [460322] + [1048576]*5 + [65536]  # 27 staged files grouped here
    directories = 11
    encoded, native, witness = [], [], []
    for mode in ["observe"]*o + ["fixture"]*q + ["reader"]*c:
        if mode == "observe":
            native.append(65536)
            encoded.append(36408+716)
        else:
            native.extend([4096, 32769, 4097, 16384, 8192, 8192])
            directories += 1
            encoded.append(58890 - (256-23)*64 - 2)
        witness.append(16384)
        channels, events = (5, 17) if mode == "reader" else (4, 15)
        encoded.append(546 + 72*channels + 10*events + 2*4097)
    files.extend(native)
    files.extend(witness)
    n, t = o+q+c, q+c
    # Source path counts derived from the individual loops and helper widths.
    nonempty = 2*(1 << 20)+2
    private = nonempty*n + (7*33+8+65536)*o + (7*33+5+1048576)*q + (nonempty+1)*c
    sums = dict(
        nativeFiles=len(native), witnessFiles=len(witness), attemptDirectories=directories-11,
        nativeReservationBytes=sum(native), witnessReservationBytes=sum(witness),
        nativeEncodingUpperBytes=37124*o+43976*t,
        witnessEncodingUpperBytes=9178*(o+q)+9270*c,
        supervisorStarts=n, directChildrenAtMost=t, outerPipes=4*n+c, internalPipes=5*t,
        backendQueues=t, fd3TransferWithProbeBytes=(512*1024+1)*n,
        fd4TransferWithProbeBytes=4097*c,
        outerDecisionSeconds=(120+60)*n+(600+30)*o+(300+10)*t,
        privateOperations=private, storeOperations=(1 << 17)*t,
        storeClockSamples=2*((1 << 17)*t)+5*t, storeIdleSleeps=(1 << 20)*n,
        driverLoopSleeps=(2*n+n+o+3*t)*(1 << 20), backendStartSleeps=(1 << 20)*t,
        observerFilesystemCalls=(1 << 14)*o, backendReadCalls=(1 << 18)*t,
        backendWriteCalls=(1 << 17)*t, backendPollCalls=(1 << 16)*t)
    return dict(hypotheticalDistinctScopes=dict(Observe=o, Qualify=q, Call=c),
                scopeSums=sums, incrementalReservationBytes=sum(native)+sum(witness),
                incrementalEncodingUpperBytes=sum(encoded),
                fixedPlusScopeReservations=dict(regularFiles=len(files)+26,
                    directories=directories, logicalBytes=sum(files)),
                actualPhysicalBytes=None, authority="None")


def matrix(raw):
    keys = sorted(example(0, 0, 0)["scopeSums"])
    table = [["Observe", "Qualify", "Call", "regularFiles", "directories", "logicalBytes",
              "incrementalReservationBytes", "incrementalEncodingUpperBytes", *keys]]
    for o, q, c in product(range(5), range(17), range(2)):
        expected = example(o, q, c)
        actual = ledger.project(raw, o, q, c)
        check(actual == expected, (o, q, c))
        total = expected["fixedPlusScopeReservations"]
        table.append([o, q, c, total["regularFiles"], total["directories"], total["logicalBytes"],
                      expected["incrementalReservationBytes"], expected["incrementalEncodingUpperBytes"],
                      *[expected["scopeSums"][k] for k in keys]])
    return "".join("\t".join(map(str, row)) + "\n" for row in table).encode("ascii")


def negatives(raw):
    inputs = refused(ledger.compose, dict(raw, extra=b""))
    for k, b in raw.items():
        missing = raw.copy()
        del missing[k]
        inputs += refused(ledger.compose, missing)
        for bad in (b[:-1], b+b" ", bytes([b[0] ^ 1])+b[1:], bytearray(b)):
            inputs += refused(ledger.compose, {**raw, k: bad})
    inputs += refused(ledger.compose, dict(raw, witness=raw["private"], private=raw["witness"]))
    counts = 0
    for idx in range(3):
        for invalid in (-1, True, False, 0.0, "1", None, [], 2**53):
            values = [0, 0, 0]
            values[idx] = invalid
            counts += refused(ledger.project, raw, *values)
    counts += refused(ledger.project, raw, 0, 0, 2)
    counts += refused(ledger.project, raw, 50, 1024, 2)
    # The driver sleep column reaches the exact integer limit first.
    for i, multiplier in enumerate((4, 6)):
        count = ((1 << 53)-1) // (multiplier << 20)
        values = [0, 0, 0]
        values[i] = count
        high = ledger.project(raw, *values)
        check(high["scopeSums"]["driverLoopSleeps"] == count * (multiplier << 20), "high value")
        values[i] += 1
        counts += refused(ledger.project, raw, *values)
    rosters = sum(refused(ledger.roster, v) for v in (-1, True, 1.0, None, 2**53))
    rosters += refused(ledger.roster, 0, 1)
    return dict(inputRefusals=inputs, countRefusals=counts, rosterRefusals=rosters)


def run():
    raw = ledger.read_inputs()
    report = ledger.compose(raw)
    check(ledger.encode(report) == ledger.encode(ledger.compose(dict(reversed(list(raw.items()))))),
          "source record order")
    check(report["status"] == "Blocked" and not report["executionPlanComplete"] and
          not report["completeEffectsLedger"] and not any(report["authorizedTargetEffects"].values()) and
          not any(report["authorizedModeCounts"].values()) and
          all(report[k] is None for k in ("actualSchedule", "actualAllocationBytes", "actualSpaceBytes",
                                          "actualRosterFit", "priorEligibility")), "authorization")
    check(report["authority"]["production"] == "CLOSED_NO_LOCAL_EXECUTION" and
          report["authority"]["binding"] == "BindingBlocked" and
          report["authority"]["providerAdapter"] == "Unavailable" and
          report["authority"]["PE02IndependentlyRequired"] and
          not report["authority"]["trustRootAdopted"], "gates")
    check(report["openInputs"] == [f"F{i:02}" for i in range(1, 14)] and
          [(r["id"], r["binding"]) for r in report["remainingBeforeCompleteProposal"]]
          == [(f"F{i:02}", None) for i in range(1, 8)], "open inputs")
    check(report["openRequirements"] == [f"RA-{i:02}" for i in range(1, 10)] +
          [f"CQ-{i:02}" for i in range(1, 17)] and
          report["historicalRecipeOnlyUnsupported"] == ["CQ-03", "CQ-05", "CQ-06", "CQ-09", "CQ-10"],
          "requirements")
    check(report["separateBuildAllowances"] == dict(sequentialBuilds=2,
          cumulativeTemporaryEntries=256, cumulativeTemporaryBytesWritten=134217728,
          cumulativeProcessStarts=128, threadsPeakPerBuild=128, sumOfBuildDecisionSeconds=600),
          "build units")
    check(report["fixedProposal"]["byGroup"] == {
        k: dict(files=f, logicalBytes=b) for k, f, b in [
            ("stagedSource", 27, 460322), ("buildProducts", 2, 2097152),
            ("deployment", 1, 1048576), ("buildWitnesses", 2, 2097152),
            ("deploymentWitness", 1, 65536)]}, "fixed inventory")
    check(report["illustrativeOnly"] == [example(*v) for v in (
        (0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 2, 1), (1, 12, 1))], "examples")
    for n, shared in product((0, 1, 63, 64, 65, 70, 88, 119), (False, True)):
        conflicts = (["Exceeds64Identities"] if n > 64 else []) + (
                     ["RequiredTraversalForbidden"] if shared else [])
        check(ledger.roster(n, shared) == dict(distinctRequired=n, minimumShortfall=max(0, n-64),
              conflicts=conflicts, disposition="ConflictUnderAssumptions" if conflicts else "Unresolved"),
              "roster sensitivity")
    check(report["conditionalRosterPressure"] ==
          [dict(priorObserve=1, priorQualify=q, ifAllPriorRegularFilesIndividuallyRequired=ledger.roster(n))
           for q, n in [(4, 63), (5, 70), (12, 119)]] and
          report["if88DistinctPriorFilesRequired"] == ledger.roster(88), "pressure scenarios")
    table = matrix(raw)
    if sys.argv[1:] == ["matrix"]:
        sys.stdout.buffer.write(table)
    else:
        summary = dict(matrixRows=len(table.splitlines())-1,
                       columns=len(table.splitlines()[0].split(b"\t")),
                       matrixBytes=len(table), matrixSHA256=sha256(table).hexdigest(),
                       reportSHA256=sha256(ledger.encode(report)).hexdigest(),
                       conditionalRosterCases=16, nearIntegerLimitCases=2, **negatives(raw))
        print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["matrix"]):
        raise SystemExit("Use no arguments or matrix")
    run()
