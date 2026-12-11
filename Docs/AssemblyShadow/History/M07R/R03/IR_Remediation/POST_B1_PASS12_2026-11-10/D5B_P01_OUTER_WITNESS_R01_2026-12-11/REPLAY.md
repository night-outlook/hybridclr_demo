# Outer witness reference replay

The three source files were extracted directly from commit `baf256cb84de0afc8206cc67eedbbc0a678a05c8` into a fresh Linux x86-64 scratch directory. [SOURCE_HOST_EVIDENCE.json](SOURCE_HOST_EVIDENCE.json) records the input pins, Python version, exact arguments, output text, hashes and 20-second per-process limits.

From a disposable Web checkout at the evidence commit, reproduce the pure tests as follows.

```bash
set -euo pipefail
cd Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_OUTER_WITNESS_R01_2026-12-11/reference
timeout 20 python3 -I -S -B -c 'import sys,unittest;sys.path.append(".");unittest.main(module="test_outer_witness",verbosity=2)'
timeout 20 python3 -I -S -B -c 'import sys,runpy;sys.path.append(".");runpy.run_module("check_vectors",run_name="__main__")'
timeout 20 python3 -I -S -B -O -c 'import sys,unittest;sys.path.append(".");unittest.main(module="test_outer_witness",verbosity=2)'
timeout 20 python3 -I -S -B -O -c 'import sys,runpy;sys.path.append(".");runpy.run_module("check_vectors",run_name="__main__")'
```

Both normal and optimized CPython 3.12.16 runs exited 0. Each ran 14 test methods and the same separate vector program. Compare case outputs exactly and allow the unittest elapsed-time field to vary. Optimized execution checks that no acceptance or rejection depends on Python assert statements. The tests have no installed target input.

| Check | Expected per configuration |
| --- | --- |
| Independently laid out synthetic Call vector | 1,026 bytes, SHA-256 `0ea5d4376c17507b4a81e138a4acb84362c2f0a9df87aa1f8e4d4a7c9da8f0b6` |
| Proper prefixes, with recomputed pins | 1,026 refusals including empty. Also test suffix, oversize and wrong context. |
| One-bit mutations, each checked with original pin | 8,208 refusals |
| Same mutations with recomputed pins and unchanged expected binding | 4,793 refusals and 3,415 exact round trips describing altered evidence. Every decoded record remains EvidenceOnly. |
| Three modes × six wait outcomes × four stdout lengths × four stderr lengths | 288 separate checks of exact discrepancy sets, sizes, round trips and unresolved obligations |

[Unit tests](reference/test_outer_witness.py) cover hand-built bytes, field and mode boundaries, every channel's closure uncertainty, unknown identities, missing milestones, input order, wait relative to output completion, regressions, unavailable samples, equality at expiry, tighter bounds and both output probes. The maximum-size cases include all five fault tags. The short input labels and arbitrary pin values are invented. Digest comparisons for outbound input never require or establish actual delivery.

[Vector checks](reference/check_vectors.py) visit each byte in order and bits 0–7 at each byte. The six wait pairs in order are absent, unknown, exits 0, 2 and 70, and signal 15. Output lengths range over 0, 1, 4,096 and 4,097, with stderr varying fastest. Each mode digest covers the concatenated 96 binary record hashes in that order. Only synthetic fingerprints and counts are printed.

These checks exercise the [reference codec](reference/outer_witness.py). They do not run the supervisor, a reader, a caller or the earlier suites. They provide no empirical Mac, installation, eligibility, live wait or durability evidence.
