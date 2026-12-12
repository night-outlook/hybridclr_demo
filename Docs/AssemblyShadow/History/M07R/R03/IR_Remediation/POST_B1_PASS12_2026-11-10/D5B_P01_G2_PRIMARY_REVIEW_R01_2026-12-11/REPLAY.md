# Automatic Primary review on Web Linux

Run from a verified demo checkout at the evidence publication H. Use the exact Git objects locally available to the Web reviewer. Git replacement objects and lazy fetching are disabled inside these checks. Missing history or a missing blob stops the check. The recorded environment used Python 3.12.16 on Linux x86_64.

~~~bash
set -euo pipefail
R=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_G2_PRIMARY_REVIEW_R01_2026-12-11
P=d5e360b24a7febc27a5e253e450092be66c69dca
test "$(git rev-parse HEAD^)" = "$P"
T=$(mktemp -d)
python3 -I -S -B "$R/checks/check_all.py" "$P" </dev/null >"$T/results" 2>"$T/err"
test ! -s "$T/err"
cmp "$T/results" "$R/RESULTS.json"
~~~

For later Primary work, use the same `check_all.py` command with the full committed revision under examination in place of P. The examined identity and associated stream digest will change. Inspect the new diff and run its focused tests separately. Only the retained baseline is checked. Changes to protected objects require investigating the difference and its actual impact before updating a baseline. The command does not approve new files or later operational claims.

- [check_all.py](checks/check_all.py) compares normal and optimized runs of the three checks. Each gets EOF on stdin, separate captured streams and a 180-second limit. Both must return 0 with identical output and empty stderr.
- [review.py](checks/review.py) accepts one full commit ID descended from or equal to B `528bfe6e1ece7629931275db7092d8c20e66cf93`. It reads committed objects. It compares the retained entries, including modes, at B and the examined commit. It checks the historical publications and recorded scope at B. A match says nothing about missing external records, the current working tree, other branches or later additions outside the protected entries.
- [test_review.py](checks/test_review.py) exercises the positive control and 72 rejection cases against in-memory variants. It checks decisions, authority, requirement counts, evidence, Git identity and preservation.
- [replay.py](checks/replay.py) runs a fixed list of Python programs from B, with isolated temporary inputs and a 30-second limit per invocation. Each output must equal its retained bytes. It checks the effects ledger, build comparison, custody comparison, eligibility comparison, store oracle and witness vectors. The R01 source remains applicable under the accepted R02 documentation and metadata corrections. Optimization follows the parent interpreter. No native compilation, target observation, Make invocation, actual installation check or operational run is included.

On failure, retain the failed command, revisions, path, exit, stderr and changed output in the current Web investigation. Diagnose and address routine issues within Primary. The [review policy and decision record](PRIMARY_REVIEW.md) identifies when independent assessment is warranted.
