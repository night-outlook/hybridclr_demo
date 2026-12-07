"""Source-host collection for the six R05 synthetic regression methods."""
from pathlib import Path
import datetime
import hashlib
import json
import subprocess
import sys


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "gitBlob": hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()}


phase, root_text = sys.argv[1:]
root = Path(root_text).resolve()
work = Path(__file__).resolve().parent
tool = Path("Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1")
output = work / "work_evidence" / "regressions" / phase
output.mkdir(parents=True, exist_ok=False)
files = sorted(path for path in (root / tool).rglob("*")
               if path.is_file() and path.suffix in (".py", ".json"))
before = {str(path.relative_to(root)): pin(path.read_bytes()) for path in files}
argv = [sys.executable, "-B", "-m", "unittest", "-v",
        "test_archived_cleanup_interruptions", "test_cleanup_code_semantics"]
started = datetime.datetime.now(datetime.timezone.utc).isoformat()
run = subprocess.run(argv, cwd=root / tool / "tests", stdout=subprocess.PIPE,
                     stderr=subprocess.PIPE, timeout=30)
finished = datetime.datetime.now(datetime.timezone.utc).isoformat()
after = {str(path.relative_to(root)): pin(path.read_bytes()) for path in files}
assert before == after
record = {"schemaVersion": 1, "kind": "R05SyntheticRegressionRun", "phase": phase,
          "argv": argv, "cwd": str(root / tool / "tests"), "startedUtc": started,
          "finishedUtc": finished, "exitCode": run.returncode,
          "sourceFilesUnchanged": True, "sourceFiles": before,
          "collector": pin(Path(__file__).read_bytes()),
          "production": "CLOSED_NO_LOCAL_EXECUTION", "actualLocalArchiveRead": False}
for name, raw in (("stdout", run.stdout), ("stderr", run.stderr)):
    (output / (name + ".log")).write_bytes(raw)
    record[name] = {"path": name + ".log", **pin(raw)}
(output / "run.metadata.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps({"phase": phase, "exitCode": run.returncode,
                  "sourceFiles": len(before), "output": str(output)}, sort_keys=True))
print(run.stderr.decode("utf-8"))
