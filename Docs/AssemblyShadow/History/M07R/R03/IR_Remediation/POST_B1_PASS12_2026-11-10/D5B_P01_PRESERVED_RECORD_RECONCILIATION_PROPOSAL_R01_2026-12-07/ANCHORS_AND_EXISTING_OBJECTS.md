# Independent anchors and preserved-object accounting

Request: **D5B-P01-PRESERVED-RECORD-RECONCILIATION-PROPOSAL-R01**
Date: **2026-12-07**
Classification: **Proposal only; no Local operation currently assigned**
First prefix: **WEB_TO_LOCAL**
Production state: **CLOSED_NO_LOCAL_EXECUTION**

## Decision boundary

Prepare the private readiness evidence for one later, specifically decided use of the unchanged R05 preserved-record reader. The independent **PassPreservedRecordReaderSourceOnly** result at **b03c3bad8f87c864298b6593f036578da3ed36e7** remains the source-review basis. This document does not request another whole R05 source-review round.

The next checkpoint is completed private readiness accounting followed by a concrete Local scope decision. Source review, permission to perform a Local operation, and permission to publish a Local result are separate decisions. The original P01/C01 approval remains attached to its original same-session operation. No Local handoff, reader invocation, new process, fresh inventory, deployment scan, source change, persistent write, or Local-result publication is assigned here.

Evidence: [prior assessment](../D5B_P01_POST_INVENTORY_RECONCILIATION_2026-12-06/ASSESSMENT.md), “Existing-state continuation”; [future scope decisions](../D5B_P01_POST_INVENTORY_RECONCILIATION_2026-12-06/FUTURE_SCOPE_DECISIONS.md), “Any later deployment or inventory”; [R05 launch specification](../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/LAUNCH_SPEC.json), status, laterConcreteLocalScopeDecisionRequired, effects and runtimeProvenance.

## Preserved objects already exist

The deployment root is **/Users/ah/GitHub/hybridclr/d5b-p01-capture-1.0.0**. Its release is **Capture 1.0.1**; the directory suffix does not change the release identity. The preserved P01 archive root is **/Users/ah/GitHub/hybridclr/d5b-qualification-inventory-20261204-p01**. These fixed locations and their existing-state description are request preconditions supported by retained session records, not fresh physical observations made by this proposal.

The expected deployment has exactly these **eight top-level entries**:

| Class | Fixed existing entries | Readiness basis |
|---|---|---|
| Five release files | p01_capture_v1.py; p01_capture_fs.py; p01_capture_process.py; p01_capture_selfcheck.py; RELEASE_MANIFEST.json | Existing release/verification records bound to the 1.0.1 manifest and original operation |
| Admission | LOCAL_ADMISSION.json | Existing independently retained admission reference, digest and same-session provenance |
| Approval | APPROVED_SCOPE.txt | Existing independently retained approval reference, digest and original P01/C01 scope |
| Verification directory | verification | Existing R04 verification/full-selfcheck records; no recursive inspection |

The manifest’s files object names the four Python files; the manifest itself is the fifth release file. The independent session accounting must distinguish the deployment approval from the archived APPROVED_SCOPE.txt original while establishing the intended prior approval binding.

The eight-entry roster is reconciled from existing records. It does not assign a fresh listing, stat sweep, recursive scan or mode repair. The verification fixture symlink is outside the proposed read set. The fixed archive is an existing evidence sink, with every original preserved.

Do not reuse R04 verify-existing’s historical five-entry roster, run-p01’s seven-entry roster, the original selfcheck’s creation sequence, or Inventory.run’s absent-sink precondition. Missing or conflicting evidence about any preserved object is a readiness blocker; it is not permission to restore an earlier creation state.

Evidence: [prior evidence request](../D5B_P01_POST_INVENTORY_RECONCILIATION_2026-12-06/EVIDENCE_REQUEST.json), fixedRoots, expectedDeploymentTopLevelEntries and preconditions; [release manifest](../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/RELEASE_MANIFEST.json), toolVersion, deploymentRoot and files; prior assessment, “Existing-state continuation.”

## Historical reported counts remain historical

The **historical user-reported values** are **87 indexed originals, 88 total files including the index, and 466,164 complete-archive bytes**. Their basis here is the historical user Local return. This proposal establishes no newly verified digest, physical file count or archive byte total.

A summary of that return must not automatically populate originalCount or archiveTotalBytes. Before any later operation, require the existing independent prior records that support the original count, complete total, index digest, admission digest and approval digest, retained by the same approved Local session. If those records are unavailable, return the missing basis and stop. If they conflict with the reported historical quantities or each other, return the conflict and stop; do not silently choose one value.

