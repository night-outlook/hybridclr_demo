#!/usr/bin/env python3
"""Source-host OUT-01 evidence; capture unmodified child process results."""
import argparse
import hashlib
import importlib
import io
import json
from pathlib import Path
import sys
import unittest


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase")
    parser.add_argument("source", type=Path)
    parser.add_argument("tests", nargs="+")
    args = parser.parse_args()
    output = Path(__file__).resolve().parent / args.phase
    output.mkdir(parents=True, exist_ok=True)
    source = args.source.resolve()
    sys.path.insert(0, str(source / "tests"))
    entry = importlib.import_module("test_entry")
    original = entry.ArtifactTests._terminal_fault_process
    cases = []

    def captured(subject, exception_name, **kwargs):
        result, observed = original(subject, exception_name, **kwargs)
        target = kwargs.get("target", "fallback")
        original_exception = kwargs.get("original_exception", "PermissionError")
        name = "%02d-%s-%s-%s" % (len(cases) + 1, target, original_exception or "reader", exception_name or "normal")
        stdout_name, stderr_name = name + ".stdout.bin", name + ".stderr.bin"
        (output / stdout_name).write_bytes(result.stdout)
        (output / stderr_name).write_bytes(result.stderr)
        metadata = {"test": subject.id(), "originalException": original_exception,
                    "terminalException": exception_name, "target": target, "observed": observed,
                    "exit": result.returncode,
                    "stdout": {"file": stdout_name, **pin(result.stdout)},
                    "stderr": {"file": stderr_name, **pin(result.stderr)},
                    "childFlags": result.args[1:5],
                    "harness": pin(result.args[5].encode("utf-8")),
                    "stdin": "PRIVATE_ANCHOR_NOT_ECHOED", "timeoutSeconds": 10}
        (output / (name + ".metadata.json")).write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n")
        cases.append(metadata)
        return result, observed

    entry.ArtifactTests._terminal_fault_process = captured
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromName(name, entry) for name in args.tests)
    stream = io.StringIO()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    raw_log = stream.getvalue().encode("utf-8")
    (output / "unittest.stderr.txt").write_bytes(raw_log)
    (output / "unittest.stdout.txt").write_bytes(b"")
    metadata = {"phase": args.phase, "incomingCommit": "4626cc51b5208340486f2ad06e8c60e3da09238e",
                "source": str(source), "python": sys.version, "platform": sys.platform,
                "selection": args.tests, "testsRun": result.testsRun, "failures": len(result.failures),
                "errors": len(result.errors), "skipped": len(result.skipped),
                "exit": 0 if result.wasSuccessful() else 1, "subprocessCases": cases,
                "sourceFiles": {name: pin((source / name).read_bytes()) for name in
                                ("build_bundle.py", "tests/test_entry.py", "p01_reconcile_v1.py", "LAUNCH_SPEC.json")},
                "limits": "Synthetic source-host tests; no Local archive/runtime invocation; no network/Git operations."}
    (output / "run.metadata.json").write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n")
    sys.stderr.write(stream.getvalue())
    return metadata["exit"]


if __name__ == "__main__":
    sys.exit(main())
