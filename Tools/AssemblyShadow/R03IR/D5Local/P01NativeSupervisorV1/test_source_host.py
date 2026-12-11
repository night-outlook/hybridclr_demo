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
CLOCK_SEQUENCE_CASES = (
    "snapshot_rollback", "finish_rollback", "finish_untracked_high", "finish_deadline",
    "snapshot_monotone", "finish_monotone", "snapshot_guard_zero", "snapshot_guard_max",
    "snapshot_terminal_zero", "snapshot_terminal_max", "snapshot_guard_deadline",
    "snapshot_terminal_deadline", "snapshot_terminal_late", "finish_completion_zero",
    "finish_completion_max", "finish_snapshot_zero", "finish_snapshot_max",
    "finish_snapshot_deadline", "finish_terminal_rollback", "finish_terminal_zero",
    "finish_terminal_max", "finish_terminal_deadline", "private_monotone", "private_zero",
    "private_max", "private_rollback", "private_deadline", "retain_monotone",
    "retain_rollback", "retain_zero", "retain_max", "retain_deadline",
    "cleanup_first_fault_10", "cleanup_early_kill_5",
)

# Check both imported APIs and defined production entries in the included-source
# tests. The transport doubles and pure packet/fixture classifiers are permitted.
PURE_DRIVER_FORBIDDEN = re.compile(
    r"\b(?:fork|execve|kill|waitpid|kevent|kqueue|proc_pidinfo|pthread_create|"
    r"open|openat|read|write|close|fsync|nanosleep|p01_driver_run|p01_fixture_entry|"
    r"p01_store_worker|p01_observer_run|p01_private_(?:request|result)|p01_pipe_read|"
    r"g1_backend_(?:init|worker|start|clock_init|command))(?:@|$)", re.MULTILINE)

# The initialization harness links real backend setup and clock conversion.
# Its only host dependencies are test diagnostics, memory and runtime support.
INIT_BACKEND = frozenset({
    "g1_backend_init", "g1_backend_clock_init", "g1_backend_clock_ns",
    "g1_backend_abort_setup", "g1_backend_fault",
})
INIT_IMPORT = re.compile(
    r"(?:_ITM_(?:de)?registerTMCloneTable|__gmon_start__|__cxa_finalize|"
    r"__libc_start_main|__assert_fail|__errno_location|__stack_chk_fail|"
    r"__(?:asan|ubsan)_\w+|memcpy|memmove|memset|memcmp|strcmp|strlen|"
    r"stderr|stdout|puts|putchar|fputc|fwrite|printf|fprintf|__f?printf_chk|_Exit|abort)")
INIT_FORBIDDEN = re.compile(
    r"(?:mach_\w+|pthread_\w+|sigaction|getpid|pipe2?|fcntl|dup2?|setsid|chdir|"
    r"fork|execve|kill|waitpid|kevent|kqueue|proc_pidinfo|nanosleep|"
    r"open|openat|read|write|close|fsync|child_main|process_attempt|"
    r"orchestration_entry|store_entry|prepare_store|observe|retain_snapshot|"
    r"finish_process|initialize_signals|stop_and_exit|p01_(?!control_)\w+)")

