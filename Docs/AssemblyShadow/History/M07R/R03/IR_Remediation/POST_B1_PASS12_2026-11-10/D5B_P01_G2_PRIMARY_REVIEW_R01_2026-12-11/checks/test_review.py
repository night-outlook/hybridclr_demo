"""Primary review negative controls. All changes are to in-memory copies only."""
from copy import deepcopy
import json
from pathlib import Path
import sys
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review as r


def run():
    result = r.run(r.BASE)
    r.check(len(result["publications"]) == 11 and result["retainedObjects"] == 44,
            "positive control")
    cases = []

    def rejected(name, action, message):
        try:
            action()
        except ValueError as exc:
            if message not in str(exc):
                raise
        else:
            raise RuntimeError("unexpected match " + name)
        cases.append(name)

    def change(path, value, message):
        edited = deepcopy(inputs)
        target = edited
        keys = path.split("/")
        for k in keys[:-1]:
            target = target[int(k) if k.isdigit() else k]
        target[keys[-1]] = value
        rejected(path, lambda: r.decision(**edited), message)

    state = r.document(r.LAST + "/STATE.json")
    inputs = dict(state=state, missing=r.document(r.G2 + "/MISSING_INPUTS.json"),
                  req=r.document(r.G2 + "/REQUIREMENTS.json"), effects=r.document(r.G2 + "/EFFECTS.json"))
    for i in range(13):
        change(f"missing/items/{i}/verifiedBinding", "asserted", "changed binding")
    for i, row in enumerate(inputs["req"]["requirements"]):
        change(f"req/requirements/{i}/actualClosed", True, row["id"])
    change("req/requirements/0/id", "CQ-01", "requirement IDs")
    change("req/requirements/11/historicalStatus", "Unknown", "CQ-03")
    change("missing/items/1/id", "F01", "F register")
    change("missing/authorizedCollection", True, "collection scope")
    change("state/nextDecision/independentPE02RequiredAt", "None", "decision")
    change("state/nextDecision/requiredBeforeCompleteProposal", ["F03"], "before adoption")
    change("state/authority/trustRootAdopted", True, "authority")
    change("state/authority/readerInvocationAuthorized", True, "authority")
    change("state/authorizedModeCounts/Call", False, "mode counts")
    change("state/authorizedModeCounts/Observe", 1, "mode counts")
    change("state/actualTargetEffects/readerAttempts", 1, "target effects")
    change("effects/authorizedTargetEffects/builds", True, "effect scope")
    change("state/actualEligibility", True, "operation")
    change("state/retryAuthorized", True, "operation")
    change("state/gates/H2Passed", True, "critical gates")
    change("state/operationalG2Assigned", True, "operationalG2Assigned")
    change("state/permissionToCollectMissingInputs", True, "permissionToCollectMissingInputs")
    for field, value in (("verdict", "ReturnRequired"), ("openFindings", ["open"]),
                         ("requiredSourceCorrections", ["fix"]), ("passAdoptsTrustRoot", True)):
        ref = state["acceptedBuildCustody"]
        wrong = dict(r.document(ref["packet"] + "/FINDINGS.json"), **{field: value})
        rejected(field, lambda: r.review_record("BuildCustody", ref, wrong), field)

    spec = r.document(r.G2 + "/BUILD_INPUTS.json")
    for field, value, reason in (("actualBootstrap", "assumed", "build scope"),
                                 ("readerBindings", {}, "R05 agreement"),
                                 ("subtree", "0"*40, "G1 identity"),
                                 ("stagedBytes", 460323, "source sums")):
        altered = dict(spec, **{field: value})
        rejected(field, lambda: r.inventory(state, altered, inputs["effects"]), reason)
    proposal = deepcopy(inputs["effects"])
    proposal["proposed"]["staticRegularFileCeilings"]["src/driver.c"] += 1
    rejected("staged size", lambda: r.inventory(state, spec, proposal), "build ceilings")
    rejected("duplicate JSON", lambda: json.loads('{"a":0,"a":0}', object_pairs_hook=r.unique),
             "duplicate field")
    rejected("moving ref", lambda: r.run("HEAD"), "full Git ID")
    rejected("abbreviated ID", lambda: r.run(r.BASE[:9]), "full Git ID")
    real_entry = r.entry
    for path in ("Tools", r.LAST, r.RETURN, "Docs/AssemblyShadow/Handoff/LOCAL_VALIDATION.md",
                 "Docs/AssemblyShadow/Handoff/RETURN_TO_WEB.md"):
        def changed(sha, key):
            mode, kind, oid = real_entry(r.BASE, key)
            if sha != r.BASE and key == path:
                return mode, kind, "0"*40
            return mode, kind, oid
        with patch.object(r, "entry", changed):
            rejected(path, lambda: r.preserved("f"*40), "drift " + path)
    r.check(len(cases) == len(set(cases)), "duplicate case")
    return dict(positive="RetainedBaselineMatched", refused=len(cases), cases=cases)


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("No arguments accepted")
    print(json.dumps(run(), indent=2, sort_keys=True))
