# I4-R01 correction verified at source-host scope

December 4, 2026 (America/Los_Angeles). **Primary verification is complete; independent source rereview is pending. `CLOSED_NO_LOCAL_EXECUTION` remains in force.**

The correction is implemented at `night-outlook/hybridclr_demo@66a2c8ee0a624a6c1dd2628fc14430b492cfd789`, tree `9b11745b4b85d549eaba706a9316c3c372679c15`. This continuation found that source already pushed and completed its verification and evidence handoff. It makes no further source correction. The containing evidence publication is a documentation-only sole child of that tested source; its actual pushed commit is supplied in the external handoff.

## 1. Returned defect and resulting behavior

Both incoming independent reviews returned I4-R01: the four B1 child histories were checked for distinct endpoint identities and lexical separation, but not for physical ancestor overlap through another path spelling. Stable repeated maps could therefore coexist with one history physically beneath another. The incoming return is preserved at `96fd736dcc9793a85f43f33556052c34c5e613c9`, tree `c3790f2e19f6ea0f5a081f21afb6c574b0629303`. Its earlier review of source `ec37ebe69fd98d21fdf92c6b4b561e099c5c3f56` and evidence `62c340c10d25e829572a1efa39e9ddd877cdd72f` retains its original `ReturnRequired` disposition.

The corrected `observe_locations` checks all six unordered pairs of `b1Oneuse12`, `b1NativeHostRaw`, `b1B2HostRaw` and `b1Preflight` in both inner `before` and `after` samples. It uses the unchanged pinned AP2 `_separate`, which compares each endpoint's physical identity with the opposite endpoint and ancestors in both directions. Genuinely disjoint children may share the common B1 base. The retained V2 strict-descendant checks still follow successful physical separation.

Rejection occurs after the namespace and AP5 map for the affected sample have been captured, before that sample's V2 custody and original-S completion. The reason identifies the sample and both roles. Earlier completed observations remain available; failed-sample completion is never fabricated. The collector's fixed observation-leaf blob and SHA-256 now bind the corrected bytes.

The same leaf handles both outer location calls. An early failure leaves `Rejected / NotRun / NotRun / NotRun`, with no host or ref observations. A final location failure leaves `Observed / Observed / Observed / Rejected`, retaining the earlier successful namespace, host and five-identity observations and the actual failed leaf report. Neither failure becomes `Collected`.

## 2. Exact change and preservation boundary

The complete P-to-T tree comparison contains exactly these five paths:

| Path under the repository | Change |
|---|---|
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_qualification_observations_v1.py` | Add the six-pair physical ancestor comparison in both samples. |
| `Tools/AssemblyShadow/R03IR/D5Local/d5b_readonly_qualification_v1.py` | Update only the observation leaf's two byte pins. |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_qualification_observations_v1.py` | Add the 24-case negative, genuine nested-child control and original evidence output. |
| `Tools/AssemblyShadow/R03IR/D5Local/test_d5b_readonly_qualification_v1.py` | Add the four outer/inner failure cases and their original reports; retain the whole-collector control. |
| This directory's `CORRECTION.md` | Record bounded design, regression plan, preservation and remaining gate. |

Root reconstructed and hashed all 25 nonrecursive Git tree objects used for this comparison. The 84 retained catalog inputs match exact byte lengths, SHA-256 and Git blobs. Retained AP2/AP5/V2, workflows, approval literals and the V4 graph remain unchanged: 18 runtime entries, 19 import edges and 11 dependency edges. No I4 tool enters that execution graph. The three sibling feature source pins are unchanged.

The source-host snapshot contains 94 exact Connector-fetched files: the 84 retained inputs, eight I4 modules/tests, the I4 workflow and retained-input catalog. Three additionally inspected planning documents bring `SOURCE_INPUTS.json` to 97 entries. The source snapshot remained byte-identical after both verification variants. These are scoped source extractions, not claims that the recorded Mac checkouts were inspected.

