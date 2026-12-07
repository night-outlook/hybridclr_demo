# Bounded preserved-record reconciliation proposal R01

Proposal **D5B-P01-PRESERVED-RECORD-RECONCILIATION-PROPOSAL-R01**. Date **2026-12-07, America/Los_Angeles**. Incoming publication **b03c3bad8f87c864298b6593f036578da3ed36e7**.

**Prepare one later invocation of the unchanged, independently reviewed R05 reader against the existing P01 archive, only after actual private readiness evidence and a separate concrete Local scope decision are complete.** This publication prepares the proposal; it assigns no Local process, new Local file read, write, signal, deployment or publication. Production remains **CLOSED_NO_LOCAL_EXECUTION**.

## 1. Accepted source and the remaining decision

The committed [R05 independent report](../D5B_P01_RECONCILIATION_READER_R05_INDEPENDENT_REVIEW_2026-12-07/INDEPENDENT_REVIEW.md) returns **PassPreservedRecordReaderSourceOnly**. INV-05 is closed in its reviewed scope and OUT-01 is preserved. The accepted reader is **1.0.3**, source **a9e0901e4675157a6bb5e19668aff215a9b8f31b**, tree **a02649b158112e78877a3b04849df0e6757ece5a**. Its Primary handoff is **cb8a718b94457dd03c519d835de831345bd584a5**; the independent verdict is published at the incoming commit above.

The source pass stands. This proposal changes no reader, test, launch, capture/continuation artifact or historical evidence. It does not require another whole-R05 source review merely to acknowledge that pass. The independent report expressly leaves installed runtime/stdlib admission, prior-anchor origin, exact launch execution and complete caller capture outside its accepted source-only scope. Those are the remaining prerequisites for a concrete Local decision, not facts established by this publication.

The next checkpoint is **completed private readiness evidence, followed by a concrete one-attempt Local scope decision**. If an adequate admission method or caller does not already exist, return that precise capability gap and prepare a separately bounded method/caller proposal. The present packet supplies no new executable helper or implicit permission to develop or run one on the Mac.

## 2. The proposed operation

| Item | Exact proposed bound |
| --- | --- |
| Session | The same previously approved Local Mac session, independently bound to the preserved P01 operation and current admission evidence |
| Reader | Unchanged reviewed reader 1.0.3, with its original internal request ID D5B-P01-RECONCILIATION-READER-R05 |
| New processes | At most one new Python process after the separate decision; no reader-created children or additional shell/probe/helper process |
| Launch | The complete seven-element argv from the pinned LAUNCH_SPEC.json, including its exact 51,953-byte ASCII code argument |
| Working directory/environment | `/`; exact replacement environment LANG=C, LC_ALL=C, PATH=/usr/bin:/bin:/usr/sbin:/sbin |
| Stdin | One private, strict, six-key anchor object, at most 4,096 UTF-8 bytes, then EOF |
| Archive | `/Users/ah/GitHub/hybridclr/d5b-qualification-inventory-20261204-p01`, already existing |
| Archive content reads | ORIGINALS_INDEX.json followed by READ_OUTCOMES.json, CAPTURE_IDENTITY.json, LOCATION_OBSERVATIONS.json, GIT_METADATA.json and HOST_METADATA.json |
| Reader writes | Zero application writes; no deployment, result directory, archive mutation, permission repair or spool file |
| Reader bounds | 64 KiB index; 512 KiB per selected indexed record; aggregate at most 1 MiB and prior archive total; 64 KiB chunks; separate 120-second anchor and archive budgets |
| Caller bounds proposed here | 300-second total process deadline; at most 10 additional seconds of cleanup; separate bounded stdout/stderr capture and actual wait status |
| Attempts | One; consumed immediately before process creation, including a failed creation or incomplete result; no automatic retry |
| Local result publication | Not authorized by this proposal or the historical P01/C01 approval |

The six named files are the archive-content read set. The reader also performs its fixed ancestry/endpoint metadata checks. Interpreter startup, standard-library imports, native-loader dependencies, source acquisition, private stdin delivery and caller capture have their own admission/effect accounting. This is not a claim that the entire process or its infrastructure reads only six files or has no operating-system effects.

The actual reader always selects all five indexed JSON files. The older reconciliation request's conditional read wording and optional separate selfcheck report are not additional modes of R05. A separate report or raw stream is outside this invocation.

## 3. Existing objects remain the starting state

[EXISTING_OBJECTS.json](EXISTING_OBJECTS.json) and [ANCHORS_AND_EXISTING_OBJECTS.md](ANCHORS_AND_EXISTING_OBJECTS.md) account for the already-preserved deployment, admission, approval, verification and evidence sink. The historical deployment contract has eight top-level entries: four capture modules, RELEASE_MANIFEST.json, LOCAL_ADMISSION.json, APPROVED_SCOPE.txt and the verification directory. Capture version is 1.0.1; the deployment folder's 1.0.0 suffix does not redefine it.

The historical Local return reports 87 indexed originals, 88 files including the index and 466,164 bytes. This packet makes no new physical observation or complete-original verification. Those numbers cannot become ready-to-use anchors merely because they appear in this proposal. Their independent earlier evidence must be established privately; a conflict is returned, not repaired by selecting whichever number makes the archive pass.

The actual archive, all originals, deployed release, admission, approval, verification tree, retained selfcheck and previous source/evidence packets remain intact. No old five-entry/seven-entry roster is enforced by the proposal, no absent-evidence-sink precondition is reused, and no old verify/selfcheck/run sequence is renewed. The unavailable receipt parent and unestablished candidate absence remain unresolved historical facts. No new receipt parent, candidate, configuration diagnostic or xcodebuild observation is included.

