# Hybrid Assembly Shadow H4 · Round 2

GateReviewer · 17 December 2026 Pacific · Owner-authorized conditional return from PI · Awaiting owner decision

## Recommendation and authority

**Recommend PassedWithExplicitDeferredRisk for the bounded M09 engineering scope.** All four round-one conditions are satisfied within that scope. No new blocking finding was identified. This recommendation depends on explicit acceptance of R1–R6 and the operating assumptions below. The owner's first-round Failed remains controlling until a superseding owner decision. No M10 work, X02, signing for distribution, release or push follows from this review.

The owner authorized a return to this same reviewer after remediation, validation and independent review. I confirmed the PI delivery to this thread, the original decision and the actual final IR and LV receipts before accepting the review. The first-round decision digest is 98fafe82c7b39bd397b725e52ef5a75cb49d34ffc6f288e1735cc5880ab2a5ce and the report digest is 69af35e0d28937805e04e8aedacfb1329a375b57a25cf3ef84209dda48d96f90. Both round-one manifests verify. The previous H3 decision and all prior failures remain in force for their own scopes.

I applied Docs/AssemblyShadow/Plan/HUMAN_REVIEW_GATES.md §§2, 7, 11, the revised DESIGN.md recovery and publication invariants, stages/M09-bootstrap-and-recovery.md and its T09-01–10 cases, EVIDENCE_CONTRACT.md and the four original closure criteria. I reviewed the M10 entry boundary without advancing it. The reviewed operating envelope is Unity 2022.3.62f2, macOS 26.5.2 arm64, IL2CPP Development ON, M07-Baseline-M09, fixed M00 ordinary image, P01/P03/P05 and named fault fixtures. It requires the same trusted policy across restarts, a private local single-writer root, a trusted clock, the early fixed AOT entry and a supervisor that holds and redelivers unacknowledged controls before offline startup. No older journal reader may share this root.

## Version and evidence binding

| Role | Git revision |
|---|---|
| demo archive HEAD | 91da0aac61ccd59f27ab7147a8aa341348ff1c27 |
| demo reviewed by IR and LV | 205240784c8e68500b5941139b89ecf0fc84744f |
| demo export and build script | 183b269d46d65f247089d4a55a5ff8651c842f0b plus measured overlays |
| demo separate matrix runner | 5521ff796103ca988976f8f8c917fcda1b49d221 |
| hybridclr | 8e701f6fd4595b27950ec59426766a8706b9dfff |
| hybridclr_unity | 5ee5c3b6b6819c0ce41ec07080b241489340315d |
| il2cpp_plus | c029e431527cc4da89c6bb373397d465f9da738b |

The demo archive includes receipts and documentation added after independent review. No Assets, Packages, ProjectSettings or OnProbe source delta exists from the export commit to the archive. Runner changes are external to the exported project. See changes.tsv for the 17 relevant source, harness and guide changes from round one. All three sibling HEADs match their prior reviewed revisions. I excluded the nine paused R03IR working items.

The archive root is Docs/AssemblyShadow/History/M09/H4/2026-12-17-remediation. I matched all 22 entries of SHA256SUMS (digest 49b2725dac5f1b2185578c978266d736beb58dae85866276c753c09cab1b4d9b), all six original coordination receipts and the registered role IDs. IR b72f6a8c-9e30-4c9a-8d6a-47a8d6e5f133 closed the four within scope. LV 1254c89b-1565-4fc9-af72-5fb90527b1f4 verified observed outcomes. The earlier preflight gap regarding interruptions during recovery was covered by the additional restart cases and the supplemental host fixture. Neither role decided H4.

The raw job is /Users/ah/GitHub/hybridclr/.assembly-shadow-outputs/a1c9c840-a797-468e-8b7f-bba95e4528ec. The raw review directory and the three committed run files match byte for byte. The index SHA-256 is 6cdac93a587b9feb3bb90627e7f71b6c40ebfd7873b5f4289512b67c917a9033. I independently checked all 11 pin-file hashes, 184 reports, export tar and 1,344 Git files, ten overlay digests, pinned 98 HybridCLR and 930 IL2CPP source entries, 62 linked assemblies, the exact deployment records, provider DLLs, observed MVIDs and resource catalog hashes. The three generated installation changes are AssemblyManifest.cpp, MethodBridge.cpp and UnityVersion.h. This establishes retained identity at the observed boundaries. It does not reconstruct every compiler read or mapped page.

