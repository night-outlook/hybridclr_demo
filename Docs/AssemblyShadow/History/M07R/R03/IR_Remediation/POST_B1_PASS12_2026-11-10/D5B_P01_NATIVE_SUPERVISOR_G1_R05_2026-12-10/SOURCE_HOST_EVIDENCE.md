# G1 R05 source-host evidence

**Tested P** `395c90ccd2144c6c20ff5f603cdfa425458fbcb1`, tree `1319dbd7b29577f12255e135a931a7f61bd15554`, supervisor subtree `81b902e7f0b19690be5b9bcb0369de157712286f`. Its only parent is R04 independent return `47dff8f73d2bea29ca4de2d4547c711f52f91aa2`. H is the direct evidence child. Its external Git identity binds the evidence and both handoff prefixes. Independent decision pending.

All 55 P source and packet files matched by Git blob and complete content on readback. A fresh reconstruction from the verified P objects supplied the 48-file source directory. All 54 manifest entries and the manifest matched. All 48 source files matched again after each replay. See [source identity](SOURCE_IDENTITY.json), [prior review checks](CONSUMED_REVIEW_CHECKS.json), [remote state](REMOTE_STATE.json) and [preservation](PRESERVATION.json).

## Results

| Scope | Result |
| --- | --- |
| [Suite](source_host/SUMMARY.json) | 140/140 expected command outcomes. 280 separate raw streams verified. Linux x86_64, GCC 14.2.0 and Python 3.12.16. |
| [Worker](source_host/worker_sequence.stdout.txt) | 57 cases, 2,716 checks per build. The first 46 case traces match the prior replay. |
| [Controller](source_host/controller_sequence.stdout.txt) | 56 cases, 686 checks per build. Both arms, TERM, KILL, competing faults and terminal cancellation. |
| Earlier regressions | Setup 26 scenarios in two modes and 2,122 checks per build. Completion 34 cases and 1,310 checks per build. |
| Other portable coverage | Core 125 assertions, driver 817 assertions, backend five families, observer 30, request 21, packet refusal 49, store 22 and private I/O 17. |
| Short fixtures | 1–8 returned 2. Case 9 ended by SIGTERM as specified. Cases 10–12 were excluded. The pinned literal remained inert. |
| [Original worker probe](probes/PROBE_RESULTS.json) | 7/7 cases in each build. All four original refusals and three controls preserved. |
| [Independent supplement](supplement/PROBE_RESULTS.json) | 18/18 cases in each build. All nine former failures corrected in this replay. All nine controls retained. |

Each probe has six commands and twelve separate streams. Normal and ASan/UBSan run streams agree within each probe. Init, worker and controller test traces also agree across builds. The suite retains all 134 R04 command names and expected outcomes, plus six new controller commands. Of 268 prior streams compared file by file with the R04 independent suite, 259 individual streams matched. The seven changed symbol listings and two extended worker outputs are enumerated in [CASE_COMPARISON.json](CASE_COMPARISON.json). The source-host tests use only the sanitizer subsets selected by test_source_host.py. Leak checks were disabled.

## Counterexamples and scope

[baseline_r04/](baseline_r04/) contains a separate replay of both probes against a verified copy of the 47 R04 source files. Its supplement intentionally records exit 1 in both builds. The prior loop and run traces matched the independent return. The complete historical R04 suite was compared from retained records. The fresh full suite was run on P.

| Independent case | R04 result | R05 result |
| --- | --- | --- |
| Winning capture 225 s, earlier fault 220 s, worker at 225 or 226 s | TERM | KILL, winning diagnostic unchanged |
| Competing poll at 224.999999999 s | 10,000,000 ns | 1 ns |
| Arm expiry, rollback or zero | Continued | STOP on the second read |
| Command expiry or zero | Continued | STOP on the second read |
| Dispatch at 222 s followed by 221 s | Continued | STOP on the third read |

All six corrected controller cases had zero modeled closes. [The supplement trace](supplement/normal_run.stdout.txt) records the decision in stop. The command column preserves the command before that decision because this harness substitutes a return for stop_and_exit. The separate controller harness actually calls publish_stop, including backend STOP when initialized and p01_store_cancel. Its terminal cases assert the published flags and the exact read count. Neither harness executes real shutdown. The cases model ordered publications and owner-local readings. They establish no actual Darwin clock anomaly or scheduling outcome.

Both the suite and supplemental replay extracted [the loop](supplement/loop.inc) from P driver.c lines 1224–1322. Its SHA-256 is `c5a5f034fd88c7e11ba4d4640bc61d80bc8bd51d6da6ff79225c08339b26e5a7`. The old slice is used only for the baseline. The supplemental C harness retains its original historical line comment. Both reviewer C files are byte-identical to the R04 return.

## Reproduction on a bounded Linux source host

Use a fresh copy of P and the published H packet. Set SOURCE to P's absolute supervisor directory, PACKET to H's R05 packet directory, REVIEW to the R04 independent packet directory and OUT to a fresh absolute output directory outside these paths. From SOURCE run the following commands.

```sh
python3 -I -B test_source_host.py --evidence-dir "$OUT/source_host" --sanitizers
python3 -I -B "$PACKET/replay/replay_probes.py" --source "$SOURCE" --review "$REVIEW" --out "$OUT" --commit 395c90ccd2144c6c20ff5f603cdfa425458fbcb1 --tree 1319dbd7b29577f12255e135a931a7f61bd15554
```

Verify source identities separately before invoking the replay script. The commit and tree arguments label its records. The script checks the reviewer C digests, current slice, unchanged source, symbol sets, traces and exit statuses. [Outer invocations](replay/COMMAND.json), [suite result](replay/RESULT.json) and [probe result](replay/PROBE_RUNNER_RESULT.json) record the actual commands, statuses and stream identities. The runner enforces 45 seconds per command and a 1 MiB output check per stream. Each outer process had a 240-second timeout. Sanitized runs use ASAN_OPTIONS=detect_leaks=0 and UBSAN_OPTIONS=halt_on_error=1. Fixture commands use the frozen C locale and replacement PATH in the runner.

The worker probe uses the default initialization symbol checks. The supplement requires two more defined backend exports, start and command. The new controller-only gate also requires the defined store cancellation function. The import restrictions remain in effect. A preliminary controller test build stopped at its symbol check before execution when the expanded required set was omitted from one membership check. P uses the same set for both checks. All records above for P come from the post-publication replay.

No production entry, Darwin SDK build, actual qualification fixture, installed runtime observation, private data, provider contact, Unity, Local validation or R05 reader attempt. G2 remains blocked. All 25 actual rows are open. No root was adopted. PE-02 remains independently required.

## Raw stream preservation

The source delta passes git diff --check. The evidence delta reports one blank line at EOF in source_host/compiler.stdout.txt. This is the verbatim cc --version output, identical to R04 with SHA-256 `78fc11ae2c3ff7c235eb18ed90989d18f6cc864fb27027f839368cd0888deebc`. It is preserved for reproducibility. The remaining paths pass the default whitespace check.
