"""Replay bounded source fixtures from the repository root on Web Linux."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

G1 = Path("Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1")
HERE = Path(__file__).resolve().parent
HISTORY = Path("Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10")
INPUTS = ("private_io.c private_io.h request.c request.h observer.c observer.h hash.c hash.h "
          "request_observation_test.c store.c store.h launch.h").split()
FIXTURES = "roster.py check_roster.py store_roster.c observe_roster.c wire_roster.c".split()
STORE = "getuid open openat mkdirat fstat fstatat write fsync close nanosleep".split()
PRIVATE = "openat fstat fstatat fcntl poll read write close fsync getuid geteuid".split()
FLAGS = ("-std=c11 -D_POSIX_C_SOURCE=200809L -D_DEFAULT_SOURCE -Wall -Wextra -Werror "
         "-pedantic -ffunction-sections -fdata-sections -I .").split()
CHECKED = ("-O1 -fno-omit-frame-pointer -fsanitize=address,undefined "
           "-fno-sanitize-recover=all -no-pie").split()


def check(ok, detail):
    if not ok:
        raise RuntimeError(detail)


def pin(b):
    return dict(bytes=len(b), sha256=sha256(b).hexdigest())


def sources():
    return [*(G1 / f for f in INPUTS),
            HISTORY / "D5B_P01_PRIVATE_IO_BUDGET_R01_2026-12-11/checks/io_cases.c",
            HISTORY / "D5B_P01_ATTEMPT_STORE_R01_2026-12-11/checks/store_model.c",
            *(HERE / f for f in FIXTURES)]


def main():
    log = dict(commands=[], inputs={}, symbols={}, runsPerBuild=2, leakDetection=False,
               measuredDarwin=False, actualRosterFit=None, authority="None")
    with TemporaryDirectory() as tmp:
        for path in sources():
            check(path.name not in log["inputs"], path)
            data = path.read_bytes()
            log["inputs"][path.name] = pin(data)
            Path(tmp, path.name).write_bytes(data)

        def run(argv):
            limit = 60 if argv[0] == "gcc" else 20
            p = subprocess.run(argv, cwd=tmp, timeout=limit, capture_output=True,
                               stdin=subprocess.DEVNULL)
            log["commands"].append(dict(argv=argv, timeoutSeconds=limit, exit=p.returncode,
                                        stdout=pin(p.stdout), stderr=pin(p.stderr)))
            check(p.returncode == 0 and not p.stderr, (argv, p.returncode, p.stderr[:1200]))
            return p.stdout

        def symbols(name, prefix=None, ops=None):
            imports = sorted(s.split()[-1].split("@")[0] for s in
                             run(["nm", "-u", name]).decode("ascii").splitlines())
            check(not set(imports).intersection(PRIVATE+STORE), ("operation", name, imports))
            log["symbols"][name] = imports
            if prefix:
                check({s for s in imports if s.startswith(prefix)} == {prefix+op for op in ops},
                      ("substitution", name, imports))
                return
            public = sorted(s.split()[-1] for s in
                            run(["nm", "-g", "--defined-only", name]).decode("ascii").splitlines()
                            if s.split()[-1].startswith("p01_"))
            log["symbols"][name+".project"] = public
            required = {"p01_sha256_hex"}
            if name.startswith("store"):
                required.update("p01_store_"+s for s in
                                "init submit_prepare submit_finalize cancel worker get_prepare get_finalize descriptors".split())
            elif name.startswith("observe"):
                required.update(["p01_digest_valid", "p01_private_io_status_get", "p01_private_result"])
            else:
                required.update(["p01_digest_valid", "p01_observer_validate", "p01_request_decode",
                                 "p01_request_encode", "p01_request_observation_pins"])
            optional = {"p01_sha256_init", "p01_sha256_update", "p01_sha256_final"}
            check(required <= set(public) <= required | optional, ("project symbols", name, public))

        log["compiler"] = run(["gcc", "--version"]).decode().splitlines()[0]
        log["python"] = run(["python3", "-V"]).decode().strip()
        expected = {}
        for flags in ([], ["-O"]):
            for key in ("coverage", "storage", "wire"):
                args = [] if key == "coverage" else [key]
                out = run(["python3", "-I", "-S", "-B", *flags, "check_roster.py", *args])
                check(out == expected.setdefault(key, out), ("Python comparison", key))
        rows = [s.split(b"\t") for s in expected["storage"].splitlines()]
        check(len(rows) == 261 and len({tuple(r[:4]) for r in rows}) == 261
              and all(len(r) == 10 for r in rows), "storage shape")
        wire = [s.split(b"\t") for s in expected["wire"].splitlines()]
        check(len(wire) == len({tuple(r[:2]) for r in wire}) == 21
              and all(len(r) == 9 for r in wire), "wire shape")
        log["outputPins"] = {k: pin(v) for k, v in expected.items()}
        check(json.loads(expected["coverage"])["smallSetCases"] == 4080, "coverage")

        for label, opts in (("opt", ["-O2"]), ("checked", CHECKED)):
            cc = ["gcc", *FLAGS, *opts]
            binaries = []
            for group, unit, prefix, ops in (("observe", "private_io", "model_", PRIVATE),
                                              ("store", "store", "sim_", STORE),
                                              ("wire", None, None, None)):
                exe = group+"_"+label
                if unit:
                    obj = exe+".o"
                    run(cc + ["-D"+op+"="+prefix+op for op in ops] + ["-c", unit+".c", "-o", obj])
                    symbols(obj, prefix, ops)
                    extra = [obj]
                else:
                    extra = ["request.c", "observer.c"]
                run(cc + [group+"_roster.c", "hash.c", *extra, "-Wl,--gc-sections", "-o", exe])
                symbols(exe)
                binaries.append(exe)
            env = [] if label == "opt" else ["env", "ASAN_OPTIONS=detect_leaks=0"]
            for _ in range(log["runsPerBuild"]):
                obs, store, wire_bytes = [run(env + ["./"+exe]) for exe in binaries]
                check(len(obs.splitlines()) == 51 and len(store.splitlines()) == 210 and
                      obs+store == expected["storage"], ("storage rows", label))
                check(wire_bytes == expected["wire"], ("wire rows", label))
        log["storage"] = dict(rows=len(rows), conflicts=sum(int(r[6]) for r in rows),
                              conflictsAfterCreation=sum(r[6] == b"1" and int(r[7]) > 0 for r in rows),
                              conflictsWithBytes=sum(r[6] == b"1" and int(r[9]) > 0 for r in rows))
        log["wire"] = dict(rows=len(wire), countRefusals=sum(r[6:8] == [b"0", b"0"] for r in wire),
                           stalePinRefusals=sum(r[8] == b"1" for r in wire))
    print(json.dumps(log, sort_keys=True, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 1 or not sys.platform.startswith("linux"):
        raise SystemExit("Web Linux only, repository root, no arguments")
    main()
