# Independent review — post-S4 increment 4

Date: **2026-12-04, America/Los_Angeles**. Role: Independent Review.

## Disposition: ReturnRequired

**Increment 4 is not independently accepted. Primary must correct I4-R01 before a new source-review decision.** The read-only location observer does not apply physical ancestor separation to the four B1 child histories. Different path spellings can therefore describe overlapping B1 histories while the observer reports `Observed` and the enclosing collector reports `Collected`. This contradicts the advertised point-in-time checks. It does not establish a current execution-authority bypass: every Local, production and runtime gate remains closed.

The source and evidence publication otherwise reconciled in the inspections described below. All five scoped CI records identify the exact tested source T, the freshly fetched issued log bytes match the archived originals, and the method totals match the source/workflow rosters. Those successful cases do not cover the newly identified ancestor-alias condition. A passing recorded suite is not acceptance of a missing case.

The complete structured audit, exact byte identities, method inventory, archive joins, source traces and conditional counterexample are in [INDEPENDENT_EVIDENCE.json](INDEPENDENT_EVIDENCE.json). The final disposition is also appended to [LOCAL_VALIDATION.md](../../../../../../Handoff/LOCAL_VALIDATION.md), and the bounded implementation return is appended to [RETURN_TO_WEB.md](../../../../../../Handoff/RETURN_TO_WEB.md).

## 1. Exact reviewed state and method

| Role | Exact commit |
|---|---|
| Accepted base B | `f62c7c467574d2fb3d6222a64f88cd98a02d0d0c` |
| Tested demo source T | `ec37ebe69fd98d21fdf92c6b4b561e099c5c3f56` |
| Tested demo source tree | `7a221e353fa7e5921369b1c39a517547586fff7f` |
| Submitted evidence child M | `62c340c10d25e829572a1efa39e9ddd877cdd72f` |
| Submitted evidence tree | `eef4ac020ea78c790f414ac900caa8941bb6355e` |

The Git objects establish T as a sole child of B and M as a sole child of T. B→T adds exactly twelve files: four modules, four test suites, one workflow and three packet documents. T→M has exactly sixty changes, all under `Docs/AssemblyShadow/`; it changes no implementation or workflow. Exact nonrecursive Git-tree inspection and tree-object arithmetic support these comparisons, rather than a recursive listing with an assumed completeness limit. The 84 retained inputs and the accepted V4 graph remain unchanged. The new qualification modules are outside that executable graph. [Evidence: `provenance`, `retainedIntegration`, `collector`.]