| Identity | Value |
|---|---|
| Build GUID | 8f1eedd680474f469dd84ea5496929d1 |
| Baseline SHA-256 | a8e1e9a724ca37f77e95066df028449a1871ba525a451f1ba026357bd9b923a6 |
| Executable SHA-256 | e890c9401efef00af99b4ecd479b3909498d5b77421d918aa81956ba1c0d376b |
| GameAssembly SHA-256 | 3cb6b65b3e263c900e6625427efc816194e4ac4aa8052d0a8bc32aa1ba88631d |
| Metadata SHA-256 | 52c07ddba1f1f6461eb9dd2a3dafd554bf8824cf7de1a990dc350c630f4c50f7 |
| Delivery target | 25105aedd8340b8307ce81cacd4749c18e21f8202a859e6bab9ee7f39e4ba62b |

I independently verified the public policy and inventory signature pairs in five folders, eight package headers, 121 member occurrences and four signed disable inputs. The altered control signature failed verification. All 27 sealed app files match. Strict deep signature verification returned 1 on pre-final.app and 0 on the actual ad hoc development copy. ScriptingAssemblies.json is named in the retained failure. GameAssembly is identical across these two copies. I used no private key. The recorded deletion remains a PI custody statement.

## Findings

### H4-01 · High · Closed within supervised, same-policy process recovery

Delivery.cs 159–187 checks the framed control and intake expiry before persisting the bounded original through a callback. Repository.cs 104–132 and 150–199 set the guard before backup, sync a temporary file and publish control.pending before RSA verification. A definitive invalid signature can clear it. An unresolved post-capture exception stops selection. On restart the constructor at lines 40–69 verifies the captured control under the same policy before any selection. Disable advances the serial, retires Ready and LKG together and syncs before marker clearance. A second interruption can reprocess the control. Intake-time expiry remains applicable to that private captured copy.

I checked all 22 Ready-only and LKG-only groups, 110 launches. The signed serial-2 bytes survived the failure boundaries. Each offline successor chose baseline, older P01 replay stayed baseline and serial-3 P03 installed. The two-occupied-slot sequence at PIDs 24208–24251 includes another kill during recovery and preserves serial 4 while rejecting P03. Separate traces show a definitive bad signature retaining P01, a captured control recovered after expiry, and a truncated marker stopping startup until restored. Four actual source Dispose exceptions are supplemental Mono checks. Player faults at copy, flush, close, rename, sync and cleanup are trace-boundary injections and kills.

The important limit is capture failure. PID 24186 stopped before Begin without a durable marker. The supervisor redelivered before PID 24193 could continue, and only PID 24201 then opened offline. An unsupervised reboot could lack any record of that input. The original closure criterion allowed reliable redelivery. This condition must travel with the approval.

### H4-02 · High · Closed for process restart and the stated commit point

Repository.cs 77–94, 134–148 and 240–249 retain BusinessStarted in health.pending. Even a visible Healthy is uncommitted while that backup exists. Recovery accepts only the matching attempt or its exact healthy transition. A conflict stops startup. The process commit point is successful backup removal after sync of the new journal. Healthy telemetry and the outer OK acknowledgement can fail after that point without reversing success. OnProbe.cs 104–122 preserves failure termination.

All 14 prior/empty groups, 35 launches, matched the expected state and selected version. Before removal, failed rename/sync boundaries and interruption restored prior P01 or baseline. After removal, exceptions at Healthy and OK and termination at Healthy retained P03. The additional backup obstruction, recovery interruption, conflicting backup and failed reattempt of LKG produced the expected stops and recoveries. A failed reattempt of P01 itself retires P01 and uses baseline. Player exceptions at Healthy and OK occur after appending. The missing Healthy line was observed separately in Mono. No claim of a kernel fsync fault, physical power-loss survival or lossless external acknowledgement.

### H4-03 · Medium · Closed for the requested VM and coordinator paths

OnProbe.cs 156–165 resubmits an admitted nonempty member. Startup.cs 99–117 omits the final submission only in an internal test mode and calls the ordinary Validate step. Envelope verification and the VM validators remain active. I checked the actual Stage input hashes, retained bytes and fresh successor identities.

