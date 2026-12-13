"""Independent LV02 compact-receipt reconciliation. No execution of archived programs.
Run from any directory: python3 -B reconcile_lv02.py /path/to/hybridclr_demo
The Python packaging of the independent connector checks is for replay; the
review executed equivalent checks through the connector, not this wrapper.
"""
import hashlib
import json
import os
import subprocess
import sys

REF = "92f661f05f8d772614908d329eceed3c75a78c57"
ROOT = "Docs/AssemblyShadow/History/M07R/R03/"
ARCH = ROOT + "native-m-4bdfa804a5ca/"
OLD = ROOT + "contracts-17ae69d6c450/methods.json"
REPLAY = "ecdae00236b597b5fa5c7a1ab9d93bc5f894f151c1d42c9c653e084cd1439c62"
DIGESTS = {
    ARCH + "RESULT.json": "6eeae99a74c6e58b65f2978c18817d581d390d9906dc5c2dc5f5e9ad0f7f1c58",
    OLD: "ce0a3574987f45c365ae3bdcf7a6ad1acaf81a2855ae919aad966d5bec2ae1a5",
}


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def read(repo, path, expected):
    data = subprocess.check_output(["git", "-C", repo, "show", REF + ":" + path],
                                   env=dict(os.environ, GIT_NO_LAZY_FETCH="1"))
    require(hashlib.sha256(data).hexdigest() == expected, path)
    return json.loads(data)


def norm(row):
    x = json.loads(json.dumps(row))
    for key in ("old", "active"):
        if x[key] is not None:
            del x[key]["ptr"]
            del x[key]["owner"]
    x["mapped"] = x["mapped"] is not None
    return x


def main(repo):
    result = read(repo, ARCH + "RESULT.json", DIGESTS[ARCH + "RESULT.json"])
    old = read(repo, OLD, DIGESTS[OLD])
    d = {f: read(repo, ARCH + f, sha) for f, sha in result["records"].items()}
    fresh = d["first.json"]
    a, b, m = old["profile"]["observations"], fresh["profile"]["observations"], d["matrix.json"]["cases"]
    verified = d["verified.json"]
    require(len(a) == len(b) == len(m) == 20, "case count")
    changed = []
    for x, y, z in zip(a, b, m):
        require(x["case"] == y["case"] == z["case"], "case order")
        require(all(y[k] == z[k] for k in ("pid", "runId", "semantic")), "case join")
        require(y["rawSha256"] == z["hashes"]["raw.json"] and
                y["exitSha256"] == z["hashes"]["exit.json"] and
                z["receipt"] == verified["supervised"], "case digests")
        s = y["semantic"]
        require(s["mapped"] is None or s["mapped"] == s["active"]["ptr"], "mapping")
        if norm(x["semantic"]) != norm(s):
            changed.append(y["case"])
    require(changed == ["M07-target"], "changed cases")
    for rows in (a, b):
        for k in ("pid", "birth", "runId", "rawSha256", "exitSha256"):
            require(len({json.dumps(x[k]) for x in rows}) == 20, k)
    cases = {r["case"]: r["semantic"] for r in b}
    before = {r["case"]: r["semantic"] for r in a}
    x, y = before["M07-target"]["active"]["shape"], cases["M07-target"]["active"]["shape"]
    require(x["parameters"][0]["mods"] == 0 and
            x["key"] == cases["M07-baseline"]["active"]["shape"]["key"], "B M07")
    require(y["parameters"][0]["mods"] == 1 and y["code"] == 13 and y["key"] == "" and
            y["reason"] == "ShadowMethodSignatureUnsupported CustomModifierOrPinned" and
            cases["M07-target"]["state"] == 6 and cases["M07-target"]["first"] is None and
            cases["M07-target"]["results"] == [], "LV02 M07")
    for k in ("M01-map", "M02-map", "M15-map"):
        require(cases[k]["results"] == [41, 41], k)
    five = cases["M05-map"]
    require(five["state"] == 9 and five["recovery"] == "RestartRequired" and
            five["active"]["flags"] & 16 and not five["old"]["flags"] & 16 and
            five["first"]["reason"].startswith("ShadowMethodNotFound") and
            not five["results"], "M05")
    for f in ("build", "inspect", "verified", "player-space", "build-space", "first", "close"):
        require(result["phases"][f]["stdoutSha256"] == result["records"][f + ".json"], f)
    require(result["phases"]["second"]["stdoutSha256"] ==
            result["records"]["first.json"] == result["externalSha256"]["second.json"] ==
            REPLAY, "recorded replay digests")
    require(result["phases"]["settled"]["stdoutSha256"] == result["records"]["verified.json"],
            "recorded settled digest")
    require(fresh["generation"] == d["inspect.json"]["evidence"] and
            fresh["binding"] == verified["binding"] == result["binding"], "generation")
    require(fresh["profile"]["compilation"] == verified["compilation"] and
            fresh["profile"]["counts"] == verified["counts"] and
            all(d["build.json"][k] == v for k, v in verified.items()), "actions")
    require(old["profile"]["compilation"]["sharedInputsSha256"] ==
            fresh["profile"]["compilation"]["sharedInputsSha256"], "managed inputs")
    require({k:v["sha256"] for k,v in verified["package"]["signedImages"].items()} ==
            fresh["profile"]["signedSha256"], "signed hashes")
    require(all(not x["buildAccepted"] and not x["runtimeAcceptance"]
                for x in (old, fresh, result, verified)), "acceptance flags")
    storage = result["storage"]
    require(storage["finalPoolBytes"] == storage["initialPoolBytes"] +
            sum(storage["newRootBytes"].values()) == d["close.json"]["retainedBytes"], "storage")
    print(json.dumps({"scope": "NativeMethodsOnly", "digestFiles": 2+len(d),
                      "cases": len(b), "changed": changed, "replay": REPLAY,
                      "headroomBytes": 16*2**30-storage["finalPoolBytes"],
                      "secondReplayBytesAvailable": False,
                      "continuousMappingProven": fresh["continuousMappingProven"],
                      "historicalCompilerReadsProven": fresh["historicalCompilerReadsProven"]},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main(sys.argv[1])
