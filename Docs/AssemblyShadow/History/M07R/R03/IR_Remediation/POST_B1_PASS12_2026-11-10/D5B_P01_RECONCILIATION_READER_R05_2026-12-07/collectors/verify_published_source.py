"""Verify freshly fetched immutable R05 source; no actual Local invocation."""
from pathlib import Path
import ast
import datetime
import hashlib
import json
import platform
import re
import subprocess
import sys

WORK = Path(__file__).resolve().parent
ROOT = WORK / "verified_source"
BASE = WORK / "base_source"
TOOL = Path("Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1")
PACKET = Path("Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_RECONCILIATION_READER_R05_2026-12-07")
OUTPUT = WORK / "hybridclr_demo" / PACKET
manifest = json.loads((ROOT / "_verification_manifest.json").read_text())


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "gitBlob": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()}


def verify_inputs():
    for row in manifest["files"]:
        assert pin((ROOT / row["path"]).read_bytes()) == {key: row[key] for key in ("bytes", "sha256", "gitBlob")}, row["path"]


def methods(directory):
    result = {}
    for path in sorted((directory / TOOL / "tests").glob("test_*.py")):
        for cls in ast.parse(path.read_bytes()).body:
            if isinstance(cls, ast.ClassDef):
                for node in cls.body:
                    if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                        result[path.stem + "." + cls.name + "." + node.name] = ast.dump(node, include_attributes=False)
    return result