## 4. Readiness evidence that must exist before a decision

The public [READINESS_TEMPLATE.json](READINESS_TEMPLATE.json) is an unfilled evidence-accounting template. It is neither stdin, an admission receipt, an approval, nor an executable envelope. Actual private values and evidence references belong in a completed private record. The strict reader anchor object stays separate and retains exactly its existing keys.

Four evidence areas must be established:

1. **Session and objects:** independent existing records bind the intended session and existing preserved objects. A summary or an archived declaration alone cannot replace an omitted required identity or provenance fact.
2. **Runtime and stdlib:** independent installation evidence binds `/usr/bin/python3` through the actual interpreter, exact version/build, startup/import resolution, provider-approved source/bytecode/archive/frozen/native modules and relevant native-loader dependencies. Current binding and any change since the earlier admission must be accounted for. The reader's self-reported platform/flag/version checks and a new version probe through an unadmitted interpreter cannot supply this trust.
3. **Prior anchors:** independently retained prior index/admission/approval SHA-256 values, original count and archive total are available and attributable to the original session. Only absent separately retained byte lengths may be represented by null. Values copied now from the archive under review or invented fixture values do not qualify.
4. **Caller:** an existing independently reviewed caller or managed facility has a concrete identity and can pass the exact argv/environment/cwd, deliver the private stdin bytes and EOF, preserve distinct raw streams from startup, record actual exit versus signal termination, and enforce the proposed finite ownership/timeout/cleanup contract. A console excerpt, merged PTY transcript or unspecified shell wrapper does not establish these properties.

The runtime/stdlib, actual anchor provenance and caller capability are **NotEstablished in this Primary session**. Source acceptance does not change those states. The design requirements, private evidence fields and stop rules are detailed in [ADMISSION_AND_CALLER.md](ADMISSION_AND_CALLER.md) and [NEXT_DECISION.md](NEXT_DECISION.md).

## 5. Exact launch binding

[LAUNCH_BINDING.json](LAUNCH_BINDING.json) pins the unchanged standalone, launch specification, anchor schema, literal argument and canonical argv vector. Source delivery is the already reviewed literal zlib/base85 transport in LAUNCH_SPEC.json; it is not an import from a checkout, deployment of a new file, regenerated wrapper or ad hoc inline program.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| Standalone reader | 156028 | 921d61a49f3a9636d0d46e70760e0e130b865982a399401aa009620778f30ba8 |
| Launch specification | 54191 | fa57315150a7165b79d3773df0f16ec3c0b73d12c6887ec3b9e5a8be0a55e076 |
| Exact code argument | 51953 | bc3aae9dd09389f7eb3a151a98c7903dce9d4076ffd15eb19aaed18912bf3ddc |

Acquire and verify the source specification through the admitted source/caller channel; pass its decoded JSON argv strings as an argument vector. Do not reconstruct a shell command, change interpreter/flags/environment, normalize the literal, call a test-only function with a different root or add a reader option. If exact delivery cannot be demonstrated within the caller's supported argument capacity, readiness is blocked.

## 6. A verified result remains Partial

The exact R05 identity projection unconditionally appends **WholeR04WrapperDigestNotRecorded**. The normal result therefore remains **VerifiedSelectedRecords / Partial / exit 2**. Its generic Complete/exit-0 branch exists in source but is unreachable on this unmodified normal path. A Complete/0 observation is an unexplained source/invocation mismatch for this release and must not be accepted as a stronger result.

The caller must retain the original stdout bytes, separate stderr bytes, actual termination state and completion/cleanup evidence before interpreting the object. A complete-looking JSON record paired with exit 74, a signal, a timeout, nonempty stderr, interrupted capture or uncertain cleanup is not an accepted projection. The full decision table and exact reconciliation questions are in [RETURN_CONTRACT.md](RETURN_CONTRACT.md).

Even an admitted Partial/2 result establishes selected-record consistency against supplied prior anchors, plus validated historical inventory/identity projection. It does not freshly verify every original, authenticate anchor origin by itself, establish current checkout or host state, resolve the wrapper-digest gap, qualify a clean worktree, revise capture policy, or produce Player coverage.

## 7. Publication and stopping point

This packet and the two current canonical prefixes are documentation only. [SOURCE_INPUTS.json](SOURCE_INPUTS.json) pins the 19 authenticated source/review/context inputs. [SOURCE_CHECKS.json](SOURCE_CHECKS.json) records inert source/launch binding and document checks; the 234-test independent R05 run remains explicitly retained evidence and is not rerun or relabeled as fresh execution here. [REMOTE_STATE.json](REMOTE_STATE.json) records four-repository bootstrap and Connector write/readback smoke results. Canonical and historical preservation is bound by CANONICAL_PRESERVATION.json and PUBLICATION_CONTRACT.json.

Stop after proposal publication and remote verification. No Local handoff or execution is assigned. The next Primary assessment uses an actual private readiness return to prepare a concrete Local decision; a missing capability produces a precise gap rather than an improvised operation.

**Gates retained:** CLOSED_NO_LOCAL_EXECUTION; D5BLocalExecution and D5LocalValidation NotAuthorized; approvedEnvelopeGitBlob null; independentlyReviewedExecutableAdmission Pending; R03Accepted, H2Passed and ReadyForHumanReviewGate false; native/Unity/Player NotRun; all 18 real Player cells NoCoverage.
