# Reproduce the Web ledger

Read the [review request](INDEPENDENT_REVIEW_REQUEST.md) first. Use a verified Web source checkout. The two Python files and eight historical JSON inputs are bound by [source-host evidence](SOURCE_HOST_EVIDENCE.json) at P. H retains their bytes. Primary copied exactly those ten Git blobs to their repository paths in a fresh Web Linux temporary directory. No build tools or target inputs are needed for this ledger. The earlier attempt store acceptance has its own [separate replay](ATTEMPT_STORE_ACCEPTANCE.md).

From a checkout at H, run the following block. If working from a sparse checkout, extract the listed ten P blobs and three H outputs to their recorded paths first. No dependency installation, native build, operational arguments or external data source is involved.

~~~bash
set -euo pipefail
R=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_EFFECTS_LEDGER_R01_2026-12-11
W="$R/checks"
tmp=$(mktemp -d)
for flag in normal optimized
do
  options=(-I -S -B)
  if [ "$flag" = optimized ]; then options+=(-O); fi
  timeout 20 python3 "${options[@]}" "$W/ledger.py" > "$tmp/ledger-$flag.json"
  timeout 20 python3 "${options[@]}" "$W/check_ledger.py" > "$tmp/checks-$flag.json"
  timeout 20 python3 "${options[@]}" "$W/check_ledger.py" matrix > "$tmp/matrix-$flag.tsv"
  cmp "$tmp/ledger-$flag.json" "$R/LEDGER.json"
  cmp "$tmp/checks-$flag.json" "$R/CHECKS.json"
  cmp "$tmp/matrix-$flag.tsv" "$R/MATRIX.tsv"
done
~~~

The recorded environment used Python 3.12.16 on Linux x86_64. All six commands exited 0 with empty stderr. The normal and optimized output pairs matched byte for byte. Bounds checks remain active under `-O`. The wrappers above add timeouts and comparison files. The exact Python argument vectors, stream lengths and SHA-256 and Git identities are in the evidence.

## How to check the implementation

- [ledger.py](checks/ledger.py) reads a fixed list of previously committed Web records relative to its source directory. It checks the exact input set, type, size and SHA-256 before parsing. Digest agreement binds the reviewed bytes to this implementation. It cannot authenticate an installation or replace verification of the Git chain. Run only in verified source scratch.
- [check_ledger.py](checks/check_ledger.py) reconstructs each small example by appending anonymous file sizes, calculating format widths and counting individual loops. It compares the entire projection against the implementation. It does not read a saved report or test table to derive expected values. Both sources are Primary work.
- [MATRIX.tsv](MATRIX.tsv) has a header, LF line endings and 170 data rows × 33 decimal integer fields. The first three columns are O, Q and C. The next three include the fixed proposal. The next two cover incremental reservation and encoding only. Remaining columns are separate scope sums, ordered by name. See [field interpretation](LEDGER.md).
- [CHECKS.json](CHECKS.json) records table and report hashes. The grid is O = 0–4, Q = 0–16 and C = 0–1. It includes Q values beyond the twelve fixture IDs to keep fixture vocabulary separate from case count. There are also 16 roster checks and two near-limit positive arithmetic controls.
- The 76 expected refusals cover 42 input mutations (missing, truncated, extended, changed, wrong type, extra or swapped), 28 count errors (including a second Call and overflow) and six invalid roster arguments. One earlier reviewed record cannot silently substitute for another. The 64-entry capacity and required-ancestor cases are evaluated separately.

No target path is opened, no stable scope key is generated, and the reports carry no authorization. Earlier native evidence remains scoped to its own synthetic environments. This replay supplies no actual scheduling, storage, enforcement, retention or deployment evidence.
