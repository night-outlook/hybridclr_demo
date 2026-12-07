"""Independent inert reconciliation of R05 source and published evidence."""
import ast
import base64
import collections
import hashlib
import json
import re
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT / "repo"
OLD = ROOT.parent / "p01r04_review/repo"
PACKET = "Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_RECONCILIATION_READER_R05_2026-12-07"
IMPL = "Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1"
B = "04da2f9aec00e122dc4f59a638b6d9a05bbf929e"
P = "a9e0901e4675157a6bb5e19668aff215a9b8f31b"
H = "cb8a718b94457dd03c519d835de831345bd584a5"


def j(path):
    return json.loads(path.read_bytes())


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "gitBlob": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()}


def match(raw, expected):
    actual = pin(raw)
    for key in actual:
        if key in expected:
            assert actual[key] == expected[key], (key, actual, expected)
    return actual


retrieved = j(ROOT / "retrieved_files.json")
verified_files = {path: match((REPO / path).read_bytes(), row) for path, row in retrieved.items()}
tree_data = j(ROOT / "git_tree_originals.json")
trees, roots = tree_data["trees"], tree_data["roots"]
tree_checks = []
for sha, value in trees.items():
    assert not value.get("truncated", False)
    entries = sorted(value["tree"], key=lambda e: e["path"].encode() + (b"/" if e["type"] == "tree" else b""))
    assert len({e["path"] for e in entries}) == len(entries)
    raw = b"".join(e["mode"].lstrip("0").encode() + b" " + e["path"].encode() + b"\0" + bytes.fromhex(e["sha"]) for e in entries)
    actual = hashlib.sha1(b"tree " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    assert actual == sha == value["sha"]
    tree_checks.append({"sha": sha, "entries": len(entries), "recomputedMatches": True})


def diff(a, b, prefix=""):
    if a == b:
        return []
    am = {x["path"]: x for x in trees[a]["tree"]} if a else {}
    bm = {x["path"]: x for x in trees[b]["tree"]} if b else {}
    result = []
    for name in sorted(am.keys() | bm.keys()):
        left, right = am.get(name), bm.get(name)
        if left and right and all(left[k] == right[k] for k in ("sha", "mode", "type")):
            continue
        path = prefix + name
        if (not left or left["type"] == "tree") and (not right or right["type"] == "tree"):
            result.extend(diff(left["sha"] if left else None, right["sha"] if right else None, path + "/"))
        else:
            result.append({"path": path, "status": "added" if not left else "deleted" if not right else "modified",
                           "before": left["sha"] if left else None, "after": right["sha"] if right else None,
                           "modeBefore": left["mode"] if left else None, "modeAfter": right["mode"] if right else None})
    return result


def resolve(label, path):
    current = roots[label]
    for index, part in enumerate(path.split("/")):
        found = next((x for x in trees[current]["tree"] if x["path"] == part), None)
        if found is None:
            return None
        if index == len(path.split("/")) - 1:
            return found
        assert found["type"] == "tree"
        current = found["sha"]


deltas = {"B_P": diff(roots["B"], roots["P"]), "P_H": diff(roots["P"], roots["H"])}
assert collections.Counter(x["status"] for x in deltas["B_P"]) == {"added": 8, "modified": 7}
assert collections.Counter(x["status"] for x in deltas["P_H"]) == {"added": 17, "modified": 2}
assert all(x["path"].startswith("Docs/AssemblyShadow/") for x in deltas["P_H"])
assert all(x["modeAfter"] == "100644" and x["modeBefore"] in (None, "100644") for group in deltas.values() for x in group)
for row in tree_data["resolutions"]:
    found = resolve(row["label"], row["path"])
    if row.get("missing"):
        assert found is None
    else:
        assert found["sha"] == row["sha"]
for path, actual in verified_files.items():
    assert resolve("H", path)["sha"] == actual["gitBlob"]

provenance = j(ROOT / "live_provenance.json")
commits = {}
for label, sha in (("B", B), ("P", P), ("H", H)):
    obj = json.loads(provenance["commit_" + sha]["structuredContent"]["content"])
    assert obj["sha"] == sha and obj["tree"]["sha"] == roots[label]
    commits[label] = {"commit": sha, "tree": roots[label], "parents": [x["sha"] for x in obj["parents"]]}
assert commits["P"]["parents"] == [B] and commits["H"]["parents"] == [P]
for key in ("B_P", "P_H"):
    compare = provenance["base_source" if key == "B_P" else "source_handoff"]["structuredContent"]
    assert compare["total_commits"] == 1 and not compare["too_large"]
    assert {(r["path"], r["status"]) for r in deltas[key]} == {(r["filename"], r["status"]) for r in compare["files"]}

receipt = j(REPO / PACKET / "SOURCE_PUBLICATION_RECEIPT.json")
static = j(REPO / PACKET / "SOURCE_HOST_STATIC.json")
verification = j(REPO / PACKET / "VERIFICATION.json")
preservation = j(REPO / PACKET / "CANONICAL_PRESERVATION.json")
inputs = j(REPO / PACKET / "SOURCE_INPUTS.json")
source_paths = {r["path"] for r in deltas["B_P"]}
handoff_paths = {r["path"] for r in deltas["P_H"]}
assert source_paths == {r["path"] for r in receipt["files"]}
assert {(r["path"],r["status"]) for r in deltas["B_P"]} == {(r["path"],r["status"]) for r in receipt["completeSourceDelta"]}
assert {(r["path"],r["status"]) for r in deltas["P_H"]} == {(r["path"],r["status"]) for r in receipt["containingHandoffContract"]["completeDelta"]}
for listing in (receipt["files"],receipt["unchangedInputs"],static["authenticatedFilesBeforeAndAfter"]):
    for row in listing:
        match((REPO / row["path"]).read_bytes(),row)
assert len(receipt["unchangedInputs"]) == 38 and len(static["authenticatedFilesBeforeAndAfter"]) == 53
for row in receipt["unchangedInputs"]:
    assert {resolve(label,row["path"])["sha"] for label in ("B","P","H")} == {row["gitBlob"]}
baseline_pins = {}
for row in inputs["files"]:
    path=row["path"]
    raw=(OLD/path).read_bytes()
    baseline_pins[path]=match(raw,row)
    assert pin(raw)["gitBlob"] == resolve("B",path)["sha"]
assert len(baseline_pins)==45
canonical=[]
local_owned=[]
for row in preservation["records"]:
    path=row["path"]
    raw=(REPO/path).read_bytes()
    prior=(OLD/path).read_bytes()
    match(prior,row["incoming"])
    match(raw,row["expectedHandoff"])
    assert resolve("B",path)["sha"] == resolve("P",path)["sha"] == pin(prior)["gitBlob"]
    if row["operation"] == "PrefixOnly":
        assert raw[row["prefixBytes"]:]==prior
        canonical.append({"path":path,"prefixBytes":row["prefixBytes"],"preservedOriginalBytes":len(prior),"exactOriginalSuffix":True})
    else:
        assert row["operation"] == "Unchanged" and raw==prior
        assert resolve("H",path)["sha"] == pin(prior)["gitBlob"]
        local_owned.append({"path":path,**pin(raw),"unchangedInBPH":True})
assert len(canonical)==len(local_owned)==2
py_files=sorted((REPO/IMPL).rglob("*.py"))
for path in py_files:
    ast.parse(path.read_bytes(),filename=str(path),feature_version=(3,9))
assert len(py_files)==17
for path in sorted(source_paths):
    raw=(REPO/path).read_bytes(); value=raw.decode()
    assert b"\r" not in raw and raw.endswith(b"\n")
    assert all(line==line.rstrip() for line in value.splitlines())
    if path.endswith(".json"):
        json.loads(raw)
bundle = b"#!/usr/bin/env python3\n# Generated by build_bundle.py; edit parts, then rebuild.\n"
codes = {"ReaderInterrupted", "ReaderUnexpectedFailure", "UnrecognizedReaderFailure"}
for name in ("common", "filesystem", "inventory", "identity", "entry"):
    raw = (REPO / IMPL / "parts" / (name + ".py")).read_bytes()
    for node in ast.walk(ast.parse(raw, feature_version=(3, 9))):
        if isinstance(node, ast.Constant) and type(node.value) is str and re.fullmatch(r"[A-Z][A-Za-z0-9_]{2,100}", node.value):
            codes.add(node.value)
    bundle += b"\n# BEGIN PART " + name.encode() + b"\n" + raw + b"# END PART " + name.encode() + b"\n"
bundle += ("\nRC_ERROR_CODES = frozenset(" + repr(tuple(sorted(codes))) + ")\n\nif __name__ == \"__main__\":\n    sys.exit(main())\n").encode()
assert bundle == (REPO / IMPL / "p01_reconcile_v1.py").read_bytes()
launch = j(REPO / IMPL / "LAUNCH_SPEC.json")
literal = launch["argv"][5]
values = {}
for node in ast.parse(literal, feature_version=(3, 9)).body:
    if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
        if node.targets[0].id in ("_packed", "_expected_bytes", "_expected_sha256"):
            values[node.targets[0].id] = ast.literal_eval(node.value)
decoder = zlib.decompressobj()
decoded = decoder.decompress(base64.b85decode(values["_packed"].encode()), values["_expected_bytes"] + 1)
assert decoded == bundle and decoder.eof and not decoder.unconsumed_tail and not decoder.unused_data
assert values["_packed"] == base64.b85encode(zlib.compress(bundle, 9)).decode()
assert len(bundle) == values["_expected_bytes"] == 156028
assert pin(bundle)["sha256"] == values["_expected_sha256"] == "921d61a49f3a9636d0d46e70760e0e130b865982a399401aa009620778f30ba8"
assert pin(bundle)["gitBlob"] == "fd28e4eacd3aa8548786c9594b7b34e2bb729265"
assert len(literal.encode("ascii")) == launch["sourceDelivery"]["argumentBytes"] <= 65536
match(bundle, launch["source"])

assert pin((REPO / IMPL / "LAUNCH_SPEC.json").read_bytes())["gitBlob"] == "c7b576d78162ac99b6f5e8d4da4fbe5984afca68"

for path in source_paths:
    assert resolve("P",path)["sha"] == verified_files[path]["gitBlob"]
assert len(verified_files)==74
result={"schemaVersion":1,"kind":"IndependentR05SourceAndEvidenceReconciliation","result":"AllAssertionsPassed",
 "commits":commits,"completeDeltas":deltas,"recomputedGitTrees":tree_checks,
 "retrievedOriginals":verified_files,"retrievedCount":len(verified_files),"resolvedPathChecks":len(tree_data["resolutions"]),
 "retainedInputCount":38,"baselineInputPinsMatched":baseline_pins,"canonicalPrefixes":canonical,
 "localOwnedPreserved":local_owned,"python39GrammarCount":len(py_files),
 "bundle":{**pin(bundle),"reconstructedExactly":True,"literalDecodedExactly":True,
 "literalArgumentBytes":len(literal.encode("ascii")),"literalPython39Grammar":True},
 "scope":"Inert source, Git, AST, hashes and published evidence; no project code executed by this script"}
(ROOT/"independent_static_evidence.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
print(json.dumps({"result":result["result"],"trees":len(tree_checks),"resolvedPaths":len(tree_data["resolutions"]),
 "sourceDelta":collections.Counter(x["status"] for x in deltas["B_P"]),
 "handoffDelta":collections.Counter(x["status"] for x in deltas["P_H"]),
 "originals":len(verified_files),"retainedInputs":38,"baselineInputs":len(baseline_pins),
 "canonicalPrefixes":canonical,"localOwnedBlobs":local_owned,
 "python39Files":len(py_files),"bundle":result["bundle"]},indent=2))