| Fault | Raw observation | Recovery |
|---|---|---|
| mixed/repeat/2, PID 23671 | Two successful submissions then duplicate member error 5, 50,688 bytes retained | PID 23689 P01 |
| mixed/validate/2, PID 23646 | Four of five submitted then coordinator Validate error 11, 117,248 bytes retained | PID 23663 P01 |

Both were state 2, disposition 1, generation 0, unpublished. Both exited 1 without Abort after irreversible registration, Commit, ordinary load or business. The five empty-input controls still cover the earlier internal-call check. The retained-effects condition is satisfied. Native state 8 injection remains fixture-only.

### H4-04 · Medium · Closed for fresh and historical finalization

ON/build.py emits export.json. ON/provenance.py checks the Git archive, direct pins or mandatory historical replacement and overlays. ON/archive.py stages all outputs in a sibling temporary directory and renames the directory after successful collection. I independently regenerated both Git tar hashes and verified the actual four-file replacement from bf94f61990b4ed7af4f3266e46a9b221240ce074 to 9ca634ae7229a524dff13f1c1a6cdd497c267ad6. The historical replacement index's 127 report hashes and two output hashes agree with the retained evidence for 113 attempts and 1,448 pairs. The new direct 281-process index requires no historical delta. The supplied negative test source and records cover missing, wrong-source, inconsistent archive or delta, and overlay mismatch on both paths.

The first combined invocation failed at the M08/M09 evidence module collision after building and before launching a Player. The corrected runner uses another interpreter. The successful matrix was separately invoked against the original fresh build, including actual archive publication. The original problem is resolved on that documented path. A clean single-command rerun and forced interruption of the archive writer remain NotRun. The eight provenance negatives are retained test results and were not rerun by GR.


## Gate-wide recovery and transaction checks

I reconciled 281 distinct Player PIDs across 85 roots with 2,050 recorded files and 3,281 paired native observations. The runner recorded 194 normal exits, 29 exits with code 1, 19 with code 3 and 39 kills with code -9. Successful selections were 73 baseline, 83 P01, 36 P03 and two P05. All roots ended successfully. Of the 87 stops, 71 had immediate success on the next launch. Another 16 were followed by further injected faults or interruptions before recovery. Eight prelaunch refusals are separate. The 103 Mono regression cases split into 76 normal, 18 code 3 and nine killed. They do not increase Player coverage.

The revised DESIGN disposition rules control T09-04/05. The older examples of unconditional Abort and baseline before Commit cannot safely apply after irreversible metadata registration. Before Begin, a definitively rejected package can leave an independently valid selection available. Unresolved persistence or control state blocks selection. For an admitted attempt, only an expressly safe disposition permits Abort. Retained effects, uncertain publication, initializer failure and failed business startup require termination. A subsequent launch examines the journal, verifies eligible complete slots, prefers valid Ready to eligible last-known-good (LKG) and otherwise uses baseline. A failed LKG must not loop. A persisted disable outranks both.

| Case | Observed behavior and boundary |
|---|---|
| T09-01 | The fixed AOT entry, verified P01 install and offline selection, transition to P03 and reopen completed. No observed attempt published twice. A slot inventory entry alone does not prove health. |
| T09-02/03 | Missing local input, invalid signature, signed target mismatch, trailing damage and first-DLL damage each rejected twice before Begin. The baseline remained available. Transport was local. |
| T09-04/05 | H4-03 now covers the two retained-effects paths. Budget refusal 23 allowed Abort to state 7, followed by a fresh P01 recovery. Duplicate provider refusal 5 and the precommit stop did not enter business. |
| T09-06 | InitFail PIDs 24147 and 24163 stopped at managed state 4, generation 0 and CommitStarted. Separate terminal native records show result 19, observation return 0, state 9 and generation 1. Both exited 1 before business. PIDs 24156 and 24170 selected P01 and baseline respectively. No terminal reading is backfilled into the older build. |
| T09-07 | Handoff, warmup, resources, entry, health and health-write failures halted forward progress. Recovery used another process. The injected wrapper faults and explicit readiness result cover the named paths only. See H4-02 for the commit boundary. |
| T09-08 | Following healthy P01, kills at Verified and Complete retained P01. Ready selected P03. Starting, CommitStarted, Committed and BusinessStarted restored P01. Healthy retained P03. Each recovery had a distinct PID. |
| T09-09 | P05 installed and reopened under PIDs 24045 and 24052. A kill at Committed and a resource failure led from 24067 to 24074 and 24097 to 24107 respectively, both restoring P01. The catalog, seven bundles, prefab lifecycle and combined text support the observed code/resource pairing. Reading back value 705 is outstanding. |
| T09-10 | H4-01 covers both pointers, retries, higher serials, recovery interruptions and the pre-capture redelivery dependency. |

