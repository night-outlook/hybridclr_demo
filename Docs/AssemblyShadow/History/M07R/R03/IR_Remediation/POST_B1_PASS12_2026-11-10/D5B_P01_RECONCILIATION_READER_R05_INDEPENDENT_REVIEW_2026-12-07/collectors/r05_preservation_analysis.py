#!/usr/bin/env python3
"""Independent R05 preservation checks; repository code is parsed as data only.

This script does not import or execute project code, tests, generated launch code,
capture code, or any archive reader. It reads the supplied materialized source
mirrors, parses AST/JSON, hashes bytes, and decodes generated source as inert data.
"""
import ast
import base64
import copy
import difflib
import hashlib
import json
import re
import zlib
from pathlib import Path

WORK = Path(__file__).resolve().parent
CURRENT = WORK / "repo"
PRIOR = WORK.parent / "p01r04_review" / "repo"
IMPL = Path("Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1")
PACKET = Path("Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_RECONCILIATION_READER_R05_2026-12-07")
NEW_REQUEST = "D5B-P01-RECONCILIATION-READER-R05"
OLD_REQUEST = "D5B-P01-RECONCILIATION-READER-R04"
EVIDENCE = {
    "scope": "Inert byte/AST preservation analysis; does not reopen user-reported OUT-01 closure",
    "currentSource": "a9e0901e4675157a6bb5e19668aff215a9b8f31b",
    "currentTree": "a02649b158112e78877a3b04849df0e6757ece5a",
    "incomingHandoff": "04da2f9aec00e122dc4f59a638b6d9a05bbf929e",
    "containingHandoff": "cb8a718b94457dd03c519d835de831345bd584a5",
    "projectCodeExecuted": False,
    "projectTestsExecuted": False,
    "launchCodeExecuted": False,
    "realMacArchiveOrCaptureAccessed": False,
}


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "gitBlob": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()}


def normalize(raw):
    return raw.replace(b"1.0.3", b"1.0.2").replace(NEW_REQUEST.encode(), OLD_REQUEST.encode())


def up_metadata(value):
    if isinstance(value, str):
        return value.replace("1.0.2", "1.0.3").replace(OLD_REQUEST, NEW_REQUEST)
    if isinstance(value, dict):
        return {k: up_metadata(v) for k, v in value.items()}
    if isinstance(value, list):
        return [up_metadata(v) for v in value]
    return value


def parse(raw):
    return ast.parse(raw, feature_version=(3, 9))


def digest_ast(node):
    return hashlib.sha256(ast.dump(node, include_attributes=False).encode()).hexdigest()


def test_methods(raw):
    methods = {}
    for cls in parse(raw).body:
        if isinstance(cls, ast.ClassDef):
            for method in cls.body:
                if isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)) and method.name.startswith("test_"):
                    methods[cls.name + "." + method.name] = {
                        "line": method.lineno, "endLine": method.end_lineno,
                        "astSha256": digest_ast(method),
                    }
    return methods


def match_pin(raw, expected):
    return all(pin(raw)[k] == expected[k] for k in ("bytes", "sha256", "gitBlob"))


# Establish the local bytes against the immutable-read records and the packet's
# exact incoming-source pins. Commit graph/tree authentication is a separate
# reviewer task; these mirrors intentionally are not local Git checkouts.
old_inputs = json.loads((CURRENT / PACKET / "SOURCE_INPUTS.json").read_bytes())["files"]
old_auth = []
retained_auth = []
for row in old_inputs:
    rel = Path(row["path"])
    old_raw = (PRIOR / rel).read_bytes()
    old_auth.append({"path": str(rel), "matchesInputPin": match_pin(old_raw, row), **pin(old_raw)})
    new_raw = (CURRENT / rel).read_bytes()
    retained_auth.append({"path": str(rel), "unchanged": new_raw == old_raw,
                          "matchesIncomingPin": match_pin(new_raw, row)})
EVIDENCE["incomingMirrorPinVerification"] = old_auth
EVIDENCE["currentVsIncomingInputs"] = retained_auth
assert all(x["matchesInputPin"] for x in old_auth)
assert sum(x["unchanged"] for x in retained_auth) == 38

retrieved = json.loads((WORK / "retrieved_files.json").read_bytes())
current_files = sorted(p for p in (CURRENT / IMPL).rglob("*") if p.is_file() and p.suffix in (".py", ".json"))
current_auth = []
for path in current_files:
    rel = str(path.relative_to(CURRENT))
    record = retrieved[rel]
    current_auth.append({"path": rel, "ref": record["ref"],
                         "matchesRetrievalPin": match_pin(path.read_bytes(), record), **pin(path.read_bytes())})