def check_init_symbols(symbols: str, *, controller: bool = False) -> None:
    """Require the real initializer and abort code, but no native dependencies."""
    required = INIT_BACKEND
    if controller:
        required = required | {"g1_backend_start", "g1_backend_command", "p01_store_cancel"}
    defined = set()
    for line in symbols.splitlines():
        fields = line.split()
        if len(fields) not in (2, 3):
            raise RuntimeError(f"unexpected initialization nm record: {line!r}")
        kind, name = fields[-2:]
        name = name.split("@", 1)[0]
        if len(fields) == 2 and not INIT_IMPORT.fullmatch(name):
            raise RuntimeError(f"unexpected initialization test import: {name}")
        if len(fields) == 3 and kind == "T":
            defined.add(name)
            if controller and name == "p01_store_cancel":
                continue
        # Check defined entries too, including compiler-generated clones.
        base = name.split(".", 1)[0]
        if INIT_FORBIDDEN.fullmatch(base) or (base.startswith("g1_backend_") and base not in required):
            raise RuntimeError(f"production API remained in initialization test: {name}")
    if required - defined:
        raise RuntimeError(f"missing initialization test functions: {sorted(required - defined)}")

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
            clock_sources = ["-DP01_DRIVER_SOURCE_HOST_TEST", "clock_sequence_test.c",
                             "control.c", "hash.c", "json.c", "packet.c", "fixture.c"]
            run("clock_sequence_compile", flags + sections + clock_sources +
                ["-Wl,--gc-sections", "-o", str(build / "clock_sequence")])
            clock_symbols = run("clock_sequence_symbols", ["nm", str(build / "clock_sequence")]).stdout.decode()
            if PURE_DRIVER_FORBIDDEN.search(clock_symbols):
                raise RuntimeError("production entry or I/O/thread/process API remained in clock test")
            for case in CLOCK_SEQUENCE_CASES:
                run("clock_" + case, [str(build / "clock_sequence"), case])

            def run_init_sequence(name: str, options: list[str], env: dict[str, str] | None = None) -> None:
                backend = str(build / (name + ".o"))
                executable = str(build / name)
                common = options + sections + ["-DP01_DRIVER_SOURCE_HOST_TEST"]
                # Only the backend double needs Darwin declarations.
                run(name + "_compile", common + declarations +
                    ["-c", "init_backend_test.c", "-o", backend])
                run(name + "_link", common + ["init_sequence_test.c", "control.c", backend,
                                             "-Wl,--gc-sections", "-o", executable])
                symbols = run(name + "_symbols", ["nm", executable]).stdout.decode()
                check_init_symbols(symbols)
                run(name, [executable], env=env)

            run_init_sequence("init_sequence", flags)

            def run_worker_sequence(name: str, options: list[str],
                                    env: dict[str, str] | None = None) -> None:
                # Use the same inert setup and complete symbol gate as the
                # reviewer probe. Retain abort and the clock initializer
                # even if the latter is inlined at every call site.
                executable = str(build / name)
                run(name + "_compile", options + sections + declarations +
                    ["-DP01_DRIVER_SOURCE_HOST_TEST", "worker_sequence_test.c",
                     "-Wl,--gc-sections", "-Wl,--undefined=g1_backend_abort_setup",
                     "-Wl,--undefined=g1_backend_clock_init",
                     "-o", executable])
                symbols = run(name + "_symbols", ["nm", executable]).stdout.decode()
                check_init_symbols(symbols)
                run(name, [executable], env=env)

            run_worker_sequence("worker_sequence", flags)
            # Regenerate the exact running loop for every test invocation.
            driver = (ROOT / "driver.c").read_bytes().splitlines(keepends=True)
            entry, = [i for i, line in enumerate(driver)
                      if line.startswith(b"_Noreturn void p01_driver_run(")]
            begin, = [i for i, line in enumerate(driver) if i > entry and
                      line == b"    for (polls = 0; polls < P01_DRIVER_POLLS; ++polls) {\n"]
            end = driver.index(b"    }\n", begin + 1)
            loop = b"".join(driver[begin:end + 1])
            if b"process_exit_ready(" not in loop or b"stop_and_exit(d)" not in loop:
                raise RuntimeError("incomplete controller loop")
            (build / "controller_loop.inc").write_bytes(loop)

            def run_controller(name: str, options: list[str],
                               env: dict[str, str] | None = None) -> None:
                executable = str(build / name)
                run(name + "_compile", options + sections + declarations +
                    ["-DP01_DRIVER_SOURCE_HOST_TEST", "-DF_FULLFSYNC=51", "-I", str(build),
                     "controller_sequence_test.c", "control.c", "store.c", "-Wl,--gc-sections",
                     "-Wl,--undefined=g1_backend_abort_setup", "-Wl,--undefined=g1_backend_clock_init",
                     "-Wl,--undefined=g1_backend_start", "-Wl,--undefined=g1_backend_command",
                     "-o", executable])
                records[-1]["controllerLoop"] = {"firstLine": begin + 1, "lastLine": end + 1,
                                                "sha256": hashlib.sha256(loop).hexdigest()}
                symbols = run(name + "_symbols", ["nm", executable]).stdout.decode()
                check_init_symbols(symbols, controller=True)
                run(name, [executable], env=env)

            run_controller("controller_sequence", flags)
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
                # Keep the pure test's normal optimization level: it folds the
                # immediate transport acknowledgement before section GC, so the
                # unreachable production polling/sleep branch is also removed.
                run("clock_sequence_sanitize_compile", sanitize + ["-O2"] + sections + clock_sources +
                    ["-Wl,--gc-sections", "-o", str(build / "clock_sequence_asan")])
                clock_sanitize_symbols = run("clock_sequence_sanitize_symbols",
                    ["nm", str(build / "clock_sequence_asan")]).stdout.decode()
                if PURE_DRIVER_FORBIDDEN.search(clock_sanitize_symbols):
                    raise RuntimeError("production API remained in sanitized clock test")
                for case in CLOCK_SEQUENCE_CASES:
                    run("clock_sanitize_" + case, [str(build / "clock_sequence_asan"), case], env=sanit_env)
                run_init_sequence("init_sequence_sanitize", sanitize + ["-O2"], sanit_env)
                run_worker_sequence("worker_sequence_sanitize", sanitize + ["-O2"], sanit_env)
                run_controller("controller_sequence_sanitize", sanitize + ["-O2"], sanit_env)
        passed = True
    finally:
        sources = {str(p.relative_to(ROOT)): {"bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
                   for p in sorted(ROOT.rglob("*")) if p.is_file() and (p.suffix in (".c", ".h", ".inc", ".py", ".md") or p.name == "Makefile")}
        summary = {"schemaVersion": 1, "suite": "G1NativeSourceHost", "passed": passed,
                   "host": platform.platform(), "python": platform.python_version(), "compiler": compiler,
                   "productionDarwinExecutableRun": False, "DarwinSDKBuild": False,
                   "R05ReaderExecuted": False, "privateAnchorsRead": False,
                   "actualRAorCQRowsClosed": 0, "sanitizersRequested": args.sanitizers,
                   "scriptedClockCases": len(CLOCK_SEQUENCE_CASES),
                   "leakSanitizer": "NotRun: host ptrace; detect_leaks=0",
                   "records": records, "sourceFiles": sources}
        (evidence / "SUMMARY.json").write_text(json.dumps(summary, indent=2) + "\n")
        print(json.dumps({"passed": passed, "records": len(records), "evidence": str(evidence)}))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