The count excludes ORIGINALS_INDEX.json; the complete total includes it. Adding one to a prior indexed-original count derives a historical file count. It does not count the present directory. A later R05 comparison reconciles the index accounting with the supplied prior values while reading only the selected payloads. It does not become a fresh complete-original check.

Evidence: [anchor schema](../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/ANCHOR_SCHEMA.json), originalCount, archiveTotalBytes and provenance; [prior reconciliation instructions](../D5B_P01_POST_INVENTORY_RECONCILIATION_2026-12-06/RECONCILE_EXISTING.md), “Entry and stopping conditions” and “Bounds and checks.”

## Exact private anchor contract

Use the unchanged R05 contract only after its independent prior basis has been established privately. Its input is one UTF-8 JSON object, at most **4,096 accepted bytes**, followed by EOF. It has exactly six top-level keys. Unknown keys are rejected at every anchor object.

| Required top-level key | Accepted shape and meaning |
|---|---|
| schemaVersion | Integer 1; Boolean values are not integers for this contract |
| index | Exactly bytes and sha256; mandatory 64-character lowercase hexadecimal SHA-256; bytes is an integer from 1 through 65,536 or null |
| originalCount | Mandatory integer from 7 through 151; previously independently counted indexed originals, excluding the index |
| archiveTotalBytes | Mandatory integer no greater than 33,554,432; minimum is index.bytes when supplied, otherwise 1; previously independently recorded complete archive bytes including the index |
| admission | Exactly bytes and sha256; mandatory 64-character lowercase hexadecimal SHA-256; bytes is an integer from 1 through 65,536 or null |
| approval | Exactly bytes and sha256; mandatory 64-character lowercase hexadecimal SHA-256; bytes is an integer from 1 through 32,768 or null |

All three SHA-256 values, originalCount and archiveTotalBytes are mandatory independent prior anchors. Missing independent support for any of them is a blocker. Example digests, fixture anchors and values copied from the archive being checked without a prior independent basis are forbidden.

Only a **separate prior length observation** may be absent. The bytes key still exists and has the value null in that case. Do not omit the key, invent a prior observation, or copy a newly observed length into a field described as prior. A null length does not waive the mandatory digest comparison, the held-file checks, the indexed lengths, or any size ceiling. The resulting comparison remains NoSeparateLengthAnchor.

Provenance evidence belongs outside this strict object. Record privately which independently retained prior evidence supports each anchor, how it is bound to the same approved session and original operation, and whether the separate length was retained. Do not add these annotations to stdin. Do not echo, invent, commit or publish actual private anchor values.

The reader detaches and compares the supplied anchor object. It does not authenticate the origin of those values. A successful comparison cannot substitute for the private prior-evidence accounting.

Evidence: anchor schema, requiredExactKeys, fields, provenance and privacy; [entry source](../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/parts/entry.py), validate_anchors and rc_read_anchor_stdin.

## Actual application read and effect accounting

R05 always reads the following archive payloads in order. The historical request’s conditional location/Git/host wording does not make these three reads optional in the reviewed implementation.

| Order | Fixed archive payload | Content-read bound |
|---|---|---|
| 1 | ORIGINALS_INDEX.json | Prior index length when supplied, otherwise 65,536 bytes; mandatory prior digest comparison |
| 2 | READ_OUTCOMES.json | Validated indexed length, positive and at most 524,288 bytes |
| 3 | CAPTURE_IDENTITY.json | Validated indexed length, positive and at most 524,288 bytes |
| 4 | LOCATION_OBSERVATIONS.json | Validated indexed length, positive and at most 524,288 bytes |
| 5 | GIT_METADATA.json | Validated indexed length, positive and at most 524,288 bytes |
| 6 | HOST_METADATA.json | Validated indexed length, positive and at most 524,288 bytes |

Aggregate acquired archive payload bytes, including the index, are bounded by the smaller of **1,048,576** and the independently anchored complete-archive total. Reads use at most 65,536-byte chunks. The archive operation has a 120-second elapsed deadline; anchor input has a separate 120-second deadline. Checks around operations and between reads do not promise kernel-read preemption.

Application accesses also include named and held metadata checks and read-only opens for the fixed archive ancestry, the archive directory and each selected file. FileSetReader retains and revalidates the directory chain and selected descriptors. The archive root must have the approved session owner and mode 0700; selected files must be regular, single-link, owned by that session and mode 0600. System ancestors are checked as directories without imposing private-directory modes on them. No directory listing or recursive traversal is assigned.

