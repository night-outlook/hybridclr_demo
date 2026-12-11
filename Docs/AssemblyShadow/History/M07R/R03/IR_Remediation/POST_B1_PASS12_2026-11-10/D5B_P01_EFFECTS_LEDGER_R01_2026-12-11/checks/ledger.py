"""Read only the pinned Web records. Project logical costs, never an execution plan."""
from hashlib import sha256
import json
from pathlib import Path
import sys

# Keys are local labels. File names are relative to the shared history directory.
PINS = {
    "effects": ("D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.json",
        5345, "28e22449945fbe9eb9907b8588b8d9bf92240036905fefe8c6cc5f126880349d"),
    "build": ("D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/BUILD_INPUTS.json",
        9467, "57c95272325df24078d528b6d6ddcc386a03ac813ad3f61058fde7d6fc97af37"),
    "open": ("D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/MISSING_INPUTS.json",
        7537, "30d4fdd96ec7458eb2c0f63b2a748a5eef2bbd99c9604af249f6196dfecf3fa4"),
    "rows": ("D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/REQUIREMENTS.json",
        9032, "52840a67e903185bc09a2f19ab835f430495b908394e31ba0e5966940064f9d0"),
    "state": ("D5B_P01_ATTEMPT_STORE_R01_2026-12-11/STATE.json",
        32304, "bb610413f3c04f5acf2f66ea1b379529686efe11e637ddedd19d7adc968ffe49"),
    "witness": ("D5B_P01_OUTER_WITNESS_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json",
        13246, "2a78fde66a3c90ea56ca589d7aba80d8eede78d0f6dee5bacbde50b06d9602de"),
    "private": ("D5B_P01_PRIVATE_IO_BUDGET_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json",
        16571, "694d263ecfd54f19cbb13c6ebebbafe33e71a8a777bfbd31fcdffec7705cfdd3"),
    "store": ("D5B_P01_ATTEMPT_STORE_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json",
        20253, "0a1b540944c1f7998e23f7c6c250ac311a841f45fbc127d26410de3b304f194d"),
}
MODES = ("Observe", "Qualify", "Call")
MAX_INTEGER = (1 << 53) - 1  # Exact JSON integers for this report's consumers.
BASE = "81b28726d311fdc26e3f292027f0ffa8016cce6b"
SUBTREE = "81b902e7f0b19690be5b9bcb0369de157712286f"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def number(n):
    require(type(n) is int and 0 <= n <= MAX_INTEGER, "report integer range")
    return n


def read_inputs():
    """Web checkout only. No target, names, counts or paths supplied at the CLI."""
    here = Path(__file__).resolve().parents[2]
    data = {}
    for label, (name, length, _) in PINS.items():
        with (here / name).open("rb") as f:
            data[label] = f.read(length + 1)
    return data


def verified(data):
    require(type(data) is dict and data.keys() == PINS.keys(), "input set")
    for key, (_, length, digest) in PINS.items():
        raw = data[key]
        require(type(raw) is bytes and len(raw) == length and sha256(raw).hexdigest() == digest,
                "input identity: " + key)
    return {key: json.loads(data[key].decode("utf-8")) for key in PINS}


def roster(distinct_required, shared_ancestor=False):
    """Conditional lower bound for a single proposed roster, never a fit verdict."""
    count = number(distinct_required)
    require(type(shared_ancestor) is bool, "ancestor flag")
    excess = max(0, count - 64)
    reasons = []
    if excess:
        reasons.append("Exceeds64Identities")
    if shared_ancestor:
        reasons.append("RequiredTraversalForbidden")
    return dict(distinctRequired=count, minimumShortfall=excess, conflicts=reasons,
                disposition="ConflictUnderAssumptions" if reasons else "Unresolved")


