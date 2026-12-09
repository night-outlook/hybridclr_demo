"""Capture only the new pure comparator's source-host unit tests.

This utility does not implement or qualify the R05 caller. The reviewed launch
fixture is read by the tests only as inert public data, never executed.
"""
import ast
import hashlib
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
import time

WORK = Path(__file__).resolve().parent
ROOT = WORK / "exact_source" / "hybridclr_demo"
IDENTITY = json.loads((WORK / "source_commit.json").read_text())
CODE = Path("Tools/AssemblyShadow/R03IR/D5Local/P01InvocationDataV1")
EVIDENCE = WORK / "exact_source_evidence"
REQUEST = "D5B-P01-INVOCATION-DATA-VALIDATOR-R01"

def pin(data):
    return {
        "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
        "gitBlob": hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest(),
    }

def dump(name, value):
    (EVIDENCE / name).write_text(json.dumps(value, ensure_ascii=True, indent=2) + "\n")

def verify_sources():
    result = []
    for expected in IDENTITY["files"] + IDENTITY["unchangedTestInputs"]:
        data = (ROOT / expected["path"]).read_bytes()
        actual = pin(data)
        for key in ("bytes", "sha256", "gitBlob"):
            assert actual[key] == expected[key], (expected["path"], key)
        result.append(dict(path=expected["path"], **actual))
    return result

EVIDENCE.mkdir(exist_ok=False)
before = verify_sources()
module = ast.parse((ROOT / CODE / "invocation_data_v1.py").read_text(), feature_version=(3,9))
tests = ast.parse((ROOT / CODE / "test_invocation_data_v1.py").read_text(), feature_version=(3,9))
imports = sorted(alias.name for n in ast.walk(module) if isinstance(n, ast.Import) for alias in n.names)
assert imports == ["hashlib", "json"]
assert not any(isinstance(n, ast.ImportFrom) for n in ast.walk(module))
public = sorted(n.name for n in module.body if isinstance(n, ast.FunctionDef) and not n.name.startswith("_"))
assert public == ["provider_adapter_status", "validate_invocation_data"]
assert not any(isinstance(n, ast.If) for n in module.body)
cases = []
for n in tests.body:
    if isinstance(n, ast.ClassDef):
        names = [c.name for c in n.body if isinstance(c, ast.FunctionDef) and c.name.startswith("test_")]
        if names:
            cases.append({"class": n.name, "methodCount": len(names), "methods": names})
expected = sum(x["methodCount"] for x in cases)
assert expected > 0
method_bodies = [ast.dump(ast.Module(body=child.body, type_ignores=[]), include_attributes=False)
                 for node in tests.body if isinstance(node, ast.ClassDef)
                 for child in node.body if isinstance(child, ast.FunctionDef)
                 and child.name.startswith("test_")]
distinct_method_bodies = len(set(method_bodies))
argv = [sys.executable, "-I", "-B", "-m", "unittest", "discover",
        "-s", str(ROOT / CODE), "-p", "test_invocation_data_v1.py", "-v"]
started = time.monotonic()
timed_out = False
try:
    completed = subprocess.run(argv, cwd=str(ROOT), stdin=subprocess.DEVNULL,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               timeout=60, check=False)
    stdout, stderr, returncode = completed.stdout, completed.stderr, completed.returncode
except subprocess.TimeoutExpired as error:
    timed_out = True
    stdout, stderr, returncode = error.stdout or b"", error.stderr or b"", None
elapsed = time.monotonic() - started
(EVIDENCE / "unittest.stdout.txt").write_bytes(stdout)
(EVIDENCE / "unittest.stderr.txt").write_bytes(stderr)
after = verify_sources()
match = re.search(rb"\nRan ([0-9]+) tests in ([0-9.]+)s\n", stderr)
reported = int(match.group(1)) if match else None
ok = (returncode == 0 and not timed_out and reported == expected and
      stderr.endswith(b"\nOK\n") and stdout == b"" and before == after)
