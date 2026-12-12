"""One Web command for the Primary baseline checks. Use verified source files."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys


def execute(pair):
    script, flags = pair
    cmd = [sys.executable, "-I", "-S", "-B", *flags, Path(__file__).with_name(script)]
    if script == "review.py":
        cmd.append(sys.argv[1])
    p = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, timeout=180)
    if p.returncode or p.stderr:
        sys.stderr.buffer.write(p.stderr)
        raise RuntimeError(f"{script} {flags} exited {p.returncode}")
    return p.stdout


def main():
    if len(sys.argv) != 2 or not re.fullmatch("[0-9a-f]{40}", sys.argv[1]):
        raise SystemExit("Supply one full committed demo revision.")
    results = {}
    streams = {}
    with ThreadPoolExecutor(max_workers=2) as pool:
        for name in ("review.py", "test_review.py", "replay.py"):
            normal, optimized = pool.map(execute, [(name, []), (name, ["-O"])])
            if normal != optimized:
                raise ValueError("configuration mismatch " + name)
            results[name] = json.loads(normal)
            streams[name] = dict(bytes=len(normal), sha256=sha256(normal).hexdigest())
    audit, replay = results["review.py"], results["replay.py"]
    if audit["baseline"] != replay["baseCommit"] or audit["examined"] != sys.argv[1]:
        raise ValueError("inconsistent subjects")
    report = dict(configurations=["normal", "optimized"], exit=0, stderrBytes=0,
                  matchedStreams=streams, results=results, operationalAuthority=False)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
