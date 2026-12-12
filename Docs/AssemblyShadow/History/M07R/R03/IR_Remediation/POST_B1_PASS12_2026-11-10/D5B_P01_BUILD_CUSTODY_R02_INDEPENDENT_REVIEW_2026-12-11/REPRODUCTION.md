# Reproduce the CUST-IR-01 adjudication

Run on Web Linux from the review repository root with the original Git objects already present. This review used Python 3.12.16 on Linux x86_64 and Git 2.56.1. The historical run includes the interpreter and platform strings in its output. Use the same versions for byte comparison. The verifier uses Git with replacement objects and lazy fetching disabled. It reads the immutable B, P, H, R and M objects plus the earlier objects required by the [R01 verifier](../D5B_P01_BUILD_CUSTODY_R01_INDEPENDENT_REVIEW_2026-12-11/REPRODUCTION.md).

Read [review.py](checks/review.py) and the [historical checks](../D5B_P01_BUILD_CUSTODY_R01_INDEPENDENT_REVIEW_2026-12-11/checks) first. The test material is synthetic. No Make, compilation, deployment or target operation is involved.

~~~bash
set -euo pipefail
export GIT_NO_LAZY_FETCH=1 GIT_NO_REPLACE_OBJECTS=1
V=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_BUILD_CUSTODY_R02_INDEPENDENT_REVIEW_2026-12-11
T=$(mktemp -d)
python3 -I -S -B "$V/checks/review.py" </dev/null >"$T/identity" 2>"$T/e1"
python3 -I -S -B "$V/checks/review.py" replay </dev/null >"$T/replay" 2>"$T/e2"
test ! -s "$T/e1"
test ! -s "$T/e2"
cmp "$T/identity" "$V/IDENTITIES.json"
cmp "$T/replay" "$V/raw/replay.json"
~~~

Both commands should exit zero with empty stderr. The first verifies the Git object hashes and raw headers, exact path deltas, both contracts, one-field correction and reversal, protected objects and inherited fields. The unchanged positive control must pass. All nine reported variant classes and seven further negative controls must fail the independent comparison. See [IDENTITIES.json](IDENTITIES.json).

The second command extracts the two original review programs from R into a new directory for each of four invocations. It invokes `python3 -I -S -B` on R’s `checks/review.py` with no argument, then `replay`, `challenge` and `matrix`. Their respective time limits are 120, 200, 360 and 360 seconds. Each receives EOF on stdin. The [replay record](raw/replay.json) includes complete argument lists, exit status, output lengths, SHA-256 values and Git blob IDs for each stream. The verifier compares stdout to the corresponding R blob directly.

The historical check must still report `matchesCustodyPublication=false` and `contractMatchesGit=true` for H. The independent R02 identity check separately requires the corrected line, the pinned copy and M’s actual parent. Verify the [index](INDEPENDENT_EVIDENCE.json) by comparing its full Git blob IDs and SHA-256 values with the listed files. The containing Git tree binds the index. The independent publication must have sole parent M and add only the indexed packet.
