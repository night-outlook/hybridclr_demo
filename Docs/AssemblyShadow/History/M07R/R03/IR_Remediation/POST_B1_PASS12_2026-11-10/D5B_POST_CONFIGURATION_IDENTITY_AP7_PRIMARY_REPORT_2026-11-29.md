# D5-B AP7 Primary Implementation Report

Date: 2026-11-29 America/Los_Angeles. Capture timestamps remain UTC.

**Primary status: ImplementedAndVerified_PendingIndependentReview. Independent AP7 verdict: Pending.**

## 1. Exact identities and accepted baseline

| Item | Record |
| --- | --- |
| Baseline / AP6 R2 independent publication | `d0bbfcb5b8cd09fc3721e836d2b7cd423484f4e3` |
| AP7 source T | `a91b31dc9dad371eb868873cad11e43ae24ce628` |
| AP7 source tree | `f7df0b09992c88188527ed64f9d575bb55fe5d71` |
| Branch | `codex/assembly-shadow-r01b-h1` |
| Source delta | One commit, exactly five paths |
| Preserved content | Twenty accepted source/configuration/test files and both AP6 designs |
| Exact-source Actions evidence | [Run 46371395568, job 141688811506](https://github.com/night-outlook/hybridclr_demo/actions/runs/46371395568/job/141688811506), attempt 1; one successful job and 23 successful returned steps |
| Next owner | Independent inert AP7 source review |
| Requested verdict | `PassPostConfigurationIdentityObservationSourceOnly` or `ReturnRequired` |

Corrected AP6 R2 remains `PassIdentityConfigurationCompositionSourceOnly` for source `3c89be0d2a8955155a84a1f554d3b72e4f0c55a3`, tree `78801ffb44855638e2f26f4e738226b6d3a69d7a`, independently published at `d0bbfcb5b8cd09fc3721e836d2b7cd423484f4e3`. `D5B-AP6-IR-01` is `ClosedInCorrectedSource` on that corrected source. The original `ReturnRequired` decision remains attached to `c4abb8ec7ab32ba0579c8a3686fa33b4487a37cb`, with independent publication `bf1eb9b0384bc83f20adc31948765208fefab7b1` and its finding/evidence preserved. AP5 remains `PassFiveIdentityObservationSourceOnly` for `0dff80b0fffb37d8c13ff08ad955454a60dde5d6`; R5, AP1 R2, AP2, AP3 and AP4 retain their accepted scopes. AP7 does not reopen or extend those decisions.

Read the [AP7 design](D5B_POST_CONFIGURATION_IDENTITY_AP7_DESIGN_2026-11-29.md), [independent review request](D5B_POST_CONFIGURATION_IDENTITY_AP7_INDEPENDENT_REVIEW_REQUEST_2026-11-29.md), [machine evidence](D5B_POST_CONFIGURATION_IDENTITY_AP7_PRIMARY_EVIDENCE_2026-11-29.json), [host transcript](D5B_POST_CONFIGURATION_IDENTITY_AP7_SOURCE_HOST_2026-11-29.log) and [CI transcript](D5B_POST_CONFIGURATION_IDENTITY_AP7_CI_46371395568_JOB_141688811506.log). This records Primary implementation and verification, not an independent verdict.

## 2. Increment and bounded behavior

AP1's remaining activation work includes runtime identity rechecks. AP6 ends by comparing AP5-after with AP2 observations captured before candidate initialization; it deliberately does not reobserve five identities after configuration consumers. AP7 adds that bounded observation through a companion, preserving accepted helpers.

AP7 verifies both original external pins, initializes the exact accepted AP6/AP5 helpers privately, calls AP6 once, validates its embedded identity/configuration observations, calls fresh AP5 once, and compares six complete maps. All five checkout/remote roles and thirteen location roles participate. Recursive equality retains exact types, all fields and ordered list elements. The baseline is AP6's embedded AP5-after observation; post-AP5-before and post-AP5-after are each compared against it. AP6 child scope fields remain unchanged.

Comparison scope: `AP6IdentityAfter_VersusPostConfigurationAP5BeforeAndAfter`. Checks are checkout-before/after, location-before/after and remote-before/after. Complete checkout records retain commit/ref/tree/parents/origin, administration paths and directory identities, Git executable, config/index digests and worktree digest/counts. Remote records retain endpoint/transport and response digest/count. No smaller runner projection substitutes for complete maps.

Four original immutable byte/pin inputs retain 1 MiB bounds and pin checks before helper initialization. Trusted POSIX Python -I -S -B, canonical no-follow single-link helper reads, blob authentication before initialization, private module registrations and cleanup/process checks remain required. No supplied-report, context, transport, callback, skip switch or execution-mode API is added.

Only final acceptance sets sequentialPostConfigurationIdentityVerified. The three post-observation flags mean post AP5 validated even if later cross-comparison or cleanup rejects. Attempted, normally returned and validated-completed stages remain distinct. Only validated child success/rejection facts may suppress activity possibilities; malformed or unreported attempted stages remain conservatively possible. Earlier candidate activity survives later failure.

Two bounded Primary peer issues were corrected before freezing the assessed source: successful child capability flags must agree with completed activity, and child operation flags remain closed, including AP6/AP5 Q authorization. The source/design peer record binds exact Git blobs/SHA-256 and records no remaining finding in that static scope. A separate integration/workflow peer record inspects real-chain instrumentation, mutation timing, fixed inputs and retained gates without executing code. Neither record supplies an independent verdict.

## 3. Actual verification and integration boundary

The source host passed 273 actual unittest methods across eight suites: 233 retained methods and 40 AP7 unit methods. Both pinned-source integration suites are explicitly NotRun on that host. Exact-source CI passed 276 actual methods across ten suites: the same 273, one retained AP6 integration method and two new AP7 integration methods. Source method identities and actual verbose-log footers support the counts. Unit AP6 composition is an explicit double; embedded and post-stage AP5 use actual temporary Git/path/ref fixtures. Required CI uses actual fixed sibling sources, accepted AP6/AP4 and both fresh AP5 APIs with real configuration consumers. Production HTTPS remains unqualified.

| Suite | Host methods | Host footer | CI methods | CI footer | Result |
| --- | ---: | --- | ---: | --- | --- |
| R5 | 94 | 0.122s | 94 | 0.406s | OK / OK |
| AP1R2 | 22 | 6.872s | 22 | 7.375s | OK / OK |
| AP2 | 25 | 11.713s | 25 | 12.102s | OK / OK |
| AP3 | 20 | 6.747s | 20 | 7.517s | OK / OK |
| AP4 | 18 | 6.942s | 18 | 7.416s | OK / OK |
| AP5 | 31 | 16.267s | 31 | 17.785s | OK / OK |
| AP6Unit | 23 | 18.750s | 23 | 18.987s | OK / OK |
| AP7Unit | 40 | 70.356s | 40 | 74.682s | OK / OK |
| AP6Integration | NotRun | Exact sibling inputs unavailable | 1 | 3.773s | NotRun / OK; required |
| AP7Integration | NotRun | Exact sibling inputs unavailable | 2 | 10.933s | NotRun / OK; required |

The supplementary focused AP7 unit run records its actual command, working directory, timestamps, forty source/actual method identities, before/after source hashes and separately captured stdout/stderr. Both small raw logs are embedded in machine evidence. This is not forty additional distinct methods beyond the host/CI totals.

Units cover persistent byte/index/ref drift across identity roles, all fifteen observed administrative directories, historical/evidence location replacement, all six comparison boundaries, typed equality, freshness, original inputs, detached reports, CLI/path/pin denials, malformed child reports, partial progress and cleanup. AP6 is explicitly doubled in this layer; actual AP5 fixtures do not conceal that scope.

Retained AP6 integration emits its unchanged V1 receipt with ten real temporary file-ref queries. AP7's stable case records actual API order/original pins, two actual AP5 instances, both real AP4 consumers, twenty file-ref queries (ten per AP5), and six completed comparisons. The mutation case first invokes both real consumers through a test-only private AP4 consumption wrapper, then appends one newline byte to the actual runner plan. AP6 returns its correctly scoped success. Fresh post AP5 rejects tracked-byte drift during local-before, before its remote phase. The rejection receipt preserves ten earlier ref reads, completed consumers, exact before/after plan blobs, actual order and partial/capability facts. No public observer, candidate consumer, observation class or report is doubled in integration. The stable case adapts private file transport only; the negative additionally performs the disclosed mutation. Fixture H/A are distinct from tested source T and documentation M.

Required integrations fail rather than skip when exact full-object-store sibling inputs are unavailable. They remain NotRun on this host and are qualified by exact-source CI. Machine evidence contains all three actual receipt objects and method identities. Unrelated workflow metadata remains observational and is not AP7 qualification.

Both host and CI retain old-wrapper exit 2, NotAuthorized, outputCreated=false, closed WEB_TO_LOCAL and an absent unapproved-envelope path. Production approval literals remain null. Static records include three Python ASTs, parsed workflow YAML, eleven Bash blocks, additive preservation of fourteen prior workflow steps, complete method inventories and byte stability.

## 4. Source and evidence custody

| Source/design/workflow path | Git blob | SHA-256 | Bytes |
| --- | --- | --- | ---: |
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_post_configuration_identity.py` | `a075b2f43b8d49ef81c168a86791c9c7043416cb` | `7ee5072d2ac2a676a937041c607f82acba9e7eae741caa3231675bcd3c8a6eaf` | 25460 |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_post_configuration_identity.py` | `8f52060a0bbc3cbdfebe00e9fbbc8241f59c082b` | `31abbfa531599d767ee21758640ad8db3bb694eed9f4627f69d5e2eb8238a375` | 57840 |
| `Tools/AssemblyShadow/R03IR/D5Local/integration_d5b_post_configuration_identity.py` | `228f0a1d9531ce3ca0ef6a1790937d0775ac0b75` | `3a78e56f83b8d727180378fab508df815f960dfce664880ac87c8f0a4f93ef73` | 31138 |
| `.github/workflows/r03-b2-d5b-local-admission-source-host.yml` | `be92aa04685a122c1f80b11eff943d769d71c5c7` | `e1217232c708ad9716fe6c5a61421da3db86f21ab7dd87c923c87715e5945ffd` | 13117 |
| `Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_POST_CONFIGURATION_IDENTITY_AP7_DESIGN_2026-11-29.md` | `ddd5b9980eb68f96e7c75aac8542a4fae4599ebf` | `11b57a248c947cdafd25a53f98bdc02f112783a89f33a841cdeda2fbea22c16c` | 12478 |

The five paths are the new observer, unit suite, integration suite, AP7 design and workflow's two required AP7 steps. Twenty accepted source/configuration/test blobs and both earlier designs match baseline pins. Host-tested bytes match exact remote T readback. Baseline-to-T comparison records one commit and five changed paths. These checks do not qualify a physical Mac checkout.

Host transcript: Git blob `5f8b9913b0d5e68795a011c351cff5ec2a949799`, SHA-256 `5b906d24c25eff6dcb9a123ae3f74106f5b7c5c4e48ba7a63d58433332c64738`, 58470 bytes. CI transcript: Git blob `b57dc89347b9b96b75f5f8f4bd5e3c9d7d1f03c4`, SHA-256 `b79e0aa5bb0fc08cd10eaa487fab32139555078d1ac83355e33b85a9dbfa5ae1`, 196131 bytes. Logs are copied byte-for-byte. CI retains UTF-8 encoding of Connector-decoded text, including any BOM; no original ZIP/archive-byte attestation is made.

Complete validators retain source/readback hashes, method identities, actual commands, tool/environment provenance, closed receipts, run/job/step metadata and retrieval limits. Environment records distinguish ambient fixture Git from system-path observer/integration Git. The assembler reads inert bytes/AST and existing records; it runs no repository code, tests, network operation or publication command.

## 5. Four repositories and physical-state limits

| Repository | Branch | Tested source / fixed sibling identity | Historical Mac path | Physical state |
| --- | --- | --- | --- | --- |
| `night-outlook/hybridclr_demo` | `codex/assembly-shadow-r01b-h1` | `a91b31dc9dad371eb868873cad11e43ae24ce628` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_demo` | Unverified |
| `night-outlook/hybridclr` | `codex/assembly-shadow-r01b-h1` | `c3c232023724cbad565b85e9b2c3beea8ce2789a` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr` | Unverified |
| `night-outlook/hybridclr_unity` | `codex/assembly-shadow-r01b-h1` | `948c0e3b4f8891481301770115e8ba4945eea6de` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_unity` | Unverified |
| `night-outlook/il2cpp_plus` | `codex/assembly-shadow-r01b-h1` | `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/il2cpp_plus` | Unverified |

The demo row names tested T; resolve later documentation HEAD M separately. No listed path, package, overlay, native output, build or installed toolchain was inspected or requalified. Local-owned LOCAL_VALIDATION blob `cbc4141a1f79c16c920d1723a81c5507b87b7e5f` and RETURN_TO_WEB blob `411948c65d0ab04a36ed0f43a8944b6c8291ed30` remain historical. Native B1 oneuse-12 focused PASS is not AP7 qualification.

Same-conversation operational smoke proof on `codex/assembly-shadow-smoke-20261125-primary-r5-a6fad0` was reused with four ref and four commit-object GET readbacks. Exact bases/commits and limits remain in evidence. This is operational proof only: no new smoke mutation and no production runner or approval identity is implied.

## 6. Publication and next owner

CI qualifies source T `a91b31dc9dad371eb868873cad11e43ae24ce628`, tree `f7df0b09992c88188527ed64f9d575bb55fe5d71`. Documentation packet M is a separate documentation/evidence-only sole child of T, not the CI-tested source. Its SHA is not guessed or embedded in its own contents. Resolve M externally after publication and verify its sole parent, eight-path documentation delta/blobs, complete canonical suffixes, protected source/design bytes, Local-owned records and all four feature refs. That readback is planned, not self-attested here.

Assembly supplies five history files and three canonical prefixes. Root prepends each prefix to its complete exact baseline suffix. Final documentation changes those five records plus README, CURRENT_STATUS and WEB_TO_LOCAL. AP7 design already belongs to T. Original AP6 ReturnRequired history, corrected AP6 R2 acceptance, earlier decisions and Local-owned records remain intact.

Independent review is inert source/hash/log assessment. It must name exact T and externally resolved M, assess this bounded source/evidence contract, and separately publish `PassPostConfigurationIdentityObservationSourceOnly` or `ReturnRequired` with exact readback. It must not execute reviewed/predecessor modules or tests, trigger additional CI, modify source/pins, or perform Local/Mac/production operations. Concrete defects return to Primary. Primary stops after documentation publication and final readback.

Repeated sequential observations do not establish a simultaneous snapshot, continuous/exclusive custody, frozen refs, exclusion of change-and-restoration, current identity throughout configuration, or identity remaining current after return. Three Git administrative directory identities per checkout do not establish complete administrative or raw index-byte custody. Location identity does not verify arbitrary evidence-parent contents or prospective output absence. Captured configuration does not bind future reads. Semantic source/data admission, executable closure, standard-library identity, Python sandboxing, production five-checkout qualification, plan/adapter authority and Q validation/custody/revocation remain separate.

Production APPROVED_EXECUTION_ENVELOPE_BLOB=None and APPROVED_LOCAL_HANDOFF_BLOB=None remain unchanged. WEB_TO_LOCAL=CLOSED_NO_LOCAL_EXECUTION; D5BLocalExecution and D5LocalValidation remain NotAuthorized. Explicit Local approval, Q execution, production activation, native build, Unity and Player execution remain closed. R03Accepted, H2Passed and ReadyForHumanReviewGate remain false. Current real native/Unity/Player work is NotRun; zero real Player cells have passed and all 18 remain NoCoverage. Historical Mac paths are physically Unverified. Temporary proposal pins confer no production approval.