def fixed_costs(build, proposal):
    staged = {"src/" + name: row["bytes"] for name, row in build["filesRelativeToSource"].items()}
    require(build["subtree"] == SUBTREE and len(staged) == build["stagedFiles"] == 27 and
            sum(staged.values()) == build["stagedBytes"] == 460322, "staged source")
    grouped = {
        "stagedSource": staged,
        "buildProducts": {"build-" + x + "/p01-supervisor": 1048576 for x in "ab"},
        "deployment": {"bin/p01-supervisor": 1048576},
        "buildWitnesses": {"witness/build-" + x + ".bin": 1048576 for x in "ab"},
        "deploymentWitness": {"witness/deploy.bin": 65536},
    }
    files = {k: v for group in grouped.values() for k, v in group.items()}
    dirs = proposal["relativeDirectories"]
    require(files == proposal["staticRegularFileCeilings"] and
            len(files) == sum(map(len, grouped.values())) == proposal["staticFilesMaximum"] == 33 and
            sum(files.values()) == proposal["staticPayloadMaximum"] == 5768738, "fixed files")
    require(len(set(dirs)) == len(dirs) == proposal["staticDirectoryCount"] == 11 and
            not set(files).intersection(dirs) and
            all(path.split("/")[0] in dirs for path in files), "fixed directories")
    return dict(regularFiles=len(files), directories=len(dirs), logicalBytes=sum(files.values()),
                byGroup={name: dict(files=len(group), logicalBytes=sum(group.values()))
                         for name, group in grouped.items()})


def build_allowances(proposed):
    multiplicity = proposed["buildsMaximum"]
    tmp = proposed["additionalTransientPerBuild"]
    build = proposed["buildPerRunProposed"]
    return dict(sequentialBuilds=multiplicity,
                cumulativeTemporaryEntries=multiplicity * tmp["entriesCreatedMax"],
                cumulativeTemporaryBytesWritten=multiplicity * tmp["cumulativeFileBytesWrittenMax"],
                cumulativeProcessStarts=multiplicity * build["processesIncludingMakeAndHelpers"],
                threadsPeakPerBuild=build["threadsPeak"],
                sumOfBuildDecisionSeconds=multiplicity * build["seconds"])


