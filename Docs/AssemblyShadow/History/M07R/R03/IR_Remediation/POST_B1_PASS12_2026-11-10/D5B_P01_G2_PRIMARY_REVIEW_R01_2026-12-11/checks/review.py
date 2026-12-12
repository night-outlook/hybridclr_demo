"""Check the retained P01 evidence at a committed revision. No candidate execution."""
from functools import cache
from hashlib import sha1, sha256
import json
import re
import subprocess
import sys

BASE = "528bfe6e1ece7629931275db7092d8c20e66cf93"
ROOT = "Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/"
G2 = ROOT + "D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10"
LAST = ROOT + "D5B_P01_ATTEMPT_ELIGIBILITY_R01_2026-12-11"
RETURN = ROOT + "D5B_P01_ATTEMPT_ELIGIBILITY_R01_INDEPENDENT_REVIEW_2026-12-11"
PASSES = ("G1Review", "G2Preparation", "PE02Compatibility", "OuterWitness",
          "PrivateIOBudget", "AttemptStore", "EffectsLedger", "RosterCoverage",
          "BuildComparison", "BuildCustody", "AttemptEligibility")
UNSUPPORTED = ["CQ-03", "CQ-05", "CQ-06", "CQ-09", "CQ-10"]


def check(ok, label):
    if not ok:
        raise ValueError(label)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":"))


def equal(a, b, label):
    check(canonical(a) == canonical(b), label)


def unique(pairs):
    obj = dict(pairs)
    check(len(obj) == len(pairs), "duplicate field")
    return obj


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", "--no-lazy-fetch",
                                    *args], stdin=subprocess.DEVNULL, timeout=30)


def full(oid):
    check(type(oid) is str and re.fullmatch("[a-f0-9]{40}", oid), "full Git ID required")
    return oid


def object_hash(kind, body):
    return sha1(kind.encode() + b" %d\0" % len(body) + body).hexdigest()


@cache
def entry(commit, path):
    data = git("ls-tree", "-z", full(commit), "--", path)
    meta, name = data.split(b"\t", 1)
    check(name == path.encode() + b"\0", "single tree entry " + path)
    mode, kind, oid = meta.decode().split()
    return mode, kind, full(oid)


@cache
def document(path):
    mode, kind, oid = entry(BASE, path)
    check((mode, kind) == ("100644", "blob"), "document mode " + path)
    body = git("cat-file", "blob", oid)
    check(object_hash("blob", body) == oid, "document hash " + path)
    return json.loads(body, object_pairs_hook=unique)


@cache
def header(commit):
    body = git("cat-file", "commit", full(commit))
    check(object_hash("commit", body) == commit, "commit hash")
    lines = body.partition(b"\n\n")[0].splitlines()
    tree, = [full(x[5:].decode()) for x in lines if x.startswith(b"tree ")]
    parents = [full(x[7:].decode()) for x in lines if x.startswith(b"parent ")]
    check(object_hash("tree", git("cat-file", "tree", tree)) == tree, "root tree")
    return tree, parents


def preserved(target):
    objects = dict(document(LAST + "/PRESERVATION.json")["requiredUnchangedGitObjects"])
    objects.update({p: entry(BASE, p)[2] for p in (LAST, RETURN)})
    check(len(objects) == 44, "retained set")
    for path, oid in objects.items():
        expected = entry(BASE, path)
        check(expected[2] == oid and entry(target, path) == expected, "drift " + path)
    return objects


