# Web Linux replay of the six-file store

Read the [review request](INDEPENDENT_REVIEW_REQUEST.md) first. Verify the seven [source inputs](SOURCE_HOST_EVIDENCE.json) against P before running. Primary extracted those seven Git blobs to their repository paths in a fresh Web Linux directory. H preserves them and adds [the reference table](STORE.tsv) and [run record](RUN.json). The following replay from a verified H checkout uses GCC with ASan and UBSan, GNU nm, Python 3.12 and temporary scratch. The recorded host was Linux x86_64, GCC 14.2.0 and Python 3.12.16.

~~~bash
set -euo pipefail
R=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_ATTEMPT_STORE_R01_2026-12-11
W="$R/checks"
tmp=$(mktemp -d)
timeout 90 python3 -I -S -B "$W/replay.py" > "$tmp/run.json"
timeout 20 python3 -I -S -B "$W/oracle.py" | cmp - "$R/STORE.tsv"
timeout 20 python3 -I -S -B "$W/oracle.py" bounds > "$tmp/bounds.json"
python3 -I -S -B - "$R" "$tmp" <<'PY'
from pathlib import Path
from hashlib import sha256
import json, sys
r, t = map(Path, sys.argv[1:])
old = json.loads((r / "RUN.json").read_bytes())
new = json.loads((t / "run.json").read_bytes())
for key in ("inputs", "table", "bounds", "cases", "complete", "prepareFailures",
            "finalFailures", "runsPerBuild", "leakDetection", "measuredDarwin"):
    assert new[key] == old[key], key
assert new["bounds"] == json.loads((t / "bounds.json").read_bytes())
assert len(new["commands"]) == 18
for a, b in zip(new["commands"], old["commands"], strict=True):
    assert a["argv"] == b["argv"] and a["exit"] == 0 and not a["stderr"]["bytes"]
table = (r / "STORE.tsv").read_bytes()
assert new["table"] == dict(bytes=len(table), sha256=sha256(table).hexdigest())
assert sum(c["stdout"] == new["table"] for c in new["commands"]) == 5
print("All four C runs match the 484-row Python table")
PY
~~~

## Design and evidence

[replay.py](checks/replay.py) takes no arguments. It copies six files into a temporary directory and checks each subprocess with stdin disconnected. The outer limit is 90 seconds. Inner limits are 60 seconds for GCC and 20 for other commands. All 18 inner commands exited normally with empty stderr. Recorded tool versions and symbol output hashes may vary on another host. Investigate those separately and keep every table comparison exact.

[store_model.c](checks/store_model.c) runs the real store worker synchronously with deterministic substitutes compiled into the unedited `store.c` translation unit for `getuid`, `open`, `openat`, `mkdirat`, `fstat`, `fstatat`, `write`, `fsync`, `close` and `nanosleep`. The sleep callback simulates publication through the public APIs. An injected clock returns 100 in preparation and 210 in finalization with a deadline of 1,000, except at specified cuts. No target is opened or supplied. The runner checks all ten undefined replacement names, absence of the original names and `fcntl` among undefined symbols, and the allowed public project symbols before execution. Inspect the source as well.

[oracle.py](checks/oracle.py) constructs synthetic records using ordered Python dictionaries, compact JSON, explicit little-endian event packing and SHA-256. It neither imports project code nor reads any generated data. It predicts a sequence of operations and guard samples, the effects surviving each stop, and the lengths and hash of each row's accumulated output. The C side hashes the actual bytes offered and accepted by the simulated writes. The final table digest field covers the concatenation of the six actual prefixes in fixed file order, with boundaries given by their length columns. This comparison digest exists only in the test. The C side separately verifies the live manifest hash on complete results and its absence on failures.

Both `-O2` and `-O1 -fsanitize=address,undefined -fno-sanitize-recover=all -no-pie` binaries ran twice. The checked runs disable leak detection. Each execution matched 484 rows including 39 complete stores, 214 preparation failures and 231 final-result failures. The last category includes idle exhaustion and cancellation even when no final submission ran.

| Case group | Count | Focus |
| --- | ---: | --- |
| `depth_1` through `depth_32` | 32 | All supported component counts after root |
| `operation_1` through `operation_138` | 138 | Refuse one operation on the reference Call path, using EINTR on close and EIO elsewhere |
| `guard_1` through `guard_281` | 281 | Reach the cutoff at each individual sample, including before and after operations and between stages |
| Named controls | 20 | Empty streams, full fault records, one-byte writes, collisions, no progress, cap edges, cancellation, refused submission, regression, idle limits, overlapping failures and partial text writes |
| `roster_0` through `roster_12` | 13 | Twelve identities in the last occupied slot and a clear control |

The headerless TSV columns are `name`, `stage`, `code`, `native_errno`, `operations`, `clock_samples`, `sleeps`, `created`, `durable`, `closed`, `unknown`, `unresolved`, `consumed`, `complete`, `peak`, `write_attempts`, six byte counts in attempt, stdout, stderr, events, receipt and manifest order, `total` and `sha256`. P or F selects the published result. Numeric fields are decimal. See `store.h` for code values. Created uses bit 0 for the directory and bits 1–6 for new files. Durable uses bits 0–5 for files. Closed, unknown and unresolved use descriptor slots as described in [accounting](ACCOUNTING.md). Peak counts simultaneously held model descriptors, excluding discarded uncertain numbers.

These checks exercise one sequential schedule and selected variations. They give no concurrency, leak, actual filesystem, durability, Darwin, target timing, installation, eligibility, prior custody or controller evidence. No release build, supervisor, live observer, provider, reader or Local action is part of the replay.
