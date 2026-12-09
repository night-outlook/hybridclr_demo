"""Independent source-host replay. This utility never invokes the R05 reader."""
import ast
import hashlib
import json
from pathlib import Path
import platform
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "exact_source"
OUT = ROOT / "independent_artifacts"
OUT.mkdir(exist_ok=True)
identity = json.loads((ROOT / "submitted_packet/SOURCE_IDENTITY.json").read_text())
verification = json.loads((ROOT / "identity_verification.json").read_text())
assert verification["sourceIdentityVerifiedBeforeExecution"] is True


def pin(path, data):
    return {
        "path": path,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "gitBlob": hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest(),
    }


def source_pins():
    result = []
    for expected in identity["files"] + identity["unchangedTestInputs"]:
        observed = pin(expected["path"], (SOURCE / expected["path"]).read_bytes())
        assert all(observed[k] == expected[k] for k in ("bytes", "sha256", "gitBlob"))
        result.append(observed)
    return result


before = source_pins()
test_path = "Tools/AssemblyShadow/R03IR/D5Local/P01InvocationDataV1/test_invocation_data_v1.py"
parsed = ast.parse((SOURCE / test_path).read_text(), feature_version=(3, 9))
expected_names = [node.name for node in ast.walk(parsed) if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")]
assert len(expected_names) == len(set(expected_names)) == 62
argv = [sys.executable, "-I", "-B", "-m", "unittest", "discover", "-s", "Tools/AssemblyShadow/R03IR/D5Local/P01InvocationDataV1", "-p", "test_invocation_data_v1.py", "-v"]
started = time.monotonic()
completed = subprocess.run(argv, cwd=SOURCE, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60, check=False)
elapsed = time.monotonic() - started
(OUT / "replay.stdout.txt").write_bytes(completed.stdout)
(OUT / "replay.stderr.txt").write_bytes(completed.stderr)
after = source_pins()
stderr = completed.stderr.decode("utf-8", "strict")
names = re.findall(r"^(test_\w+) \([^\n]+\) \.\.\. ok$", stderr, re.MULTILINE)
inventory_matches = len(names) == 62 and sorted(names) == sorted(expected_names)
normal = completed.returncode >= 0
result = {
    "schemaVersion": 1,
    "kind": "IndependentPureSuiteSourceHostReplay",
    "sourceCommit": identity["sourceCommit"],
    "sourceTree": identity["sourceTree"],
    "sourceVerifiedBeforeExecution": True,
    "transport": "ImmutableGitHubConnectorFiles_MinimalSourceMaterialization",
    "host": {"pythonVersion": sys.version, "executable": sys.executable, "platform": platform.system(), "machine": platform.machine()},
    "command": {"argv": argv, "cwd": str(SOURCE), "stdin": "DEVNULL", "environment": "InheritedSourceHostEnvironment", "timeoutSeconds": 60},
    "process": {"returnCode": completed.returncode, "normalExit": completed.returncode if normal else None, "signal": None if normal else -completed.returncode, "timedOut": False, "completeCapture": True, "truncated": False, "directChildReaped": True, "elapsedSeconds": elapsed},
    "streams": {"stdout": pin("replay.stdout.txt", completed.stdout), "stderr": pin("replay.stderr.txt", completed.stderr)},
    "tests": {"expectedMethods": 62, "observedOkMethods": len(names), "methodInventoryMatches": inventory_matches, "reported62": bool(re.search(r"^Ran 62 tests in [0-9.]+s$", stderr, re.MULTILINE)), "unittestOk": stderr.rstrip().endswith("OK"), "failures": 0 if completed.returncode == 0 and inventory_matches else None, "errors": 0 if completed.returncode == 0 and inventory_matches else None, "skips": 0 if inventory_matches else None},
    "sourceBefore": before,
    "sourceAfter": after,
    "sourceUnchanged": before == after,
    "readerExecuted": False,
    "launchLiteralExecuted": False,
    "actualCallerQualificationEvidence": False,
    "actualQualificationRowsClosed": 0,
    "binding": "BindingBlocked",
    "providerAdapter": "Unavailable",
    "production": "CLOSED_NO_LOCAL_EXECUTION",
}
(OUT / "REPLAY_RESULT.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({"returnCode": completed.returncode, "observedOkMethods": len(names), "methodInventoryMatches": inventory_matches, "sourceUnchanged": before == after, "stdoutBytes": len(completed.stdout), "stderrBytes": len(completed.stderr)}, indent=2))
assert completed.returncode == 0 and inventory_matches and result["tests"]["reported62"] and result["tests"]["unittestOk"]