| Repository | Branch | Submitted pushed commit | Recorded Mac checkout |
|---|---|---|---|
| `night-outlook/hybridclr_demo` | `codex/assembly-shadow-r01b-h1` | `62c340c10d25e829572a1efa39e9ddd877cdd72f` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_demo` |
| `night-outlook/hybridclr` | `codex/assembly-shadow-r01b-h1` | `c3c232023724cbad565b85e9b2c3beea8ce2789a` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr` |
| `night-outlook/hybridclr_unity` | `codex/assembly-shadow-r01b-h1` | `948c0e3b4f8891481301770115e8ba4945eea6de` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_unity` |
| `night-outlook/il2cpp_plus` | `codex/assembly-shadow-r01b-h1` | `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/il2cpp_plus` |

Repository access, branch heads, exact commit objects, source originals, packet originals and the five CI records were freshly inspected through the GitHub Connector. The README and current WEB_TO_LOCAL handoff were read first, followed by the packet's review request, Primary report, implementation/procedure, accepted design/plan/matrix, source and existing evidence. The review used no missing state inferred from chat history. The Mac strings above are recorded locations, not observed physical checkout state.

Only reviewer-authored inert JSON, AST, byte hashing and Git-object arithmetic were performed. No project module was imported or executed, no project test or integration fixture was rerun, no CI was dispatched, and no Mac, Unity, native, Player, controller, writer, collector, assessor or reconciler operation was performed. Recomputed digests and source-derived Git objects below are review calculations, not new project executions or recovered physical originals.

## 2. Material finding I4-R01 — B1 child histories lack physical ancestor separation

**Owner:** Primary Implementation. **Severity:** material source-gate defect. **Disposition:** `ReturnRequired`.

### Required behavior

The accepted M16 case includes historical aliases. I4's `IMPLEMENTATION.md` states that the four B1 child roots are strict, pairwise-disjoint descendants of their B1 base and that protected locations obey physical separation rules. `OPERATOR_PROCEDURE.md` section 4 repeats the pairwise-disjoint requirement and rejection of overlapping physical identities. These promises concern an overlap already visible at an observation point. [Sources: implementation line 49; operator line 42; matrix M16 line 22; exact original identities in the structured finding and peer audit.]

### Source trace at T

All code paths below are under `Tools/AssemblyShadow/R03IR/D5Local/`.

| File and symbol | Exact Git blob | Relevant behavior |
|---|---|---|
| `d5b_qualification_observations_v1.py`, `observe_locations`, lines 348–376 | `032e7d99e1f976653141b9222829b7faa27c4dbd` | New I4 leaf composes AP5 and V2 custody observations at both boundaries and compares stable maps. |
| `d5b_local_admission_v2.py`, `separate` and `check_custody`, lines 502–537 | `443ce5c9662a478797637f0913900b565e329c1d` | Checks strict B1 lexical descent, then compares B1 child pairs using path equality and lexical `parents` only. |
| `d5b_five_identity.py`, `_observe_locations`, lines 182–194 | `ab4e9cbf796d4ab91602a14a9294d3773e75879c` | Requires six distinct history root identities. Other physical checks cover checkout pairs and workspace/history separation. |
| `d5b_runner_closure.py`, `_separate`, lines 106–114; `_observe_locations`, lines 132–150 | `2535bc14c31f1ff2d73fdb8c7be1d7dab605d990` | Already compares each endpoint identity with the other path's ancestor identities, explicitly for aliases/case folding. It is called for other protected pairs, but not for B1 child pairs. |
| `d5b_readonly_qualification_v1.py`, `_locations`, lines 244–269 | `0cd2350587baa355b2c0298f65759a8242dcc06b` | Checks returned paths, identities and stable samples; it does not supply the missing B1 ancestor comparison. |

The complete originals are indexed by length, SHA-256 and Git blob in `INDEPENDENT_EVIDENCE.json`; the observation leaf's helper literals match those exact retained originals. The finding concerns the new I4 composition's reliance on a weaker retained predicate. It does not request an unbounded change to the accepted retained implementation.

### Conditional source counterexample

This is a **static filesystem identity model**, not an observed Mac state and not an executed project regression. Assume a stable, non-symlink, case-insensitive directory tree where resolution preserves the supplied spelling. This is the class of alias explicitly considered by the retained AP2 helper's comment and physical comparison.

| Historical role | Declared path | Device/inode |
|---|---|---|
| `originalS` | `/vol/history/OriginalS` | `(1,100)` |
| `b1EvidenceBase` | `/vol/history/B1` | `(1,101)` |
| `b1Oneuse12` | `/vol/history/B1/Child` | `(1,102)` |
| `b1NativeHostRaw` | `/vol/history/B1/child/Nested` | `(1,103)` |
| `b1B2HostRaw` | `/vol/history/B1/Other1` | `(1,104)` |
| `b1Preflight` | `/vol/history/B1/Other2` | `(1,105)` |

The ancestor `/vol/history/B1/child` has identity `(1,102)`, exactly the physical directory named by `b1Oneuse12`. Thus `b1NativeHostRaw` is physically inside `b1Oneuse12`.

All six historical **root** identities are distinct, so AP5's history uniqueness check passes. All four B1 child spellings strictly descend from the exact B1 base. The lexical pair predicate does not recognize `Child` as the ancestor spelled `child`, so V2's child-pair condition passes as well. Workspace `/vol/ws`, runner `/vol/runner` and parent `/vol/evidence` can be physically disjoint from every history; original S can independently satisfy its exact comparator checks. Those other checks do not reject this model.

Repeated observations remain equal because the prohibited overlap is stable. The current source therefore has no rejection of this condition during the initial `locationsBefore` leaf, its repeated sample, the identities leaf or `locationsAfter`. Provided the unrelated host/identity checks succeed, the source can reach `Observed` and `Collected`. This is a conditional control-flow inference; no such returned report was generated during this review.

### Why this is a source return

Qualification of actual volume naming rules, independent custody, continuous exclusion and production provenance remains explicitly deferred. That deferral does not explain omission of a directly observable ancestor overlap from the point checks the tooling claims to perform. The existing physical comparator needs only endpoint and ancestor identities; it requires no naming experiment and no new production trust provider.

The archived positive fixtures use ordinary distinct B1 siblings. The existing observation negatives cover equal lexical role paths, an outside-base path, runner/parent overlap and symlinks. They do not cover distinct endpoint identities with an endpoint matching another child's ancestor. The root reviewer traced every involved layer and obtained a separate peer adjudication of the source/contract distinction. The observer subreview's identifier `I4-M16-01` is the same finding, normalized to **I4-R01** in the final disposition; it is not a second return.

### Bounded correction and rereview evidence

1. Add an I4-owned physical separation check for **all six unordered pairs of the four B1 child roles**, using the pinned AP2 `_separate` helper or an equivalent endpoint/ancestor identity check. Preserve the legitimate strict containment of all four beneath the common B1 base. All 84 retained inputs can remain unchanged.
2. Add a clearly labeled regression for distinct child root identities where one root equals another child's ancestor identity, including role/order coverage and a genuinely disjoint positive control. A deterministic identity double may exercise this source condition; label it as such. It must not be described as Mac qualification.
3. Preserve failed-stage observations and demonstrate that the new condition rejects in the initial location stage before host/identity/later collection. Exercise the later-sample rejection/progress boundary where applicable. Do not convert partial evidence into a completed stage.
4. Update affected new leaf/catalog literal pins and refresh the bounded source-host/CI evidence required by the existing workflow. Publish the corrected exact tested source and its documentation-only evidence child, retaining original byte identities and explicit substitution labels.
5. Request independent rereview. Keep Local execution, physical qualification, production controls, executable admission, Unity/native/Player operations and the next milestone closed. The independent reviewer has made no implementation correction and has run none of those operations.

The current handoff does not instruct this reviewer to perform Primary's corrective work. That return is recorded in `RETURN_TO_WEB.md` for Primary's next turn.

## 3. Verified source behavior and remaining limits

### Acyclic collection and pure assessment

The collection request has exactly seven pre-review fields. The observation binds that request. Later review/subject/decision references enter a separate assessment basis; claims bind that basis. I independently verified the six acyclic fixture originals and eighteen cross-original joins, including request, observation, synthetic review, synthetic subject, basis and claims. The all-positive and acyclic fixtures supply ten embedded-original occurrences. All four supplied byte arrays/pins are checked before the assessor parses the first original. Strict parsing rejects duplicate keys, invalid UTF-8, nonfinite numbers and bounded-shape violations. [Evidence: `pureContract`.]

The pure result remains `ConsistentDeclaredBindings_Unqualified`. Its scope keeps supplied stage payloads opaque; referenced originals' contents, actual review coverage, authenticated origins, trusted current time and real control mechanisms are not independently established by matching declared references. The ten obligations, ten bindings and eight non-substitutes match the pinned retained adapter. The implemented principal rules match the documented contract: reviewer differs from approver, and custodian differs from controller/reviewer/approver. This review does not invent an additional all-four independence condition.

The fifth internal correction's exact RED source/test originals are archived: source Git blob `386cb53e4ae6ceea94b7a8178b4bee9c06ccec6e` and test Git blob `a51a4d7dd91860edce6b8c77fcdf166ce7cdc4bb`. Their old late-field request explains the acyclic-order failure. The final pure suite has 48 methods. The first four internal RED findings lack their exact old source original; their logs are historical observations, not a basis for an exact-old-source replay claim. No RED or GREEN case was rerun here.

### Fixed collector and caller-side joins

The CLI reads, bounds and authenticates all three leaf originals before executing those captured bytes in private module slots. The observation leaf captures nine retained helper/configuration inputs before use. Import container identities/contents and private aliases are restored. The public operations provide no general callback, transport or report-injection parameter. These are properties of a trusted installation; they do not sandbox a hostile interpreter or attest a production OS. [Evidence: `collector`, `observers`.]

The collector sequence is `locationsBefore → host → identities → locationsAfter`. Exact typed checks join returned namespace/location/original-S maps, host machine/boot/Unity/space, all five requested local commit/tree/ref identities, remote identities and repeated boundary maps. A failed returned leaf preserves the returned report and collector join failure; earlier stages remain recorded and later stages are not invoked. Original-file reads and nested report sizes are bounded. The pure `assess` operation performs no probes. The missing B1 child-pair physical check remains material despite these other checks.

Two whole-collector archives were independently reconciled with their named source substitutions. Their captured observer and collector bytes differ only in the declared original-S/pin substitutions; their private AP5 copy appends the declared file-transport seam. Both archives join all four stages, nine helper pins in three observation calls, ten real private-file ref responses and eight explicit host metadata doubles. Source-derived arithmetic reconstructs the five disposable checkout commits/trees and their index-size facts. That reconstruction is not represented as an archived raw commit original. The archived unchanged-filesystem assertion and digest are retained as fixture assertions; full inventory bodies are not available for independent reproduction.

### Host, namespace and receipt semantics

The host reader uses fixed metadata commands, a fixed environment and closed stdin, bounds each stream to 1 MiB, enforces the 45-second subprocess deadline and bounded cleanup, brackets executable identities, and distinguishes complete stream digests from retained prefixes. The ioreg output deliberately retains the selected UUID and stream digests rather than its full raw text. The review does not manufacture those omitted originals. Blocking filesystem behavior and OS/interpreter/tool provenance remain explicit assumptions. [Evidence: `observers`.]

The observation fixtures preserve their actual mechanisms and substitutions: disposable checkouts and filesystem entries, real private-file Git reads, a substituted historical comparator, synthetic Mac/tool metadata and a receipt fixture tuple separate from the AP5 tuple. Namespace relocation and move-and-restore ref examples demonstrate why matching samples cannot establish continuous control. No file transport is relabeled as production HTTPS.

The V2 receipt projection validates physical structure and original products while leaving writer result, command result, output creation and publication outcome unknown where no authoritative completion observation exists. Response delivery remains unobserved and retry remains false. A different inspection path reports the current comparison while relocation history stays `Unknown`; it does not infer whether the directory was moved, copied or created there. All eighteen receipt cells retain `NoCoverage`/`NotRun`. The enclosing reconciler preserves failures without claiming completion or creating a new candidate. [Evidence: `observers`, `collector`.]

### Fresh retained I3 evidence

All eleven retained I3 receipt archives were freshly decoded from this I4 publication and matched to the newly retrieved I3 job transcript. Ten integration packets yielded eighty original record arrays and 180 runtime-pin comparisons. Independent Git arithmetic reconstructed their source/runner/review/Q relationships, exact two-leaf runner publication, 18 runtime entries, 19 import edges and 11 dependency edges. The changed-plan after-mutation row remains pin-only: its recorded Git blob is `d6ac0f8ebf6ab60e53c4fbb735d7132765885d3b` and SHA-256 is `f9b9f84607b97cdd09f64d68a2f5f0b80734684f2f8fca2a1ef5ee36fcbded1e`. A matching source-derived appended-newline digest does not supply missing after bytes. [Evidence: `retainedIntegration`.]

The identity audit joined 34 complete observations, 340 checkout rows, 340 remote rows, 340 private-file queries and 884 location rows. The changed-input case preserves four completed source rows and no runner row in its rejected `postIdentity/localBefore` observation; it has no additional remote query. The controller-death case preserves three completed identity calls in a predeath sidecar, not a returned bootstrap result. A later duplicate attempt is separately counted and does not restore release authority. [Evidence: `retainedIdentities`.]

The controller ledger supplies 32 cases, 256 initial record originals, 1,064 available Git-object instances and 53 prerequisite/provenance sets. Their object identities, witness/intents, transitions, provider references and review/Q joins reconcile. Fixture signature keys are intentionally absent, so this review checks source and original bindings without claiming independent HMAC reverification or production origin authentication. [Evidence: `retainedController`.]

## 4. CI, host and original-byte accounting

All five scoped provider records show attempt 1, success and the exact T head. Freshly fetched issued job logs match the archived bytes, including BOM/newlines; job and step metadata also match. Method counts were derived independently from exact source AST, workflow commands and complete raw log records. [Evidence: `provenance`, `methodReconciliation`.]

| Scoped CI group | Run ID | Job ID | Method executions |
|---|---:|---:|---:|
| I4 qualification | 47291854503 | 144901896690 | 121 |
| I3 controller/writer | 47291854577 | 144901896927 | 105 |
| I2 publication/identity | 47291854452 | 144901896730 | 86 |
| S4 | 47291854420 | 144901896532 | 253 |
| Retained suite | 47291854485 | 144901897164 | 315 |
| **Scoped CI total** | | | **880** |

The 880 CI executions contain **841 distinct method identities**. The 39 repeated V1-plan methods occur in two groups and are counted once in the distinct total. The separate I4 host run has **121 methods**, distributed 48 pure, 27 host, 15 observations and 31 collector. It repeats the I4 CI method identities. The combined count is therefore **1,001 executions across the same 841 distinct methods**. Per-suite host log bytes/digests reconcile with the combined archived host original.

The instrumented telemetry records 334 pure-assessor subtest rows and 42 observation subtest rows per I4 run. These 376 rows cover only two of four I4 suites; they are not additional methods and the all-four-suite subtest total remains unknown. The separate B1 ancillary success and four cancelled ancillary workflows are outside the five scoped passed totals. No claim that every workflow passed is made.

There are **29 independently decoded and pinned archives**: fifteen distinct I4 records, eleven I3 receipts and three supporting bundles. Twenty-one I4 transcript record occurrences map to those fifteen I4 originals. Eleven I3 chunk streams map exactly to eleven archives containing **14,766,042 decoded bytes**. The content-addressed bundle contains **2,065 distinct original byte sequences totaling 5,860,166 bytes**, and all **3,919 reference pointers** were resolved and checked. Every supported byte-length, SHA-256 and Git-object identity check matched. Evidence integrity does not remedy I4-R01 or establish a missing physical fact. [Evidence: `archiveReconciliation`.]

## 5. Publication ownership, exit state and next action

This independent review publishes only the packet's two review files and append-only additions to `Handoff/LOCAL_VALIDATION.md` and `Handoff/RETURN_TO_WEB.md`. The prior bytes of both Local-owned records are preserved. Primary-owned README, CURRENT_STATUS and WEB_TO_LOCAL, the submitted source, workflows, retained inputs and archived Primary originals remain unchanged. The containing independent-review commit is a documentation-only child of M; its actual pushed SHA is reported in the final handoff rather than invented inside its own contents.

The exit disposition is **`ReturnRequired`**. I4 source acceptance is withheld pending Primary's bounded I4-R01 correction and independent rereview. No physical-qualification proposal is accepted and no subsequent milestone is entered by this result.

The following remain unchanged: `approvedEnvelopeGitBlob=null`; `independentlyReviewedExecutableAdmission=Pending`; `explicitUserLocalApproval=NotAuthorized`; `WEB_TO_LOCAL=CLOSED_NO_LOCAL_EXECUTION`; `D5BLocalExecution=NotAuthorized`; `D5LocalValidation=NotAuthorized`; `R03Accepted=false`; `H2Passed=false`; `ReadyForHumanReviewGate=false`; and all claim, dispatch, write, native-build, Player-launch, production-qualification and origin-authentication permissions false. Native, Unity and Player validation are `NotRun`; all eighteen real Player cells remain `NoCoverage`.

Recorded Mac paths, physical qualification, production HTTPS, protected source/runner/approval refs and administrative/recovery routes, independent custody and exclusion, trusted time, authenticated decision/review origins and executable admission remain open. These limits are preserved even for the source/evidence portions that reconciled successfully.

**Copyable continuation for Primary:** `Read Handoff/LOCAL_VALIDATION.md and Handoff/RETURN_TO_WEB.md at the latest pushed review commit, correct I4-R01 only, republish exact source/evidence for independent rereview, and keep CLOSED_NO_LOCAL_EXECUTION.`

---

## Independent reinspection of the pinned handoff — 2026-12-04

**Disposition: `ReturnRequired`. I4-R01 remains open and owned by Primary Implementation.** This fresh review independently confirms the missing physical ancestor comparison between the four B1 child histories. No additional material finding was established in the pure assessor, host collector, receipt reconciliation, preservation, or original-evidence checks described here. The valid recorded evidence remains valid within its stated fixture/source scope.

### Submitted revision and observed publication state

The reviewed implementation remains `ec37ebe69fd98d21fdf92c6b4b561e099c5c3f56`, tree `7a221e353fa7e5921369b1c39a517547586fff7f`. The submitted evidence remains `62c340c10d25e829572a1efa39e9ddd877cdd72f`, tree `eef4ac020ea78c790f414ac900caa8941bb6355e`. The source's sole parent is accepted base `f62c7c467574d2fb3d6222a64f88cd98a02d0d0c`; the submitted evidence's sole parent is that exact tested source.

At this review's initial branch read, the demo branch had already advanced to `b725561f380e09278342faa1689ae0d3cbeb19ac`, an existing independent-review child of the submitted evidence. Its entire delta contains the two review files and the two Local-owned handoff records. It changes no source or original Primary packet input. The three sibling feature heads still match `c3c232023724cbad565b85e9b2c3beea8ce2789a`, `948c0e3b4f8891481301770115e8ba4945eea6de`, and `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3` respectively. The submitted evidence commit was therefore not relabeled as the current branch head.

This publication extends that existing review state. It preserves the preceding report text and both complete Local-owned records as exact byte prefixes, retains the earlier machine audit sections, and records the earlier publication metadata explicitly before updating the current publication/report identities. The new `independentReinspection` object in [INDEPENDENT_EVIDENCE.json](INDEPENDENT_EVIDENCE.json) contains this review's independent calculations and scope. Source reviewers established their source traces before consulting the previous report for publication preservation. The recorded Mac checkout paths remain physically unverified.

### Independent confirmation of I4-R01

The accepted design requires the B1 evidence base's four child roles to be pairwise physically disjoint. At the tested source, `d5b_qualification_observations_v1.py::observe_locations` (lines 348–376; blob `032e7d99e1f976653141b9222829b7faa27c4dbd`) composes two checks:

- AP5 `_observe_locations` checks that the six history endpoints have distinct `(device, inode)` identities (`d5b_five_identity.py`, lines 182–194; blob `ab4e9cbf796d4ab91602a14a9294d3773e75879c`).
- Retained V2 `check_custody` checks the B1 children's lexical ancestry and calls lexical `separate()` on their six pairs (`d5b_local_admission_v2.py`, lines 502–537; blob `443ce5c9662a478797637f0913900b565e329c1d`).

Distinct endpoints do not prove disjoint directory subtrees. In the conditional filesystem model described above, `/vol/history/B1/Child` and `/vol/history/B1/child/Nested` can have different endpoint identities while the first endpoint equals an ancestor identity of the second. Both path strings are beneath the declared B1 base, the lexical separation predicate succeeds, and repeated samples can be stable. The actual omitted fact is physical ancestry. This remains a static source counterexample with explicit alias assumptions; this review did not run a regression or inspect a real Mac volume.

The request schema, actual collector-return checks, outer before/after comparison, and pure assessor supply no compensating physical ancestor comparison. The current history regression covers missing roles, duplicate root spelling, outside roots, runner overlap, and an evidence parent equal to the B1 base. It does not cover distinct endpoints joined by an aliased ancestor (`test_d5b_qualification_observations_v1.py`, lines 312–332; blob `14976bbcf3a2aa55eb30182ce0c32d28c11ca3ba`).

The retained AP2 `_separate()` already compares each endpoint identity with the other path's ancestor identities (`d5b_runner_closure.py`, lines 106–114; blob `2535bc14c31f1ff2d73fdb8c7be1d7dab605d990`). Applying that comparison in the new I4 observation layer is a bounded correction. The issue concerns an advertised observation-time check; continuous custody, production authentication, and live execution authority remain separate open requirements.

### Independently checked source and evidence relationships

The live Git-tree inspection reconstructed **57 complete nonrecursive tree objects**, compared **38 tree pairs**, and resolved **158 fetched-source/evidence/canonical paths** to their exact blobs and modes. These counts include the later review-document boundary and supporting path resolutions. The implementation boundary independently yields exactly **12 regular-file additions**, zero existing-path modifications or deletions, and all **84 retained inputs unchanged**. The evidence boundary independently yields exactly **60 Docs-only changes: 57 additions and three modified canonical headers**. The three old canonical suffixes and the two incoming Local-owned originals match their recorded byte lengths, SHA-256 values, and Git blobs.

The fixed V4 catalogs retain **18 runtime entries, 19 import edges, and 11 dependency edges**. All catalog pins match captured originals and the retained-input audit; no new I4 module enters the executable dependency graph. The new collector's three fixed leaves and observation helper's nine fixed inputs match their literal pins. Static review confirms capture and authentication before leaf execution, fixed collection order, real return-value joins, failure retention, and the successful observation's 4 MiB bound. This review did not execute those paths.

All five CI runs were independently read through the provider, including job/step records and original issued decoded UTF-8 logs. Every issued log is byte-for-byte equal to its committed copy, including the preserved BOM and line endings; every run is successful at the exact tested source.

| Group | Existing run | Recorded method executions |
|---|---|---:|
| I4 qualification | [47291854503](https://github.com/night-outlook/hybridclr_demo/actions/runs/47291854503) | 121 |
| I3 controller/writer | [47291854577](https://github.com/night-outlook/hybridclr_demo/actions/runs/47291854577) | 105 |
| I2 executable runner | [47291854452](https://github.com/night-outlook/hybridclr_demo/actions/runs/47291854452) | 86 |
| S4 | [47291854420](https://github.com/night-outlook/hybridclr_demo/actions/runs/47291854420) | 253 |
| Retained source-host | [47291854485](https://github.com/night-outlook/hybridclr_demo/actions/runs/47291854485) | 315 |
| **Five scoped CI groups** | | **880** |
| Separate recorded I4 source-host run | `logs/HOST_TESTS.log` / `HOST_METADATA.json` | **121** |

The method inventory was derived independently from source AST, exact workflow invocation order, raw method/result lines, and unittest summaries before comparison with the supplied inventory. The CI union contains **841 distinct identities**; exactly **39 V1 plan methods** occur in both S4 and retained CI. The host run repeats exactly the I4 identities, giving **1,001 combined executions and the same 841 distinct methods**. The source inventory also contains three out-of-scope D5Admission test files; their 133 methods are excluded from these execution totals. Both docstring display occurrences match their source AST. All four host-suite bodies match their recorded lengths and hashes after separating the combined log's command headers and one separator LF per suite.

Each I4 run reports **334 + 42 = 376 subtest rows** from two instrumented suites. The other two suites do not publish row totals, so the all-four-suite row count remains `Unknown`. No subtest row or inert review calculation is counted as a new project test success. Ancillary workflows remain outside the five scoped totals.

All **29 archives** passed archived-file, compressed-stream, and decoded-original identity checks with exactly one complete XZ stream. Direct log extraction matches all **21 I4 archive references to 15 distinct decoded records**, and all **11 I3 receipt originals** match the original `I3_RECEIPT`/ordered `I3_BYTES` blocks. The independent byte audit verifies **2,065 unique originals totaling 5,860,166 bytes**, every **3,919 indexed reference**, declared original metadata, and available complete/prefix stream labels. Index paths containing literal slashes in harness filenames were resolved uniquely against original dictionary keys; no original was reserialized to create an identity.

The retained integration inspection checks ten controller/writer cases and 32 controller-race cases. It joins the available H/E/A/C/I/Q originals, transformed writer, runtime catalogs, commit parents, transition records, product manifests, and exact cell originals. The evidence contains **34 complete AP5 observations and 340 private-file ref query rows**, including the predeath sidecar once. Stable returns, changed-plan rejection before claim, uncertain claim/dispatch acknowledgements, withdrawal, truncated response, worker deaths, and controller death remain separate recorded outcomes. The valid full truncated-response original differs from delivered bytes by exactly two trailing bytes; existing products do not turn the controller's rejected completion into success. The dead controller has no returned result, and its captured sidecar remains explicitly in progress. These are inert checks of recorded outcomes and joins, with no semantic runtime replay.

### Assessor and receipt conclusions

The pure assessor authenticates all four originals before parsing; the collection request has seven fields and precedes observation, downstream review/subject, later basis, and claims. The archived six-original chain, all ordered pins, and operation references reconcile. Exact retained inventories remain ten obligations, ten bindings, and eight non-substitutes. The strongest result remains `ConsistentDeclaredBindings_Unqualified`; collector-stage payloads and referenced subject/review/control contents do not receive semantic or production authentication credit.

Receipt reconciliation consumes the genuine retained V2 projection and preserves exactly five successful physical files, four ordered manifest members excluding the manifest, and eighteen `NoCoverage`/`NotRun` cells. Original-byte capture joins the inspected ledger and brackets directory identity. Current path mismatch remains separate from `relocationHistory=Unknown`. Structure supplies no unknown creation count, ownership, prior custody, cleanup, writer return, command exit, response delivery, retry permission, or power-loss durability. No additional material receipt finding was established.

### Bounded Primary return and stop

Primary should add physical ancestor separation for every pair of the four B1 child roots during both I4 location passes, preserve the retained helper bytes, add the omitted ancestor-alias regression with truthful fixture labels, update the changed I4 leaf/collector pins, and republish corrected immutable source plus renewed exact-source evidence and method inventories. A new independent review must assess that corrected checkpoint. This review performs no correction.

The inherited after-mutation plan entry remains **pin-only**. The first internal RED sequence still lacks its exact old source original; its failure log is preserved and receives no exact-source replay credit. The separate acyclic RED source/test originals and their recorded failed log are independently hashed but were not executed. OS/interpreter/tool trust, cooperative read limits, retained Git capture limits, actual Mac/volume properties, production HTTPS/ref administration, independent origins/current time, and continuous custody remain open as documented.

`approvedEnvelopeGitBlob=null`; `independentlyReviewedExecutableAdmission=Pending`; `explicitUserLocalApproval=NotAuthorized`; `WEB_TO_LOCAL=CLOSED_NO_LOCAL_EXECUTION`; `D5BLocalExecution=NotAuthorized`; `D5LocalValidation=NotAuthorized`; `R03Accepted=false`; `H2Passed=false`; `ReadyForHumanReviewGate=false`. Claim, dispatch, write, native-build, Player-launch, origin-authentication and production-qualification permission remain false. Native/Unity/Player operations remain `NotRun`; all 18 real Player cells remain `NoCoverage`/`NotRun`.

**Stopped after independent source-review publication.** No project test rerun, CI dispatch, project import/evaluation, collector/assessor/reconciler invocation, physical probe, candidate creation, implementation fix, authority publication, native build, Unity operation, or Player operation was performed.
