"""One independent exact-source synthetic suite and deterministic build check."""
import datetime
import hashlib
import json
import platform
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT / "repo"
IMPL = "Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1"
manifest = json.loads((ROOT / "retrieved_files.json").read_text())


def checks():
    for name, row in manifest.items():
        raw = (REPO / name).read_bytes()
        assert len(raw) == row["bytes"]
        assert hashlib.sha256(raw).hexdigest() == row["sha256"]
        assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == row["gitBlob"]


checks()
runs = []
for name, argv in (
    ("unittest", [sys.executable, "-B", "-m", "unittest", "discover", "-s", IMPL + "/tests", "-p", "test_*.py", "-v"]),
    ("bundle", [sys.executable, "-B", IMPL + "/build_bundle.py", "--check"]),
):
    started = datetime.datetime.now(datetime.timezone.utc).isoformat()
    run = subprocess.run(argv, cwd=REPO, capture_output=True, timeout=60, check=False)
    ended = datetime.datetime.now(datetime.timezone.utc).isoformat()
    row = {"name": name, "argv": argv, "cwd": str(REPO), "exitCode": run.returncode,
           "startedUtc": started, "finishedUtc": ended}
    for stream, raw in (("stdout", run.stdout), ("stderr", run.stderr)):
        path = ROOT / ("independent_" + name + "." + stream + ".log")
        path.write_bytes(raw)
        row[stream] = {"path": path.name, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    if name == "unittest":
        passed = re.findall(rb"^test_[^ ]+ \(([^)]+)\) \.\.\. ok$", run.stderr, re.MULTILINE)
        row["passedMethods"] = len(passed)
        row["uniquePassedMethods"] = len(set(passed))
        row["summary"] = run.stderr.decode().splitlines()[-4:]
        assert run.returncode == 0 and len(passed) == len(set(passed)) == 234 and run.stderr.endswith(b"\nOK\n")
    else:
        row["result"] = json.loads(run.stdout)
        assert run.returncode == 0 and row["result"]["result"] == "Matched" and run.stderr == b""
    runs.append(row)
checks()
result = {"schemaVersion": 1, "kind": "IndependentR05ExactSourceSyntheticReproduction",
          "sourceCommit": "a9e0901e4675157a6bb5e19668aff215a9b8f31b",
          "sourceTree": "a02649b158112e78877a3b04849df0e6757ece5a",
          "handoffCommit": "cb8a718b94457dd03c519d835de831345bd584a5",
          "python": platform.python_version(), "implementation": platform.python_implementation(),
          "platform": platform.system(), "originalsBeforeAfter": len(manifest), "allOriginalsUnchanged": True,
          "runs": runs, "scope": "Synthetic source host only; no actual capture or selfcheck run, Mac archive/runtime, CI, Unity/native/Player or Local operation"}
(ROOT / "independent_execution.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
print(json.dumps(result, indent=2))
