# Independent source review — post-S4 increment 3

**Disposition: `PassPostS4AuthorityControllerAndOneUseWriterSourceOnly`.**

**Review date:** December 3, 2026, America/Los_Angeles. **Material open findings:** none within the submitted source checkpoint. **Local status:** `CLOSED_NO_LOCAL_EXECUTION`.

The independent review accepts the implemented authority-controller, process-bound client/bootstrap, publication verifier and one-use dry-writer checkpoint on tested demo source `522528f1346cbd0b6d4ca20a03078f14c879cfeb`, tree `d1415485cd49eade57c6dcaeb961b8e636bc3655`. Its submitted evidence commit is `e25e78163e2617fce217b5ed461c787f3faa929d`, tree `832a4023b175b7641dc1cfb22321ff58091886ac`. The verdict is recorded in [LOCAL_VALIDATION.md](../../../../../../Handoff/LOCAL_VALIDATION.md#post-s4-increment-3-independent-source-verdict).

This is acceptance of source and archived fixture evidence. It does not authorize Local execution, establish production authority, qualify the recorded Mac paths or advance the real Unity/native/Player gates. Increment 4 is eligible for a separate user continuation to Primary Implementation. The approved plan identifies that next increment as qualification tooling and admission evidence; it retains its own independent source review and later physical/activation decisions.

## 1. Authority, method and exact review boundary

The review began with the project README and Primary-owned WEB_TO_LOCAL, followed by this packet's [request](INDEPENDENT_REVIEW_REQUEST.md), [Primary report](PRIMARY_REPORT.md), evidence, source inventory, accepted design, plan and verification matrix. Repository identity, requested branch, read access, write permission and branch heads were checked through the GitHub Connector. Published Git objects are authoritative. The Mac paths below are recorded identifiers, not inspected checkouts.

| Repository | Branch | Exact review input | Recorded Mac checkout |
|---|---|---|---|
| `night-outlook/hybridclr_demo` | `codex/assembly-shadow-r01b-h1` | Source `522528f1346cbd0b6d4ca20a03078f14c879cfeb`; evidence `e25e78163e2617fce217b5ed461c787f3faa929d` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_demo` |
| `night-outlook/hybridclr` | `codex/assembly-shadow-r01b-h1` | `c3c232023724cbad565b85e9b2c3beea8ce2789a` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr` |
| `night-outlook/hybridclr_unity` | `codex/assembly-shadow-r01b-h1` | `948c0e3b4f8891481301770115e8ba4945eea6de` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/hybridclr_unity` |
| `night-outlook/il2cpp_plus` | `codex/assembly-shadow-r01b-h1` | `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3` | `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/il2cpp_plus` |

Independent work consisted of Connector reads, source inspection, source-AST inspection, lossless archive decoding, strict JSON parsing, SHA-256 and Git-object arithmetic, and comparison with existing issued CI logs. Reviewer-authored arithmetic programs were used only on inert data. No project module, test, verifier, fixture builder or archived runner was imported or executed. Primary's reconciliation program was readable evidence, not the implementation of this independent verdict. No CI was dispatched; no Local, native, Unity, Player or physical validation was performed; implementation and existing evidence were not edited.

The machine-readable [INDEPENDENT_EVIDENCE.json](INDEPENDENT_EVIDENCE.json) contains the acquisition identities, source and history comparisons, method identities, original-byte and object reconciliation, case/stage checks, detailed component reasoning and limits. Its reviewer scratch labels only identify transient acquisition locations. Repository paths at the pinned commits identify authoritative inputs.

## 2. Source lineage and evidence-only child

Fresh commit/tree and comparison reads verify this sole-parent chain:

| Checkpoint | Commit | Change from preceding checkpoint |
|---|---|---|
| Accepted increment 2 | `4ae60ec49cd632db9523b4864a05c681e82788c1` | Starting accepted source-review record |
| Initial increment 3 | `21598d2451359564316ca47840300f32a60d9811` | Fourteen additions: thirteen Python files and one workflow |
| Controller/workflow correction | `48a3edc54bf0846895f1ef9973607ced464727b5` | Four files |
| Startup correction | `9e4e333e8f23ae3fe2897ce22b1bbb5a13cd6742` | Bootstrap and its test file |
| Final tested source T | `522528f1346cbd0b6d4ca20a03078f14c879cfeb` | Integration evidence-preservation correction |
| Submitted evidence M | `e25e78163e2617fce217b5ed461c787f3faa929d` | Seventy-five paths, entirely under `Docs/AssemblyShadow/` |

The accepted-increment-2-to-T comparison still consists of the same fourteen new files. T→M has one commit and T as M's sole parent. Its seventy-five paths comprise seventy-two packet files and three canonical documentation files. Every non-Docs root entry is identical, including the complete Tools and `.github` subtrees. The tested source is therefore T, not the later evidence or review HEAD.

Both Local-owned canonical records were preserved byte for byte by Primary's evidence publication:

| Record | Git blob at both T and M | Original bytes |
|---|---|---:|
| `Handoff/LOCAL_VALIDATION.md` | `7b42c756ea6d9e1beb4133f957e6c364077182e0` | 1,308,261 |
| `Handoff/RETURN_TO_WEB.md` | `e937db403195a3de8ea6d1ac44cceaaee7c95b22` | 717,343 |

All eighty-four listed source inputs match their independently calculated byte length, SHA-256 and Git blob, Connector blob and remote-tree path/mode/blob/size. Sixty-eight retrieved Git tree objects were independently rehashed. All seventy-one entries of the Primary packet index match downloaded bytes. These checks include the fourteen additions, retained dependencies and historical supporting snapshots; a hash check of a supporting script does not imply its execution.

The retained V1/V2 writer and custody approval literals remain `None`. The V3 and V4 source writer literals also remain `None`. The fixture's literal-bearing A is a separate disposable object, with no production approval implied.

## 3. Publication, closure and original-record joins

The independent publication review examined the complete verifier and its eleven-method suite. The verifier accepts a runtime catalog from trusted installed configuration, authenticates the original E bytes before parsing, checks H and A as actual commits and trees, requires A's sole parent to be H, requires E absent from H, and compares the complete recursive tree/mode delta. Unrelated modes and object IDs must remain identical. The only changed leaves are the envelope and V4 writer. The writer transformation must be the unique complete-line replacement of its closed literal with E's Git blob; appended content or another tree change cannot satisfy that contract. Required new runtime entries and all thirteen retained frozen source pins remain enforced.

For every one of the ten final integration originals, independent Git-format arithmetic reconstructed the entire fixture H from exact T source bytes, the externally supplied eighteen-file catalog, retained frozen inputs and the unrelated sentinel. It yields:

| Fixture H fact | Independently reconstructed value |
|---|---|
| Commit | `49fccb7262e7ea59c6642b950f473aefd15abb6b` |
| Tree | `3a3c8dcc0061d5bdce2b5c650753cd98f158accc` |
| Parents | None |
| Regular files / recursive entries | 24 / 30 |
| File bytes | 553,425 |
| Index-flags projection SHA-256 | `29b88091eebc570637cfd3bab4064ebd03f64421eb101e9eb9b3127b3299a44b` |
| Stage-zero index projection SHA-256 | `278874e07a5ae94cfd1be59952c50e9d36f2bdc1b3a157603246173395eb4124` |

Each case's original E and independently transformed writer reconstruct its full A tree, its 25 files/31 entries, exact byte total and both index projections. The archived raw H/A commit bytes hash to their declared commit IDs and have the expected tree/parent relation. H is the disposable demo fixture assembled from reviewed source; the three sibling checkouts use the listed real pinned sibling commits. H is not represented as the actual tested demo commit T.

The eight raw originals—basis, envelope, closure, identity, review, subject, decision and grant—reconcile in each integration, giving eighty original pin pairs. Independent reconstruction matches the complete pre-review packet, canonical review digest, subject, decision, grant and normalized one-use destination key. The exact original host/namespace evidence pins join to that packet. The committed review tree reconstructs from its six original files. Q reconstructs from exactly the grant and canonical handoff files; its raw commit, tree, parent and external expected-Q identity agree. The captured transition records independently reconstruct their trees and parent links.

The final closure has eighteen runtime entries, nineteen import edges and eleven dependency edges, plus the concrete controller endpoint and authority callables. All 180 case/runtime pin comparisons match exact reviewed source or the permitted transformed writer. The source exposes the genuine retained writer/receipt plan readers, nested compiler and profile consumer. It obtains and compares their complete configuration before proceeding. Both actual entries have owned callable traces and the complete permitted runner import graph; success additionally validates all returned fields and actual product bytes.

**Evidence boundary:** the changed-plan case records the after-mutation blob and SHA-256, without the original after bytes. The recorded source describes appending a newline, and the independently calculated digest of that candidate equals the recorded after pin. This remains a pin-only mutation observation. It is not promoted to a captured after-original or a new execution.

## 4. Controller and live-session reasoning

The reviewed final controller blob is `a9a25327b08d105811f95e666082be16d57dfd06`; the controller test blob is `e643be347f26abd203889623d32a9d478769781a`. The implementation checks provider originals against independently installed fixture role keys before parsing, then joins exact actor/channel/record identities, decision/review subjects, validity intervals, committed review bytes and the enrolled destination. It rechecks prerequisites at use. The reviewed authentication path uses the accepted immutable-record parser and actual Q/review objects, not an uncommitted description of them.

The witness reserves the normalized namespace/basename and records transition intent before Git publication. Real Git compare-and-swap updates use the exact predecessor. Claim competes with revocation from Q; dispatch competes with spent withdrawal from the claim. Confirmation requires both the successful Git result and exact target readback. Unknown outcomes quarantine the authority and retain the spent/uncertain grant and permanent reservation. A prior witnessed state in an acknowledgement-loss receipt does not mean the old capability remains reusable.

Live controller/worker process identity, start identity, nonce and exact session/result object ownership prevent copied records, restart or a surviving Git commit from recreating a released capability. The witness rejects restored-tip discrepancies; returning the ref to a later value does not remove that recorded quarantine. Permanent destination reservations survive withdrawal, candidate deletion and restart. The tests cover competing processes, both withdrawal orders, acknowledgement loss, a real crash after claim CAS, aliases and replaced parents, copied confirmations and restart adoption.

The final same-instance release check and consumption both occur inside the serialized witness transaction. The original RED ledger contains two overlapping successful release calls. GREEN and final CI each record one successful release and one `DispatchAlreadyReleased`. This establishes the submitted at-most-one release property. The shipped bootstrap serializes its own requests; this review makes no claim that every controller API supports arbitrary concurrent calls.

Independent controller arithmetic reconciles the final controller ledger and the two composed RED/GREEN ledgers, including initial originals, raw Git objects, successful provider provenance, canonical review/Q trees, witness grant bundles, permanent names, transition intents and outcomes. The final thirty-two case names match the exact source AST methods. The separate host ledger is authenticated and reconciled separately in the machine evidence. These are evidence occurrences, not additional executed test methods.

The fixture provider signing keys are intentionally absent from published evidence. Their source validation path and captured payload/provenance joins were independently reviewed; signatures were not independently recomputed. Decision, review, clock and custody actors are explicitly fixture providers. No production decision channel or physical custodian has been qualified by this evidence.

## 5. Client, bootstrap and one-use writer

The client authenticates channel frames with the live worker PID, nonce and exact integer sequence. Its consumption state is spent before validating the supplied pins or sending the request. A lost reply, wrong subject, malformed transition, fork or replay cannot restore it. The bootstrap pins its installed controller and captures runtime bytes from the independently installed distribution and authenticated runner. It repeats capture in the worker and checks the declared configuration against actual retained consumer results.

The order is initial identity, genuine configuration, post-configuration identity, confirmed claim, release identity, confirmed dispatch and bound release. The output parent is opened only after the client receives the valid one-use release. Full returned worker shape, exact closed authority fields, callable ownership, imports, configuration, receipt and physical product structure must all agree before command completion is accepted.

The startup fix uses nonblocking writes, one finite monotonic deadline, an immutable nonempty payload bounded to 24 MiB, stdin detachment and closure on every outcome. Existing child kill/reap cleanup remains. Its additional source checks cover malformed deadlines and input-boundary values. The supporting historical reproduction and tests are accounted separately below.

The writer maintains an explicit incomplete veto, exclusive staging and recorded ownership. It arms the final-unlink boundary before attempting to remove `INCOMPLETE.json`; failure diagnostics are disabled thereafter. Subsequent observation and descriptor cleanup do not mutate products. Ordinary final rename is not advertised as no-replace or power-loss durability. Creation attempt, owned output, visible/uncertain publication, writer return, process exit and response delivery remain separate observations.

## 6. Integration outcomes and exact stages

All ten final integration originals reconcile with source and issued receipts. A passing test method for a negative case means the specified refusal or failure was observed; it does not turn that attempt into a successful writer operation.

The two stable controls attempt the nine outer stages in this order: `controller`, `originalsAndPublication`, `initialIdentity`, `worker`, `configuration`, `postIdentity`, `claim`, `releaseIdentity`, `dispatch`. Completion records the same sequence with `worker` completed last, after accepted returned evidence. Both controls have exit 0, separate successful command completion, five final files and four ordered manifest members. Their eighteen cells remain `NoCoverage` with evidence class `NotRun`.

| Case | Recorded primary result or boundary | Observed output | Primary / later-query counts |
|---|---|---|---:|
| Stable CLI | All nine stages complete; command and structure verified | Five final files | 30 / 10 |
| Stable direct | All nine stages complete; command and structure verified | Five final files | 30 / 10 |
| Changed after configuration | `postIdentity` rejects the changed runner plan during local-before; configuration already completed; no claim | None | 10 / 0 |
| Claim acknowledgement loss | `claim` attempted, not completed; confirmed claim unavailable; later admission rejects at controller quarantine | None | 20 / 0 |
| Dispatch acknowledgement loss | Claim and release identity complete; `dispatch` not completed; confirmed dispatch unavailable; later admission rejects at quarantine | None | 30 / 0 |
| Withdrawal after claim | Dispatch rejects `ExpectedAuthorityHeadChanged`; witnessed state `withdrawn_spent` | None | 30 / 10 |
| Worker death before mkdir | Dispatch/release completed; worker killed, exit -9, response unavailable; worker completion unestablished | None | 30 / 10 |
| Worker death after mkdir | Dispatch/release completed; worker killed, exit -9, response unavailable | `INCOMPLETE.json`, `ADMISSION.json`, `CELLS.json` | 30 / 10 |
| Truncated response | Process exit 0; actual stdout loses its final two bytes; invalid worker response; command completion unknown | Five structurally valid final files | 30 / 10 |
| Controller death after mkdir | Controller exit -9 and no bootstrap return; external supervisor observes worker exit 2 with `PartialOutput` | Incomplete/admission/cells plus `FAILURE.json` | 30 / 10 |

The seven later duplicate attempts in the table contribute ten initial-identity queries apiece and then refuse with `SessionStateChanged`. They do not alter output. The two acknowledgement-loss follow-ups stop immediately with `AuthorityQuarantined: UnknownAuthorityTransitionOutcome` and add no queries. The changed-input case has no later duplicate. Total recorded queries are **340 = 270 primary + 70 follow-up**.

Independent AP5 reconciliation verifies thirty-four complete observations, each with the full seventy-two-field typed header, sixty-eight before/after phases, 340 checkout rows, 340 remote rows and 884 location rows. There are 2,040 exact original-I field comparisons over role, repository, root, commit, ref and tree. All completed before/after maps, initial/post/release maps and applicable duplicate maps agree. Independent H/A object arithmetic matches all thirty-four tree/index projections. The failed thirty-fifth identity invocation, in the changed case, contains four source rows, thirteen locations, five attempted local checkout calls and no runner row, completed local pass or fresh remote call.

Every recorded remote query matches its full tuple, requested HTTPS URL, actual private-file URL, exact stdout bytes/hash, empty stderr and integer zero exit. Private-file transport remains explicit. The data do not qualify production HTTPS ownership or frozen live refs. Device/inode, configuration and worktree digests are reconciled as recorded observations; destroyed fixture directories were not revisited.

For the truncated response, independent arithmetic verifies delivered stdout equals the captured full stdout minus exactly two bytes. `worker` remains null. `commandCompleted`, `writerReturnedSuccessfully`, `outputCreated` and `publicationVisible` remain unknown despite valid physical structure; `completionEstablished` is false and retry remains forbidden. Product presence does not replace missing successful return evidence.

For controller death, the original predeath sidecar is **189,178 bytes**, SHA-256 `5191741e0bae4aa84142357d9b4b1848bc6494047c21880a90671c7e93852ccb`, Git blob `f56e7aab8f0ae626cdb3da33d3dac98e61d18913`. Its complete parsed value equals the authenticated original at eleven events/thirty queries, including after follow-up work. The complete case later contains thirteen events/forty queries. The sidecar stays an in-progress observation. The only later returned report belongs to a distinct duplicate attempt; it is not a result from the killed bootstrap.

The external supervisor receives worker stdout/stderr read descriptors, not the controller channel or adoptable authority. It observes and reaps the worker, then reconciles owned partial output read-only. That reconciliation reports no committed publication and no retry. Restart denials are exactly `ClaimNotOwnedByThisLiveController` and `DispatchNotOwnedByThisLiveController`.

## 7. Historical corrections and preserved evidence

| Correction | Original observation | Corrected source/evidence and scope |
|---|---|---|
| Witness-path alias | An apparent independent witness path resolved inside the Git root | Controller resolves and retains both paths before containment checks and creation; targeted GREEN refusal |
| Concurrent release | Two overlapping release calls both returned in RED | Release check and consumption inside the serialized transaction; one return and one `DispatchAlreadyReleased` in GREEN/final |
| Workflow context | Initial workflow failed with zero jobs | Source moves runner-context use into step environment; later exact-source jobs run. The zero-job API observation is distinct from the source/documentation diagnosis; an unavailable annotation was not invented |
| Worker startup transfer | Historical buffered write to a nonreading real child remained blocked at the external 0.25-second observation deadline | Final nonblocking bounded transfer; four focused methods and twenty-one full-suite methods pass in historical supporting logs |
| Predeath projection alias | Intermediate original sidecar has 11 events/30 queries while the aliased parsed projection expanded to 13/40 | Final integration detaches lists and checks full equality before and after follow-ups; final raw sidecar stays 11/30 |

The RED controller is blob `b763e13734bb55f36e3b51ee2a71a504fb1329f4`, composed with the new targeted regression tests. GREEN uses final controller `a9a25327b08d105811f95e666082be16d57dfd06`. The RED runtime bootstrap is `e22edaa41c8d57ee8ddc7eab7a7335b43d45d180`; GREEN uses `a7b0aa5523b1cfd52e2430c64da7114936fa24be`; final T uses `951467838b6e03a0c4f806f2b218bcf72ac10ffd`. Composed historical evidence is not labeled as a full final-source run.

The startup reproduction transfers only 25,165,824 repeated ASCII `x` bytes to demonstrate the original pipe boundary. Both disposable reproduction children were killed and reaped. The historical intermediate CI itself succeeded; it is not described as a hang. The four focused methods are contained in the twenty-one-method suite, and both supporting runs remain outside final-T totals.

The intermediate controller-death receipt remains preserved as 640,782 bytes, SHA-256 `d78ed1cde0c5ff1b96aa1c1157bb54d656ebf79128f1675a670b6509f35e64c9`. Its original sidecar is 189,181 bytes, SHA-256 `cb38216ca1535473795cee97d4d3cbab880ff72f9e9be9d19d75ce1082e0ec22`, blob `90d7087b19695aaed061014d64fb092965de64cf`. The historical integration blob `f745616ed14d76c3f95f2e7feee16806d9f8a0d3` is distinct from final `804c0f0d973978e395263147c764dc09c57c341c`. The discrepant historical projection was explained and retained, not silently replaced.

## 8. Host/CI provenance and method accounting

All fifteen indexed archives match stored, compressed and decoded lengths, SHA-256 values and Git blobs. Their transport is canonical 76-column base64 with LF, and each contains one complete XZ stream. All eleven final receipt streams reconstructed from the freshly issued I3 log have contiguous offsets, matching receipt-header pins and decoded bytes identical to their indexed archives.

The four freshly issued scoped CI logs equal the committed logs byte for byte, including BOM and newline bytes. Each run is push-triggered, attempt 1, at T; returned run/job/step statuses are completed/success. The initial bare checkout observation in each log identifies T.

| Evidence group | Source-bound suites | Passed method occurrences | Run / job |
|---|---:|---:|---|
| Primary host | 5 | 95 | Archived [host log](i3_host_evidence/HOST_TESTS.log), source manifest and result metadata |
| Final I3 CI | 6 | 105 | [47277338313](https://github.com/night-outlook/hybridclr_demo/actions/runs/47277338313) / 144854188721 |
| Final I2 CI | 4 | 86 | [47277338326](https://github.com/night-outlook/hybridclr_demo/actions/runs/47277338326) / 144854188897 |
| Final S4 CI | 11 | 253 | [47277338271](https://github.com/night-outlook/hybridclr_demo/actions/runs/47277338271) / 144854188692 |
| Final retained CI | 11 | 315 | [47277338368](https://github.com/night-outlook/hybridclr_demo/actions/runs/47277338368) / 144854188657 |
| **Final scoped CI total** | **32** | **759** | **720 distinct file-qualified methods** |
| **Host plus final scoped CI** | **37** | **854** | **720 distinct file-qualified methods** |

The new host suites are publication 11, controller 32, client 9, bootstrap 21 and writer 22. I3 CI adds the ten genuine integration methods to those same ninety-five. Exact source AST classes/methods agree with every verbose log row and `Ran … / OK` summary. The host/I3 intersection is ninety-five methods. S4/retained overlap by thirty-nine methods; every other group intersection is empty. Individual host log copies occur exactly once in the aggregate and add no executions. Subcases, receipt copies and historical runs add no distinct-method credit.

Excluded historical observations are the zero-job initial workflow failure, the 101-method controller/workflow intermediate, the 105-method startup intermediate, the two-method RED/GREEN targeted runs and startup supporting runs. Excluded ancillary workflows at T are the successful Native B1 source-host run and four completed/cancelled runs: independent-review terminal, L factory, K source-bound and K terminal. Therefore this verdict makes no all-repository-CI-passed claim and no native/runtime claim from the source-host workflow names.

## 9. Limits, ownership and final disposition

This review closes the submitted increment 3 source checkpoint, including the implemented actor/time, controller state, live handoff, writer and failure-observation portions identified in the request. It does not close every M05/M10–M20 physical or production obligation. Outstanding qualifications include production decision/review/clock/custody channels, protected HTTPS/ref administration, an independent witness with an appropriate restoration policy, real volume/name rules, continuous physical custody, trusted OS/interpreter distribution and the actual Mac/toolchain/history/evidence-parent observations.

The source provides fixture mechanisms and recorded repeated observations. It does not establish a simultaneous five-checkout snapshot, freeze real remote refs, authenticate physical custody continuously, make ordinary rename a no-replace primitive, or guarantee power-loss durability. Source review of a MAC verifier does not independently prove the unavailable key material or production key custody. The one changed-plan after-mutation observation remains pin-only. These are stated limits of acceptance, not newly hidden or inferred successes.

No material issue requires a return to Primary. `RETURN_TO_WEB.md` remains unchanged. `LOCAL_VALIDATION.md` receives the final independent disposition as an append; its prior bytes are preserved. README and current status receive a current acceptance pointer while retaining their complete prior records. Primary-owned WEB_TO_LOCAL and the existing packet originals are preserved. The documentation-only review commit is to have M as its sole parent; its own containing commit is resolved externally, avoiding a self-referential commit claim.

| Gate or action | Final state |
|---|---|
| Increment 3 independent source disposition | **`PassPostS4AuthorityControllerAndOneUseWriterSourceOnly`** |
| Material open return | None within this source checkpoint |
| Local execution | `CLOSED_NO_LOCAL_EXECUTION` |
| `D5BLocalExecution` / `D5LocalValidation` | `NotAuthorized` / `NotAuthorized` |
| Physical Mac paths / production HTTPS / physical custody | Unverified |
| Native build/link, real Unity, real Player | `NotRun` |
| Real Player cells | 0 passed; all 18 `NoCoverage` |
| Production publication / grant / claim / dispatch / product output issued in this cycle | 0 / 0 / 0 / 0 / 0 |
| `R03Accepted` / `H2Passed` / `ReadyForHumanReviewGate` | false / false / false |
| Increment 4 | Separate user continuation to Primary Implementation required |

**Final result: `PassPostS4AuthorityControllerAndOneUseWriterSourceOnly`.**
