#!/usr/bin/env python3
"""Finite Linux source-host checks. Never runs the Darwin driver or R05 reader.

Outputs are reproducible preparation evidence, never runtime admission or
caller qualification. The R05 literal is inert argument data in finite native
fixture subjects. Synthetic files are confined to a new temporary directory.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parent

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence-dir", type=Path, required=True)
    parser.add_argument("--sanitizers", action="store_true")
    args = parser.parse_args()
    evidence = args.evidence_dir.resolve()
    evidence.mkdir(parents=False, exist_ok=False)
    compiler = shutil.which("cc")
    if not compiler or platform.system() != "Linux":
        raise SystemExit("this source-host recipe requires Linux cc; no native fallback")
    records: list[dict] = []
    def run(name: str, command: list[str], *, data: bytes | None = None,
            env: dict[str, str] | None = None, cwd: str | Path = ROOT,
            expected: int = 0) -> subprocess.CompletedProcess:
        started = time.monotonic_ns()
        completed = subprocess.run(command, input=data, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, timeout=45, cwd=cwd,
                                   env=env, check=False)
        elapsed = time.monotonic_ns() - started
        for label, content in (("stdout", completed.stdout), ("stderr", completed.stderr)):
            if len(content) > 1048576:
                raise RuntimeError("unexpected source-host log size")
            (evidence / f"{name}.{label}.txt").write_bytes(content)
        # Do not copy the 51,953-byte literal into command evidence; retain its
        # exact length/digest and complete source pin. It was never evaluated.
        shown = [{"bytes": len(x.encode()), "sha256": hashlib.sha256(x.encode()).hexdigest(),
                  "meaning": "inert pinned R05 literal"} if len(x) > 4096 else x for x in command]
        record = {"name": name, "argv": shown, "cwd": str(cwd),
                  "expectedExit": expected, "actualExit": completed.returncode,
                  "elapsedNanoseconds": elapsed,
                  "stdoutBytes": len(completed.stdout), "stderrBytes": len(completed.stderr),
                  "stdoutSha256": hashlib.sha256(completed.stdout).hexdigest(),
                  "stderrSha256": hashlib.sha256(completed.stderr).hexdigest(),
                  "passed": completed.returncode == expected}
        records.append(record)
        if not record["passed"]:
            raise RuntimeError(f"{name} failed: {completed.returncode}, expected {expected}")
        return completed
    passed = False
    try:
        run("compiler", [compiler, "--version"])
        flags = [compiler, "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror", "-pedantic",
                 "-D_POSIX_C_SOURCE=200809L", "-D_DEFAULT_SOURCE", "-pthread"]
        with tempfile.TemporaryDirectory(prefix="p01-g1-source-host-") as temporary:
            build = Path(temporary)
            core = ["core_test.c", "hash.c", "json.c", "launch.c", "packet.c", "control.c",
                    "request.c", "fixture.c", "observer.c"]
            run("core_compile", flags + core + ["-o", str(build / "core")])
            run("core", [str(build / "core")])
            run("packet_refusal_compile", flags + ["packet_refusal_test.c", "packet.c", "json.c", "-o", str(build / "packet_refusal")])
            run("packet_refusal", [str(build / "packet_refusal")])
            run("request_observation_compile", flags + ["request_observation_test.c", "request.c", "hash.c", "observer.c", "-o", str(build / "request_observation")])
            run("request_observation", [str(build / "request_observation")])
            run("observer_compile", flags + ["-DP01_OBSERVER_TEST_WRAP", "observer_test.c", "observer.c", "hash.c", "-Wl,--wrap=close", "-o", str(build / "observer")])
            run("observer", [str(build / "observer")])
            wrapped = ["-Dwrite=p01_test_write", "-Dfsync=p01_test_fsync", "-Dclose=p01_test_close"]
            run("store_compile", flags + wrapped + ["-c", "store.c", "-o", str(build / "store.o")])
            run("store_link", flags + ["store_test.c", "hash.c", "json.c", str(build / "store.o"), "-o", str(build / "store")])
            run("store", [str(build / "store")])
            private_wrapped = ["-Dopenat=p01_io_test_openat", "-Dfstat=p01_io_test_fstat", "-Dread=p01_io_test_read", "-Dwrite=p01_io_test_write", "-Dfsync=p01_io_test_fsync", "-Dclose=p01_io_test_close"]
            run("private_io_compile", flags + private_wrapped + ["-c", "private_io.c", "-o", str(build / "private_io.o")])
            run("private_io_link", flags + ["private_io_test.c", "hash.c", str(build / "private_io.o"), "-o", str(build / "private_io")])
            run("private_io", [str(build / "private_io")])
            declarations = ["-D__APPLE__", "-DF_SETNOSIGPIPE=73", "-Itest_support/darwin_declarations"]
            sections = ["-ffunction-sections", "-fdata-sections"]
            run("backend_declarations_compile", flags + declarations + sections + ["-c", "backend_darwin.c", "-o", str(build / "backend.o")])
            run("backend_test_compile", flags + ["-DG1_BACKEND_SOURCE_HOST_TEST"] + sections + ["-c", "backend_test.c", "-o", str(build / "backend_test.o")])
            run("backend_pure_link", flags + [str(build / "backend.o"), str(build / "backend_test.o"), "-Wl,--gc-sections", "-o", str(build / "backend")])
            run("backend_pure", [str(build / "backend")])
            symbols = run("backend_symbols", ["nm", str(build / "backend")]).stdout.decode()
            if re.search(r"\b(?:fork|execve|kill|waitpid|kevent|kqueue|proc_pidinfo)(?:@|$)", symbols, re.MULTILINE):
                raise RuntimeError("native process APIs remained in pure test binary")
            run("driver_pure_compile", flags + sections + ["-DP01_DRIVER_SOURCE_HOST_TEST", "driver_test.c", "control.c", "hash.c", "-Wl,--gc-sections", "-o", str(build / "driver")])
            run("driver_pure", [str(build / "driver")])
            driver_symbols = run("driver_symbols", ["nm", "-u", str(build / "driver")]).stdout.decode()
            if re.search(r"\b(?:fork|execve|kill|waitpid|kevent|kqueue|proc_pidinfo|pthread_create|open|openat|read|write|close|fsync|nanosleep)(?:@|$)", driver_symbols, re.MULTILINE):
                raise RuntimeError("production I/O/thread/process APIs remained in pure driver test")
            # Declaration-only checks are not compilation against a Darwin SDK.
            for source in ("main.c", "driver.c", "private_io.c", "store.c", "observer.c"):
                run("declarations_" + source[:-2], flags + declarations + ["-DF_FULLFSYNC=51", "-Dst_mtimespec=st_mtim", "-Dst_ctimespec=st_ctim", "-fsyntax-only", source])
            run("fixture_compile", flags + ["fixture_test_main.c", "fixture.c", "launch.c", "hash.c", "json.c", "-o", str(build / "fixture")])
            raw = (ROOT / "r05_literal.inc").read_text()
            literal = bytes(int(n) for n in re.findall(r"\b\d+\b", raw.split("{", 1)[1].split("}", 1)[0]))[:-1]
            if len(literal) != 51953 or hashlib.sha256(literal).hexdigest() != "bc3aae9dd09389f7eb3a151a98c7903dce9d4076ffd15eb19aaed18912bf3ddc":
                raise RuntimeError("literal fixture input does not match frozen source")
            exact_env = {"LANG": "C", "LC_ALL": "C", "PATH": "/usr/bin:/bin:/usr/sbin:/sbin"}
            fixture_packet = b'{"kind":"SyntheticNativeObservation","inputBytes":10,"runtimeAdmitted":false,"callerQualified":false}\n'
            for case in range(1, 10):
                result = run(f"fixture_{case:02}", [str(build / "fixture"), "--g1-fixture", str(case), literal.decode("ascii")],
                             data=b"synthetic\n", cwd="/", env=exact_env, expected=-15 if case == 9 else 2)
                expected_out = fixture_packet if case in (1, 2, 3, 9) else b"X" * (32768 if case == 4 else 32769) if case in (4, 5) else b""
                expected_err = b"X" * {6: 1, 7: 4096, 8: 4097}.get(case, 0)
                if result.stdout != expected_out or result.stderr != expected_err:
                    raise RuntimeError(f"finite fixture {case} mismatched")
            if args.sanitizers:
                sanitize = flags + ["-O1", "-g", "-fno-omit-frame-pointer", "-fsanitize=address,undefined"]
                sanit_env = dict(os.environ, ASAN_OPTIONS="detect_leaks=0", UBSAN_OPTIONS="halt_on_error=1")
                run("core_sanitize_compile", sanitize + core + ["-o", str(build / "core_asan")])
                run("core_sanitize", [str(build / "core_asan")], env=sanit_env)
                run("observer_sanitize_compile", sanitize + ["-DP01_OBSERVER_TEST_WRAP", "observer_test.c", "observer.c", "hash.c", "-Wl,--wrap=close", "-o", str(build / "observer_asan")])
                run("observer_sanitize", [str(build / "observer_asan")], env=sanit_env)
                run("store_sanitize_compile", sanitize + wrapped + ["-c", "store.c", "-o", str(build / "store_asan.o")])
                run("store_sanitize_link", sanitize + ["store_test.c", "hash.c", "json.c", str(build / "store_asan.o"), "-o", str(build / "store_asan")])
                run("store_sanitize", [str(build / "store_asan")], env=sanit_env)
                run("private_io_sanitize_compile", sanitize + private_wrapped + ["-c", "private_io.c", "-o", str(build / "private_io_asan.o")])
                run("private_io_sanitize_link", sanitize + ["private_io_test.c", "hash.c", str(build / "private_io_asan.o"), "-o", str(build / "private_io_asan")])
                run("private_io_sanitize", [str(build / "private_io_asan")], env=sanit_env)
        passed = True
    finally:
        sources = {str(p.relative_to(ROOT)): {"bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                   for p in sorted(ROOT.rglob("*")) if p.is_file() and (p.suffix in (".c", ".h", ".inc", ".py", ".md") or p.name == "Makefile")}
        summary = {"schemaVersion": 1, "suite": "G1NativeSourceHost", "passed": passed,
                   "host": platform.platform(), "python": platform.python_version(), "compiler": compiler,
                   "productionDarwinExecutableRun": False, "DarwinSDKBuild": False,
                   "R05ReaderExecuted": False, "privateAnchorsRead": False,
                   "actualRAorCQRowsClosed": 0, "sanitizersRequested": args.sanitizers,
                   "leakSanitizer": "NotRun: host ptrace; detect_leaks=0",
                   "records": records, "sourceFiles": sources}
        (evidence / "SUMMARY.json").write_text(json.dumps(summary, indent=2) + "\n")
        print(json.dumps({"passed": passed, "records": len(records), "evidence": str(evidence)}))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