Source transport, the independently admitted installed Mac interpreter, its startup/runtime inputs, the caller’s cwd/environment, stdin delivery, EOF and private output channel are separate readiness items. The six fixed payloads describe the archive-content read set; they are not a claim that the whole process accesses only six filesystem objects.

| Existing object or input class | Effect of the proposed R05 operation |
|---|---|
| Deployed release files | No content reads or modification by the archive reader; identity is reconciled through retained evidence and capture identity |
| LOCAL_ADMISSION.json | No payload read or modification; compare recorded admission references with independent prior anchors |
| Deployment or archived APPROVED_SCOPE.txt | No payload read or modification; compare prior approval anchors with the index entry and recorded admission/identity binding |
| Existing verification tree and selfcheck report | No fresh read or modification; embedded selfcheck is the reader’s comparison basis |
| Existing archive originals | Read the index and five fixed JSON payloads with metadata checks; preserve every original |
| STREAM payloads and SUMMARY.md | No payload reads; stream references and recorded metadata are bound to the index |
| Repository, administrative configuration and host executables | No fresh inventory/query/read by the archive reader |
| Fresh response | At most one bounded private projection, with no assigned persistent output file |

The historical request names an optional existing verification/results/selfcheck_report.json for discrepancy review. R05 explicitly sets optionalSelfcheckRead to false and reports EmbeddedOnly with separateReportCompared false. Do not silently add that read. An adequately verified already-available representation may inform private readiness; if a needed discrepancy cannot be resolved from permitted existing evidence, identify the precise gap and stop.

The stored selfcheck report’s serialization preceded its reportArchive outcome and R04 continuation. Its expected reportArchive null and absent continuation are not, by themselves, corruption. Do not demand byte equality with the embedded returned selfcheck or rewrite either record.

The proposed launch specifies one new Python process, no child processes, no network, zero application writes, no deployment change, no capture replay and no repository synchronization. Those are effects for a later concrete decision, not authorization now. No append, overwrite, new sink, alternate destination, retry, persistent report or cleanup follows from this proposal.

Evidence: entry source, RC_SELECTED_NAMES, rc_reconcile_records and rc_bind_streams; [standalone reader](../../../../../../../../Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1/p01_reconcile_v1.py), FileSetReader, id_project_identity and id_selfcheck; launch specification, effects, limits, output and stdin; prior reconciliation instructions, “Read order” and “Bounds and checks.”

## Integrity, attribution and findings remain separate

A later successful reader comparison establishes the following bounded conclusions:

| Conclusion | Exact claim and limit |
|---|---|
| Selected-record integrity | Index SHA-256 and any supplied prior length match; each selected JSON’s bytes, SHA-256 and Git blob match its validated index entry |
| Index accounting | The roster is valid; its entry count and the index byte length plus all indexed lengths match the supplied prior count/total; stream references match indexed metadata |
| Approval comparison | The archived approval index entry matches the independent prior approval digest and any supplied prior length; approval bytes are not reread |
| Capture attribution | Pinned release/manifest and recorded admission/R04 source/bootstrap/fixture relationships are compared; the admission digest and any supplied length match the prior anchor |
| Prior complete-original check | Remains an earlier check supported by its separately retained evidence; freshAllOriginalVerification remains false |
| Origin and installation provenance | Supplied anchor origins are not authenticated by the reader; recorded declarations are not independent installed-runtime provenance |
| Inventory findings | Historical P01 point observations with their source-defined limits; they are not current repository, filesystem or host observations |

No independent index Git-blob anchor is supplied, so the reader reports NoIndependentBlobAnchorSupplied_NotClaimed. Preserve the explicit false values for streamPayloadsRead, historicalObservationsPromotedToCurrent, R03Accepted, H2Passed and ReadyForHumanReviewGate. Production remains closed.

### Reachable successful result

The unchanged R05 identity projection unconditionally includes the CAPTURE_IDENTITY.json gap **WholeR04WrapperDigestNotRecorded**. rc_reconcile_records therefore produces **readerResult = VerifiedSelectedRecords**, **result = Partial**, and main returns **exit 2** after a successful bounded reconciliation. Complete/exit 0 is a generic branch that is unreachable through this R05 identity path.

The unavoidable wrapper-digest gap is a retained provenance limitation, not a request to fabricate an anchor, rewrite the archive, rerun R04, or change the reader to make the result Complete. Even if additional independent prior wrapper evidence exists outside the archive, do not relabel the unchanged reader’s emitted result.