def decision(state, missing, req, effects):
    """Reconcile the recorded blocked decision. Never turn a new record into admission."""
    ids = [f"F{i:02}" for i in range(1, 14)]
    rows = missing["items"]
    equal([x["id"] for x in rows], ids, "F register")
    equal(state["openUnboundInputs"], ids, "open inputs")
    check(all(x["status"] == "Open" and x["verifiedBinding"] is None for x in rows),
          "changed binding requires assessment")
    check(missing["authorizedCollection"] is False and missing["futureRolesAreAssignments"] is False,
          "collection scope")
    d = state["nextDecision"]
    equal(d["requiredBeforeCompleteProposal"], ids[:7], "before adoption")
    check(d["status"] == "Blocked" and d["permissionToCollect"] is False
          and d["assignment"] is None and d["independentPE02RequiredAt"] == "G3", "decision")
    gates = state["gates"]
    check(gates["production"] == "CLOSED_NO_LOCAL_EXECUTION"
          and gates["D5BLocalExecution"] == gates["D5LocalValidation"] == "NotAuthorized"
          and gates["approvedEnvelopeGitBlob"] is None and gates["H2Passed"] is False
          and gates["R03Accepted"] is False and gates["ReadyForHumanReviewGate"] is False,
          "critical gates")
    for key in ("operationalG2Assigned", "permissionToCollectMissingInputs",
                "operationalG2DecisionReady", "operationalGateAdded", "operationalRecordSupplied"):
        check(state[key] is False, key)
    a = state["authority"]
    check(a["binding"] == "BindingBlocked" and a["production"] == "CLOSED_NO_LOCAL_EXECUTION"
          and a["providerAdapter"] == "Unavailable" and a["trustRootAdopted"] is False
          and a["readerInvocationAuthorized"] is False and a["PE02IndependentlyRequired"] is True
          and a["G2"] == "Blocked_NoG2AssignmentOrAuthorization", "authority")
    check(state["localAssignment"] is None and effects["localAssignment"] is None
          and state["eligibilityChange"] is False and state["retryAuthorized"] is False
          and state["actualEligibility"] is None and state["actualStableKey"] is None
          and state["externalParentIdentified"] is False, "operation")
    equal(state["authorizedModeCounts"], dict(Observe=0, Qualify=0, Call=0), "mode counts")
    zero = state["actualTargetEffects"]
    check(len(zero) == 15 and all(type(n) is int and n == 0 for n in zero.values()), "target effects")
    equal(zero, effects["authorizedTargetEffects"], "effect scope")
    rows_actual = req["requirements"]
    expected = [f"{prefix}-{i:02}" for prefix, n in (("RA", 9), ("CQ", 16)) for i in range(1, n+1)]
    equal([r["id"] for r in rows_actual], expected, "requirement IDs")
    for r in rows_actual:
        want = "Unsupported" if r["id"] in UNSUPPORTED else "Unknown"
        check(r["actualClosed"] is False and r["historicalStatus"] == want, r["id"])
    equal(a["unsupportedUnchangedR04RecipeOnly"], UNSUPPORTED, "R04 scope")
    equal([req["actualOpen"], req["actualClosed"], req["candidateBound"], a["allActualRowsOpen"],
           a["actualRAorCQRowsClosed"], a["unknownRows"]], [25, 0, False, 25, 0, 20], "coverage")
    return dict(beforeAdoption=ids[:7], separateUserDecision="F08", independentRuntime="F10",
                independentRuntimeRequiredAt="G3", actualRequirementsOpen=25,
                unsupportedUnchangedR04Only=UNSUPPORTED, unknown=20, authority=a,
                inputRegister=[{k: row[k] for k in ("id", "scope", "evidenceRole", "neededBy", "status")}
                               for row in rows])


def review_record(name, rec, findings):
    check(rec["verdict"] == findings["verdict"] and rec["verdict"].startswith("Pass"),
          name + " verdict")
    for data in (rec, findings):
        for field in ("materialFindings", "requiredCorrections", "requiredSourceCorrections", "openFindings"):
            equal(data.get(field, []), [], name + " " + field)
        for field in ("passAdoptsTrustRoot", "passAuthorizesLocalOperation"):
            check(data.get(field, False) is False, name + " " + field)
    for k in sorted((rec.keys() & findings.keys()) - {"packet"}):
        equal(rec[k], findings[k], name + " " + k)


def lineage(name, rec, objects):
    packet, publication = rec["packet"], rec["publication"]
    f = document(packet + "/FINDINGS.json")
    review_record(name, rec, f)
    tree, parents = header(publication)
    check(tree == rec["publicationTree"], name + " review tree")
    check(entry(publication, packet)[2] == objects[packet] == rec.get("packetTree", objects[packet]),
          name + " review packet")
    if name == "G2Preparation":
        prior, subject = f["reviewedCommit"], f["reviewedDirectory"]
        check(header(prior)[0] == f["reviewedTree"], "G2 preparation")
    else:
        src, evidence = f["sourceCommit"], f["evidenceCommit"]
        check(header(src)[0] == f["sourceTree"] and header(evidence) == (f["evidenceTree"], [src]),
              name + " source evidence")
        prior = f.get("correctionCommit", evidence)
        if prior != evidence:
            check(header(prior) == (f["correctionTree"], [f["baseCommit"]])
                  and header(f["baseCommit"]) == (f["baseTree"], [evidence]), name + " correction")
            check(entry(evidence, f["originalDirectory"])[2] == objects[f["originalDirectory"]]
                  and entry(f["baseCommit"], f["priorIndependentDirectory"])[2] ==
                  objects[f["priorIndependentDirectory"]], name + " original packets")
        subject = f["packet"] if name == "G1Review" else f["reviewedDirectory"]
        for key in ("reviewedSourceCommit", "reviewedTestSource", "reviewedSource"):
            if key in rec:
                tree_key = key.removesuffix("Commit") + "Tree"
                check(rec[key] == src and rec[tree_key] == f["sourceTree"], name + " accepted source")
        if name == "G1Review":
            check(rec["reviewedHandoffCommit"] == evidence and rec["reviewedHandoffTree"] ==
                  f["evidenceTree"], "G1 evidence")
            equal({x["id"]: x["disposition"] for x in rec["closedFindings"]},
                  {**{f"G1-IR-0{i}": "Closed_SourceOnly" for i in range(1, 5)},
                   "N-01": "Resolved_DocumentationOnly_PreservedFromR02"}, "G1 closures")
        if "reviewedEvidence" in rec:
            check(rec["reviewedEvidence"] == evidence and rec["reviewedEvidenceTree"] ==
                  f["evidenceTree"], name + " retained evidence")
    check(parents == [prior] and entry(prior, subject)[2] == objects[subject],
          name + " reviewed subject")
    check(rec.get("reviewedPacket", subject) == subject and
          rec.get("reviewedPacketTree", objects[subject]) == objects[subject], name + " packet")
    return dict(verdict=f["verdict"], review=publication, subject=prior, packet=packet)