EVIDENCE["currentMirrorPinVerification"] = current_auth
assert all(x["matchesRetrievalPin"] for x in current_auth)

# Only these two exact metadata replacements are permitted for the builder,
# entry, common part and anchor contract.
normalized = []
for rel in ("build_bundle.py", "parts/entry.py", "parts/common.py", "ANCHOR_SCHEMA.json"):
    old = (PRIOR / IMPL / rel).read_bytes()
    new = (CURRENT / IMPL / rel).read_bytes()
    normalized.append({"path": str(IMPL / rel), "equalAfterOnlyVersionRequestNormalization": normalize(new) == old,
                       "versionOccurrences": new.count(b"1.0.3"),
                       "requestOccurrences": new.count(NEW_REQUEST.encode()),
                       "prior": pin(old), "current": pin(new)})
EVIDENCE["metadataOnlyFiles"] = normalized
assert all(x["equalAfterOnlyVersionRequestNormalization"] for x in normalized)

unchanged = []
for rel in ("parts/filesystem.py", "parts/identity.py"):
    old = (PRIOR / IMPL / rel).read_bytes()
    new = (CURRENT / IMPL / rel).read_bytes()
    unchanged.append({"path": str(IMPL / rel), "byteIdentical": old == new, **pin(new)})
EVIDENCE["filesystemIdentity"] = unchanged
assert all(x["byteIdentical"] for x in unchanged)

old_test_files = sorted((PRIOR / IMPL / "tests").glob("*.py"))
assert len(old_test_files) == 8
test_files = []
old_method_count = 0
for old_path in old_test_files:
    rel = old_path.relative_to(PRIOR)
    old_raw, new_raw = old_path.read_bytes(), (CURRENT / rel).read_bytes()
    old_methods, new_methods = test_methods(old_raw), test_methods(new_raw)
    old_method_count += len(old_methods)
    test_files.append({"path": str(rel), "byteIdentical": old_raw == new_raw,
                       "allMethodASTsIdentical": old_methods == new_methods,
                       "methodCount": len(old_methods), "methods": old_methods, **pin(new_raw)})
EVIDENCE["priorTestFiles"] = test_files
EVIDENCE["priorMethodCount"] = old_method_count
assert old_method_count == 228
assert all(x["byteIdentical"] and x["allMethodASTsIdentical"] for x in test_files)
new_names = {p.name for p in (CURRENT / IMPL / "tests").glob("*.py")} - {p.name for p in old_test_files}
assert new_names == {"test_archived_cleanup_interruptions.py", "test_cleanup_code_semantics.py"}
EVIDENCE["addedTestFiles"] = {name: test_methods((CURRENT / IMPL / "tests" / name).read_bytes()) for name in sorted(new_names)}
EVIDENCE["addedMethodCount"] = sum(len(x) for x in EVIDENCE["addedTestFiles"].values())
assert EVIDENCE["addedMethodCount"] == 6

prior_inventory = (PRIOR / IMPL / "parts/inventory.py").read_bytes()
current_inventory = (CURRENT / IMPL / "parts/inventory.py").read_bytes()
insertion = b'''    # Every retained interruption code follows _cleanup.interrupt(), which
    # sets interrupted before run_command raises and prevents archiving.
    # Reject the marker even if a record conceals that flag or signal state.
    need(not any(code in ("ProcessGroupSignalInterrupted", "LeaderSignalInterrupted",
                          "PipeCloseInterrupted", "LeaderWaitInterrupted")
                 for code in cleanup["errors"]), "InventoryArchivedCleanupInterrupted")
'''
assert current_inventory.count(insertion) == 1
assert current_inventory.replace(insertion, b"", 1) == prior_inventory
inventory_diff = "".join(difflib.unified_diff(prior_inventory.decode().splitlines(True), current_inventory.decode().splitlines(True),
                                          fromfile="incoming/parts/inventory.py", tofile="candidate/parts/inventory.py"))
(WORK / "r05_preservation_inventory.diff").write_text(inventory_diff)
tree = parse(current_inventory)
new_nodes = []
for func in tree.body:
    if isinstance(func, ast.FunctionDef) and func.name == "inv_capture":
        for i, statement in enumerate(func.body):
            if (isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Call)
                    and isinstance(statement.value.func, ast.Name) and statement.value.func.id == "need"
                    and len(statement.value.args) == 2 and isinstance(statement.value.args[1], ast.Constant)
                    and statement.value.args[1].value == "InventoryArchivedCleanupInterrupted"):
                new_nodes.append((func, i, statement))
