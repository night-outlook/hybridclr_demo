# Independent source review — P01 preserved-record reader R05

**Verdict: PassPreservedRecordReaderSourceOnly.**

Request: **D5B-P01-RECONCILIATION-READER-R05**. Reader: **1.0.3**. Review date: **2026-12-07, America/Los_Angeles**. Role: independent source reviewer, separate from Primary Implementation and Local Validation.

**INV-05 is closed within the assigned cleanup-interruption scope. The user-reported R04 OUT-01 closure is preserved. No material finding or remaining counterexample was found in this bounded review. Production remains CLOSED_NO_LOCAL_EXECUTION.** This result accepts the reviewed source behavior and its evidence; it supplies no Local invocation or executable admission.

## 1. Exact subject and publication identities

Repository: `night-outlook/hybridclr_demo`. Branch: `codex/assembly-shadow-r01b-h1`.

| Object | Exact identity |
| --- | --- |
| Incoming handoff B | `04da2f9aec00e122dc4f59a638b6d9a05bbf929e` |
| B tree | `f91498db155f61b6b0be4c839facca1328ccf4d2` |
| Corrected source P | `a9e0901e4675157a6bb5e19668aff215a9b8f31b` |
| P tree | `a02649b158112e78877a3b04849df0e6757ece5a` |
| P sole parent | B |
| Containing Primary handoff H | `cb8a718b94457dd03c519d835de831345bd584a5` |
| H tree | `444de66e9ecde6354e7475c3b1654e9f59fb2a07` |
| H sole parent | P |

The independent review is an append-only documentation child of H. Its actual commit identity is supplied by the external publication readback; no document claims to embed its own containing commit ID. This directory is separate from the preserved Primary R05 packet.

Fresh GitHub Connector reads authenticated the exact commit objects, complete comparisons, file originals and tree objects. The reviewer recomputed **53 nonrecursive Git tree objects**, resolved **222 B/P/H path bindings**, and checked **74 fetched originals** by byte length, SHA-256 and Git blob. The comparison also rehashed **45 incoming originals** and bound their blobs to B's actual trees, rather than assuming prior workspace state.

Complete deltas:

- **B → P: 15 paths**, seven modifications and eight additions. The additions are two tests and six R05 source documents. Only the inventory predicate changes executable behavior; the other non-generated modifications are version/request metadata.
- **P → H: 19 paths**, seventeen additions and two canonical prefixes, all under `Docs/AssemblyShadow`. No source, test, old evidence, capture/continuation or Local-owned file changes occur in H.
- The declared source and containing-handoff path/status lists match these complete tree-derived deltas exactly.

The implementation root is `Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1`.

| Generated artifact | Bytes | SHA-256 | Git blob |
| --- | ---: | --- | --- |
| `p01_reconcile_v1.py` | 156028 | `921d61a49f3a9636d0d46e70760e0e130b865982a399401aa009620778f30ba8` | `fd28e4eacd3aa8548786c9594b7b34e2bb729265` |
| `LAUNCH_SPEC.json` | 54191 | `fa57315150a7165b79d3773df0f16ec3c0b73d12c6887ec3b9e5a8be0a55e076` | `c7b576d78162ac99b6f5e8d4da4fbe5984afca68` |

The standalone was reconstructed from its five parts as inert data. The exact literal decoded to those bytes with complete single-stream termination and no trailing compressed data. Its **51,953-byte** ASCII argument remains below the 65,536-byte cap. Independent inert reconstruction and the fresh builder `--check` both matched the committed standalone and complete launch specification.

## 2. INV-05 — closed, source-only

### Producer reachability

The exact retained producer files are `P01CaptureV1/source/p01_capture_process.py` and `P01CaptureV1/source/p01_capture_v1.py` under `Tools/AssemblyShadow/R03IR/D5Local`. They are unchanged and authenticated against B/P/H.