def inventory(state, spec, effects):
    check(spec["designOnly"] is True and spec["nativeCallObserved"] is False
          and all(spec[k] is None for k in ("actualBuild", "actualSystemHeaderClosure",
                  "actualBinary", "actualLoadedClosure", "actualToolchain", "actualBootstrap")),
          "build scope")
    src = spec["sourceCommit"]
    g1 = state["acceptedG1Review"]
    check(g1["reviewedSourceCommit"] == src and header(src)[0] == spec["sourceTree"]
          and entry(src, spec["sourceDirectory"])[2] == spec["subtree"] == g1["sourceSubtree"]
          == entry(BASE, spec["sourceDirectory"])[2], "G1 identity")
    pins = ("sourcePin", "launchPin", "literalArgumentPin", "canonicalArgvPin")
    equal(spec["readerBindings"], {k: state["acceptedReader"][k] for k in pins},
          "R05 agreement")
    proposed = effects["proposed"]
    files = proposed["staticRegularFileCeilings"]
    staged = spec["filesRelativeToSource"]
    equal({"src/" + k: v["bytes"] for k, v in staged.items()},
          {k: n for k, n in files.items() if k.startswith("src/")}, "build ceilings")
    for name, pin in staged.items():
        mode, kind, oid = entry(src, spec["sourceDirectory"] + "/" + name)
        check((mode, kind, oid) == ("100644", "blob", pin["gitBlob"]), name)
        data = git("cat-file", "blob", oid)
        check(object_hash("blob", data) == oid and len(data) == pin["bytes"] and
              sha256(data).hexdigest() == pin["sha256"], name + " staged bytes")
    check(len(staged) == spec["stagedFiles"] == 27 and sum(v["bytes"] for v in staged.values())
          == spec["stagedBytes"] == 460322, "source sums")
    check(len(files) == proposed["staticFilesMaximum"] == 33 and sum(files.values())
          == proposed["staticPayloadMaximum"] == 5768738 and proposed["executionPlanComplete"] is False,
          "static proposal")
    return dict(stagedFiles=len(staged), stagedBytes=spec["stagedBytes"],
                proposedFixedFiles=len(files), proposedFixedBytes=sum(files.values()))


def run(target):
    full(target)
    git("merge-base", "--is-ancestor", BASE, target)
    objects = preserved(target)
    state = document(LAST + "/STATE.json")
    last = document(RETURN + "/FINDINGS.json")
    for key in sorted(last.keys() & state.keys()):
        equal(last[key], state[key], "eligibility return " + key)
    reviews = {}
    for name in PASSES:
        if name == "AttemptEligibility":
            rec = dict(packet=RETURN, publication=BASE, publicationTree=header(BASE)[0],
                       verdict="PassAttemptEligibilitySourceOnly")
        else:
            rec = state["accepted" + name]
        reviews[name] = lineage(name, rec, objects)
    effects = document(G2 + "/EFFECTS.json")
    disposition = decision(state, document(G2 + "/MISSING_INPUTS.json"),
                           document(G2 + "/REQUIREMENTS.json"), effects)
    plan = inventory(state, document(G2 + "/BUILD_INPUTS.json"), effects)
    return dict(result="RetainedBaselineMatched", role="PrimaryImplementation",
                baseline=BASE, examined=target, examinedTree=header(target)[0],
                retainedObjects=len(objects), publications=reviews, inventory=plan,
                historicalDisposition=disposition, independentVerdictIssued=False,
                operationalAuthority=False)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Supply one full committed demo revision.")
    print(json.dumps(run(sys.argv[1]), sort_keys=True, indent=2))