The evidence publication preserves every previous README, CURRENT_STATUS and WEB_TO_LOCAL byte as a historical suffix and leaves both Local-owned canonical files unchanged. It preserves the incoming independent reports, earlier Primary packet, source files and workflows. `SOURCE_TREE_DELTA.json`, `RETAINED_PRESERVATION.json` and `CANONICAL_PREFIX_PRESERVATION.json` provide exact identities.

## 3. Focused old-runtime reproduction and corrected results

The separate RED harness copies the corrected source snapshot, then replaces exactly the observation module and collector with their original parent bytes. The new regression tests remain unchanged. This is an explicitly mixed old-runtime/new-test harness, not the original old test suite or an invented Git source commit. Its exact originals, commands, raw stdout/stderr and pin manifest are preserved in the host bundle and `RED_HARNESS.json`.

| Focused behavior | Original runtime in RED | Corrected runtime in GREEN |
|---|---|---|
| Six pairs × two ancestor directions × two inner samples | All 24 returned `Observed`; the negative method reports 24 assertion failures, exit 1. | All 24 reject at the selected sample. |
| Genuine disjoint nested children | `Observed`; positive method passes, exit 0. | `Observed`; positive method passes. |
| Both outer calls × both inner samples | All four returned `Collected`; the negative method reports four assertion failures, exit 1. | All four reject at the selected outer/inner stage. |
| Genuine disjoint whole collector | `Collected`; positive method passes, exit 0. | `Collected`; positive method passes. |

The original `Observed` and `Collected` results are present in emitted records; they were not inferred from exit codes. RED has four method executions: two intentionally failing negative methods and two passing controls. These executions are excluded from corrected-source pass totals.

The ancestor model creates actual distinct disposable history endpoints and changes only one selected intermediate identity returned by the private AP2 directory reader. The physical comparator, AP5 reader, V2 checks and collector remain genuine. The tests check attempted and completed stages, earlier/failed maps, import restoration, unchanged inventory, absent candidate and closed authority. Initial collector failure records zero host metadata calls and zero ref queries; final failure retains eight host metadata calls and ten file-ref queries. The actual Linux directories are disjoint; no Mac naming behavior is claimed.

## 4. Full corrected-source verification

The fresh Primary host run used Python 3.12.16 on Linux x86_64, Git 2.56.1. It ran the four exact I4 suites with `python3 -I -S -B <test-file> -v`: evidence 48, host 27, observations 17 and collector 32 methods. **All 124 methods passed, with four exit-zero results.** `HOST_METADATA.json` records exact commands, directories, timings, interpreter identity and separate complete stdout/stderr streams. The host evidence is distinct from the existing exact-source Python 3.11 CI runs.

| Exact-T CI scope | Run ID | Job ID | Suites | Method executions |
|---|---:|---:|---:|---:|
| I4 qualification | 47310631650 | 144964765492 | 4 | 124 |
| I3 controller/writer | 47310631596 | 144964765920 | 6 | 105 |
| I2 publication/identity | 47310631739 | 144964766197 | 4 | 86 |
| S4 | 47310631644 | 144964765975 | 11 | 253 |
| Retained source-host | 47310631602 | 144964765502 | 11 | 315 |
| **Scoped CI total** | | | **36** | **883** |

All five runs are successful push runs at T, attempt 1, with one successful job each; all 87 recorded steps succeeded. Their workflow commands, exact source AST, verbose method lines and 36 count/OK footers reconcile. The 39-method retained plan-authority suite runs in both S4 and retained, leaving **844 distinct methods across 35 distinct suite files**. The 124-method host run repeats exactly the I4 CI set. Combined corrected-source evidence therefore contains **1,007 successful method executions across the same 844 distinct methods**.

Each GREEN I4 run separately emits 334 evidence-suite and 66 observation-suite instrumented subtest rows, or 400. These rows are not additional methods. The all-four-suite subtest count remains unknown because only two suites emit counters.

