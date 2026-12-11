"""Rebuild the isolated store test from the repository root on Web Linux."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

G1 = Path("Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1")
HERE = Path(__file__).resolve().parent
OPS = "getuid open openat mkdirat fstat fstatat write fsync close nanosleep".split()
FLAGS = ("-std=c11 -D_POSIX_C_SOURCE=200809L -D_DEFAULT_SOURCE -Wall -Wextra -Werror "
         "-pedantic -ffunction-sections -fdata-sections -I .").split()
CHECKED = ("-O1 -fno-omit-frame-pointer -fsanitize=address,undefined "
           "-fno-sanitize-recover=all -no-pie").split()


def check(ok, detail):
    if not ok:
        raise RuntimeError(detail)


def pin(data):
    return dict(bytes=len(data), sha256=sha256(data).hexdigest())


def main():
    result = dict(inputs={}, commands=[], symbols={}, runsPerBuild=2, leakDetection=False,
                  measuredDarwin=False)
    with TemporaryDirectory() as td:
        for name in ("store.c", "store.h", "hash.c", "hash.h", "store_model.c", "oracle.py"):
            b = ((HERE if name in ("store_model.c", "oracle.py") else G1) / name).read_bytes()
            Path(td, name).write_bytes(b)
            result["inputs"][name] = pin(b)

        def run(args):
            limit = 60 if args[0] == "gcc" else 20
            p = subprocess.run(args, cwd=td, capture_output=True, timeout=limit, stdin=subprocess.DEVNULL)
            result["commands"].append(dict(argv=args, timeout=limit, exit=p.returncode,
                                           stdout=pin(p.stdout), stderr=pin(p.stderr)))
            check(p.returncode == 0 and not p.stderr, (args, p.returncode, p.stderr[:1500]))
            return p.stdout

        def symbols(path):
            names = sorted(line.split()[-1].split("@")[0] for line in
                           run(["nm", "-u", path]).decode("ascii").splitlines())
            check(not set(names).intersection(OPS + ["fcntl"]), ("unsubstituted", names))
            result["symbols"][path] = names
            if path.endswith(".o"):
                check({n for n in names if n.startswith("sim_")} ==
                      {"sim_" + n for n in OPS}, ("substitutions", names))
            else:
                public = sorted(line.split()[-1] for line in
                                run(["nm", "-g", "--defined-only", path]).decode("ascii").splitlines()
                                if line.split()[-1].startswith("p01_"))
                required = {"p01_store_" + name for name in
                            "init submit_prepare submit_finalize cancel worker get_prepare get_finalize descriptors".split()}
                required.add("p01_sha256_hex")
                optional = {"p01_sha256_init", "p01_sha256_update", "p01_sha256_final"}
                check(required <= set(public) <= required | optional, ("entry points", public))
                result["symbols"][path + ".project"] = public

        result["compiler"] = run(["gcc", "--version"]).decode().splitlines()[0]
        result["python"] = run(["python3", "-V"]).decode().strip()
        oracle = ["python3", "-I", "-S", "-B", "oracle.py"]
        expected = run(oracle)
        result["bounds"] = json.loads(run(oracle + ["bounds"]))
        rows = [line.split("\t") for line in expected.decode("ascii").splitlines()]
        check(len(rows) == len({row[0] for row in rows}) == 484, "row count")
        check(all(len(row) == 24 for row in rows), "width")
        result["table"] = pin(expected)
        result["cases"] = len(rows)
        result["complete"] = sum(r[2] == "0" for r in rows)
        result["prepareFailures"] = sum(r[1] == "P" for r in rows)
        result["finalFailures"] = sum(r[1] == "F" and r[2] != "0" for r in rows)
        for label, options in (("opt", ["-O2"]), ("checked", CHECKED)):
            cc = ["gcc", *FLAGS, *options]
            obj, exe = label + ".o", "cases_" + label
            run(cc + ["-D" + op + "=sim_" + op for op in OPS] + ["-c", "store.c", "-o", obj])
            symbols(obj)
            run(cc + ["store_model.c", "hash.c", obj, "-Wl,--gc-sections", "-o", exe])
            symbols(exe)
            prefix = [] if label == "opt" else ["env", "ASAN_OPTIONS=detect_leaks=0"]
            for _ in range(result["runsPerBuild"]):
                observed = run(prefix + ["./" + exe])
                if observed != expected:
                    for i, (a, b) in enumerate(zip(observed.splitlines(), expected.splitlines())):
                        check(a == b, (label, i, a, b))
                    raise RuntimeError("table length or formatting differs")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    if not sys.platform.startswith("linux") or len(sys.argv) != 1:
        raise SystemExit("Web Linux only, repository root, no arguments")
    main()