assert len(new_nodes) == 1
func, position, new_node = new_nodes[0]
del func.body[position]
assert ast.dump(tree, include_attributes=False) == ast.dump(parse(prior_inventory), include_attributes=False)
EVIDENCE["inventoryDelta"] = {"exactlyOneSixLineInsertion": True, "allPriorASTPreservedAfterRemovingNewNeed": True,
                             "predicateStartLine": new_node.lineno, "predicateEndLine": new_node.end_lineno,
                             "predicateASTSha256": digest_ast(new_node)}

# Independently reproduce standalone bytes from parsed parts. No builder import.
parts = ("common", "filesystem", "inventory", "identity", "entry")
output = b"#!/usr/bin/env python3\n# Generated by build_bundle.py; edit parts, then rebuild.\n"
codes = {"ReaderInterrupted", "ReaderUnexpectedFailure", "UnrecognizedReaderFailure"}
for name in parts:
    raw = (CURRENT / IMPL / "parts" / (name + ".py")).read_bytes()
    assert raw.endswith(b"\n") and b"\r" not in raw
    for node in ast.walk(parse(raw)):
        if isinstance(node, ast.Constant) and type(node.value) is str and re.fullmatch(r"[A-Z][A-Za-z0-9_]{2,100}", node.value):
            codes.add(node.value)
    output += b"\n# BEGIN PART " + name.encode() + b"\n" + raw + b"# END PART " + name.encode() + b"\n"
output += ("\nRC_ERROR_CODES = frozenset(" + repr(tuple(sorted(codes))) + ")\n\nif __name__ == \"__main__\":\n    sys.exit(main())\n").encode("ascii")
standalone = (CURRENT / IMPL / "p01_reconcile_v1.py").read_bytes()
assert output == standalone
EVIDENCE["inertStandaloneRegeneration"] = {"bytesMatch": True, "source": pin(standalone), "allowlistedLiteralCount": len(codes)}
prior_standalone_ast = parse((PRIOR / IMPL / "p01_reconcile_v1.py").read_bytes())
prior_code_assignment = next(n for n in prior_standalone_ast.body if isinstance(n, ast.Assign)
                             and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "RC_ERROR_CODES")
prior_codes = set(ast.literal_eval(prior_code_assignment.value.args[0]))
assert codes - prior_codes == {"InventoryArchivedCleanupInterrupted", "LeaderSignalInterrupted", "ProcessGroupSignalInterrupted"}
assert not prior_codes - codes
EVIDENCE["inertStandaloneRegeneration"]["publicAllowlistAdditions"] = sorted(codes - prior_codes)
EVIDENCE["inertStandaloneRegeneration"]["publicAllowlistRemovals"] = []

old_spec = json.loads((PRIOR / IMPL / "LAUNCH_SPEC.json").read_bytes())
new_spec = json.loads((CURRENT / IMPL / "LAUNCH_SPEC.json").read_bytes())
old_code, new_code = old_spec["argv"][5], new_spec["argv"][5]


def top_assignment(code, name):
    found = [n for n in parse(code).body if isinstance(n, ast.Assign) and len(n.targets) == 1
             and isinstance(n.targets[0], ast.Name) and n.targets[0].id == name]
    assert len(found) == 1, name
    return found[0]


def literal_assignment(code, name):
    return ast.literal_eval(top_assignment(code, name).value)


decoded_results = []
for label, code, spec, root in (("incoming", old_code, old_spec, PRIOR), ("candidate", new_code, new_spec, CURRENT)):
    packed = literal_assignment(code, "_packed")
    expected_bytes = literal_assignment(code, "_expected_bytes")
    expected_sha256 = literal_assignment(code, "_expected_sha256")
    assert len(code.encode("ascii")) <= 65536 and len(packed) <= 65536
    assert type(expected_bytes) is int and 0 < expected_bytes <= 262144
    decoder = zlib.decompressobj()
    decoded = decoder.decompress(base64.b85decode(packed.encode("ascii")), expected_bytes + 1)
    assert decoder.eof and not decoder.unconsumed_tail and not decoder.unused_data
    assert len(decoded) == expected_bytes and hashlib.sha256(decoded).hexdigest() == expected_sha256
    assert decoded == (root / IMPL / "p01_reconcile_v1.py").read_bytes()
    assert spec["source"] == pin(decoded)
    assert spec["sourceDelivery"]["argumentBytes"] == len(code.encode("ascii"))
    decoded_results.append({"source": label, "sourcePin": pin(decoded), "argumentBytes": len(code.encode("ascii")),
                            "singleCompleteCompressedStream": True, "matchesStandalone": True})
EVIDENCE["decodedPayloadsAsData"] = decoded_results

