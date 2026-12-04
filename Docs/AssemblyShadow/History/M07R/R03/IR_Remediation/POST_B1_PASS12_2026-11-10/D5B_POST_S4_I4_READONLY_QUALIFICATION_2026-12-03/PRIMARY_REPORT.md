# Post-S4 increment 4 — Primary implementation and evidence report

**Primary work is complete for independent source review. Independent acceptance remains pending. Local execution remains `CLOSED_NO_LOCAL_EXECUTION`.** This continuation began on December 3, 2026, America/Los_Angeles; original provider UTC timestamps remain intact in the evidence.

## 1. Exact checkpoint and publication

The requested accepted base was `f62c7c467574d2fb3d6222a64f88cd98a02d0d0c`. The tested source is **`ec37ebe69fd98d21fdf92c6b4b561e099c5c3f56`**, tree **`7a221e353fa7e5921369b1c39a517547586fff7f`**, with that accepted base as its sole parent. That source adds exactly 12 paths and modifies no existing path. The containing evidence commit is a documentation-only commit with this tested source as its sole parent; resolve its full commit externally and verify the complete comparison. The final chat handoff supplies the latest pushed containing commit, rather than mislabeling the tested source as a later documentation HEAD.

| Repository | Branch | Immutable source pin | Recorded Mac path; not physically inspected |
|---|---|---|---|
| `night-outlook/hybridclr_demo` | `codex/assembly-shadow-r01b-h1` | `ec37ebe69fd98d21fdf92c6b4b561e099c5c3f56` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_demo` |
| `night-outlook/hybridclr` | `codex/assembly-shadow-r01b-h1` | `c3c232023724cbad565b85e9b2c3beea8ce2789a` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr` |
| `night-outlook/hybridclr_unity` | `codex/assembly-shadow-r01b-h1` | `948c0e3b4f8891481301770115e8ba4945eea6de` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_unity` |
| `night-outlook/il2cpp_plus` | `codex/assembly-shadow-r01b-h1` | `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/il2cpp_plus` |

Canonical remotes are `https://github.com/night-outlook/<repository>.git`. All four repository identities, feature refs, Connector permissions and fresh write smokes were verified before implementation. Four disposable smoke branches remain because no branch-deletion capability was exposed. They are explicitly recorded in [BOOTSTRAP_SMOKES.json](BOOTSTRAP_SMOKES.json), together with their exact harmless commits and readbacks. Smoke success is an operational prerequisite, not product acceptance. The three sibling feature refs did not change.

The source file originals were read back at the exact published source commit. [SOURCE_INPUTS.json](SOURCE_INPUTS.json) binds 96 captured inputs: 84 preserved prior inputs and 12 additions. [SOURCE_ADDITIONS.json](SOURCE_ADDITIONS.json), [FILE_CHANGES.json](FILE_CHANGES.json) and [PUBLICATION_SOURCE_RECORD.json](PUBLICATION_SOURCE_RECORD.json) give the exact paths, modes, hashes, sizes, parent and Connector comparison.

The independent Primary tree-frontier check captured 29 complete nonrecursive Git trees, reconstructed all 29 IDs and compared 15 tree pairs. It found exactly the declared 12 added blobs, all mode `100644`, no removed/modified existing file and no existing directory-mode change. The unchanged frontier contains 242 equal subtrees and 704 equal leaves. The full originals and arithmetic are in [SOURCE_TREE_DELTA.json](SOURCE_TREE_DELTA.json). This is a complete changed-frontier proof; it does not pretend a partial file snapshot reconstructs every unchanged repository object.

The evidence child's exact file inventory is [EVIDENCE_PUBLICATION_FILES.json](EVIDENCE_PUBLICATION_FILES.json). It lists every staged path and byte identity except its own self-referential identity, which the containing Git tree supplies. [CANONICAL_PREFIX_PRESERVATION.json](CANONICAL_PREFIX_PRESERVATION.json) binds the three historical suffixes and the two unchanged Local-owned files.

## 2. Delivered behavior