def coefficients(records):
    e = records["effects"]
    src, proposed = e["sourceCeilings"], e["proposed"]
    w = proposed["outerWitnessPerMode"]
    encoding = records["witness"]["summary"]["maximumEncoding"]
    io = records["private"]["summary"]["limits"]
    store = records["store"]["summary"]["limits"]
    reserve = src["store"]["PAYLOAD_MAX"]
    require(sum(src["attemptFiles"].values()) == reserve == records["store"]["summary"]["payloadReservationBytes"]
            and len(src["attemptFiles"]) == src["store"]["FILE_COUNT"] == 6, "store reservation")
    require(store["sharedOperations"] == src["store"]["OPERATION_MAX"] and
            store["clockSamples"] == 2 * store["sharedOperations"] + 5 and
            store["idleSleeps"] == src["store"]["IDLE_POLLS_MAX"], "store clocks")
    require(io["fifoMax"] + io["privateMargin"] == src["privateIO"]["OPERATIONS_MAX"] and
            io["nonemptyFifoMax"] + io["darwinResultMax"] == io["observePrivateDarwin"] and
            io["nonemptyFifoMax"] + io["selfMax"] == io["qualifyPrivate"] and
            io["nonemptyFifoMax"] + io["fifoMax"] == io["callPrivate"], "private counters")
    require(src["observationRawUpperBound"] + src["headerBytes"] == src["observationEnvelopeUpperBound"]
            and src["store"]["FORBIDDEN_MAX"] == 64, "observer and roster")
    matrix = {}
    for mode in MODES:
        attempt = int(mode != "Observe")
        call = int(mode == "Call")
        native = reserve if attempt else src["observe"]["RESULT_BYTES"]
        encoded = store["driverDarwin"] if attempt else src["observationEnvelopeUpperBound"]
        witness = w["recordBytesMaximum"]
        snapshot = encoding[mode]["maximumTotalBytes"]
        channels = encoding[mode]["channels"]
        seconds = w["attemptTotalSeconds" if attempt else "observeTotalSeconds"]
        require(native + witness == proposed["oneAttemptWithWitnessBytes" if attempt
                                            else "oneObserveWithWitnessBytes"], "mode reservation")
        require(encoded <= native and channels == 4 + call and
                snapshot + encoding[mode]["marginBytes"] == witness and
                snapshot == encoding[mode]["maximumFramingBytes"] +
                w["supervisorStdoutProbeCap"] + w["supervisorStderrProbeCap"], "encoding")
        matrix[mode] = dict(
            nativeFiles=6 if attempt else 1, witnessFiles=1, attemptDirectories=attempt,
            nativeReservationBytes=native, witnessReservationBytes=witness,
            nativeEncodingUpperBytes=encoded, witnessEncodingUpperBytes=snapshot,
            supervisorStarts=1, directChildrenAtMost=attempt, outerPipes=channels,
            internalPipes=5*attempt, backendQueues=attempt,
            fd3TransferWithProbeBytes=src["requestBytes"] + 1,
            fd4TransferWithProbeBytes=call * (src["backend"]["INPUT_CAP"] + 1),
            outerDecisionSeconds=seconds,
            privateOperations=io[{"Observe": "observePrivateDarwin", "Qualify": "qualifyPrivate",
                                  "Call": "callPrivate"}[mode]],
            storeOperations=attempt * store["sharedOperations"],
            storeClockSamples=attempt * store["clockSamples"],
            # Storage starts even in Observe, where no store job is submitted.
            storeIdleSleeps=store["idleSleeps"],
            driverLoopSleeps=(4 + 2*attempt) * src["driverPolls"],
            backendStartSleeps=attempt * src["backend"]["START_POLL_CAP"],
            observerFilesystemCalls=(1-attempt) * src["observe"]["FILESYSTEM_CALLS"],
            backendReadCalls=attempt * src["backend"]["READ_CALL_CAP"],
            backendWriteCalls=attempt * src["backend"]["WRITE_CALL_CAP"],
            backendPollCalls=attempt * src["backend"]["POLL_CALL_CAP"])
    return matrix


def _project(fixed, units, observe, qualify, call):
    """Evaluate counts only. Each stands for a distinct scope with no reuse credit."""
    counts = dict(zip(MODES, map(number, (observe, qualify, call)), strict=True))
    require(call <= 1, "single original entitlement")
    require(set(units) == set(MODES) and all(units[m].keys() == units["Observe"].keys()
                                           for m in MODES), "unit columns")
    sums = {k: number(sum(counts[m] * number(units[m][k]) for m in MODES))
            for k in units["Observe"]}
    increment = number(sums["nativeReservationBytes"] + sums["witnessReservationBytes"])
    encoded = number(sums["nativeEncodingUpperBytes"] + sums["witnessEncodingUpperBytes"])
    require(encoded <= increment, "encoding above reservation")
    retained = dict(regularFiles=number(fixed["regularFiles"] + sums["nativeFiles"] + sums["witnessFiles"]),
                    directories=number(fixed["directories"] + sums["attemptDirectories"]),
                    logicalBytes=number(fixed["logicalBytes"] + increment))
    return dict(hypotheticalDistinctScopes=counts, scopeSums=sums,
                incrementalReservationBytes=increment, incrementalEncodingUpperBytes=encoded,
                fixedPlusScopeReservations=retained, actualPhysicalBytes=None,
                authority="None")