def run(argv, timeout):
    start = datetime.datetime.now(datetime.timezone.utc).isoformat()
    value = subprocess.run(argv, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    end = datetime.datetime.now(datetime.timezone.utc).isoformat()
    return value, {"argv": argv, "cwd": str(ROOT), "startedUtc": start, "finishedUtc": end, "exitCode": value.returncode}


verify_inputs()
old, new = methods(BASE), methods(ROOT)
added = sorted(set(new) - set(old))
modified = sorted(name for name in old.keys() & new.keys() if old[name] != new[name])
removed = sorted(set(old) - set(new))
assert (len(old), len(new), len(added), modified, removed) == (228, 234, 6, [], [])
regression_map = json.loads((ROOT / PACKET / "REGRESSION_MAP.json").read_text())
assert sorted(name for finding in regression_map["findings"] for name in finding["newTests"]) == added
preserved_tests = []
for path in sorted((BASE / TOOL / "tests").glob("*.py")):
    relative = path.relative_to(BASE)
    assert path.read_bytes() == (ROOT / relative).read_bytes(), str(relative)
    preserved_tests.append({"path": str(relative), **pin(path.read_bytes())})
assert len(preserved_tests) == 8
for relative in ("build_bundle.py", "parts/entry.py"):
    before = (BASE / TOOL / relative).read_bytes()
    after = (ROOT / TOOL / relative).read_bytes()
    normalized = after.replace(b"1.0.3", b"1.0.2").replace(b"RECONCILIATION-READER-R05", b"RECONCILIATION-READER-R04")
    assert before == normalized, relative
python_paths = sorted((ROOT / TOOL).rglob("*.py"))
for path in python_paths:
    ast.parse(path.read_bytes(), filename=str(path.relative_to(ROOT)), feature_version=(3, 9))
assert len(python_paths) == 17

suite, suite_meta = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", str(TOOL / "tests"), "-p", "test_*.py", "-v"], 60)
for name, raw in (("stdout", suite.stdout), ("stderr", suite.stderr)):
    filename = "SOURCE_HOST_UNITTEST." + name + ".log"
    (OUTPUT / filename).write_bytes(raw)
    suite_meta[name] = {"path": filename, **pin(raw)}
summary = re.search(rb"Ran (\d+) tests in ([0-9.]+)s\s+OK\s*$", suite.stderr)
assert suite.returncode == 0 and summary is not None and int(summary[1]) == 234
modules = {}
for module in re.findall(rb"^test_\S+ \((test_[a-z_]+)\.[^)]+\) \.\.\. ok$", suite.stderr, re.M):
    name = module.decode("ascii")
    modules[name] = modules.get(name, 0) + 1
assert modules == {"test_archived_cleanup_interruptions": 4, "test_archived_interruption": 2,
                   "test_cleanup_code_semantics": 2, "test_entry": 48, "test_filesystem": 65,
                   "test_identity": 24, "test_inventory": 89}, modules
suite_meta["tests"] = {"run": 234, "passed": 234, "failures": 0, "errors": 0, "skipped": 0,
                       "secondsReported": float(summary[2]), "modules": modules}
build, build_meta = run([sys.executable, "-B", str(TOOL / "build_bundle.py"), "--check"], 15)
build_meta.update({"stdout": build.stdout.decode("utf-8"), "stderr": build.stderr.decode("utf-8")})
assert build.returncode == 0 and json.loads(build.stdout)["result"] == "Matched"
verify_inputs()

static = {"schemaVersion": 1, "kind": "ExactSourceStaticAndMethodAccounting", "sourceCommit": manifest["sourceCommit"],
          "sourceTree": manifest["sourceTree"], "python39GrammarFiles": [str(path.relative_to(ROOT)) for path in python_paths],
          "python39GrammarFileCount": len(python_paths), "authenticatedFilesBeforeAndAfter": manifest["files"],
          "testMethods": {"incoming": 228, "current": 234, "unchangedAst": 228, "modified": modified, "added": added, "removed": removed},
          "allEightIncomingTestAndHelperFilesByteIdentical": preserved_tests,
          "OUT01TerminalControlFlowUnchangedAfterVersionAndRequestNormalization": True,
          "allRegressionIdsResolveToActualTests": True, "runtimeMatrix": "NotRun"}
(OUTPUT / "SOURCE_HOST_STATIC.json").write_text(json.dumps(static, indent=2) + "\n")
verification = {"schemaVersion": 1, "kind": "ExactPublishedCleanupInterruptionSourceVerification",
    "requestId": "D5B-P01-RECONCILIATION-READER-R05", "readerToolVersion": "1.0.3",
    "sourceCommit": manifest["sourceCommit"], "sourceTree": manifest["sourceTree"], "publicationParent": manifest["publicationParent"],
    "clientDate": "2026-12-07", "clientTimezone": "America/Los_Angeles",
    "sourceObtainedBy": "Fresh immutable GitHubConnector file reads",
    "all15ChangedFilesAnd38RetainedInputBytesAndGitBlobsMatched": True,
    "sourceAndInputsUnchangedAfterVerification": True,
    "host": {"system": platform.system(), "pythonVersion": platform.python_version(), "pythonImplementation": platform.python_implementation(), "pythonExecutable": sys.executable},
    "runs": [suite_meta, build_meta], "staticReport": "SOURCE_HOST_STATIC.json", "regressionMap": "REGRESSION_MAP.json",
    "evidenceCollector": {"path": "collectors/verify_published_source.py", **pin(Path(__file__).read_bytes())},
    "result": "PassedSourceHostSyntheticVerification",
    "coverageLimits": {"actualMacArchive": "NotRead", "macRuntime": "NotRun", "runtimeVersionMatrix": "NotRun",
                       "retainedCaptureSelfcheck": "NotRerun", "unityNativePlayer": "NotRun", "independentReview": "Pending",
                       "localInvocationAuthorized": False, "production": "CLOSED_NO_LOCAL_EXECUTION"}}
(OUTPUT / "VERIFICATION.json").write_text(json.dumps(verification, indent=2) + "\n")
print(json.dumps({"sourceCommit": manifest["sourceCommit"], "sourceTree": manifest["sourceTree"], "tests": suite_meta["tests"],
                  "sourceFilesMatchedBeforeAndAfter": len(manifest["files"]), "python39GrammarFiles": len(python_paths),
                  "unchangedExistingMethods": len(old), "newMethods": len(added), "bundle": json.loads(build.stdout),
                  "host": verification["host"], "result": verification["result"]}, indent=2))