The implementation adds four standalone modules and four focused test modules under `Tools/AssemblyShadow/R03IR/D5Local/`, one dedicated workflow and three initial design/operator/catalog documents. [IMPLEMENTATION.md](IMPLEMENTATION.md) lists every source addition and its responsibility. [OPERATOR_PROCEDURE.md](OPERATOR_PROCEDURE.md) defines the later ownership, custody-loss and reconciliation procedure.

### Collection uses a fixed, pinned read-only path

The CLI captures all three new leaf originals and checks their fixed Git/SHA-256 pins before executing those same bytes in private module slots. The observation leaf captures and pins all nine retained helper/configuration inputs before execution. No caller-selected module, transport, command, provider callback or successful report replaces that path. Private fixture substitutions are isolated and identified in evidence.

The collector validates its original request before probing. It then observes locations, host metadata, five identities and locations again. It joins actual returned target, Unity, machine/boot, parent, protected-location and original-S facts, and all five before/after repository/ref/commit/tree/root rows. A failed stage stops subsequent probes and preserves available progress. Namespace and helper identity checks remain point observations. Matching samples cannot establish a simultaneous snapshot or exclude intervening movement and restoration.

The history checker retains all six roles and exact original-S identity, strict B1 child ancestry, physical source/runner/history/parent separation, ancestor device/inode samples and genuine absent-candidate lookup. Files, directories and dangling symlinks all collide. Failed lookup is unavailable evidence. Original-S comparison uses isolated Git and exact index/raw-worktree observations; it does not invoke configured `git status` filters.

The host checker reads actual Darwin/arm64, machine/boot UUID, canonical Unity bytes and SHA-256, evidence-volume free space, Xcode version/license, resolved macOS SDK and executable clang. It selects fixed absolute metadata commands with a clean environment, finite command deadlines and bounded streaming capture. It does not launch Unity, compile with clang or run a Player. Its sample times are untrusted host observations. Installed OS/tool/interpreter behavior and cooperative filesystem-read limits remain explicit assumptions.

### Collection and late assessment have an acyclic order

The pre-review collection request has exactly seven fields: `schemaVersion`, `kind`, `scope`, `identities`, `locations`, `candidateBasename`, and `target`. It contains no final review, subject or decision reference. Once the observation and real downstream review/subject/decision originals exist, a separate assessment basis binds the original request/observation and supplies late expectations. Claims bind that basis.

The tested construction order is request → observation → review/subject → assessment basis → claims. A fixture builds and archives the six actual original byte strings in that order. This avoids requiring a review hash before collecting the observation that review would cover. The post-record assessment remains a later consistency aid, not an upstream qualification original already covered by the earlier review.

The pure assessor verifies all four external original pins before any parsing. It rejects alternate encodings, duplicate keys, nonfinite values, excess size/depth/nodes, incorrect types and unexpected fields. It compares declared subject/review/operation references, actor/channel/record identities, independent principals, start-inclusive/end-exclusive time claims, all five control rows, namespace/ancestors/basename, explicit held/lost/unknown state, known custody loss, interval coverage, mutation routes, replacement exclusions, volume profile and controller restoration/destination-history claims.

Its positive result is `ConsistentDeclaredBindings_Unqualified`. It explicitly leaves supplied host/AP5/helper payloads opaque and referenced original contents unchecked. It does not authenticate expected-pin origins, actors, trusted time or the control mechanism. Matching review/subject digest strings do not prove the actual review covers a changed tuple. All ten obligations, ten bindings and eight non-substitutes remain enumerated with production satisfaction false. The actual collector supplies substantive point checks; the later production controller must load and join the genuine originals and recheck live requirements.

### Reconciliation preserves receipt and outcome distinctions

The separate `reconcile` path calls the genuine pinned V2 bound-plan compiler and receipt inspector. It captures original product bytes, joins hashes/sizes/roster and brackets directory identities around projection and capture. It performs no writer/controller operation, repair, cleanup, rename, deletion, fsync, adoption or retry.

