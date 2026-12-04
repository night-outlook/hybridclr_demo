# Post-S4 increment 3 — Primary controller and writer report

**Primary verification: Passed within the documented source-host fixture scope. Independent source review: Pending. Local execution: CLOSED_NO_LOCAL_EXECUTION.**

This packet completes Primary's in-progress increment 3 under the [accepted implementation plan](../D5B_POST_S4_EXECUTABLE_ADMISSION_DESIGN_2026-12-02/PLAN.md). It covers the fixture authority controller, process-bound client, trusted bootstrap and actual one-use dry writer. It does not issue a production grant or authorize a Local run. Dates in this report use December 3, 2026, America/Los_Angeles; machine timestamps retain UTC.

## 1. Exact source and publication chain

| Role | Commit | Tree / relationship |
|---|---|---|
| Accepted increment 2 independent review | `4ae60ec49cd632db9523b4864a05c681e82788c1` | Sole parent of the initial increment 3 source |
| Initial published increment 3 source | `21598d2451359564316ca47840300f32a60d9811` | `1768f770c586b518131830ef62a659169700baba` |
| Controller/workflow correction | `48a3edc54bf0846895f1ef9973607ced464727b5` | `de17e1990715d2b6955caed2071c4d794bec2c0f`; sole child of the initial source |
| Startup-transfer correction | `9e4e333e8f23ae3fe2897ce22b1bbb5a13cd6742` | `07764eb2ba8e20ed20b1ef266a1d2fb72c4b3784`; sole child of the controller correction |
| Final tested source, including frozen predeath projection | `522528f1346cbd0b6d4ca20a03078f14c879cfeb` | `d1415485cd49eade57c6dcaeb961b8e636bc3655`; sole child of the startup correction |
| This evidence publication | Resolve the containing evidence commit through the Connector | Documentation-only sole child of the final tested source; verify the complete compare |

All four feature branches are `codex/assembly-shadow-r01b-h1`. Unchanged siblings are `hybridclr@c3c232023724cbad565b85e9b2c3beea8ce2789a`, `hybridclr_unity@948c0e3b4f8891481301770115e8ba4945eea6de` and `il2cpp_plus@1268dd417ffe9090fcd9ea2d49542c97ed3cccb3`. Recorded Mac checkouts remain under `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/`, with each repository name as the final path component. Those physical paths were not inspected in this cycle.