In the [process helper at P](https://github.com/night-outlook/hybridclr_demo/blob/a9e0901e4675157a6bb5e19668aff215a9b8f31b/Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/source/p01_capture_process.py), `_cleanup.interrupt()` sets `metadata["interrupted"] = True` before testing the cleanup deadline (lines 157–162). Each of the four reviewed labels is emitted only after that call returns false:

| Retained label | Producer emission | Additional recorded branch fact |
| --- | --- | --- |
| `ProcessGroupSignalInterrupted` | lines 177–181 | process-group signal is Interrupted |
| `LeaderSignalInterrupted` | lines 200–204 | leader signal is Interrupted |
| `PipeCloseInterrupted` | lines 219–223 | pipesClosed is false |
| `LeaderWaitInterrupted` | lines 239–243 | leaderReaped is false |

The process helper raises `CaptureInterrupted` for every interrupted result at lines 366–367. That exception inherits `KeyboardInterrupt` at line 38. In the [driver at P](https://github.com/night-outlook/hybridclr_demo/blob/a9e0901e4675157a6bb5e19668aff215a9b8f31b/Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/source/p01_capture_v1.py), `Inventory.query()` records the detached interruption and rethrows at lines 577–581. The ordinary collection handlers at lines 726–729, 778–780 and 851–855 do not catch it, so this path cannot reach archive construction at lines 863–865. Terminal interruption reports and possible partial archive-write effects remain separate contracts.

### Reader correction

The [corrected inventory validator](https://github.com/night-outlook/hybridclr_demo/blob/a9e0901e4675157a6bb5e19668aff215a9b8f31b/Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/parts/inventory.py) validates and deduplicates cleanup error entries, then rejects the four exact original labels with `InventoryArchivedCleanupInterrupted` (lines 281–289). It does not trust a concealed top-level interruption flag or ordinary signal-state field. The earlier strict Boolean validation and `InventoryArchivedCaptureInterrupted` guard remain at lines 256–261.

This is exactly six inserted lines, including comments. Removing the new expression restores the complete incoming inventory AST. The fixed membership test preserves unknown-code redaction and gap reporting; it is not a suffix or substring rule. It does not repair contradictory input into accepted evidence.

### Independent sealed-record reproduction

The reviewer executed one bounded probe with **12 full-reader synthetic archive cases and nine strict-Boolean cases**, on Linux CPython 3.12.16. It exited **0**, with **empty stderr**, and all expectations passed. The full 234-method suite was executed separately, once, by the coordinating reviewer.

The seven original R04 synthetic case inputs were repeated exactly: attempted command records, every sealed-file byte/SHA/Git-blob/mode pin, and prior index anchor match the retained completed R04 probe. In particular, the two previously accepted false-flag contradictions were not weakened or substituted.

Their source-shaped fields include complete streams, exitCode=0, interrupted=false, no timeout/output limit/captureError, cleanupCompleted=false, commandSucceeded=false, elapsedMonotonicNs=6000000000, cleanup.required=false, ordinary NotRequired signal states, deadlineExceeded=true and the corresponding failed pipe/reap field. The failed Xcode attempt remains in the global ledger, with MetadataCommandFailed and no invented successful host observation or command copy. Stream originals, selected JSON, index entries, byte/SHA/Git-blob pins, total/count and independent synthetic anchors are resealed before the reader runs.

| Probe case | Exact R05 outcome |
| --- | --- |
| Prior PipeCloseInterrupted with interrupted=false | `InventoryArchivedCleanupInterrupted` |
| Prior LeaderWaitInterrupted with interrupted=false | `InventoryArchivedCleanupInterrupted` |
| PipeCloseFailed ordinary control | `VerifiedSelectedRecords` / `Partial`; exact failed-capture projection retained |
| LeaderWaitFailed ordinary control | `VerifiedSelectedRecords` / `Partial`; exact failed-capture projection retained |
| ProcessGroupSignalInterrupted with NotRequired signals | `InventoryArchivedCleanupInterrupted` |
| LeaderSignalInterrupted with NotRequired signals | `InventoryArchivedCleanupInterrupted` |
| Prior interrupted=true prefix and complete-stream cases | Both retain `InventoryArchivedCaptureInterrupted` |
| Unknown SyntheticFutureCleanupInterrupted | `Partial`, with redacted `UnrecognizedRecordedCode` cleanup gap |
| Unknown label followed by PipeCloseFailed | `Partial`; ordinary error retained |
| Unknown label followed by PipeCloseInterrupted | `InventoryArchivedCleanupInterrupted` |
| Unmodified partial control | `VerifiedSelectedRecords` / `Partial` |

Every refusal occurred at **ValidateInventory / InventoryRecordSet**, after selected-byte integrity admission. The order is established by `parts/entry.py` lines 185–200; this does not claim that later identity or stream-binding stages ran for refused inputs. Accepted controls confirmed selected-file/stream-reference integrity and `streamPayloadsRead=false`. The historical `WholeR04WrapperDigestNotRecorded` gap remains. All private temporary archives remained unchanged and were removed; all eleven recorded probe source/helper inputs matched before and after.

The probe JSON retains full command rows, synthetic anchors and file pins, refusal metadata and complete accepted projections. These are in-process reader outcomes, not actual Mac archive observations or installed-CLI stdout/exit claims. The raw probe stdout/stderr/exit are preserved separately.

The committed two sealed negatives require the exact refusal code, so an earlier byte-integrity error cannot satisfy them. The paired ordinary controls assert the successful integrity checks and exact failed-capture projection. Two additional committed methods test signal labels directly; the independent probe additionally exercises both through sealed archives.

## 3. OUT-01 closure and existing contract preserved

The user-reported R04 closure is preserved within its existing finite boundary. This review checked preservation rather than widening that finding's scope.

- `build_bundle.py`, `parts/entry.py`, `parts/common.py` and `ANCHOR_SCHEMA.json` equal their incoming bytes after only normalizing version 1.0.3 to 1.0.2 and the full request identifier R05 to R04.
- The literal launch equals the incoming literal after normalizing only its three payload/pin assignments and version/request metadata.
- The fallback output latches, protected rethrows, exact-integer status admission, outer terminal guard and final dispatch outside original exception handlers are unchanged. Relevant generator lines are 56–72 and 89–105; entry output handling remains at lines 304–333.
- All eight prior test/helper files are byte-identical. All 228 prior method ASTs are unchanged, including the OUT-01 terminal regressions in `tests/test_entry.py`.
- Filesystem and identity implementations are byte-identical. Fixed six-record reads, prior-anchor contract, named/held identity, strict JSON, byte/chunk/deadline limits, raw-stream non-reading and projection privacy remain unchanged.

The unchanged allowlist generator additionally extracts the new diagnostic and the two signal labels now present as individual source literals. These remain fixed strings; no private or dynamic exception text is introduced.

Existing limits remain: no unlimited repeated-fault guarantee inside final handlers, no new-fault guarantee at the irreducible final dispatch, no fatal-termination guarantee, no syscall preemption or continuous filesystem custody claim, and no inference from uncertain exceptional close outcomes.

## 4. Evidence reconciliation and fresh independent execution

The reviewer read the current canonical prefixes, request, design/scope/plan, regression map, actual modified and generated source, new and retained tests, retained producer, verification/static/raw records, internal review, source inputs, publication receipt, preservation record and remote-state record in the [Primary R05 packet at H](https://github.com/night-outlook/hybridclr_demo/tree/cb8a718b94457dd03c519d835de831345bd584a5/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_RECONCILIATION_READER_R05_2026-12-07).

All **53 current input pins** (15 source-delta files plus 38 retained inputs), **45 incoming input pins**, collector fingerprints and complete raw-stream fingerprints reconcile. The archived full-suite method IDs equal the complete current AST-defined method set. All six new IDs are present.

| Evidence category | Reconciled result |
| --- | --- |
| Incoming RED | 17 exact incoming reader files plus two new-test overlays; six methods, four missing-refusal assertion failures and two ordinary-control passes; exit 1 |
| Candidate focused GREEN | All 19 reader inputs match immutable P; six methods pass; exit 0; correctly identified as prepublication candidate evidence |
| Primary immutable-source full GREEN | 234 methods pass, zero failures/errors/skips; Linux CPython 3.12.16; raw log reports 4.745 seconds |
| Fresh independent full GREEN | 234 distinct methods pass, zero failures/errors/skips; Linux CPython 3.12.16; raw log reports 4.762 seconds; exit 0 |
| Fresh independent bundle check | `Matched`; exit 0; empty stderr |
| Independent grammar check | 17 Python files parse under Python 3.9 grammar; no runtime-matrix inference |

Module totals: archived cleanup interruption **4**, archived interruption **2**, cleanup-code semantics **2**, entry/bundle/composition **48**, filesystem **65**, identity **24**, inventory **89**: **234**. This is **228 unchanged methods plus six additions**, with no modifications or removals. Focused and reviewer probes are separate executions, not additional distinct suite methods.

Fresh full-suite stdout is empty. Its complete 37,923-byte stderr has SHA-256 `744277cf16314eed3ac68f3bfa840ee71a1b03883f9bc22f25ee2f7b065a3378`. It contains the normal verbose unittest results and successful summary. The probe stdout is 5,284 bytes, SHA-256 `337045df14538d13563018fcd1ff13b0e76421b727d5beefe695f3b69e8c7f5a`; probe stderr is empty. All 74 fetched source/evidence originals remained unchanged through the independent suite and bundle check.

The historical verification collector takes an external temporary manifest and does not independently authenticate its BASE inside that script. The independent 45-input rehash and B-tree binding supply that separate check. Candidate GREEN, archived published-source verification and fresh independent execution remain distinct evidence categories. No unobserved fetch, original runtime or Local fact is inferred from the collector text.

## 5. Canonical, historical and Local-owned preservation

The complete previous canonical documents remain exact suffixes:

| Document | New prefix bytes | Preserved incoming bytes |
| --- | ---: | ---: |
| README.md | 3872 | 494870 |
| Handoff/WEB_TO_LOCAL.md | 9736 | 575387 |

The Local-owned records are identical at B, P and H:

| Record | Git blob |
| --- | --- |
| Handoff/LOCAL_VALIDATION.md | `152930a2e75d6db8a5cb84285ac315056caa610e` |
| Handoff/RETURN_TO_WEB.md | `c071b44c9fd6429fafa3bb4707c0a0a5837bdc4a` |

Complete deltas preserve prior evidence, Capture 1.0.1 and its separate R04 continuation. The independent publication adds only this new review directory. It does not prefix or replace either canonical document, update Local-owned records, or modify implementation/tests. Actual release/admission/approval/verification/archive objects were not accessed.

Fresh remote head reads before this review publication matched H and the supplied sibling heads: hybridclr `c3c232023724cbad565b85e9b2c3beea8ce2789a`, hybridclr_unity `948c0e3b4f8891481301770115e8ba4945eea6de`, il2cpp_plus `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3`. The external final return supplies the review commit and the post-publication four-head readback.

## 6. Evidence files and bounded reproducibility

`INDEPENDENT_EVIDENCE.json` records identities, findings, references, gates and byte/SHA/Git-blob pins for the supporting files. `static/` contains complete independent provenance, preservation and evidence-audit results. `source_host/` contains fresh full-suite/build metadata and raw stdout/stderr. `probes/` preserves the exact executed INV-05 probe, full results, run metadata and raw streams. `collectors/` preserves executed reviewer orchestration/static-analysis scripts verbatim.

`prior_review/` contains exact copies of the completed R04 reviewer probe script and JSON used as comparison inputs, clearly attributed as retained prior evidence. These are not new R05 executions and do not replace Primary's immutable RED record. The prior preliminary unclassified probe stop is retained as a separate note and is not acceptance evidence.

The collectors retain their original source-host path assumptions. To reproduce them, use an isolated source-host materialization with `p01r05_review/repo` containing P and the reviewed H evidence, and `p01r04_review/repo` containing authenticated B inputs. Place the preserved R04 probe comparison files at their recorded paths and the current probe at `p01r05_review/r05_inventory_probe.py`. The run metadata records exact commands. For the complete submitted suite, the bounded commands are the ordinary unittest discovery and builder `--check` recorded in `source_host/VERIFICATION.json`. These instructions assign no command to the Mac, deployment or actual P01 archive. Original Git trees used by static analysis are independently recoverable by the exact hashes in `static/RECONCILIATION.json`.

## 7. Remaining assumptions and stopping point

The result establishes source-only behavior on the inspected, exact source and synthetic Linux CPython 3.12.16 evidence. It does not establish actual Mac archive contents, installed-runtime/stdlib provenance, prior-anchor origin, complete original invocation capture, a Python runtime matrix, physical filesystem qualification, retained selfcheck execution or Unity/native/Player results.

`WholeR04WrapperDigestNotRecorded` remains explicit. Otherwise consistent `VerifiedSelectedRecords` may coexist with `Partial`. Partial caller output or an exit/result mismatch is not an accepted invocation result.

No Primary correction is requested within this bounded review. A later Local proposal must account for the existing release, admission, approval, verification and archive objects and independently establish runtime/stdlib admission, actual prior anchors, the exact reviewed launch and complete caller stdout/stderr/exit capture. It requires its own concrete scope decision.

**Stop after this independent source review and its authorized documentation publication.**

| Gate | State retained |
| --- | --- |
| Production | CLOSED_NO_LOCAL_EXECUTION |
| D5BLocalExecution / D5LocalValidation | NotAuthorized |
| approvedEnvelopeGitBlob | null |
| independentlyReviewedExecutableAdmission | Pending |
| R03Accepted / H2Passed / ReadyForHumanReviewGate | false |
| Native / Unity / Player | NotRun |
| 18 real Player cells | NoCoverage |
