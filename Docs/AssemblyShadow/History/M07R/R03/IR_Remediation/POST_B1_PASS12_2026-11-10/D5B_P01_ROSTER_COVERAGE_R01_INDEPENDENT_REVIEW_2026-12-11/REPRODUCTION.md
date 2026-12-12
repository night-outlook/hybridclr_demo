# Reproduce the independent roster review

Use a disposable Web Linux x86-64 checkout containing this return and the B, P and H objects with history through the prior effects ledger base. Only the four scripts and evidence in this packet come from the review checkout. Repository sources for execution are read by immutable P identity. The [identity record](IDENTITIES.json) binds the source inputs, static references, all changed paths and both entry-point prefixes. The [index](INDEPENDENT_EVIDENCE.json) pins every other review artifact. Resolve the index itself from the externally verified return tree.

The recorded environment used Python 3.12.16, GCC 14.2.0, GNU nm and the address and undefined behavior sanitizer runtimes. Tool versions and import lists affect the exact logs. The replay deliberately requires the recorded bytes. From the repository root on that Web host, run the following checks with no target arguments.

~~~bash
set -euo pipefail
R=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_ROSTER_COVERAGE_R01_INDEPENDENT_REVIEW_2026-12-11
T=$(mktemp -d)
timeout 90 python3 -I -S -B "$R/checks/identities.py" > "$T/IDENTITIES.json"
cmp "$T/IDENTITIES.json" "$R/IDENTITIES.json"
timeout 230 python3 -I -S -B "$R/checks/replay.py" > "$T/replay.json"
timeout 80 python3 -I -S -B "$R/checks/replay.py" independent > "$T/comparison.json"
timeout 150 python3 -I -S -B "$R/checks/replay.py" native > "$T/native.json"
for name in replay comparison native
do
    cmp "$T/$name.json" "$R/raw/$name.json"
done
~~~

## Evidence and interpretation

1. [Identity checks](checks/identities.py) verify the submission contract, earlier ledger return and recorded stream hashes, protected Git objects, retained state and open registers. They read Git objects without rerunning older suites. The recorded handoff heads and retained transport proof describe the pre-publication snapshot. The immutable review scripts do not query or update live branches.
2. [Submitted replay](raw/replay.json) retains the four outer commands and the complete decoded inner log. The [runner](checks/replay.py) stages only 20 checked inputs in a fresh directory. The submitted wrapper uses 19 inputs in its own disposable build directory. Each of the four stdout streams must equal its H blob byte for byte. Each executable stream is also checked against the applicable part of the table. Indices in the log start at zero. Each native configuration runs twice. The checked build uses ASan and UBSan with leak detection disabled.
3. [Independent Python comparison](raw/comparison.json) uses only P’s roster.py and [challenge.py](checks/challenge.py). It receives no saved output or Primary test generator. It packs ordered pairs, checks list membership, computes unions using bit positions, and derives the exact JSON and two TSV lengths and SHA-256 values. The runner compares them with H. Normal and optimized Python must return identical bytes. The additional trials compare all result fields. A digest binds the full series, with selected individual results retained. The 121 original invalid cases are counted from the submitted loop structure and executed by the submitted replay. The 136 supplemental refusals are separately exercised.
4. [Independent native comparison](raw/native.json) uses eleven files from P and [extra.c](checks/extra.c). Only the operation-substituted units are linked with the corresponding memory model and hash code. The runner checks undefined symbols before execution. It computes the expected table from the stopping phase and descriptor layout. Both repetitions in both builds must match the retained table byte for byte. The checked configuration again disables leak detection.

## Additional native table

The nine TSV columns in `matchingTSV` are mode, component depth after root, case number, result, creation mask, open or unresolved descriptor mask, payload bytes, consumed flag and cancellation result present. A dash indicates an inapplicable field. Observe has a single creation bit, directory slots starting at zero and result slot 33. For attempts, creation bit zero is the directory and bits 1 through 6 follow file order. Descriptor bit zero names the held parent and bits 1 through 7 name those seven new entries. A count failure precedes prepare submission or output traversal. There is no prepare result to consume on that path.

| Case | Supplied entries and expected ordering |
| --- | --- |
| 0 | High-bit differences in device or inode only, with wide filler pairs. The control completes Observe or reaches successful prepare and simulated cancellation. |
| 1 | Count 65 with a root hit in the defined array. Argument checks refuse before any model operation. |
| 2 | Last object in slot 0, parent in 31 and root in 63. Root stops traversal. |
| 3 | Last object in slot 0 and parent in 31. Parent stops traversal. |
| 4 | Only the last creation matches. |
| 5 | All 64 slots name the last creation. |
| 6 | Attempt only. The directory in slot 63 precedes file 5 in slot 0. |
| 7 | Attempt only. File 2 in slot 63 precedes file 5 in slot 0. |

The root-only Observe cases use a synthetic directory with the assumed identity, UID and mode. They say nothing about a real root. Direct storage argument failures are separate from the complete over-count wire cases in the submitted replay. No finalization job, external witness, live target, operational executable or reader is involved.