Successful structure requires exactly five files, four ordered unique manifest members and all 18 cells `NoCoverage`/`NotRun`. The eight lifecycle names are a permitted lifecycle roster, not eight successful files. A current path mismatch stays explicit; `relocationHistory=Unknown` avoids inferring how the receipt reached that path. Missing creation, writer, command and delivery evidence stays unknown. The collector's own no-write field is separate from a prior writer's unknown creation result.

## 3. Corrections completed before source publication

Primary internal review identified five draft issues: semantic-looking credit for opaque stage reports; incomplete reviewer attribution/principal separation; byte JSON parsing accepting alternate encodings; no explicit custody-loss state; and circular final-reference prerequisites in the collection request. All were corrected before the single source commit was published. Additional integration review corrected the distinction between current path mismatch and historical relocation, aligned missing/empty-receipt expectations with the genuine retained inspector, and enforced the successful observation's compatibility with the assessor input bound.

The final regressions cover those findings. [INTERNAL_REVIEW_EVIDENCE.md](INTERNAL_REVIEW_EVIDENCE.md) records inspected source identities, counterexamples, corrections and limits. The first four findings' interim RED log is retained, but its exact pre-fix source bytes were not archived and are not claimed replayable. The fifth finding's RED source/test originals and source pins are archived: source `386cb53e4ae6ceea94b7a8178b4bee9c06ccec6e`, tests `a51a4d7dd91860edce6b8c77fcdf166ce7cdc4bb`; that 45-method run records one failure and one error in the two new ordering regressions. Current source and all current tests pass. Internal review is not the independent disposition requested next.

## 4. Verification and exact-source CI

| Group | Run / job | Successful method executions | Scope |
|---|---|---:|---|
| I4 qualification | `47291854503` / `144901896690` | 121 | Four new suites: 48 pure evidence, 27 host, 15 observations and 31 collector methods. |
| I3 controller/writer | `47291854577` / `144901896927` | 105 | Six suites, including fresh genuine private Git/controller/client/writer/receipt integration. |
| I2 executable runner | `47291854452` / `144901896730` | 86 | Immutable-record, publication, closure and configuration integrations. |
| S4 successor | `47291854420` / `144901896532` | 253 | Eleven retained successor/plan/configuration/identity suites. |
| Retained AP/local source-host | `47291854485` / `144901897164` | 315 | Eleven retained suites and closed-entry observation. |

All five completed successfully on source `ec37ebe69fd98d21fdf92c6b4b561e099c5c3f56`. The raw issued logs and provider metadata are indexed in [CI_METADATA.json](CI_METADATA.json). Another triggered B1 source-host workflow succeeded; four ancillary workflows were cancelled. Neither the B1 method count nor cancelled work is included in the scoped totals. This is not a blanket claim that every legacy workflow passed.

CI records **880 successful method executions across 841 distinct source-qualified method identities**. The 39 repeated V1 plan methods are derived from the retained/S4 overlap. The final local source-host run separately passed all **121** I4 methods, with unchanged source bytes before/after. It repeats those same I4 methods: **1,001 combined executions still represent 841 distinct methods**. Individual copies of host suite logs and earlier draft runs are not counted again.

The two instrumented I4 suites report 334 pure-evidence subtest rows and 42 observation subtest rows per run. These 376 reported rows are separate from method counts. The other two I4 suites do not emit that instrumentation, so a total subtest count across all four is unknown. [METHOD_INVENTORY.json](METHOD_INVENTORY.json) binds methods to actual source AST definitions and workflow invocation order; [HOST_METADATA.json](HOST_METADATA.json) records the actual host commands, exits, environment and source hashes.

The host commands were `python -I -S -B` on each of the four named test modules. CI commands and retained-suite commands are preserved verbatim in source workflows and raw logs. Negative cases passing means they produced their expected rejection/uncertainty; it does not mean malformed evidence was admitted.

The composed I4 fixture invokes genuine location/history/Git readers and genuine host collection, with explicitly named historical-S, file-transport, platform/free-space and metadata substitutions. It makes ten real private-file ref queries and eight doubled metadata calls, preserves the full temporary filesystem inventory and leaves the candidate absent. Separate real disposable subprocess tests exercise output caps/timeouts/cleanup. Actual private ref A→B→A and directory rename/replacement cases demonstrate the limitations of sampling, not production exclusion.

