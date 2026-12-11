"""Fixed synthetic controls for the accepted generic validator. Run from repo root."""
import sys
from pathlib import Path

sys.path.append(str(Path("Tools/AssemblyShadow/R03IR/D5Local/P01RuntimePlanV1").resolve()))
import runtime_plan_v1 as subject
from test_runtime_plan_v1 import component, digest, encode, literal_plan, synthetic_profile


def shared_facts(profile):
    """Independent ordinary-image projection. Indices are in declaration order."""
    binding = profile["readerBinding"]
    lines = [binding[k] for k in ("sourceSha256", "launchSha256", "literalSha256",
                                  "canonicalArgvSha256")]
    for a in profile["ancestors"]:
        lines.append("A " + a["path"])
    objects = []
    for o in profile["objects"]:
        if o["kind"] != "File":
            raise ValueError("paired case requires a file")
        objects.append(o["id"])
        lines.append(f"F {o['locator']} {o['expectedBytes']} {o['sha256']}")
    roles = ["Launcher", "Interpreter", "Startup", "PythonModule"]
    ids = [c["id"] for c in profile["components"]]
    for c in profile["components"]:
        if c["form"] != "NativeImage" or c["containerId"] or c["member"]:
            raise ValueError("whole native image expected")
        parts = ["C", roles.index(c["role"]) + 1, c["name"], objects.index(c["objectId"]),
                 int(c["id"] in profile["roots"])]
        parts.extend(ids.index(d) for d in c["dependencies"])
        lines.append(" ".join(map(str, parts)))
    return digest(("\n".join(lines) + "\n").encode("ascii"))


def example(case):
    # The generic profile has no explicit link, mode, direct-dispatch, native
    # selection-group or PE-02 fields. Keep its synthetic opaque references fixed.
    profile = synthetic_profile()
    profile["ancestors"] = [{"id": f"dir{i}", "path": path, "metadataOperations": 5}
                            for i, path in enumerate(("/", "/usr", "/usr/bin"))]
    profile["absences"] = []
    profile["roots"] = ["c0"]
    names = ("Launcher", "Interpreter", "Startup", "sys", "base64", "hashlib", "json",
             "zlib", "math", "os", "re", "stat", "time", "errno", "select")
    graph = [["c1"], [f"c{i}" for i in range(2, 15)]] + [[] for _ in range(13)]
    profile["components"] = [
        component(f"c{i}", name if i < 3 else "PythonModule", name, "NativeImage",
                  "f0", dependencies=graph[i]) for i, name in enumerate(names)]
    image = {"id": "f0", "kind": "File", "locator": "/usr/bin/python3",
             "expectedBytes": 3, "sha256": digest(b"synthetic-ordinary-image-bytes"),
             "metadataOperations": 7}
    profile["objects"] = [image]
    if case in ("split_equal", "split_other", "startup_other", "later_candidate", "unused"):
        other = dict(image, id="f1", locator="/usr/bin/other")
        profile["objects"].append(other)
        if case == "split_other":
            other["sha256"] = digest(b"synthetic-distinct-image")
        if case in ("split_equal", "split_other", "startup_other"):
            profile["components"][2 if case == "startup_other" else 1]["objectId"] = "f1"
    elif case == "wrong_path":
        image["locator"] = "/usr/bin/other"
    elif case in ("empty", "max_file", "over_file"):
        image["expectedBytes"] = {"empty": 0, "max_file": 1048576, "over_file": 1048577}[case]
    elif case == "two_launchers":
        profile["components"].append(component("c15", "Launcher", "Extra", "NativeImage",
                                               "f0", dependencies=["c1"]))
        profile["roots"].append("c15")
    elif case not in ("direct", "links78", "indirect", "no_exec", "no_pe02"):
        raise ValueError(case)

    plan = literal_plan(profile)
    plan["operations"] = [
        {"kind": "InspectAncestor", "target": f"dir{i}", "byteLimit": 0, "metadataLimit": 5}
        for i in range(3)]
    for o in profile["objects"]:
        plan["operations"].append({"kind": "ReadFile", "target": o["id"],
                                   "byteLimit": o["expectedBytes"] + 1, "metadataLimit": 7})
    plan["budgets"] = dict(objectCountMaximum=2, operationCountMaximum=5,
                           metadataOperationsMaximum=29, perObjectReadBytesMaximum=1048578,
                           aggregateReadBytesMaximum=16777216, chunkBytesMaximum=65536,
                           totalSeconds=30, cleanupSeconds=5, privateResultBytes=65536)
    return profile, plan


def main():
    consistent = "StructurallyConsistentPlan"
    expected = {
        "direct": consistent, "links78": consistent, "indirect": consistent,
        "no_exec": consistent, "no_pe02": consistent, "split_equal": consistent,
        "split_other": consistent, "startup_other": consistent,
        "later_candidate": "ReferenceInvalid", "unused": "ReferenceInvalid",
        "wrong_path": "RepresentationInvalid", "empty": "RepresentationInvalid",
        "max_file": consistent, "over_file": consistent, "two_launchers": "DeclaredCoverageInvalid",
    }
    for case, outcome in expected.items():
        profile, plan = example(case)
        raw, planned = encode(profile), encode(plan)
        result = subject.validate_candidate_plan(raw, planned, digest(raw))
        objects = profile["objects"]
        counts = {"objects": len(objects), "components": len(profile["components"]),
                  "operations": len(objects) + 3, "metadataOperations": 15 + 7 * len(objects),
                  "acquisitionBytes": sum(o["expectedBytes"] + 1 for o in objects)}
        ok = outcome == consistent
        if result != {
            "schemaVersion": 1, "result": consistent if ok else "Refused",
            "reasonCode": None if ok else outcome, "claim": "SuppliedDeclarationsOnly",
            "providerAdapter": "Unavailable", "candidateBound": False, "runtimeAdmitted": False,
            "callerQualified": False, "readerInvocationAuthorized": False,
            "production": "CLOSED_NO_LOCAL_EXECUTION", "counts": counts if ok else None,
        }:
            raise RuntimeError((case, result))
        print(case, shared_facts(profile), result["reasonCode"] or result["result"],
              digest(raw), digest(planned), sep="\t")


if __name__ == "__main__":
    main()
