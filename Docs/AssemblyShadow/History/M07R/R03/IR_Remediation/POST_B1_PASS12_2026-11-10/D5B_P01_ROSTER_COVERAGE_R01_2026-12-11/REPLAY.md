# Reproduce the Web roster checks

Read the [request](INDEPENDENT_REVIEW_REQUEST.md) first. Use a verified Linux Web checkout at publication H. Its parent P is `094c4165055c2173d8ebc896ef9085e92449acbb`. The [evidence](SOURCE_HOST_EVIDENCE.json) lists 20 replay inputs at P and eight source or decision references for inspection. Verify their pins at P and H, including the replay wrapper itself, before running the checks.

Primary extracted only the 20 inputs from P to their repository paths in new scratch. From a checkout at H with those inputs and the four saved outputs present, run this block at the repository root. No command takes a target path, user input, real identity set or operational request.

~~~bash
set -euo pipefail
R=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_ROSTER_COVERAGE_R01_2026-12-11
T=$(mktemp -d)
timeout 150 python3 -I -S -B "$R/checks/replay.py" > "$T/RUN.json"
timeout 20 python3 -I -S -B "$R/checks/check_roster.py" > "$T/COVERAGE.json"
timeout 20 python3 -I -S -B "$R/checks/check_roster.py" storage > "$T/STORAGE.tsv"
timeout 20 python3 -I -S -B "$R/checks/check_roster.py" wire > "$T/WIRE.tsv"
for f in RUN.json COVERAGE.json STORAGE.tsv WIRE.tsv
do
  cmp "$T/$f" "$R/$f"
done
~~~

[RUN.json](RUN.json) contains 46 inner commands with exact arguments, timeouts, exits, both stream hashes, compiler and Python labels, symbol lists and input hashes. The [wrapper](checks/replay.py) copies 19 inputs into an isolated temporary build directory. It compares normal and optimized Python results, then compiles three fixtures with GCC 14.2.0 at -O2 and -O1 with AddressSanitizer and UndefinedBehaviorSanitizer. Leak detection is disabled. It checks substitution symbols on the storage objects and linked project symbols before running the three programs twice per build. All commands exited 0 with empty stderr on Linux x86_64 with Python 3.12.16. Toolchain-dependent symbol and command records can differ elsewhere. Account for any such difference separately and require exact table and example bytes.

- [STORAGE.tsv](STORAGE.tsv) is the 51 Observe rows followed by the 210 Qualify and Call rows. The ten tab-separated columns are mode, depth after root, case, matching slot (−1 for controls), supplied count, distinct pair count, disjointness failure, created entries, consumed flag (constant zero for Observe, where it is inapplicable) and payload bytes. No header. LF after every row. Depths are 2, 4 and 32. Each exact match appears in slots 0, 31 and 63. The interior case uses half the depth. File indices follow the six-file order in the [G2 proposal](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10/EFFECTS.md). Observe has one result at index zero.
- [WIRE.tsv](WIRE.tsv) has 21 rows with mode, case, count, distinct count, attempted roster width, attempted full request width, encode success, decode success and original digest refused (−1 if untested). Same delimiters. The over-count row measures a deliberately constructed 1,044-byte field. It has no valid encoded width. The Python report uses null for that situation. The synthetic zero-entry baselines are 4,419, 1,096 and 1,144 bytes in Observe, Qualify and Call. Each additional pair costs 16 bytes. The Observe profile and plan contribute 3,531 bytes in this example.
- [COVERAGE.json](COVERAGE.json) gives worked examples and test totals. See [model semantics](COVERAGE.md) and [test calculations](checks/check_roster.py). The Python checks derive rows without consulting stored outputs. The C cases include [request representation](checks/wire_roster.c), [Observe output](checks/observe_roster.c) and [attempt preparation](checks/store_roster.c). The fixed payload lengths refer to the chosen fixtures only. Successful preparation is followed by simulated cancellation. No result here adjudicates a receipt.

The separate [ledger acceptance](LEDGER_ACCEPTANCE.md) used the prior [review replay](../D5B_P01_EFFECTS_LEDGER_R01_INDEPENDENT_REVIEW_2026-12-11/REPRODUCTION.md), which requires the earlier Git objects. The roster fixtures require no previous executable, release build, live filesystem test, observer run, supervisor launch or reader.
