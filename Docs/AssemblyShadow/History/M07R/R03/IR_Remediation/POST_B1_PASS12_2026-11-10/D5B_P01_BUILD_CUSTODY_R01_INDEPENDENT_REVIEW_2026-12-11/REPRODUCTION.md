# Reproduce the independent custody review

Use a disposable Web Linux workspace containing this review directory and a Git object database for the [reviewed history](IDENTITIES.json). The reference run used Python 3.12.16 on Linux x86_64 and Git 2.56.1. Have the objects present before starting, including the G1 release, the earlier comparison history, B, P, H and the pinned input blobs. The checks disable lazy fetching. Read [review.py](checks/review.py), [challenge.py](checks/challenge.py) and the six imported or executed project Python sources first. No target activity is part of reproduction.

## Reproduce CUST-IR-01

From the repository root, the following Git reads distinguish the two publications. Read the raw parent fields even if the history is shallow.

~~~sh
D=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_BUILD_CUSTODY_R01_2026-12-11
H=2839d9eddf2ca0c7001dc64e7ec07583fa67b23a
P=e12b8335fa3c83114f58f8c66b4680018bd301e3
B=6bb7ce1e65a25581c5635627d070aa7f1d5b6fe0
R=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_BUILD_COMPARISON_R02_2026-12-11
git --no-replace-objects --no-lazy-fetch show "$H:$D/REMOTE_STATE.json" | sed -n '102p'
git --no-replace-objects --no-lazy-fetch show "$H:$D/PUBLICATION_CONTRACT.json" | sed -n '21p;127p'
git --no-replace-objects --no-lazy-fetch show "$B:$R/REMOTE_STATE.json" | grep publicationIdentity
for rev in "$H" "$P" "$B" a02b5c45cef4e29458eb5cf75315ab2dcf6aaf4c
do
    git --no-replace-objects --no-lazy-fetch cat-file commit "$rev" | sed -n '/^$/q; /^tree /p; /^parent /p'
done
~~~

The two publicationIdentity values in the remote records match. Both refer to correction C and parent B. The contract and Git instead identify the custody evidence H with parent P. See `publicationCheck` and `lineage` in [IDENTITIES.json](IDENTITIES.json) for the exact strings, trees and sole parents. The first command in the next section verifies that the discrepancy can be reproduced. Its successful exit confirms the historical mismatch.

## Reproduce every review output

Use the repository root on Web. The standard streams below go to a new scratch directory. Leave the published review and source files untouched.

~~~bash
set -euo pipefail
export GIT_NO_LAZY_FETCH=1
R=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_BUILD_CUSTODY_R01_INDEPENDENT_REVIEW_2026-12-11
T=$(mktemp -d)
python3 -I -S -B "$R/checks/review.py" </dev/null >"$T/identities" 2>"$T/e1"
python3 -I -S -B "$R/checks/review.py" replay </dev/null >"$T/replay" 2>"$T/e2"
python3 -I -S -B "$R/checks/review.py" challenge </dev/null >"$T/challenge" 2>"$T/e3"
python3 -I -S -B "$R/checks/review.py" matrix </dev/null >"$T/matrix" 2>"$T/e4"
for stream in "$T"/e[1-4]
do
    test ! -s "$stream"
done
cmp "$T/identities" "$R/IDENTITIES.json"
cmp "$T/replay" "$R/raw/replay.json"
cmp "$T/challenge" "$R/raw/challenge.json"
cmp "$T/matrix" "$R/raw/additional.tsv"
~~~

All four commands should exit 0 with empty stderr. The platform and interpreter strings are included in the two run records. Each command checks the replay inputs using B, P and H. The default mode verifies the publication, previous review and preservation. The replay mode runs [Primary’s four commands](../D5B_P01_BUILD_CUSTODY_R01_2026-12-11/REPLAY.md) from 35 P blobs with 30 seconds per process. The two challenge modes each run the same independent summary and matrix in normal and optimized Python. Each child has the 35 inputs plus the independent probe and a 60-second limit. All children have private temporary directories, EOF stdin and separate stdout and stderr. The duplicate run emits the [supplemental matrix](raw/additional.tsv) separately. Count the cases once.

The independent probe imports the accepted synthetic build fixture and the custody and interval modules. It derives the original table without using the submitted scenario driver or H outputs. The parent compares its reconstructed lengths and SHA-256 values with H. The matrix columns are case, disposition, refusal reason, earliest issue, subject gaps and sorted stops. The [challenge record](raw/challenge.json) includes category counts, selected full reports, a digest of all complete supplemental results and the child stream pins. The [index](INDEPENDENT_EVIDENCE.json) binds each review artifact except itself. Verify the containing commit externally as a single child of H with only the indexed additions.
