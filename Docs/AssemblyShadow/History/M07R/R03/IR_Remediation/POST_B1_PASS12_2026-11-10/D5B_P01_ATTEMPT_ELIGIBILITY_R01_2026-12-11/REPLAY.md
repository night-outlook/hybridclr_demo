# Reproduce the Web eligibility comparison

From the verified demo evidence commit H on Web Linux, verify [the contract](PUBLICATION_CONTRACT.json) and [all inputs](SOURCE_HOST_EVIDENCE.json) first. H has sole parent P `82d9f51723461628d1595d58745e8358675ba2fe`. Primary copied the four source inputs from P into a fresh Web directory for each command. The three Python files and the historical synthetic store table are unchanged at H. The 19 context inputs were checked separately. The recorded interpreter was Python 3.12.16 on Linux x86_64.

~~~bash
set -euo pipefail
R=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_ATTEMPT_ELIGIBILITY_R01_2026-12-11
A=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_ATTEMPT_STORE_R01_2026-12-11
test "$(git rev-parse HEAD^)" = 82d9f51723461628d1595d58745e8358675ba2fe
work=$(mktemp -d)
for configuration in normal optimized
do
  flags=()
  if [[ $configuration == optimized ]]
  then
    flags=(-O)
  fi
  for output in ELIGIBILITY.json MATRIX.tsv
  do
    args=()
    if [[ $output == MATRIX.tsv ]]
    then
      args=(matrix)
    fi
    out="$work/$configuration-$output"
    mkdir -p "$out/$R/checks" "$out/$A"
    for p in "$R/checks/"{eligibility,history_cases,check_eligibility}.py "$A/STORE.tsv"
    do
      git --no-replace-objects --no-lazy-fetch show "HEAD^:$p" >"$out/$p"
    done
    (cd "$out" && timeout 30 python3 -I -S -B "${flags[@]}" "$R/checks/check_eligibility.py" "${args[@]}" </dev/null >result 2>err)
    test ! -s "$out/err"
    cmp "$out/result" "$R/$output"
  done
done
~~~

Require exit 0, empty stderr and identical bytes in both configurations. [ELIGIBILITY.json](ELIGIBILITY.json) is 674 bytes. [MATRIX.tsv](MATRIX.tsv) is 43,116 bytes. The seven tab-separated columns without a header give name, disposition, sorted unique issues separated by commas, first stop, attempt reports, consumption reports and reset claims. A dash denotes no issue or no stop. Names sort in ASCII order.

Expect 683 named cases including 484 store projections. There are 608 discrepancies, 57 refusals and 18 unadjudicated results. Separately, 9,330 histories cover lengths one through five over Link, UnusedClaim, Lost, PrepareFailed, Consumed and SubmissionUnknown. Of these, 9,268 contain a stop and 4,144 contain a later unused claim. A history is counted once even if several reset claims are present. No case authorizes action.

For a mismatch preserve the exact commit, tree, inputs, command, interpreter, exit, both streams and first different case or byte in the independent packet. Return the discrepancy to Primary. This replay uses no Make, native build, private state, live supervisor, reader or Local action.