# Replace exactly the three generated payload/pin assignments with old data,
# then apply only version/request metadata normalization to the entire literal.
new_lines = new_code.splitlines(True)
old_lines = old_code.splitlines(True)
transport_fields = ("_packed", "_expected_bytes", "_expected_sha256")
for name in transport_fields:
    current_node, old_node = top_assignment(new_code, name), top_assignment(old_code, name)
    assert current_node.lineno == old_node.lineno and current_node.end_lineno == old_node.end_lineno
    assert current_node.lineno == current_node.end_lineno
    new_lines[current_node.lineno - 1] = old_lines[old_node.lineno - 1]
literal_normalized = normalize("".join(new_lines).encode("ascii"))
assert literal_normalized == old_code.encode("ascii")
EVIDENCE["launchLiteralPreservation"] = {
    "exactTextEqualAfterThreePayloadPinAssignmentsAndVersionRequestNormalization": True,
    "sourceDataAssignmentsNormalized": list(transport_fields),
    "closedTerminalBoundaryReopened": False,
    "priorLiteralSha256": hashlib.sha256(old_code.encode()).hexdigest(),
    "candidateLiteralSha256": hashlib.sha256(new_code.encode()).hexdigest(),
}

# Reconstruct the literal from inert builder AST constants and freshly encoded
# standalone data. This verifies the payload and complete wrapper byte string.
builder_ast = parse((CURRENT / IMPL / "build_bundle.py").read_bytes())
launch_function = next(n for n in builder_ast.body if isinstance(n, ast.FunctionDef) and n.name == "launch_code")
static_additions = [n.value.value for n in launch_function.body if isinstance(n, ast.AugAssign)
                    and isinstance(n.target, ast.Name) and n.target.id == "code" and isinstance(n.value, ast.Constant)]
assert len(static_additions) == 2
failure_loop = next(n for n in launch_function.body if isinstance(n, ast.For))
failure_codes = ast.literal_eval(failure_loop.iter)
failure_assignment = next(n for n in failure_loop.body if isinstance(n, ast.Assign)
                          and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "failure")
failures = {}
for failure_code in failure_codes:
    data_node = copy.deepcopy(failure_assignment.value)
    for i, value in enumerate(data_node.values):
        if isinstance(value, ast.Name):
            assert value.id == "failure_code"
            data_node.values[i] = ast.Constant(failure_code)
    failures[failure_code] = json.dumps(ast.literal_eval(data_node), sort_keys=True, ensure_ascii=True) + "\n"
expected_code = "import sys\n"
expected_code += "_packed = " + repr(base64.b85encode(zlib.compress(standalone, 9)).decode("ascii")) + "\n"
expected_code += "_expected_bytes = " + str(len(standalone)) + "\n"
expected_code += "_expected_sha256 = " + repr(hashlib.sha256(standalone).hexdigest()) + "\n"
expected_code += "_source_failures = " + repr(failures) + "\n"
expected_code += "".join(static_additions)
assert expected_code == new_code

expected_spec = up_metadata(old_spec)
expected_spec["argv"][5] = expected_code
expected_spec["source"] = pin(standalone)
expected_spec["sourceDelivery"]["argumentBytes"] = len(expected_code.encode("ascii"))
assert expected_spec == new_spec
expected_spec_bytes = (json.dumps(expected_spec, indent=2, sort_keys=True) + "\n").encode("utf-8")
assert expected_spec_bytes == (CURRENT / IMPL / "LAUNCH_SPEC.json").read_bytes()
EVIDENCE["inertLaunchRegeneration"] = {
    "literalMatchesBuilderConstantsAndComputedTransport": True,
    "allLaunchContractFieldsPreservedExceptRequestPayloadPinsAndArgumentByteCount": True,
    "completeSerializedLaunchSpecBytesMatch": True, "specification": pin(expected_spec_bytes),
}

grammar = []
for path in current_files:
    if path.suffix == ".py":
        parse(path.read_bytes())
        grammar.append(str(path.relative_to(CURRENT)))
assert len(grammar) == 17
EVIDENCE["python39GrammarFiles"] = grammar
EVIDENCE["result"] = "PreservedWithinAssignedBoundary"
(WORK / "r05_preservation_evidence.json").write_text(json.dumps(EVIDENCE, indent=2, sort_keys=True) + "\n")
print(json.dumps({"result": EVIDENCE["result"], "incomingPinsMatched": len(old_auth),
                  "retainedInputsByteIdentical": sum(x["unchanged"] for x in retained_auth),
                  "currentPinsMatched": len(current_auth), "oldTestFilesIdentical": len(test_files),
                  "priorMethodsIdentical": old_method_count, "newMethods": EVIDENCE["addedMethodCount"],
                  "literalNormalizedExact": True, "inertGeneratedBytesMatched": True,
                  "python39GrammarFiles": len(grammar), "projectCodeExecuted": False}, sort_keys=True))