The increment adds thirteen Python files and one source-host workflow. Six runtime/protocol modules implement publication, the controller, its client, bootstrap, writer and CLI. One fixture builder and six test/integration files supply the disposable evidence. Bounded corrections change the controller, its tests, bootstrap and startup tests, the integration observation capture, and the workflow. No retained V1/V2/V3 source is changed. [Complete increment source comparison](https://github.com/night-outlook/hybridclr_demo/compare/4ae60ec49cd632db9523b4864a05c681e82788c1...522528f1346cbd0b6d4ca20a03078f14c879cfeb) · [File inventory](FILE_CHANGES.json) · [84 exact source-input identities](SOURCE_INPUTS.json)

## 2. Implemented behavior

### Publication, original records and executed code

The V4 publication verifier authenticates the original executable envelope against independent Git/SHA-256 pins, checks the supplied source runtime catalog, and compares the complete actual H/A Git trees. A has H as its sole parent. Only the new regular envelope file and one designated writer literal may change. The unchanged paths, modes and empty subtrees are retained. Publication validation itself does not import the candidate or grant dispatch.

The bootstrap obtains the original record bundle from an independently installed fixture controller and verifies the unchanged eight-record contract. It captures the complete client, writer, bootstrap, controller, parser, observers and genuine configuration consumers. The rebuilt C/I records describe that final graph. Each actual child revalidates the captured originals before dispatch. The actual V2 bound-plan reader creates the fresh pinned compiler; the profile checker consumes the original profile. CLI and direct sealing use the same V4 writer.

AP5 observes the actual disposable source, distinct runner and three pinned sibling checkouts. Initial, post-configuration and release observations join the complete original identities, location maps and exact ref responses. The stable controls retain three identity passes and thirty private-file ref queries; early failures retain only the stages actually reached. A persistent plan change after genuine configuration rejects before claim.

### Controller, revocation and one-use release

The fixture controller uses actual Git compare-and-swap transitions and an independent SQLite witness. The witness records permanent destination reservations, expected authority history, signed-provider observations, intents and uncertain outcomes outside the Git repository. Q publication, claim and dispatch have distinct states. Claim and withdrawal compete for the same predecessor; dispatch and withdrawal then compete for the exact claimed predecessor. Only a confirmed transition and exact readback can advance the live bound session.

A fresh worker process receives an inherited socket endpoint, nonce and channel key. Authenticated framing binds the actual worker PID, nonce and monotonic sequence. Session consumption is burned before the release request. The controller checks fresh original records, decision/review provenance, time, custody assertions, identity and exact live state again at release. The writer's output effects begin only after the bound process receives a confirmed release response; configuration preparation and initial inspection occur earlier inside the writer function. Unknown acknowledgement, controller restart, copied results, duplicate dispatch and withdrawal cannot recreate a release.

The provider principals, decision channel, independent review channel, clock, host and physical-custody assertions are explicitly fixture implementations. Actual Git and process mechanisms are exercised; production HTTPS administration and continuous physical custody are not qualified. The witness can detect restoration of Git state while the independent witness remains intact. Restoration or compromise of that witness itself is outside the demonstrated mechanism.

### Writer products and failure observations

The V4 writer retains the genuine V2 reader, product construction and physical inspector. The eight lifecycle names remain fixed. Success produces exactly `ADMISSION.json`, `CELLS.json`, `POSTFLIGHT.json`, `MANIFEST.json` and `LOCAL_BATCH_RESULT.json`, with four ordered manifest members. All eighteen cells remain `NoCoverage` / `NotRun` and retained receipt headers preserve their closed authority facts.

The writer arms the final-unlink boundary before attempting removal of `INCOMPLETE.json`. No product write, repair or retry follows that attempted boundary. Creation attempt, ownership, publication visibility, writer return, command exit, response delivery and physical structure remain separate observations. A valid five-file receipt after a truncated response does not establish command completion. Controller death is recorded with a clearly labeled in-progress observation, actual worker outcome and read-only reconciliation, never a fabricated return from the dead controller.

## 3. Corrections made before handoff

| Finding | Reproduction on original source | Correction and evidence |
|---|---|---|
| Witness path alias | A symlink to the bare repository hid the proposed witness inside the repository's real directory. The expected rejection was absent. | Resolve both supplied paths before checking and retaining separation. Rejection occurs before the nested witness directory is created. |
| Same-controller concurrent release | Two callers synchronized immediately before the witness transaction both returned a release observation. | Check and consume the in-memory release state inside the existing serialized witness transaction. Exactly one caller returns; the other receives `DispatchAlreadyReleased`. Consumption precedes transaction completion so a commit/delivery error cannot restore release. |
| Workflow context | The initial controller workflow failed during initialization, with zero jobs. Source used `runner.temp` in job-level `env`. | Move that value to the three executing steps. GitHub's [context availability table](https://docs.github.com/en/actions/reference/workflows-and-actions/contexts#context-availability) allows the runner context there. The corrected issued run creates a job and executes its suites. The initialization diagnosis derives from the workflow and documented context rules; an unavailable annotation is not quoted as observed evidence. |
| Startup transfer deadline | The initial buffered stdin write occurs before the request-loop timeout. A bounded transfer-only reproduction with a real nonreading child remained blocked at the external 0.25-second observation deadline. Both disposable children were killed and reaped. | Transfer nonempty immutable bytes up to 24 MiB through a nonblocking descriptor under one finite monotonic deadline; detach and close stdin on every outcome. Existing parent cleanup kills and reaps a remaining child. Four real-child methods cover exact transfer/EOF, nonreader timeout, reader loss and invalid input/deadline. |
| Predeath observation alias | The intermediate controller-death receipt's authenticated original sidecar has 11 events and 30 ref queries, while later list appends expanded its parsed projection to 13 and 40. Original bytes and their hashes remained intact. | Deep-copy the later trace lists and assert full parsed-original equality before and after restart/duplicate checks in the same genuine integration case. Preserve the intermediate receipt unchanged and use the final-source receipt for the corrected observation. |

The same two controller regressions produced **RED: 2 failures, exit 1** on controller blob `b763e13734bb55f36e3b51ee2a71a504fb1329f4`, then **GREEN: 2 passes, exit 0** on `a9a25327b08d105811f95e666082be16d57dfd06`. That historical GREEN run used bootstrap blob `a7b0aa5523b1cfd52e2430c64da7114936fa24be`. The final bootstrap is `951467838b6e03a0c4f806f2b218bcf72ac10ffd`, with the same corrected controller pin and the later startup-transfer correction. The controller test blob remains `e643be347f26abd203889623d32a9d478769781a`. RED uses the new regression methods with the original controller and is labeled as that composed reproduction, not a run of the original unmodified test suite. Exact commands, logs, input hashes and original-object ledgers are retained. [RED metadata](CORRECTION_RED_RUN.json) · [RED log](CORRECTION_RED.log) · [GREEN metadata](CORRECTION_GREEN_RUN.json) · [GREEN log](CORRECTION_GREEN.log)

Startup correction evidence retains the four focused methods and the complete 21-method bootstrap suite, plus the original transfer-only reproduction. Those supporting runs are not added to the final-source method totals. The intermediate controller/writer CI completed successfully with 101 methods; its duration is not evidence of a hang. The original malformed predeath projection is retained in the intermediate archive and explicitly excluded from final-source reconciliation. [Startup evidence](startup/README.md) · [Projection correction](PROJECTION_CORRECTION.json) · [Intermediate raw CI](i3_ci_evidence/CI_I3_INTERMEDIATE.log)

The release correction establishes at-most-one successful verification on a shared controller instance. It does not claim general thread safety for every controller method or its exception bookkeeping. The shipped bootstrap handles requests serially.

## 4. Executed verification and evidence

| Verification | Named method executions | Result | Evidence |
|---|---:|---|---|
| Primary host: five V4 suites | 95 | Passed | [Host log](i3_host_evidence/HOST_TESTS.log) |
| Hosted I3: five suites + ten integrations | 105 | Passed | [Run 47277338313](https://github.com/night-outlook/hybridclr_demo/actions/runs/47277338313) / [raw log](i3_ci_evidence/CI_I3.log) |
| Retained I2 publication/configuration | 86 | Passed | [Run 47277338326](https://github.com/night-outlook/hybridclr_demo/actions/runs/47277338326) / [raw log](i3_ci_evidence/CI_I2.log) |
| Retained S4 configuration/identity | 253 | Passed | [Run 47277338271](https://github.com/night-outlook/hybridclr_demo/actions/runs/47277338271) / [raw log](i3_ci_evidence/CI_S4.log) |
| Retained Local-admission source-host suites | 315 | Passed | [Run 47277338368](https://github.com/night-outlook/hybridclr_demo/actions/runs/47277338368) / [raw log](i3_ci_evidence/CI_RETAINED.log) |


The four designated CI jobs contain **759 method executions across 720 distinct file-qualified methods**. The host repeats 95 of those methods, giving **854 fresh final-source method executions** and the same **720 distinct methods** across host and CI. Individual log copies, parameterized subcases, intermediate runs and focused correction reproductions are not added as new distinct methods.

The host's five suites cover 11 publication, 32 controller, 9 client, 21 bootstrap and 22 writer methods. The hosted integration adds ten genuine five-checkout cases. Named methods are counted once per execution; parameterized subcases are not added as extra methods. Source AST inventories, issued logs, suite summaries and method intersections are reconciled in [METHOD_INVENTORY.json](METHOD_INVENTORY.json). Static checks match all 84 captured Git blobs to the tested source, parse Python syntax, check the corrected workflow contexts and verify changed-file whitespace. The host input snapshot remained byte-identical during its test run.

The integration archive includes both successful entries; changed input; withdrawal after claim; lost claim and dispatch acknowledgements; worker death before and after mkdir; truncated actual worker response; and controller death after mkdir. [Case outcomes](CASE_OUTCOMES.json) · [Case coverage and remaining obligations](VERIFICATION_STATUS.md)

Raw hosted logs are preserved as UTF-8 bytes, including their original BOM. The workflow prints original JSON receipts in lossless xz/base64 chunks with byte lengths and SHA-256 values. The archive index binds decoded originals and stored encodings. [Archive index](EVIDENCE_ARCHIVES.json) and [decoding instructions](EVIDENCE_FORMAT.md) let a reviewer recover the original bytes without running any project module. These are fixture evidence archives, not product receipts or production authorization.

All eleven final receipt streams pass the supported byte/object checks in [EVIDENCE_RECONCILIATION.json](EVIDENCE_RECONCILIATION.json). One supplied pin pair remains explicitly unresolved there: the changed-input case's `/failureInjection/after` identifies the mutated legacy plan, but its post-mutation bytes are not separately archived in that receipt. The eight original authorization records and runtime originals are retained. This pin-only observation is not represented as an authenticated captured after-original. The reconciler also does not verify provider signatures, reconstruct every complete repository tree, replay runtime decisions or establish physical authority.

The separate B1 source-host job also succeeded. Four ancillary workflows (K terminal, K source-bound, L factory/receipt and independent-review terminal) concluded **cancelled** on the final source. They contribute no passed methods or acceptance to this packet. Their exact IDs and conclusions are retained in [CI_METADATA.json](CI_METADATA.json). No claim that all repository CI passed, or that full legacy/native/runtime regression is accepted, follows. The initial I3 workflow failed with zero jobs; the controller-corrected intermediate I3 run passed 101 methods; the startup-corrected intermediate run passed 105. Both are historical, separately identified runs; only the final source's logs and receipts qualify the current evidence.

## 5. Review scope and remaining limits

Three internal Primary source reviews examined controller transitions, bootstrap/client/publication and writer/integration behavior. The evidence audit additionally checked original byte identities, method counts and frozen observations. These contributions produced the bounded corrections above and retained the stated limits. Internal review and successful tests do not replace the independent source acceptance requested by this packet.

The interpreter, standard library, OS and independent installation remain trusted. Private Python hooks and session constructors are not an isolation boundary against arbitrary mutation in the same interpreter. Captured module origins and callable/code checks bind the reviewed normal path. They must not be described as a Python sandbox. Synthetic unit sessions are separated from the actual process-channel integrations. Writer test 22's failed-delivery subprocess only forwards the genuine earlier failure report; it is not another complete controller/writer execution.

M05/M10/M15 actor, time and authority-protocol portions, M11–M14 transitions, M06–M09 actual dispatch and M16–M18 writer portions have the exact source-host scope listed in the verification status. Increment 4 still owns read-only qualification tooling, operator procedures and the remaining physical/transport checks. Production decision provenance, protected HTTPS/ref administration, continuous custody, Mac/toolchain facts and real namespace exclusion remain unqualified. Ordinary rename and visible completion are retained; no no-replace or power-loss guarantee is added.

All production publication/grant/claim/writer-dispatch/product-output counts remain zero. Fixture counts are separately identified in their archives. `D5BLocalExecution` and `D5LocalValidation` remain `NotAuthorized`; native, Unity and Player validation remain `NotRun`; all eighteen real Player cells remain `NoCoverage`. `R03Accepted`, `H2Passed`, `ReadyForHumanReviewGate`, runtime acceptance and full legacy regression acceptance remain false.

## 6. Transport and next action

Connector access and reported read/write permissions were verified for all four canonical repositories. A fresh disposable blob/tree/commit/ref write was performed in each, followed by exact remote commit readback. [Bootstrap record](BOOTSTRAP.json) lists every base, branch and smoke SHA. The four smoke branches remain because the Connector exposes no branch-deletion operation. They are operational transport evidence only.

The next step is the [independent source review request](INDEPENDENT_REVIEW_REQUEST.md), using the committed source and archived evidence. No Local execution, new CI dispatch, physical qualification, Unity operation or Local implementation change is handed off. Increment 4 requires the independent disposition and a separate continuation. Primary-owned WEB_TO_LOCAL is updated; Local-owned LOCAL_VALIDATION and RETURN_TO_WEB remain unchanged by this publication.
