"""Primary disposable host fixture run; no Unity, Player or Mac operations."""
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

root = Path(__file__).resolve().parent
source = root / "connector_source/hybridclr_demo"
out = root / "i3_host_evidence"
out.mkdir(exist_ok=False)
receipts = out / "receipts"
receipts.mkdir()
manifest = json.loads((root / "SOURCE_INPUTS.json").read_bytes())
before = {row["path"]: (source / row["path"]).read_bytes() for row in manifest["files"]}
for row in manifest["files"]:
    raw = before[row["path"]]
    assert row["bytes"] == len(raw)
    assert row["sha256"] == hashlib.sha256(raw).hexdigest()
    assert row["gitBlob"] == hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
inputs = {"python": sys.version, "platform": platform.platform(),
          "sourceCommit": manifest["commit"], "sourceTree": manifest["tree"],
          "files": manifest["files"]}
(out / "HOST_INPUTS.json").write_text(json.dumps(inputs, indent=2) + "\n")
env = dict(os.environ, I3_EVIDENCE_DIR=str(receipts))
suites = ["test_d5b_executable_publication_v4.py", "test_d5b_authority_controller_v4.py",
          "test_d5b_controller_client_v4.py", "test_d5b_trusted_bootstrap_v4.py",
          "test_d5b_local_admission_v4.py"]
results = []
with (out / "HOST_TESTS.log").open("wb") as aggregate:
    aggregate.write(("Primary source-host verification\nSource: " + manifest["commit"] +
                     "\nTree: " + manifest["tree"] + "\nPython: " + sys.version +
                     "\nPlatform: " + platform.platform() + "\n").encode())
    for suite in suites:
        command = [sys.executable, "-I", "-S", "-B", str(source / "Tools/AssemblyShadow/R03IR/D5Local" / suite), "-v"]
        start = time.monotonic()
        result = subprocess.run(command, cwd=source, env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, timeout=180)
        (out / (suite + ".log")).write_bytes(result.stdout)
        aggregate.write(("\nCommand: " + " ".join(command) + "\n").encode())
        aggregate.write(result.stdout)
        aggregate.flush()
        row = {"suite": suite, "command": command, "exitCode": result.returncode,
               "durationSeconds": round(time.monotonic() - start, 3),
               "logBytes": len(result.stdout), "logSha256": hashlib.sha256(result.stdout).hexdigest()}
        results.append(row)
        print(json.dumps({"suite": suite, "exitCode": result.returncode}), flush=True)
unchanged = all((source / name).read_bytes() == raw for name, raw in before.items())
summary = {"sourceCommit": manifest["commit"], "sourceTree": manifest["tree"],
           "results": results, "sourceInputsUnchanged": unchanged,
           "allPassed": unchanged and all(row["exitCode"] == 0 for row in results)}
(out / "HOST_RESULTS.json").write_text(json.dumps(summary, indent=2) + "\n")
print(json.dumps({"allPassed": summary["allPassed"], "sourceInputsUnchanged": unchanged}), flush=True)
raise SystemExit(0 if summary["allPassed"] else 1)
