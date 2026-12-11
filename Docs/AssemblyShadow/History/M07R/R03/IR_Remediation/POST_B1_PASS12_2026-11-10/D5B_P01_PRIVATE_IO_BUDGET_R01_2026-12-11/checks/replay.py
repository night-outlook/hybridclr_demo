"""Rebuild inert tests only, in a temporary Web Linux workspace. No target path input."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

SOURCE = Path("Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1")
HERE = Path(__file__).resolve().parent
MOCK = "openat fstat fstatat fcntl poll read write close fsync getuid geteuid".split()
FLAGS = ("-std=c11 -D_POSIX_C_SOURCE=200809L -D_DEFAULT_SOURCE -Wall -Wextra -Werror "
         "-pedantic -ffunction-sections -fdata-sections -I .").split()
INPUTS = ("private_io.c private_io.h request.c request.h observer.c observer.h hash.c hash.h "
          "request_observation_test.c store.h launch.h").split()
PROBES = ["io_cases.c", "wire_cases.c", "expected.py"]


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def pin(b):
    return {"bytes": len(b), "sha256": sha256(b).hexdigest()}


def main():
    results = {"commands": [], "symbols": {}, "inputs": {}}
    with TemporaryDirectory() as d:
        for file in INPUTS + PROBES:
            data = ((SOURCE if file in INPUTS else HERE) / file).read_bytes()
            results["inputs"][file] = pin(data)
            Path(d, file).write_bytes(data)

        def run(argv):
            limit = 60 if argv[0] == "gcc" else 20
            p = subprocess.run(argv, cwd=d, timeout=limit, capture_output=True,
                               stdin=subprocess.DEVNULL)
            results["commands"].append(dict(argv=argv, timeout=limit, exit=p.returncode,
                                            stdout=pin(p.stdout), stderr=pin(p.stderr)))
            require(p.returncode == 0 and not p.stderr, (argv, p.returncode, p.stderr[:1000]))
            return p.stdout

        def symbols(file, obj=False):
            undefined = run(["nm", "-u", file]).decode("ascii").splitlines()
            names = sorted(line.split()[-1].split("@")[0] for line in undefined)
            # Check the substituted compilation unit before linking, then both
            # executables before running. Toolchain runtime symbols may vary.
            require(not set(names).intersection(MOCK), "unsubstituted operation")
            if obj:
                require({n for n in names if n.startswith("model_")} ==
                        {"model_" + name for name in MOCK}, "substitutions")
            else:
                defined = run(["nm", "-g", "--defined-only", file]).decode("ascii").splitlines()
                public = sorted(line.split()[-1] for line in defined
                                if line.split()[-1].startswith("p01_"))
                allowed = set("p01_digest_valid p01_sha256_init p01_sha256_update "
                              "p01_sha256_final p01_sha256_hex".split())
                if "wire" in file:
                    allowed.update(["p01_observer_validate", "p01_request_decode",
                                    "p01_request_encode", "p01_request_observation_pins"])
                else:
                    allowed.update(["p01_pipe_read", "p01_self_compare",
                                    "p01_private_result", "p01_private_io_status_get"])
                # The hash TU can inline private uses of the three SHA helpers.
                required = allowed - {"p01_sha256_init", "p01_sha256_update", "p01_sha256_final"}
                require(required <= set(public) <= allowed, ("unexpected project symbols", file, public))
                results["symbols"][file + ".project"] = public
            results["symbols"][file] = names

        results["compiler"] = run(["gcc", "--version"]).decode().splitlines()[0]
        results["python"] = run(["python3", "-V"]).decode().strip()
        py = ["python3", "-I", "-S", "-B", "expected.py"]
        predicted = run(py)
        limits = run(py + ["bounds"])
        rows = [s.split("\t") for s in predicted.decode().splitlines()]
        require(len(rows) == len({r[0] for r in rows}) == 136, "case count")
        require(all(len(row) == 18 for row in rows), "column count")
        wires = None
        builds = (("opt", ["-O2"]),
                  ("checked", ["-O1", "-fno-omit-frame-pointer", "-fsanitize=address,undefined",
                               "-fno-sanitize-recover=all", "-no-pie"]))
        for name, opts in builds:
            cc = ["gcc", *FLAGS, *opts]
            obj, io, wire = "private_" + name + ".o", "io_" + name, "wire_" + name
            run(cc + ["-D" + op + "=model_" + op for op in MOCK]
                + ["-c", "private_io.c", "-o", obj])
            symbols(obj, True)
            run(cc + ["io_cases.c", "hash.c", obj, "-Wl,--gc-sections", "-o", io])
            run(cc + ["wire_cases.c", "hash.c", "request.c", "observer.c",
                      "-Wl,--gc-sections", "-o", wire])
            symbols(io)
            symbols(wire)
            prefix = [] if name == "opt" else ["env", "ASAN_OPTIONS=detect_leaks=0"]
            for _ in range(2):
                require(run(prefix + ["./" + io]) == predicted, "I/O table mismatch")
                observed = run(prefix + ["./" + wire])
                if wires is None:
                    wires = observed
                require(observed == wires and len(wires.splitlines()) == 6, "wire mismatch")

        results["expectedRows"] = pin(predicted)
        results["bounds"] = {k: int(v) for k, v in
                             (s.split("\t") for s in limits.decode().splitlines())}
        results["wireRows"] = wires.decode()
        results["caseCount"] = len(rows)
        results["successfulHelperReturns"] = sum(r[1] == "0" for r in rows)
        results["expectedFailureReturns"] = len(rows) - results["successfulHelperReturns"]
        results["runsPerBuild"] = 2
        results["leakDetection"] = False
        print(json.dumps(results, indent=2))


if __name__ == "__main__":
    if not sys.platform.startswith("linux") or len(sys.argv) != 1:
        raise SystemExit("Web Linux replay from the repository root, no arguments")
    main()
