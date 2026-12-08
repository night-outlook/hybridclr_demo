"""Independent inert reconciliation of fetched repository bytes and saved replay.

This script never imports or executes fetched project code. It does not replay
the suite, access the network, or inspect a Mac/provider/private anchor.
"""
import ast
import collections
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def pin(data):
    return {
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "gitBlob": hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest(),
    }


def assert_pin(data, record):
    got = pin(data)
    assert got == {key: record[key] for key in got}, (got, record)
    return got


config = read_json(ROOT / "config.json")
repo = ROOT / "repo"
packet = repo / config["packet"]
publication = read_json(packet / "PUBLICATION_CONTRACT.json")
identity = read_json(packet / "SOURCE_IDENTITY.json")
inputs = read_json(packet / "SOURCE_INPUTS.json")
scope = read_json(packet / "SCOPE_STATE.json")
original_provenance = read_json(ROOT / "live_provenance.json")
tree_originals = read_json(ROOT / "git_tree_originals.json")
trees = tree_originals["trees"]
fetched_files = read_json(ROOT / "retrieved_files.json")
fetched_inputs = read_json(ROOT / "retrieved_inputs.json")


def unwrap(record):
    if "sha" in record or "ref" in record:
        return record
    if isinstance(record.get("content"), str):
        return json.loads(record["content"])
    return unwrap(record["structuredContent"])


commits = {name: unwrap(original_provenance["commit_" + name]) for name in ("B", "P", "H")}
expected = {
    "B": (config["B"], "a36fd35fe36a0d71058114db5da2192b7f2b7b58", "836b172902ac703d3f85cd8d8a758ce2f2dfcaba"),
    "P": (config["P"], config["Ptree"], config["B"]),
    "H": (config["H"], config["Htree"], config["P"]),
}
for name, (commit, tree, parent) in expected.items():
    actual = commits[name]
    assert (actual["sha"], actual["tree"]["sha"], [p["sha"] for p in actual["parents"]]) == (commit, tree, [parent])