The measured ordinary image remains 4,608 bytes with SHA-256 9108a2396fd1a292a1446a96b6e61ac19108fd930d8d2b70edb4c3af72780e27. Provider bytes total 2,673,152 per checked record. Registration, publication, ordinary load, warmup and observed business readiness remain ordered in successful patch runs. I checked 249 slot entries and 62 surviving complete sets. I found no partial active world, mixed code/resource selection, in-process baseline retry after irreversible effects or promotion of an uncommitted attempt in this evidence. The review is bounded by observed checkpoints and the fixed bootstrap. It gives no general guarantee for arbitrary Unity callbacks.

## Remaining risks and required disposition

All six remain open. Explicit deferral covers only entry to the next engineering stage under the stated conditions. No release acceptance is implied.

| Risk | Residual exposure and follow-up |
|---|---|
| R1 | Preserve Verified Replace, conservative V1 and original physical boxing identity. Exclude raw Stage, arbitrary retained handles and paired open generics with explicit nonzero size. Require separate validation before expanding these contracts. |
| R2 | One platform, fixed images and named patch combinations. Real transport, other platforms, concurrent access, missing callbacks, sustained business health and P05 field value 705 remain unproven. P02, P04 and OFF are outside this matrix. Repeat the affected recovery and resource checks for each extension. |
| R3 | H1 RSS increased about 18–19 MiB. R02 first allocation was about 24% slower. Four warm certifications failed. Boxing cost is unquantified. Establish matched performance measurements before setting any production SLA. |
| R4 | The two earlier originals and this pre-final original failed strict verification. The local ad hoc re-sign passes for development. Fix the order of final resource writes and signing, then verify the untouched deliverable. |
| R5 | The newer native revision now has this matrix. Actual page exhaustion, nonempty reverse/calli, broader layout and migration behavior and termination across threads remain unproven. Investigate the shutdown warnings below before claiming clean teardown. |
| R6 | Local test credentials, private single writer, same policy and reader, reliable control redelivery and a trusted clock are assumptions. Distribution trust, loaded-image attestation, an external monotonic floor, protection against disk snapshot rollback and power loss remain open. Exercise each before relying on it. |

**Shutdown observation under R5.** Every normal exit (194/194, including all 73 baseline selections) emitted 14 IL2CPP “Free after allocator was destroyed” lines after MemoryLeaks output. The earlier ON primary and diagnostic sets show the same pattern in 77/77 and 9/9 normal exits. A different historical stock fixture had 13 such lines in 94 logs with telemetry. Its nine interrupted logs lack the equivalent terminal output. This is an unmatched comparison. It establishes neither the cause nor a leak or correct release. The timing and presence on baseline leave the recorded selection results intact. Compare matched ON, OFF and stock builds and trace the freeing call sites before extending the lifecycle claim.

## Decision, containment and reproduction

The local demo tag assembly-shadow-m09-bootstrap still resolves to the historical 2e45138f5231a1065ed6b57562659bf86086b655. Preserve it. Use the exact second-round pins and build receipts above for any accepted scope. Retain the H3 decision, every failed job and every NotRun. Roll back only as a matched host, runtime, policy, metadata, baseline and resource set in isolation. Do not expose the new journal to an older reader. If the supervisor cannot guarantee redelivery before offline launch, keep H4 Failed for that configuration and require a durable upstream control record or equivalent demonstration.

The owner can explicitly accept R1–R6 and the bounded assumptions with PassedWithExplicitDeferredRisk, or keep Failed and specify the additional evidence required. Until then H4Passed=false. Approval would establish M10 engineering eligibility only. No execution or publication was authorized here.

For independent reproduction use the assigned demo checkout, the retained job roots and the original coordination receipts. Copy audit.py, joins.py and closure.py into a separate writable directory. Run each copy with python3 -B from the demo root with assertions enabled. The audit writes round2.tsv beside its own copy. Compare with audit.txt, joins.txt, closure.txt and the table here. changes.tsv records the focused source diff. These checks read retained artifacts, Git objects and signatures. I launched no Unity or Player, reproduced no injected fault, changed no project or coordination state and left the paused R03IR items untouched.