Four ancillary workflows (`47310631580`, `47310631590`, `47310631779`, `47310631664`) were cancelled. Another Native B1 source/host run (`47310631758`) succeeded. All five ancillary runs are excluded from the scoped totals; this report does not assert that every workflow succeeded. This continuation retrieved existing CI evidence and dispatched no new CI run.

## 5. Original-byte evidence and reviewability

The CI bundle preserves 3,572,470 bytes of issued decoded job logs, including their UTF-8 BOMs and original LF endings, full run/job/step metadata, exact workflow/test source originals, emitted record bytes and inert inventories. Eleven I3 XZ streams and three I2 gzip streams were reassembled from contiguous ordered base64 fragments. All 15,159,425 decoded bytes match the declared lengths and SHA-256 values. JSON reserialization was not used to recreate an original identity.

The separate inert nested-original audit checks supplied base64/UTF-8 records, recursively inspecting embedded JSON without importing project modules. It verifies 465 unique original byte sequences totaling 4,014,075 bytes, with 726 occurrences and zero supported-check mismatches. Supported checks include declared lengths, SHA-256, Git blob and commit identities. This bounded integrity audit is not a complete semantic replay of all retained controller cases. Referenced data with no original bytes is not reconstructed; the inherited changed-plan after-mutation record remains pin-only.

The host archive contains all 16 raw stdout/stderr streams, execution metadata, focused outcomes, exact old/new runtime and regression originals, pre/post preservation checks and a nested 94-file source snapshot. `EVIDENCE_ARCHIVES.json` binds both complete bundles, the CI bundle's ordered text parts, their compressed/expanded identities and every regular-file member. `EVIDENCE_FORMAT.md` explains bounded inert inspection. The two bundle wrappers contain archival bytes only; they are not execution instructions.

Internal source review found no concrete material issue within this correction. Its reasoning and limits are recorded in `INTERNAL_SOURCE_REVIEW.md`. It supplies supporting Primary evidence and does not replace independent adjudication.

## 6. Bootstrap, operational state and next owner

Fresh Connector reads confirmed all four canonical repository identities, feature branches and read/write permissions. Disposable tree/commit/ref-update smokes passed with exact remote commit readback in all four repositories. Branch `codex/connector-smoke-i4-r01-20261204-42beee21` remains in each repository because the Connector exposes no branch-deletion operation. The complete receipts are in `BOOTSTRAP_SMOKES.json`. These are operational transport checks, not product acceptance evidence.

Actual Mac paths/volume properties, production HTTPS and source/ref administration, continuous independent custody, authenticated origin/time and executable admission remain unqualified. The comparator provides sequential point observations, not an atomic snapshot or exclusion between reads. The strongest pure assessor result remains `ConsistentDeclaredBindings_Unqualified`; its collector-stage payloads and referenced-record semantics retain their documented limits. No new package, native library, generated build output or Player build was produced.

`WEB_TO_LOCAL=CLOSED_NO_LOCAL_EXECUTION`; `D5BLocalExecution` and `D5LocalValidation` remain `NotAuthorized`; `approvedEnvelopeGitBlob=null`; executable independent admission remains `Pending`; explicit Local approval remains `NotAuthorized`. No production H/E/A/Q publication, grant, claim, writer dispatch or product output was issued. Native, Unity and Player remain `NotRun`, all 18 real Player cells retain `NoCoverage`, and R03/H2/Human Review Gate flags remain false.

The next owner independently rereviews the corrected T/M pair and existing evidence, explicitly adjudicating I4-R01 as part of `PassPostS4ReadOnlyQualificationToolingSourceOnly` or `ReturnRequired`. `INDEPENDENT_REVIEW_REQUEST.md` and the updated canonical handoff specify the scope and output paths. Primary stops at that source gate; no physical qualification or later operation follows automatically.