def compose(data):
    records = verified(data)
    state, store = records["state"], records["store"]
    proposal = records["effects"]["proposed"]
    require(state["acceptedG1Review"]["sourceSubtree"] == SUBTREE and
            records["build"]["sourceCommit"] == state["acceptedG1Review"]["reviewedSourceCommit"] and
            state["acceptedG2Preparation"]["verdict"] == "PassG2PreparationOnly", "reviewed release")
    for key, expected in (("witness", "PassOuterWitnessSourceOnly"),
                          ("private", "PassPrivateIOBudgetSourceOnly"),
                          ("store", "PassAttemptStoreSourceOnly")):
        review = records[key]
        require(review["verdict"] == expected and not review["materialFindings"] and
                not review["requiredCorrections"] and review["authority"] == state["authority"],
                "review " + key)
    require(store["sourceCommit"] == state["sourceCommit"] and store["sourceTree"] == state["sourceTree"]
            and store["receiptAuthority"] == state["receiptAuthority"], "store review scope")
    inputs = records["open"]["items"]
    rows = records["rows"]["requirements"]
    require([x["id"] for x in inputs] == state["openUnboundInputs"] ==
            [f"F{i:02}" for i in range(1, 14)] and
            all(x["status"] == "Open" and x["verifiedBinding"] is None for x in inputs) and
            not records["open"]["authorizedCollection"], "inputs")
    require(len(rows) == len({r["id"] for r in rows}) == 25 and
            all(not r["actualClosed"] for r in rows) and
            sum(r["historicalStatus"] == "Unknown" for r in rows) == 20, "actual requirements")
    effects = records["effects"]["authorizedTargetEffects"]
    require(effects == state["actualTargetEffects"] == store["actualTargetEffects"] and
            not any(effects.values()) and proposal["actualRoot"] is None and
            not state["operationalG2Assigned"] and not state["authority"]["trustRootAdopted"] and
            not state["completeEffectsLedger"] and not proposal["executionPlanComplete"] and
            proposal["totalFutureQualificationScopes"] is None, "authority")
    fixed = fixed_costs(records["build"], proposal)
    units = coefficients(records)
    examples = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 2, 1), (1, 12, 1)]
    pressure = []
    for q in (4, 5, 12):
        prior = _project(fixed, units, 1, q, 0)["fixedPlusScopeReservations"]["regularFiles"]
        pressure.append(dict(priorObserve=1, priorQualify=q,
                             ifAllPriorRegularFilesIndividuallyRequired=roster(prior)))
    return dict(
        schemaVersion=1, kind="WebEffectsLedgerSourceOnly", baseCommit=BASE, g1Tree=SUBTREE,
        status="Blocked", authority=state["authority"], authorizedTargetEffects=effects,
        authorizedModeCounts=dict.fromkeys(MODES, 0), executionPlanComplete=False,
        actualSchedule=None, actualAllocationBytes=None, actualSpaceBytes=None,
        priorEligibility=None, actualRosterFit=None, completeEffectsLedger=False,
        historicalRecipeOnlyUnsupported=state["unsupportedUnchangedR04RecipeIds"],
        openRequirements=[r["id"] for r in rows], openInputs=state["openUnboundInputs"],
        remainingBeforeCompleteProposal=[dict(id=x["id"], role=x["evidenceRole"],
                                             record=x["requiredRecord"], binding=None)
                                         for x in inputs if x["id"] in state["nextDecision"]["requiredBeforeCompleteProposal"]],
        fixedProposal=fixed, separateBuildAllowances=build_allowances(proposal),
        perScope=units, illustrativeOnly=[_project(fixed, units, *v) for v in examples],
        conditionalRosterPressure=pressure, if88DistinctPriorFilesRequired=roster(88),
        limitations=["No authorization, evidence collection, cleanup, retry or live decision",
                     "Every unit represents a distinct purpose and key, including incomplete attempts",
                     "Do not sum unlike counters, infer a duration or use encodings to reduce reservations",
                     "Temporary writes and retained logical content do not establish physical space",
                     "Darwin bounds by inspection, witness encoding is a reference snapshot only",
                     "Roster conflicts are conditional, absence of a conflict gives no fit decision"])


def project(data, observe, qualify, call):
    """Optional in-memory calculation with the same pinned inputs and no live state."""
    report = compose(data)
    return _project(report["fixedProposal"], report["perScope"], observe, qualify, call)


def encode(report):
    return (json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("ascii")


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("No arguments. Use the pinned Web source checkout only.")
    sys.stdout.buffer.write(encode(compose(read_inputs())))