tree_checks = []
for sha, tree in sorted(trees.items()):
    assert tree["sha"] == sha and not tree.get("truncated", False)
    entries = tree["tree"]
    assert len({item["path"] for item in entries}) == len(entries)
    ordered = sorted(entries, key=lambda item: item["path"].encode("utf-8") + (b"/" if item["type"] == "tree" else b""))
    raw = b"".join(item["mode"].lstrip("0").encode("ascii") + b" " + item["path"].encode("utf-8") + b"\0" + bytes.fromhex(item["sha"]) for item in ordered)
    actual_sha = hashlib.sha1(b"tree " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
    assert actual_sha == sha, (sha, actual_sha)
    tree_checks.append({"gitTree": sha, "entries": len(entries), "rawTreeBytes": len(raw), "recomputedGitTreeMatched": True, "truncated": False})


def resolve(root, path):
    current = root
    for index, part in enumerate(path.split("/")):
        items = {item["path"]: item for item in trees[current]["tree"]}
        if part not in items:
            return None
        entry = items[part]
        if index == len(path.split("/")) - 1:
            return {**entry, "root": root, "path": path}
        assert entry["type"] == "tree", (path, part)
        current = entry["sha"]


def tree_delta(before, after, prefix=""):
    if before == after:
        return []
    old = {item["path"]: item for item in trees[before]["tree"]} if before else {}
    new = {item["path"]: item for item in trees[after]["tree"]} if after else {}
    differences = []
    for name in sorted(set(old) | set(new)):
        left, right = old.get(name), new.get(name)
        path = prefix + name
        if left and right and all(left[key] == right[key] for key in ("mode", "type", "sha")):
            continue
        if (not left or left["type"] == "tree") and (not right or right["type"] == "tree"):
            differences.extend(tree_delta(left["sha"] if left else None, right["sha"] if right else None, path + "/"))
        else:
            status = "added" if left is None else "removed" if right is None else "modified"
            differences.append({"path": path, "status": status, "before": left, "after": right})
    return differences


source_delta = tree_delta(expected["B"][1], config["Ptree"])
evidence_delta = tree_delta(config["Ptree"], config["Htree"])
for label, delta, contract in (("source", source_delta, publication["sourcePublication"]), ("evidence", evidence_delta, publication["containingEvidencePublication"])):
    expected_delta = {path: status for key, status in (("addedFiles", "added"), ("modifiedFiles", "modified"), ("deletedFiles", "removed")) for path in contract[key]}
    assert {entry["path"]: entry["status"] for entry in delta} == expected_delta
    compare = original_provenance[label + "_delta"]
    assert not compare.get("too_large") and compare["total_commits"] == 1 and compare["status"] == "ahead"
    assert {entry["filename"]: entry["status"] for entry in compare["files"]} == expected_delta
assert len(source_delta) == 3 and len(evidence_delta) == 17

source_pins = []
for record in identity["files"]:
    data = (repo / record["path"]).read_bytes()
    current_pin = assert_pin(data, record)
    source_pins.append({"path": record["path"], **current_pin})
    for tree in (config["Ptree"], config["Htree"]):
        assert resolve(tree, record["path"])["sha"] == current_pin["gitBlob"]

resolutions = []
all_paths = sorted(set(fetched_files) | set(fetched_inputs))
jobs = [(expected["B"][1], path) for path in fetched_inputs]
jobs += [(config["Ptree"], path) for path in fetched_inputs]
jobs += [(config["Ptree"], item["path"]) for item in identity["files"]]
jobs += [(config["Htree"], path) for path in all_paths]
for tree, path in jobs:
    record = resolve(tree, path)
    assert record is not None
    resolutions.append(record)
assert len(resolutions) == 81 and len(all_paths) == 38 and len(trees) == 42

fetched_file_checks = []
for path, record in fetched_files.items():
    current_pin = assert_pin((repo / path).read_bytes(), record)
    tree = config["Ptree"] if record["ref"] == config["P"] else config["Htree"]
    assert record["ref"] in (config["P"], config["H"])
    assert resolve(tree, path)["sha"] == current_pin["gitBlob"]
    fetched_file_checks.append({"path": path, "sourceCommit": record["ref"], **current_pin, "treeBlobMatched": True})

input_checks = []
canonical_prefix_paths = {"Docs/AssemblyShadow/README.md", "Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md"}
assert len(inputs["files"]) == inputs["fileCount"] == 20
assert {record["path"] for record in inputs["files"]} == set(fetched_inputs)
for record in inputs["files"]:
    path = record["path"]
    current_pin = assert_pin((ROOT / "inputs" / path).read_bytes(), record)
    assert_pin((ROOT / "inputs" / path).read_bytes(), fetched_inputs[path])
    assert record["sourceCommit"] == config["B"]
    for tree in (expected["B"][1], config["Ptree"]):
        assert resolve(tree, path)["sha"] == current_pin["gitBlob"]
    if path not in canonical_prefix_paths:
        assert_pin((repo / path).read_bytes(), record)
        assert resolve(config["Htree"], path)["sha"] == current_pin["gitBlob"]
    input_checks.append({"path": path, "sourceCommit": config["B"], **current_pin, "retainedAtP": True, "retainedAtH": "ExactPriorBytesAsSuffix" if path in canonical_prefix_paths else "SameBlob"})

preservation = []
for record in read_json(packet / "CANONICAL_PRESERVATION.json")["records"]:
    path = record["path"]
    prior = (ROOT / "inputs" / path).read_bytes()
    current = (repo / path).read_bytes()
    assert_pin(prior, record["prior"])
    if path in canonical_prefix_paths:
        assert len(current) > len(prior) and current.endswith(prior)
        prefix = current[:-len(prior)]
        assert_pin(prefix, record["prefix"])
        assert_pin(current, record["new"])
        preservation.append({"path": path, "mode": "NewPrefix_ExactPriorBytesAsSuffix", "prior": pin(prior), "prefix": pin(prefix), "new": pin(current), "priorSuffixEqual": True})
    else:
        assert current == prior
        assert resolve(config["Htree"], path)["sha"] == pin(prior)["gitBlob"]
        preservation.append({"path": path, "mode": "ExactBytesAndBlobUnchangedAtB_P_H", "pin": pin(prior)})

source_path = config["implementation"] + "/runtime_plan_v1.py"
test_path = config["implementation"] + "/test_runtime_plan_v1.py"
source_ast = ast.parse((repo / source_path).read_bytes(), feature_version=(3, 9))
test_ast = ast.parse((repo / test_path).read_bytes(), feature_version=(3, 9))
assignments = {target.id: node.value for node in source_ast.body if isinstance(node, ast.Assign) for target in node.targets if isinstance(target, ast.Name)}
reader_binding = ast.literal_eval(assignments["_READER_BINDING"])
old_reader = (repo / "Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/p01_reconcile_v1.py").read_bytes()
old_launch_bytes = (repo / "Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/LAUNCH_SPEC.json").read_bytes()
old_launch = json.loads(old_launch_bytes)
literal_bytes = old_launch["argv"][5].encode("utf-8")
canonical_argv = (json.dumps(old_launch["argv"], ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n").encode("ascii")
calculated_binding = {name: pin(data)["sha256"] for name, data in (("sourceSha256", old_reader), ("launchSha256", old_launch_bytes), ("literalSha256", literal_bytes), ("canonicalArgvSha256", canonical_argv))}
assert reader_binding == calculated_binding
assert old_launch["argv"][:5] == ["/usr/bin/python3", "-I", "-S", "-B", "-c"] and len(old_launch["argv"]) == 7 and old_launch["argv"][6] == "--anchors-stdin"
binding_pins = {name: pin(data) for name, data in (("source", old_reader), ("launch", old_launch_bytes), ("literalArgument", literal_bytes), ("canonicalArgv", canonical_argv))}
for name, record_name in (("source", "sourcePin"), ("launch", "launchPin"), ("literalArgument", "literalArgumentPin"), ("canonicalArgv", "canonicalArgvPin")):
    assert binding_pins[name] == scope["acceptedReader"][record_name]

imports = sorted(alias.name for node in source_ast.body if isinstance(node, ast.Import) for alias in node.names)
public_api = sorted(node.name for node in source_ast.body if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"))
assert imports == ["hashlib", "json", "re"]
assert public_api == ["provider_adapter_status", "validate_candidate_plan"]
assert not any(isinstance(node, (ast.If, ast.ImportFrom)) for node in source_ast.body)

methods = []
body_groups = collections.defaultdict(list)
classes = {}
for klass in (node for node in test_ast.body if isinstance(node, ast.ClassDef)):
    names = []
    for method in (node for node in klass.body if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")):
        assert not method.decorator_list
        qualified = "test_runtime_plan_v1." + klass.name + "." + method.name
        body_key = ast.dump(ast.Module(body=method.body, type_ignores=[]), include_attributes=False)
        body_groups[body_key].append(qualified)
        names.append(method.name)
        methods.append({"qualified": qualified, "class": klass.name, "method": method.name, "startLine": method.lineno, "endLine": method.end_lineno})
    if names:
        classes[klass.name] = len(names)
ast_ids = {item["qualified"] for item in methods}
manifest = read_json(packet / "REGRESSION_CASES.json")
manifest_ids = {"test_runtime_plan_v1." + klass["class"] + "." + method for klass in manifest["classes"] for method in klass["methods"]}
assert len(ast_ids) == len(methods) == manifest["count"] == 101 and len(body_groups) == 100 and ast_ids == manifest_ids
assert classes == {item["class"]: item["methodCount"] for item in manifest["classes"]}

primary_run = read_json(packet / "REGRESSION_EVIDENCE.json")
fresh_run = read_json(ROOT / "independent_execution.json")
stream_records = {}
raw_stderr = {}
for label, run, location in (("primaryRetained", primary_run, packet), ("independentFresh", fresh_run, ROOT)):
    assert run["sourceCommit"] == config["P"] and run["sourceTree"] == config["Ptree"] and run["soleParent"] == config["B"]
    assert run["sourceBefore"] == run["sourceAfter"] == source_pins and run["sourceUnchanged"] is True
    for item in source_pins:
        if label == "independentFresh":
            assert_pin((ROOT / "exact_source/hybridclr_demo" / item["path"]).read_bytes(), item)
    process = run["process"]
    assert process["returnCode"] == process["normalExit"] == 0 and process["signal"] is None and not process["timedOut"] and process["directChildReaped"] and process["completeCapture"] and not process["truncated"]
    stream_records[label] = {}
    for name in ("stdout", "stderr"):
        item = run["streams"][name]
        data = (location / item["path"]).read_bytes()
        stream_records[label][name] = {"path": item["path"], **assert_pin(data, item)}
        if name == "stdout":
            assert data == b""
        else:
            raw_stderr[label] = data
            rows = re.findall(r"^([^\s]+) \(([^)]+)\) \.\.\. (.+)$", data.decode("utf-8"), re.M)
            assert len(rows) == 101 and {row[1] for row in rows} == ast_ids and all(row[2] == "ok" for row in rows)
            assert re.search(rb"\nRan 101 tests in [0-9.]+s\n\nOK\n\Z", data)
    assert run["tests"]["failures"] == run["tests"]["errors"] == run["tests"]["skips"] == 0
normalized = [re.sub(rb"(?m)^Ran 101 tests in [0-9.]+s$", b"Ran 101 tests in <elapsed>s", raw_stderr[label]) for label in ("primaryRetained", "independentFresh")]
assert normalized[0] == normalized[1]
assert fresh_run["tests"]["reported"] == fresh_run["tests"]["listedMethods"] == primary_run["tests"]["reportedTests"] == 101
assert fresh_run["command"]["argv"][1:] == ["-I", "-B", "-m", "unittest", "discover", "-s", config["implementation"], "-p", "test_runtime_plan_v1.py", "-v"]
assert fresh_run["host"]["platform"] == "Linux" and fresh_run["host"]["pythonVersion"].startswith("3.12.16 ")

disposition_path = next(path for path in fetched_inputs if path.endswith("/REQUIREMENT_DISPOSITION.json"))
disposition = read_json(ROOT / "inputs" / disposition_path)
assert len(disposition["requirements"]) == 25 and all(row["candidateRequirementClosed"] is False for row in disposition["requirements"])
status_counts = dict(collections.Counter(row["normalizedLocalStatus"] for row in disposition["requirements"]))
assert status_counts == {"Unknown": 20, "Unsupported": 5}
assert scope["binding"]["currentState"] == "BindingBlocked" and not scope["binding"]["candidateBound"]
assert scope["implementation"]["actualRuntimeCallerQualificationRowsClosed"] == 0 and scope["implementation"]["providerAdapter"] == "Unavailable"
assert set(scope["externalDependencies"]) == {"PE-01", "PE-02", "PE-03"}
assert scope["gates"]["production"] == "CLOSED_NO_LOCAL_EXECUTION"
assert scope["gates"]["D5BLocalExecution"] == scope["gates"]["D5LocalValidation"] == "NotAuthorized"
assert scope["gates"]["approvedEnvelopeGitBlob"] is None
assert not any(scope["gates"][key] for key in ("R03Accepted", "H2Passed", "ReadyForHumanReviewGate"))

review_directory = config["packet"].replace("R01_2026", "R01_INDEPENDENT_REVIEW_2026")
assert resolve(config["Htree"], review_directory) is None

head_checks = []
for name, sha in (("hybridclr_demo", config["H"]), ("hybridclr", "c3c232023724cbad565b85e9b2c3beea8ce2789a"), ("hybridclr_unity", "948c0e3b4f8891481301770115e8ba4945eea6de"), ("il2cpp_plus", "1268dd417ffe9090fcd9ea2d49542c97ed3cccb3")):
    record = unwrap(original_provenance["ref_" + name])
    assert record["object"]["sha"] == sha and record["ref"] == "refs/heads/" + config["branch"]
    head_checks.append({"repository": "night-outlook/" + name, "branch": config["branch"], "sha": sha, "observedBy": "GitHubConnector_ReadOnlyBootstrap", "macCheckoutObserved": False})

result = {
    "schemaVersion": 1,
    "kind": "IndependentInertSourceAndEvidenceReconciliation",
    "requestId": "D5B-P01-RUNTIME-PLAN-VALIDATOR-R01",
    "result": "Passed",
    "reviewedIdentities": {name: {"commit": value[0], "tree": value[1], "soleParent": value[2]} for name, value in expected.items()},
    "completeSourceDelta": source_delta,
    "completeEvidenceDelta": evidence_delta,
    "gitTrees": {"count": len(tree_checks), "allCompleteNonrecursive": True, "allRecomputedGitTreesMatched": True, "pathResolutionCount": len(resolutions), "proof": "GIT_TREE_EVIDENCE.json"},
    "sourcePins": source_pins,
    "fetchedPublicationFilesMatched": len(fetched_file_checks),
    "retainedInputsMatched": len(input_checks),
    "uniqueOriginalRepositoryPaths": len(all_paths),
    "allFetchedCopiesStillMatchImmutablePinsAfterReview": True,
    "canonicalPreservation": preservation,
    "allExistingPathsUnchangedInSourceDelta": True,
    "allExistingPathsExceptExactCanonicalPrefixesUnchangedInEvidenceDelta": True,
    "r05Binding": {"literalAstConstants": reader_binding, "independentlyCalculatedDigests": calculated_binding, "pins": binding_pins, "oldLaunchOrReaderExecuted": False, "literalDecodedCompiledOrExecuted": False},
    "python39Grammar": {"result": "Passed", "paths": [source_path, test_path], "runtimeExecution": False},
    "validatorDirectImports": imports,
    "validatorPublicFunctions": public_api,
    "topLevelIfCount": 0,
    "methods": {"classCounts": classes, "distinctQualifiedMethods": len(ast_ids), "distinctNormalizedMethodBodies": len(body_groups), "sameBodyGroups": [ids for ids in body_groups.values() if len(ids) > 1], "sourceManifestPrimaryAndIndependentLogsMatch": True, "inventory": methods},
    "streams": stream_records,
    "primaryAndFreshStderrEqualExceptUnittestElapsedLine": True,
    "primaryHistoricalProcessFacts": "RecordedByPrimary_NotNewlyObservedByIndependentReview",
    "freshReplay": "SOURCE_HOST_EXECUTION.json",
    "sourceBeforeAfterAtBothRunsMatched": True,
    "actualQualification": {"candidateBinding": "BindingBlocked", "requirementCount": 25, "statusCounts": status_counts, "unsupportedScope": "UnchangedHistoricalR04RecipeOnly", "rowsClosedByThisReview": 0, "externalDependencies": scope["externalDependencies"], "providerAdapter": "Unavailable"},
    "gates": scope["gates"],
    "newReviewDirectoryAbsentAtH": review_directory,
    "initialFourRemoteHeads": head_checks,
    "newProjectExecutionPerformedByThisScript": False,
    "macProviderPrivateAnchorOrReaderOperationPerformed": False,
}
save_json(ROOT / "independent_static.json", result)
save_json(ROOT / "git_tree_evidence.json", {"schemaVersion": 1, "kind": "IndependentCompleteNonrecursiveGitTreeProof", "trees": trees, "recomputedTreeChecks": tree_checks, "pathResolutions": resolutions, "completeDeltas": {"B_to_P": source_delta, "P_to_H": evidence_delta}, "scope": "RepositoryObjectsOnly_NoMacFilesystemObservation"})
save_json(ROOT / "retrieved_original_pins.json", {"schemaVersion": 1, "publicationOriginals": fetched_file_checks, "incomingRetainedInputs": input_checks, "uniqueRepositoryPathCount": len(all_paths), "immutablePinsMatchedAfterReview": True})
save_json(ROOT / "independent_preservation.json", {"schemaVersion": 1, "B": config["B"], "P": config["P"], "H": config["H"], "records": preservation, "proof": "Complete tree-derived B-to-P and P-to-H deltas and original byte comparisons", "unchangedHistoryAndImplementationBeyondNewSource": True, "privateMacObjectsReadOrChanged": False})
save_json(ROOT / "git_provenance.json", {"schemaVersion": 1, "transport": "GitHubConnector", "commits": commits, "comparisons": {"B_to_P": original_provenance["source_delta"], "P_to_H": original_provenance["evidence_delta"]}, "initialRemoteHeads": head_checks, "commitObjectsSuppliedByGitHub": True, "treeObjectIdsIndependentlyRecomputed": 42, "macCheckoutsInspected": False})
print(json.dumps({"result": result["result"], "treeObjects": len(tree_checks), "pathResolutions": len(resolutions), "completeDeltas": [len(source_delta), len(evidence_delta)], "sourcePins": len(source_pins), "publicationOriginals": len(fetched_file_checks), "retainedInputs": len(input_checks), "uniqueRepositoryPaths": len(all_paths), "methods": len(ast_ids), "normalizedMethodBodies": len(body_groups), "freshReplay": "101/101, exit 0", "actualQualificationRowsClosed": 0}, indent=2))