Evidence: standalone reader, id_project_identity’s unconditional gaps list; entry source, rc_reconcile_records result selection and main exit selection.

## Required private readiness return

The following are review-record fields outside the reader input and output schemas. They specify evidence that must be ready for a concrete Local decision; they do not add a CLI, change the reader, or claim that a readiness return has already been received.

| Field | Required private content |
|---|---|
| requestId | D5B-P01-PRESERVED-RECORD-RECONCILIATION-PROPOSAL-R01 |
| readinessStatus | Initially NotEstablished_PendingPrivateReadinessAndConcreteDecision; distinguish missing evidence, conflict and readiness for a decision |
| sourceReviewBasis | R05 request, accepted source-only decision and b03c3bad8f87c864298b6593f036578da3ed36e7; unchanged pinned source/launch reference |
| sameSessionBasis | Retained reference and status establishing the same approved Local Mac session and original operation |
| existingObjects | For release, admission, approval, verification and archive: fixed role/name; retained evidence reference; availability; identity/scope reconciliation status; precise missing or conflicting fact |
| anchorBasis | For index, admission and approval: independent prior evidence reference, required digest availability, separate-length retained/absent status and session binding; for originalCount and archiveTotalBytes: independent prior record and conflict status |
| historicalArchiveBasis | Historical user Local return distinguished from the prior independent complete-check record; count/total reconciliation status; earlier-only scope |
| runtimeAndCallerBasis | Existing independent installed-runtime admission and session linkage; unchanged pinned source transport; caller/input/output capability; any missing guarantee |
| readAndEffectAccounting | Fixed six archive payloads, ancestry/endpoint metadata accesses, bounds, separate runtime/caller inputs, and proposed effects; no assignment of those effects yet |
| blockers | Fixed affected role, missing guarantee or conflict, evidence needed to resolve it, and stop disposition; no raw exception text or arbitrary private data |
| nextCheckpoint | Complete private readiness record and concrete Local scope decision; no automatic launch or additional whole R05 source-review round |
| publicationStatus | No Local-result publication assigned; private values and originals remain private |

Keep the readiness return finite, use only necessary validated facts and references, and apply the prior request’s 32,768-ASCII-byte return ceiling. A reference must identify the retained evidence well enough for private review; a declaration that provenance “matches” is insufficient.

If a later operation is separately authorized, preserve its emitted schema, result/exit status, selected-record integrity, independent-provenance limitations, full fixed-code findings, relevant command outcomes, validated source-identity comparisons and missing-evidence list. Keep that later record distinct from the readiness return, the historical P01 result and the source-only review. A truncated output is not a result; after output may have started, no second record may be appended.

## Blockers and stop conditions

Current readiness status is **NotEstablished_PendingPrivateReadinessAndConcreteDecision**. No actual private anchor values or completed same-session readiness evidence are established by this proposal. An assessed missing prerequisite produces a separate BlockedReadiness return; this packet does not claim that a Local readiness assessment has already occurred.

Stop with the exact affected role and gap if:

1. A mandatory independent prior digest, original count or complete total is missing, lacks independent support, or conflicts with retained records or the historical return. An absent separate length alone uses null and is not this blocker.
2. A required preserved-object reference, same-session binding, original approval scope, installed-runtime admission or caller capability is missing or contradictory.
3. Continuing would require a fresh deployment listing, repair, changed release/roster, recreated verification, new archive, source execution not separately decided, or reuse of an absent-sink assumption.
4. A needed comparison requires out-of-scope payloads, dynamic paths from records, fresh selfcheck-report reads, fresh host observations, configuration reads or repository operations.
5. A later permitted reader encounters an integrity, roster, schema, identity, ownership, mode, no-follow, count/total, binding, size or deadline discrepancy. Do not widen bounds, scan elsewhere or repair the input.
6. Output cannot be completed safely within the bounded single-record contract. Stop after the terminal result or output failure; do not retry, append or choose another destination.
7. A proposed action relies on source publication or the original P01/C01 approval as permission for a new Local operation or Local-result publication.

The known WholeR04WrapperDigestNotRecorded gap remains part of a valid Partial reconciliation result. It must not be confused with a missing mandatory stdin anchor or silently turned into a fresh-observation task.

Preserve all existing deployment, admission, approval, verification and evidence objects. The next decision is made from completed private readiness evidence and a concrete one-shot Local scope. This proposal assigns no Local handoff or operation. The readiness record and the reader’s eventual projection preserve **WEB_TO_LOCAL = CLOSED_NO_LOCAL_EXECUTION**; no production gate opens through reconciliation.

