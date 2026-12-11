#!/usr/bin/env python3
"""Replay the independent G1 worker and controller probes on exact Linux source.

Read only the two pinned harnesses from the R04 return. Extract loop.inc afresh
from driver.c. The two-iteration test maps shutdown to a decision and does not
enter a production thread or the actual supervisor. Keep a full nm record and
check it before each run. A nonzero test outcome is saved before failing.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time

PROBES = (
    ("probes", "worker_gate.c", "63de8c28da3c188439d462404e52c99ea5c06c25e96b267b8f54fc65f73fa66c", 7),
    ("supplement", "deadline_gate.c", "6beff41696b83c1bc1d9a15d1d301290497104178e5c9be878abf9af7fc32183", 18),
)
FLAGS = ["-std=c11", "-O2", "-Wall", "-Wextra", "-Werror", "-pedantic",
         "-D_POSIX_C_SOURCE=200809L", "-D_DEFAULT_SOURCE", "-pthread",
         "-ffunction-sections", "-fdata-sections", "-DP01_DRIVER_SOURCE_HOST_TEST",
         "-D__APPLE__", "-DF_SETNOSIGPIPE=73", "-Itest_support/darwin_declarations", "-I."]
SAN = ["-g", "-fno-omit-frame-pointer", "-fsanitize=address,undefined"]
SAN_ENV = {"ASAN_OPTIONS": "detect_leaks=0", "UBSAN_OPTIONS": "halt_on_error=1"}


def pin(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
            "gitBlob": hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()}


def snapshot(source):
    return {str(f.relative_to(source)): pin(f.read_bytes()) for f in sorted(source.rglob("*")) if f.is_file()}


def regenerate(source, out):
    lines = (source / "driver.c").read_bytes().splitlines(keepends=True)
    entry, = [i for i, s in enumerate(lines) if s.startswith(b"_Noreturn void p01_driver_run(")]
    first, = [i for i, s in enumerate(lines) if i > entry and s == b"    for (polls = 0; polls < P01_DRIVER_POLLS; ++polls) {\n"]
    last = lines.index(b"    }\n", first + 1)
    data = b"".join(lines[first:last + 1])
    if b"stop_and_exit(d)" not in data or b"process_exit_ready(" not in data:
        raise ValueError("unexpected controller loop structure")
    (out / "loop.inc").write_bytes(data)
    return {"source": "driver.c", "firstLine": first + 1, "lastLine": last + 1,
            "pin": pin(data), "iterationCap": 2, "clockCallsPerCaseMaximum": 32,
            "origin": "Contiguous current driver.c loop, including both braces. The original harness comment gives R04 line numbers."}


def run_one(src, out, records, name, argv, overrides=None):
    env = overrides or {}
    start = time.monotonic_ns()
    proc = subprocess.run(argv, cwd=src, timeout=45, stdin=subprocess.DEVNULL,
                          capture_output=True, env={**os.environ, **env}, check=False)
    rec = {"name": name, "argv": argv, "cwd": str(src), "environmentOverrides": env,
           "actualExit": proc.returncode, "expectedExit": 0, "timeoutSeconds": 45,
           "elapsedNanoseconds": time.monotonic_ns() - start}
    for key in ("stdout", "stderr"):
        data = getattr(proc, key)
        if len(data) > 1048576:
            raise ValueError("unexpected probe output size")
        filename = f"{name}.{key}.txt"
        (out / filename).write_bytes(data)
        rec[key] = {**pin(data), "file": filename}
    records.append(rec)
    if proc.returncode and not name.endswith("_run"):
        raise RuntimeError(f"{name} failed, see {out}")
    return proc.stdout.decode()


def replay(args, before, tmp, compiler, group, filename, digest, count):
    src = args.source
    out = args.out / group
    out.mkdir()
    data = (args.review / group / filename).read_bytes()
    if pin(data)["sha256"] != digest:
        raise ValueError("reviewer harness pin mismatch")
    harness = out / filename
    harness.write_bytes(data)
    spec = importlib.util.spec_from_file_location("host_gate", src / "test_source_host.py")
    gate = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gate)
    link = ["-Wl,--gc-sections", "-Wl,--undefined=g1_backend_abort_setup"]
    report = {"sourceCommit": args.commit, "sourceTree": args.tree, "probe": pin(data),
              "symbolGate": "P test_source_host.py check_init_symbols on complete decoded nm output before each run",
              "records": [], "streamStorage": "Separate stdout and stderr files per command, including empty streams."}
    if group == "supplement":
        report["slice"] = regenerate(src, out)
        gate.INIT_BACKEND |= {"g1_backend_command", "g1_backend_start"}
        report["symbolGate"] += ", with two extra required exports g1_backend_command and g1_backend_start for this probe only"
        link += ["control.c", "-Wl,--undefined=g1_backend_clock_init",
                 "-Wl,--undefined=g1_backend_command", "-Wl,--undefined=g1_backend_start"]
    report["requiredBackendSymbols"] = sorted(gate.INIT_BACKEND)
    records = report["records"]
    passed = True
    try:
        for kind in ("normal", "sanitized"):
            binary = str(tmp / (harness.stem + "_" + kind))
            san = kind == "sanitized"
            run_one(src, out, records, kind + "_compile",
                    [compiler] + FLAGS + (SAN if san else []) + [str(harness)] + link + ["-o", binary])
            symbols = run_one(src, out, records, kind + "_symbols", ["nm", binary])
            gate.check_init_symbols(symbols)
            records[-1]["symbolGatePassed"] = True
            result = run_one(src, out, records, kind + "_run", [binary], SAN_ENV if san else {})
            lines = result.splitlines()
            failures = [line.split()[0] for line in lines[:-1] if line.endswith("FAIL")]
            good = (records[-1]["actualExit"] == 0 and records[-1]["stderr"]["bytes"] == 0 and
                    len(lines) == count + 1 and lines[-1] == f"cases={count} failed=0" and
                    all(line.endswith("pass") for line in lines[:-1]))
            records[-1].update(casesExpected=count, failedCases=failures, passed=good)
            print(group, kind, records[-1]["actualExit"], lines[-1:] or "no trace", failures, flush=True)
            passed &= good
        report["runStreamsAgree"] = all(records[2][s]["sha256"] == records[5][s]["sha256"]
                                        for s in ("stdout", "stderr"))
        passed &= report["runStreamsAgree"]
    finally:
        report["sourceUnchanged"] = snapshot(src) == before
        report["passed"] = passed and report["sourceUnchanged"] and len(records) == 6 and all(
            r.get("passed", False) for r in records[2::3])
        (out / "PROBE_RESULTS.json").write_text(json.dumps(report, indent=2) + "\n")
    return report["passed"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("source", "review", "out"):
        parser.add_argument("--" + key, type=lambda p: Path(p).resolve(), required=True)
    for key in ("commit", "tree"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    if not all(re.fullmatch("[a-f0-9]{40}", s) for s in (args.commit, args.tree)):
        parser.error("full lowercase Git identities required")
    compiler = shutil.which("cc")
    if not compiler or platform.system() != "Linux" or not shutil.which("nm"):
        parser.error("Linux with cc and nm required")
    if any(args.out.is_relative_to(p) for p in (args.source, args.review)):
        parser.error("output must be outside source and independent return")
    sys.dont_write_bytecode = True
    before = snapshot(args.source)
    args.out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="p01-g1-probes-") as directory:
        checks = [replay(args, before, Path(directory), compiler, *p) for p in PROBES]
    return 0 if all(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
