# Reproducing the PE-02 source comparison

Test source P is `78069e0816c8cea330dde571bdbbd7308379d068`, tree `4403914feece5ab3485c457c6913e115b7702f1c`. P adds only [native.c](probe/native.c) and [generic.py](probe/generic.py) to the [accepted base](../D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_PRIMARY_ACCEPTANCE_2026-12-10/PRIMARY_ACCEPTANCE.md). The evidence publication is P's direct child. [REPLAY.json](REPLAY.json) gives the 13 Git inputs, exact commands, timeouts, results, output pins and linked symbols. Tests ran in fresh Linux x86-64 scratch populated from P with those files only.

| Source-host check | Result for each run |
| --- | --- |
| Existing generic suite | 101 tests passed, one run. This counts test methods, including the previously documented duplicate body. |
| Existing request-observation test | 21 checks, no failures, one run |
| Generic paired cases | 15/15 expected, 10 structurally consistent and 5 refused. Two identical outputs. |
| Native, GCC 14.2 optimized and instrumented | 47/47 expected in each of two runs per build. All four outputs match. Raw validation returned OK 12 times per run. Preparation refused 37 cases and 10 round-tripped exactly. |
| Shared comparison | 15/15 pairs agree on all projected facts. Three succeed on both sides, seven only on generic, one only on native and four on neither. |

One preliminary instrumented execution exited 1 when LeakSanitizer reported a fatal error with a ptrace incompatibility hint. The retained instrumented runs used AddressSanitizer and UndefinedBehaviorSanitizer with leak detection disabled. No leak coverage claimed. Compiler, symbol and test diagnostics can vary across hosts. Compare case rows, exit conditions and scope, allowing for elapsed times and tool versions.

## What the checks exercise

- `probe/native.c` includes the exact existing request fixture with its main renamed. The paired variant uses NativeImage for all components. The other 32 cases use the original built-in graph as a starting point. External-comparison scope exercises the literal path rule on **data**. No runtime observation takes place. Even the dummy scope and authorization fields are fixture values.
- Raw `p01_observer_validate` tests pin syntax and equality against placeholders. `p01_request_observation_pins` separately computes the synthetic body pins and applies request validation. Only successful preparation proceeds to encode, decode with the hash of those bytes, then re-encode and compare every byte. This is internal consistency. No external authenticity is implied. No serialized request is retained.
- In [native.tsv](native.tsv), fields are case, common SHA-256 or `-`, observed raw enum suffix checked against the expected enum, preparation/round-trip outcome and encoded length (zero denotes refusal at preparation). The two raw successes that cannot enter the request are `host_path` (source-host scope) and `below_envelope` (one byte below the raw result structure plus 1,024). No claim about the Mac ABI follows.
- The original three-byte, three-ancestor fixture needs 4 acquired bytes, 22 metadata calls, 2 reads and 32 filesystem calls at these minima. Increasing only the read allowance to 3 requires 33 filesystem calls. Fifteen 1,048,576-byte files and one 1,048,560-byte file plus 16 probes sum to 16,777,216 bytes. One extra byte fails. These are declared costs. No actual file bytes were acquired.
- `probe/generic.py` reuses the pinned test module's helper data and defines explicit operations for the paired fixtures. It checks complete returned dictionaries, including every denial and count, via the public `validate_candidate_plan`. [generic.tsv](generic.tsv) gives case, common SHA-256, result or refusal reason, and exact synthetic JSON profile and plan SHA-256 values.
- Both projections use ASCII with LF after each line. The four reader pins appear in source, launch, literal and canonical-argv order. Ancestors use `A path`, ordinary native files `F path length digest` and components `C role name object root [dependency indices]` in declaration order. Roles use 1–4 in Launcher, Interpreter, Startup, PythonModule order. Object and dependency indices are zero-based. These fixtures have no separators in their identifiers. This is a test comparison of shared fields only. It excludes native policies, dispatch flags, selections, provider/evidence references, budgets and other format-specific fields. Native and generic bytes and body pins are never interchangeable.
- The linker discards unused functions. The nine externally visible project functions in each probe are the raw validator, three pure request functions and five digest functions. No call to `p01_observer_run`, store, worker, controller, supervisor or reader. Source-host compilers and tests read public project code and their own runtime dependencies. No declared target is opened as a test input. No full supervisor suite replay, target build, installation access or Local execution.

## Bounded replay for Independent Review

Run in an isolated **Web Linux** checkout at the evidence publication, from the repository root. Verify P and all pins first. The following reproduces the focused checks. The recorded run instead used the same source paths extracted from P and a fresh temporary working directory. No command belongs to Local Validation. Use a fresh temporary output directory and discard it after review.

```bash
set -euo pipefail
D=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_PE02_COMPATIBILITY_R01_2026-12-11
S=Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1
work=$(mktemp -d)
flags=(-std=c11 -Wall -Wextra -Werror -pedantic -D_POSIX_C_SOURCE=200809L
       -D_DEFAULT_SOURCE -ffunction-sections -fdata-sections -Wl,--gc-sections -I "$S")
deps=("$S/request.c" "$S/observer.c" "$S/hash.c")
timeout 60 gcc "${flags[@]}" "$S/request_observation_test.c" "${deps[@]}" -O2 -o "$work/existing"
timeout 20 "$work/existing"
timeout 60 python3 -I -S -B -c 'import sys,unittest; sys.path.append("Tools/AssemblyShadow/R03IR/D5Local/P01RuntimePlanV1"); unittest.main(module="test_runtime_plan_v1")'
timeout 60 gcc "${flags[@]}" "$D/probe/native.c" "${deps[@]}" -O2 -o "$work/release"
timeout 60 gcc "${flags[@]}" "$D/probe/native.c" "${deps[@]}" -O1 -fno-omit-frame-pointer \
  -fsanitize=address,undefined -fno-sanitize-recover=all -no-pie -o "$work/checked"
for build in release checked; do
  timeout 20 nm -g --defined-only "$work/$build"
  timeout 20 nm -u "$work/$build"
done
for pass in 1 2; do
  timeout 20 python3 -I -S -B "$D/probe/generic.py" > "$work/generic"
  timeout 20 "$work/release" > "$work/native"
  timeout 20 env ASAN_OPTIONS=detect_leaks=0 "$work/checked" > "$work/checked.tsv"
  cmp "$work/native" "$work/checked.tsv"
  cmp "$work/native" "$D/native.tsv"
  cmp "$work/generic" "$D/generic.tsv"
  cut -f1,2 "$work/generic" > "$work/left"
  awk -F '\t' '$2!="-" {print $1"\t"$2}' "$work/native" > "$work/right"
  cmp "$work/left" "$work/right"
done
```

The [comparison](COMPATIBILITY.md) explains the dispositions. These Web checks supply zero PE-02 records and close zero actual requirements.
