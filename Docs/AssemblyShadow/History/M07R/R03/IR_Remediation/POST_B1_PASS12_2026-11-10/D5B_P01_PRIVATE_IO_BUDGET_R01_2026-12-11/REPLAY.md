# Reproduce the Web source tests

**D5B-P01-PRIVATE-IO-BUDGET-R01** · Linux x86_64 · GCC 14.2 · Python 3.12.16

Use an isolated Web Linux source workspace only. Read the [review request](INDEPENDENT_REVIEW_REQUEST.md) first. Verify the 15 [input pins](SOURCE_HOST_EVIDENCE.json) against P, and the six separate context pins for inspection. P is the sole parent of H. H adds the comparison files and leaves all inputs unchanged. Primary used a fresh directory containing just those 15 Git blobs in their repository locations. A clean verified H tree also supplies those bytes and allows the following comparisons directly from the repository root. The commands use temporary build files, GCC with ASan and UBSan, GNU nm, timeout, cmp and Python's standard library.

~~~bash
set -euo pipefail
R=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_PRIVATE_IO_BUDGET_R01_2026-12-11
W="$R/checks"
tmp=$(mktemp -d)
timeout 90 python3 -I -S -B "$W/replay.py" > "$tmp/run.json"
python3 -I -S -B "$W/expected.py" | cmp - "$R/OPERATIONS.tsv"
python3 -I -S -B "$W/expected.py" bounds > "$tmp/bounds.tsv"
python3 -I -S -B - "$R" "$tmp" <<'PY'
from pathlib import Path
from hashlib import sha256
import json, sys
r, t = map(Path, sys.argv[1:])
old = json.loads((r / "RUN.json").read_bytes())
new = json.loads((t / "run.json").read_bytes())
for key in ("inputs", "bounds", "expectedRows", "wireRows", "caseCount",
            "successfulHelperReturns", "expectedFailureReturns", "runsPerBuild", "leakDetection"):
    assert new[key] == old[key], key
assert new["bounds"] == {k: int(v) for k, v in
    (line.split("\t") for line in (t / "bounds.tsv").read_text().splitlines())}
assert len(new["commands"]) == 28
for c, p in zip(new["commands"], old["commands"], strict=True):
    assert c["argv"] == p["argv"] and c["exit"] == 0 and c["stderr"]["bytes"] == 0
for name, hits in (("OPERATIONS.tsv", 5), ("WIRE_LENGTHS.tsv", 4)):
    b = (r / name).read_bytes()
    pin = dict(bytes=len(b), sha256=sha256(b).hexdigest())
    assert sum(c["stdout"] == pin for c in new["commands"]) == hits
assert new["wireRows"].encode() == (r / "WIRE_LENGTHS.tsv").read_bytes()
print("Matched 136 operation rows and six wire lengths in all four runs")
PY
~~~

[RUN.json](RUN.json) records command vectors, timeouts, exits, stream sizes and SHA-256 values, compiler and interpreter strings, symbol lists, input hashes, bounds and small wire output. The runner uses 60 seconds per GCC invocation and 20 per other subprocess within the outer 90-second limit. All 28 exited normally with empty stderr. Tool versions, addresses and compiler runtime symbols can affect diagnostic hashes. Account for differences separately. Keep the row comparisons exact.

## How the tests work

1. [replay.py](checks/replay.py) copies just the listed inputs into temporary scratch, builds at `-O2` and `-O1 -fsanitize=address,undefined -fno-sanitize-recover=all -no-pie` and runs both test binaries twice per build. Checked runs set `ASAN_OPTIONS=detect_leaks=0`. There is no leak coverage.
2. [io_cases.c](checks/io_cases.c) supplies deterministic results for 11 calls substituted at compile time in the unedited `private_io.c` translation unit only. The runner uses `nm` before execution to check all eleven replacements, absence of the original operation names among undefined symbols and a narrow list of global project symbols in each executable. An early trial expected separate SHA init and update definitions. GCC optimized those away. The submitted check allows three internal SHA helpers to disappear and requires the public entry points exercised by each probe. The symbol check is a cross-check alongside source inspection.
3. [expected.py](checks/expected.py) computes [OPERATIONS.tsv](OPERATIONS.tsv) from formulas without importing the C model, project or captured rows. Four C outputs matched the Python bytes. Per run 82 helper successes and 54 intentional helper failures matched. There are 36 directed cases, 66 depth cases (both helpers at 1–33) and 34 uncertain closes (each slot at full depth). Directed cases cover refusal bytes, final EOF, repeated retries, interrupted polls, partial work, guard cuts, exhausted writes, excessive depth and known versus uncertain closes. The code checks additional status consistency in memory.
4. [wire_cases.c](checks/wire_cases.c) reuses the synthetic G1 request fixture with its test main renamed. It links the request codec, hashing and observer validation using section garbage collection. [WIRE_LENGTHS.tsv](WIRE_LENGTHS.tsv) records six names and decimal byte lengths. The built-in Observe fixture uses 4,419 bytes. Changing twelve component declarations gives 3,600, then one forbidden identity gives 3,616. The wide common Observe case gives 9,712. Wide Call and Qualify give 6,245 and 10,404. No maximum Observe profile is claimed. Independently check the [formulas](BUDGET.md) since matching examples alone cannot prove the bounds.

Both TSV files are headerless with LF endings. The operation columns in order are `case`, `rc`, `reason`, `failed_operation`, `operations`, `reads`, `polls`, `writes`, `syncs`, `acquired_bytes`, `written_bytes`, `returned_pipe_length`, `closed_count`, `open_slots`, `close_unknown_slots`, `guard_calls`, `guard_before_failed`, `guard_after_failed`. Numeric fields use decimal. Interpret reason and operation codes using `private_io.h`. The two slot masks use bit 33 for the object or pipe and bits 0–32 for directories.

Only the Linux test paths were exercised. Darwin full sync is a source calculation. No release build, supervisor, live observer, controller, store, reader or target I/O ran. Synthetic outcomes establish neither kernel behavior nor live timing, durability or operational authority. No Local or Mac action.