receipt = {
    "schemaVersion": 1, "requestId": REQUEST,
    "kind": "PrimarySourceHostPureComparatorUnitTestEvidence",
    "sourceCommit": IDENTITY["sourceCommit"], "sourceTree": IDENTITY["sourceTree"],
    "soleParent": IDENTITY["soleParent"],
    "sourceVerifiedBy": "ImmutableGitHubConnectorFileReadbackBeforeExecution",
    "host": {
        "kind": "SourceHost_NotMacAdmission",
        "pythonVersion": sys.version, "executable": sys.executable,
        "platform": platform.system(), "machine": platform.machine(),
        "python39GrammarChecked": True, "python39RuntimeTested": False,
        "runtimeVersionMatrixEstablished": False,
    },
    "command": {
        "argv": argv, "cwd": str(ROOT), "stdin": "DEVNULL",
        "environment": "InheritedSourceHostEnvironment_NotReviewedR05Environment",
        "timeoutSeconds": 60,
        "transport": "SourceHostPythonSubprocessRun_SeparateBytePipes",
        "actualR05CallerQualification": False,
    },
    "process": {
        "returnCode": returncode,
        "normalExit": returncode if returncode is not None and returncode >= 0 else None,
        "signal": -returncode if returncode is not None and returncode < 0 else None,
        "timedOut": timed_out, "directChildReaped": not timed_out,
        "completeCapture": not timed_out, "truncated": False,
        "elapsedSeconds": elapsed,
    },
    "streams": {
        "stdout": dict(path="unittest.stdout.txt", **pin(stdout)),
        "stderr": dict(path="unittest.stderr.txt", **pin(stderr)),
        "interpretation": "Unit-test progress uses stderr; these are not R05 output or qualified caller receipts.",
    },
    "tests": {
        "expectedMethods": expected, "reportedTests": reported,
        "failures": 0 if ok else None, "errors": 0 if ok else None,
        "skips": 0 if ok else None, "result": "Passed" if ok else "FailedOrIncomplete",
        "classes": [{"class": x["class"], "methodCount": x["methodCount"]} for x in cases],
        "scope": "PureSuppliedInvocationDataAndPolicyDeclarations",
        "actualRuntimeCallerQualificationRowsClosed": 0,
        "callerHAIntegrationEvidence": False,
    },
    "sourceBefore": before, "sourceAfter": after, "sourceUnchanged": before == after,
    "unchangedLaunchFixtureIsInert": True, "readerExecuted": False,
    "binding": "BindingBlocked", "providerAdapter": "Unavailable",
    "production": "CLOSED_NO_LOCAL_EXECUTION", "readerInvocationAuthorized": False,
}
dump("REGRESSION_EVIDENCE.json", receipt)
dump("REGRESSION_CASES.json", {
    "schemaVersion": 1, "requestId": REQUEST, "sourceCommit": IDENTITY["sourceCommit"],
    "count": expected, "classes": cases,
    "distinctNormalizedMethodBodies": distinct_method_bodies,
    "expectedValuesIndependentOfImplementationPrivateConstants": True,
    "allStdinSynthetic": True, "publicLaunchFixtureExecuted": False,
    "actualProviderOrMacFixtures": False,
})
dump("SOURCE_HOST_STATIC.json", {
    "schemaVersion": 1, "sourceCommit": IDENTITY["sourceCommit"],
    "python39GrammarParse": {"result": "Passed", "files": 2, "runtimeExecution": False},
    "moduleImports": imports, "modulePublicFunctions": public,
    "topLevelIfStatements": 0, "publicCliOrEntryPoint": False,
    "deployedIntegrationChanged": False,
    "scope": "ASTAndImmutableSourceIdentityOnly_NotRuntimeAdmission",
    "testMethods": expected, "distinctNormalizedMethodBodies": distinct_method_bodies,
})
print(json.dumps({"result": receipt["tests"]["result"], "tests": reported, "exit": returncode,
                  "stdoutBytes": len(stdout), "stderrBytes": len(stderr),
                  "sourceUnchanged": before == after, "elapsedSeconds": elapsed}))
if not ok:
    raise SystemExit(1)