## 5. Retained graph, originals and evidence arithmetic

Every retained source/test/workflow byte in the 84-input catalog remains unchanged. V4 still has **18 runtime entries, 19 import edges and 11 declared dependency edges**. The new tools are not imported or consumed by that graph, and no retained approval literal changes. Consequently I4 introduces no V4 runtime/helper dependency to add to its C/I catalog. The fresh I3 job nevertheless rebuilds its fixture publication, closure and identity and reruns actual authority/writer integration on the unchanged graph. A later proposal to make V4 consume I4 would require changed C/I and affected M06–M09 plus authority/writer integration review.

Inert evidence reconciliation completed with zero mismatches and no missing inputs. It checked all 96 captured source rows, test-method/command/count agreement, 21 I4 archive records, all 11 fresh I3 receipt originals and the supported original-byte/hash/tree/record joins. The decoded index contains **2,065 unique byte sequences, totaling 5,860,166 bytes, referenced at 3,919 locations**. The 11 decoded I3 receipt files total 14,766,042 bytes. Their shared original inputs are deduplicated only in the byte index; complete receipt originals remain available.

[EVIDENCE_ARCHIVES.json](EVIDENCE_ARCHIVES.json) indexes 29 lossless archives: 15 distinct decoded I4 records, 11 I3 receipt originals, the content-addressed byte bundle, archived fifth-finding RED sources, and the original text of the inert analysis utilities. Raw final host and all five scoped CI logs are also retained. [EVIDENCE_FORMAT.md](EVIDENCE_FORMAT.md) describes bounded decoding and provenance. [EVIDENCE_RECONCILIATION.json](EVIDENCE_RECONCILIATION.json) and [DECODED_ORIGINALS.json](DECODED_ORIGINALS.json) preserve full checks and original pointers. These utilities parse data/AST and do not import project modules or replay runtime acceptance.

One inherited I3 changed-plan after-mutation row remains pin-only: Git blob `d6ac0f8ebf6ab60e53c4fbb735d7132765885d3b`, SHA-256 `f9b9f84607b97cdd09f64d68a2f5f0b80734684f2f8fca2a1ef5ee36fcbded1e`. Its absent raw after-original is not reconstructed or promoted. This retained limitation and the first draft RED-source gap stay explicit; neither is counted as complete original-byte coverage.

## 6. Production limits and next review

[VERIFICATION_STATUS.md](VERIFICATION_STATUS.md) maps M05/M15/M16–M20 and retained integrations to exact methods, observed disposable mechanisms and remaining physical evidence owners. Actual Mac/volume qualification, production HTTPS and administrative ref control, independently authenticated decision/review/time sources, continuous namespace exclusion, restoration/permanent-destination policy and at-use controller evidence remain unqualified. Point samples, valid receipts, reference strings, fixture signatures and historical B1 material do not fill these requirements.

No real H/E/A/Q publication, grant, claim, writer dispatch or product output was issued. Native/Unity/Player production work is `NotRun`; all 18 real Player cells remain `NoCoverage`. `D5BLocalExecution` and `D5LocalValidation` remain `NotAuthorized`; R03, H2 and Human Review Gate flags remain false. This source acceptance request is not a physical or executable-admission request.

The next owner follows [INDEPENDENT_REVIEW_REQUEST.md](INDEPENDENT_REVIEW_REQUEST.md), inspects pushed source and existing evidence, and records `PassPostS4ReadOnlyQualificationToolingSourceOnly` or `ReturnRequired`. No project-test rerun, new CI dispatch, physical probe, source fix or Local operation is assigned. Primary owns material corrections. Independent review appends its verdict to LOCAL_VALIDATION and records a material return in RETURN_TO_WEB. The current Primary publication preserves both Local-owned files and the complete previous README/CURRENT_STATUS/WEB_TO_LOCAL bytes. A source pass precedes a separately authorized physical-qualification proposal; it does not authorize the next operation automatically.
