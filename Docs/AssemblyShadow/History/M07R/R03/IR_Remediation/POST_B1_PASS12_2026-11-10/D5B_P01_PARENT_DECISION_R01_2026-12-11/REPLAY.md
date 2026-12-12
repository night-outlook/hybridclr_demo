# Reproduce the parent decision checks on Web Linux

Use a verified demo checkout at evidence publication H with the required Git objects available. Verify the [contract](PUBLICATION_CONTRACT.json) and [source pins](SOURCE_HOST_EVIDENCE.json) first. Python 3.12.16 on Linux x86_64 produced the recorded outputs. This procedure runs only the Web comparison and the earlier Python baseline checks.

~~~bash
set -euo pipefail
D=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_PARENT_DECISION_R01_2026-12-11
W=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_OUTER_WITNESS_R01_2026-12-11/reference
R=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_G2_PRIMARY_REVIEW_R01_2026-12-11
P=c244edb68477973bba2ba07bfebb0750cc7f5591
B=ddc45967f979e5e2e7b5014d8f0aeb67188d059f
test "$(git rev-parse HEAD^)" = "$P"
test "$(git rev-parse HEAD^^)" = "$B"
T=$(mktemp -d)
for flag in normal optimized; do
  for form in summary matrix; do
    workspace="$T/$flag-$form"
    mkdir -p "$workspace/$D/checks" "$workspace/$W"
    for f in "$D/checks/closeout.py" "$D/checks/check_closeout.py" "$W/outer_witness.py" "$W/test_outer_witness.py"; do
      git --no-replace-objects --no-lazy-fetch cat-file blob "$P:$f" > "$workspace/$f"
      cmp "$workspace/$f" "$f"
    done
    options=()
    arguments=()
    target=CLOSEOUT.json
    if test "$flag" = optimized; then options=(-O); fi
    if test "$form" = matrix; then arguments=(matrix); target=MATRIX.tsv; fi
    (cd "$workspace" && timeout 30 python3 -I -S -B "${options[@]}" "$D/checks/check_closeout.py" "${arguments[@]}") </dev/null >"$workspace.out" 2>"$workspace.err"
    test ! -s "$workspace.err"
    cmp "$workspace.out" "$D/$target"
  done
done
for ref in "$B" "$P"; do
  python3 -I -S -B "$R/checks/check_all.py" "$ref" </dev/null >"$T/$ref" 2>"$T/$ref.err"
  test ! -s "$T/$ref.err"
done
echo "053345d6eb92038a0a427a5d5bfd7f4bce4a511c9913a440639c0a4bdf49a715  $T/$B" | sha256sum -c -
cmp "$T/$P" "$D/PRIMARY_RESULTS.json"
sha256sum "$D/CLOSEOUT.json" "$D/MATRIX.tsv" "$T/$P"
~~~

**Expected results.** Each invocation returns 0 with empty stderr. [Summary](CLOSEOUT.json) and [matrix](MATRIX.tsv) match byte for byte with and without optimization. The tab-separated matrix contains a unique case name, classification and sorted labels. It has 4,062 rows, of which 1,608 are refused, 2,445 have discrepancies and 9 have no listed issue. The last nine include three controls per mode. All remain unadjudicated. No real records or retry.

- Per mode the tests vary all 729 assignments of success, failure or unknown to six steps and all 512 proper truncations of the two frames. This enumeration covers the listed dimensions separately. It does not exhaust combinations of every field or real process schedules.
- Compare `control` with `disk`, `lost-response`, `failure/FileClose` and `cutoff/0` through `cutoff/5`. The snapshot stays identical. The matrix tracks the missing live evidence, uncertainty, failure or expiry. In `limit/199`, `limit/200` and `limit/201` even both journal values remain unchanged.
- Other checks vary binding, subject, wait, file, step order, clock, masks, response and live evidence. `witness-zero` requires both ClockRegression and Snapshot.ElapsedLimit. The initial test expectation omitted the second issue. Primary corrected the expectation before publishing P.
- The [retained checks](../D5B_P01_G2_PRIMARY_REVIEW_R01_2026-12-11/REPLAY.md) at B and P compare 11 earlier publications, 44 objects, 72 negative cases and 11 outputs across six suites. The [P results](PRIMARY_RESULTS.json) retain the historical baseline identity. Only the examined commit, its tree and the corresponding output digest change from B. The new [preservation list](PRESERVATION.json) adds the earlier Primary packet as a 45th protected object.

Keep any failing command, revision, exit, outputs and differing bytes for diagnosis on Web. These checks provide no target build, host observation, empirical wait or storage validation.
