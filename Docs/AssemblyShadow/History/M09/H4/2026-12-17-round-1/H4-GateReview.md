# Hybrid Assembly Shadow H4 · Round 1

GateReviewer · 2026-12-17 Pacific · Owner-initiated full review · Pending owner adjudication

## Review basis and recommendation

I recommend **Failed** for the submitted scope. H4-01 and H4-02 directly affect selection after a storage error. H4-03 limits confidence in failure handling on the transaction path. H4-04 affects reproducibility. No H4 decision has been recorded. Keep M10, X02 and release closed. Preserve the H3 round 2 decision and all prior failure records.

I applied Plan/HUMAN_REVIEW_GATES.md §§2, 7, 11, the revised provisions in Plan/DESIGN.md §§1, 10–12, Plan/stages/M09-bootstrap-and-recovery.md steps 1–7 and T09-01–10, Plan/EVIDENCE_CONTRACT.md and the affected historical paths in VALIDATION_MATRIX.md. The revised disposition rules take precedence over the legacy assumption of universal pre-commit Abort. The stage file's old pre-activation status predates the authorized isolated campaign. The latest coordination record and PROGRESS.md agree on readiness for review only.

Scope is Unity 2022.3.62f2, StandaloneOSX arm64, IL2CPP Development ON, a private directory with one trusted writer, an empty opening scene, fixed early host, test authority, fixed M00 ordinary provider, P01/P03/P05 and the specified fault fixtures. No new build, Unity or Player launch, activation, signing, source edit, coordination change, push or historical substitution. I saved independent offline checks here. The nine paused R03IR changes were excluded. All paths below are relative to the assigned demo, its sibling repos, or the named evidence job. The complete change list since H3 is in changes.tsv.

| Repository | Local tag assembly-shadow-m09-bootstrap and review HEAD | Executable input |
|---|---|---|
| hybridclr_demo | 2e45138f5231a1065ed6b57562659bf86086b655 | 9ca634ae7229a524dff13f1c1a6cdd497c267ad6 plus per-build overlays |
| hybridclr | 8e701f6fd4595b27950ec59426766a8706b9dfff | primary 722a7736edf39094d76759aab1b0c1c6039c3870, diagnostic 8e701f6fd4595b27950ec59426766a8706b9dfff |
| hybridclr_unity | 5ee5c3b6b6819c0ce41ec07080b241489340315d | same |
| il2cpp_plus | c029e431527cc4da89c6bb373397d465f9da738b | same |

IR and LV reviewed demo 5d10d4aa0cc30ddd2bd33e4546f539aed85c39bd. The final change adds records and status documentation. The local engineering tag matches all four HEADs. The 113-process matrix cannot be transferred wholesale to the diagnostic binary. The native diff adds reporting around non-successful Commit returns, with no change to the VM's publication algorithm. The diagnostic probe also changes the budget and duplicate-registration injections.

## Findings and closure criteria

### H4-01 · High · A verified disable can be lost on a temporary-file error

Open, source counterexample. Assets/AssemblyShadowDemo/Startup/Repository.cs lines 89–125, Delivery.cs 158–186, Startup.cs 134–146. M09 steps 6–7, 09.6, 09.12 and T09-10 require the kill switch to take precedence before staging.

In recovery/2.state, serial 1 names P01 as Ready. The next input is a genuine same-target signed disable at serial 10. Its normal path cleared both pointers before business. In Install, Verify can finish successfully before output.Flush(true) or stream disposal throws IOException. The catch discards the already verified result. If both attempts fail there, or the next read fails, set becomes null. With subsequent I/O working, incoming is removed and Install returns normally. Select can still reopen P01 and Begin it in that very process. This requires neither an untrusted writer nor restoration of a disk snapshot. The campaign tested a successful disable and invalid downloads, without this combination. No such incident was observed in those PIDs.

**Close when** an authenticated, applicable higher disable cannot fall through to any old Ready or LKG after copy, flush, disposal or journal errors. Distinguish failed transport from a verified control. Persist the serial and cleared choices or stop before Begin and require reliable redelivery or reconciliation before resuming. Test Ready-only and LKG states, both retries, interrupted persistence, offline successor, old signed replay and a legitimate newer installation. Retain signed operands, phase, journal, exit, native state and proof of no disallowed business.

### H4-02 · High · Health publication and the reported startup outcome can disagree

Open, source counterexample. Startup.cs 169–190, Repository.cs 65–87 and 166–171, Tools/AssemblyShadow/M09/ON/OnProbe.cs 30–42 and 96–113. M09 steps 5–6 require a clear health boundary.

Finish clears pending before Healthy. Healthy replaces good and clears ready and attempt. Save renames state.tmp over state before directory fsync, then calls a throwing trace sink. If rename succeeds and fsync reports an error, the new Healthy file can already be visible. If the trace throws after sync, it is already persisted. Fail skips Failed because pending is false, stops the host and returns failure. The next process can select the new patch as healthy while the previous process reported startup failure. Business readiness had actually succeeded in this path. The defect is the contradictory outcome and the undefined durability boundary, not early promotion at Commit.

PID 89054 hit an obstruction before replacement. It retained BusinessStarted and PID 89117 restored P01 after the injected obstruction was removed. The exact journal derived by promoting that pending P03 equals the journal at the successful Healthy kill of PID 89530, which PID 89700 reopened as P03. These are controls on opposite sides of the window. Neither injected the two errors above.

**Close when** a defined health commit point separates an uncommitted attempt, ambiguous persistence and committed health. Make post-commit telemetry unable to reverse the reported result. Resolve uncertain writes conservatively and preserve a recoverable prior selection. Inject before rename, after rename at directory sync, after successful sync at message emission and at the caller's final acknowledgement. Match exit, journal and fresh offline selection with and without an earlier good patch. Keep the successful Healthy kill as a positive control.

### H4-03 · Medium · The transaction fault probes stop short of two important return paths

Open, evidence coverage. Tools/AssemblyShadow/M09/ON/OnProbe.cs 147–161, Startup.cs 81–115, hybridclr/AssemblyShadowRuntimeApi.cpp 178–195, il2cpp_plus/libil2cpp/vm/AssemblyShadow.cpp 1126–1180 and 1367–1410.

All five positions, repeated twice, exercise a real internal-call InvalidArgument exit. Empty bytes are rejected before VM StageAssembly. The previous 0–4 skeletons are present, state 2 and generation 0, with transaction lastError still 0. No failed nonempty Stage was shown at this boundary. The incomplete closure produces a real VM error 11 with four of five members staged. However, the probe calls Validate inside Stage and throws unconditionally. Startup never receives that return through Step("Validate", ...). The earlier late-hook failure did traverse Validate with BaselineAlreadyUsed in a different build. The stock fixtures injected managed returns. Neither shows the current early gateway taking that path. No partial publication was observed.

**Close when** a meaningful nonempty VM Stage refusal after prior successful members and a real failing Validate return through the coordinator are paired with state, disposition, retained effects, exit and fresh recovery. Preserve the five position controls. Show how a retained or Failed state is handled, separately identifying any fixture-only cases. No baseline fallback after irreversible registration. Do not weaken delivery verification to produce a negative.

### H4-04 · Medium · The documented fresh run cannot finish its evidence index

Open, source and file inventory. Tools/AssemblyShadow/M09/README.md 65–78, ON/build.py, phases.py, matrix.py 17–35 and archive.py 70–80. The fresh builder exports chosen commits and writes overlay.json. The final summarizer unconditionally loads job/delta.json after writing processes.json and deliveries.json. The entire ON Python directory has one reference to this filename, the read. The historical primary had a real bf94f6199 to 9ca634ae7 replacement record. The fresh diagnostic directory has no such file and used a separate indexer. A clean documented run reaching this line lacks its input and can leave a partially populated review directory. I did not execute a new build. Existing evidence checks remain valid.

**Close when** a fresh direct export records its own provenance explicitly, historical replacement records remain mandatory where applicable, and the documented flow produces a complete verifiable index without borrowing an old delta. Test clean, real-delta, missing-required-delta and inconsistent-source cases. Demonstrate finalization from a fresh job or a faithful copied-input end-to-end archive test and preserve failures.

## Independent evidence reconciliation

The roots under Docs/AssemblyShadow/History/M09 are 2026-12-17-startup and 2026-12-17-native. Their SHA256SUMS hashes are 7e9ca7a2f570d6513cd85de169dbd8cbf52f259ffb9e3b617fda722306df8b22 and 137211e4617101ddca6049865117845f1dc914ceac24fd1f6158efc1d477d8ba. All 51 and 32 entries and all 22 live M09 receipt hashes matched. The final IR 4a14e468-138d-490f-b638-c1ac5eaf77cc and LV 3bbd54a7-a5fe-4368-b6d1-c1cab5a20153 support bounded submission. I agree that the terminal and reservation evidence is sufficient for the named observations. The write-error combinations and fresh runner path above prevent my recommending acceptance. Neither independent role adjudicates H4.

The raw job is /Users/ah/GitHub/hybridclr/.assembly-shadow-outputs/1f24c144-c161-41b3-9694-5feab9e46d9b, including diagnostic/. For each build I checked 1,344 Git export files after recorded deltas, the ten overlay hashes, six shared source bodies and the corresponding OnProbe version. All 98 HybridCLR and 930 il2cpp_plus installation hashes matched their pinned Git blobs. Each installed tree had 1,025 matching files plus three declared generated changes, AssemblyManifest.cpp, MethodBridge.cpp and UnityVersion.h. I checked the generated Early method, 62 linked assemblies per build, deployment and catalog hashes, ordered images, three physical Consistent inputs, MVIDs, ordinary bytes and surviving slots. The 82 and 49 named reports matched their indexes. No claim of complete compiler-read or continuous mapped-page custody.

| Build | GUID | Baseline SHA-256 | GameAssembly SHA-256 |
|---|---|---|---|
| Primary | 2151bca4ca18418ebcee285faa2704ba | c8df9de46d114fd2e0e0ca46fd612fa06adf7495d04fbe4327838f52e443c36c | dfd86d2708f9495a1e0863e31f792c8fe3e38f352f55c9cdef678c7c6a10f301 |
| Diagnostic | bcaecc7e180844ffa1d0531736961556 | 14dabcd75a2a5d6914936ef797e5dc8e8407827640975374b265d6950d8ba11e | be75bdd23d7c4211687c812448c130ab95f3978ab9094cb1d5518503a238baa1 |

Read-only codesign --verify --deep --strict failed on both pre-final apps and passed on both ad hoc final apps. Both 27-file seals matched and GameAssembly was unchanged across each signing operation. Using only public material, I matched the public modulus to each exported key source, verified the seven policies and seven inventory signatures, eleven package headers, the disable and the intact header of the damaged DLL case. I hashed all 164 listed payload occurrences, including repeats. Negative controls separately confirm an invalid signature, a correctly signed wrong target, tail damage and first-DLL damage. This local launcher and signed policy share a test authority. They supply no shipping identity.

| Profile | PIDs | Snapshot pairs | Exit 0 | Exit 1 | Exit 3 | SIGKILL | Distinct successful next PIDs after stops |
|---|---:|---:|---:|---:|---:|---:|---:|
| Primary | 113 | 1,448 | 77 | 17 | 9 | 10 | 36 |
| Diagnostic | 15 | 135 | 9 | 6 | 0 | 0 | 6 |

I reconciled the 778 indexed attempt files to the journals, argv and PID ledgers, trace order, managed-path recovery and native diagnostic samples. All 42 failed or killed rows have successful successors in their own repository. A successful successor alone does not establish correct version selection. The sequence tables and case checks below retain the selected version, crash point and preceding journal. All 29 surviving complete files match signed package identities. Individual snapshots are sampled separately. The last managed state is distinct from the later native terminal record.

## Implementation, outcomes and limits

The measured export moves DemoEntry into Startup and binds the preserved OnProbe.Early to the native AfterRuntimeInit gateway. FixedScene's conditional AfterAssembliesLoaded route is outside this approval request. The earlier 76a580e2-77ec-41d3-9233-38b030696721 build is retained with 13 checked hashes and its BaselineAlreadyUsed refusal. Native AssemblyShadowStartup.cpp verifies a physical fixed AOT entry and terminates on refusal. OnProbe verifies signed policy and disk target before configuration, then hands off to BeforeSceneLoad. The debug, platform, GUID and engine checks there can stop business but occur after possible publication. Launcher admission and private immutable execution paths therefore remain prerequisites. Concurrent foreign startup hooks and loss of the handoff callback are unproved.

Delivery bounds the header, rows, names, lengths and total bytes, checks the exact header signature, target, expiry, serial floor and ordered admission digest, then verifies each payload and EOF. A selected slot is verified again. The baseline uses embedded resource hashes. Configure precedes selection. A single process claim freezes the coordinator, without changing the baseline native state from CandidatesRegistered to a new frozen state. A complete attempt is recorded before Begin. The Profile 2 preliminary vector includes M00, reservation covers the closure, Consistent registration precedes staging, and ordinary load follows publication. There is no supported reuse of a partially registered process.

VM Commit places the active snapshot under process lifetime ownership, distinguishes pre-publication rejection from uncertain failure and seals initializer failures after active publication. Successful snapshots show the complete selected order at generation 1, with matching active identities. Observed unpublished snapshots have generation 0. There was no observed partial active world. This does not establish every concurrent interleaving. Application failure at state 6 can terminate the process without turning into state 9. Native poison can prevent a managed observation or failed-attempt update. Durable CommitStarted is therefore significant.

| Plan | Independent assessment |
|---|---|
| T09-01 | Baseline, P01 install and offline reopen succeeded. P01 to P03 and offline P03 passed. One successful commit at most per observed process. Startup health follows explicit readiness. |
| T09-02/03 | Missing local download, bad signature, signed target mismatch, tail and DLL corruption each rejected twice and selected baseline before Begin. Eight extra prelaunch controls are recorded separately. No real CDN or network outage simulation. |
| T09-04/05 | Real missing member, previous early-use refusal and precommit stop show no business. The conservative restart after Consistent is appropriate. H4-03 remains. A direct oversize declaration returned 23 in state 2, Abort reached 7 and restart used baseline. Duplicate provider returned 5 after one registration with no Stage. These do not measure actual heap or page exhaustion. |
| T09-06 | Primary PID 91344 stopped at managed 4/0 and CommitStarted, then exited 1. No retroactive terminal reading. Diagnostic PIDs 99317 and 99327 have separate raw native result 19, query 0, state 9, generation 1 and hard exit 1 before ordinary, warmup or entry. Successors 99322 and 99333 restored P01 and baseline respectively. |
| T09-07 | Handoff, warmup, resources, entry, health and pre-rename health write failures stop business progression and exit 3. P01 or baseline is selected in another process. The phase wrapper throws before the respective DemoEntry action. The false health return follows real prefab readiness. No proof of exceptions swallowed inside arbitrary Unity callbacks. H4-02 remains. |
| T09-08 | For the eight P03 checkpoints, Verified and Complete retain P01, Ready selects P03, Starting, CommitStarted, Committed and BusinessStarted restore P01, Healthy retains P03. Kill markers and different PIDs are present. A ninth primary stop tests Ready followed by disable, a tenth tests P05 after Commit. No physical power loss test. |
| T09-09 | P05 changes the DLL, deployment, catalog and seven bundles together. PIDs 90576 and 90585 reached Healthy. After PID 90717 was killed and PID 90807 refused resources, PIDs 90738 and 90834 restored P01 respectively. DemoEntry validates marker, seven bundles, prefab instantiation, Awake, OnEnable and combined text. The P05 text equals the baseline text. The added serialized field 705 was not read independently. |
| T09-10 | PIDs 87567, 87589, 87610 and 87630 show Ready kill, signed disable, old P01 replay and offline baseline. The successful serial 10 path is real. H4-01 remains. |

The stock fixture job da31e126-1abc-4b7a-8e0b-f3b418915719 used demo de89387dc04aa3e5ee85d80cf73d3f6bdafeafa5. Each 103-child suite has 76 normal, 18 stopped and nine killed children. The 17 storage rows, 498 native classifier checks and offline five-set inspection are supplemental. Injected ordinary, abort, poison and failed-state responses cannot establish fresh ON native behavior. Retain original self-kill, installer receipt, analyzer and launcher failures, wrong log-stream assertions, subsequent successor-only checks, eight separate rechecks, debugger timeout, UPM interruption and signing failures. Do not convert them to first-pass successes.

M00–M07 impact includes shared metadata, baseline use, reflection and world identity, entry dispatch and resources. The measured M00 image is 4,608 bytes, SHA-256 9108a2396fd1a292a1446a96b6e61ac19108fd930d8d2b70edb4c3af72780e27. The real P03 closure has five assemblies. The campaign observes limited reflection, ordinary loads and prefab lifecycle behavior. It does not recertify M01 timing, every M02–M06 identity, generic, delegate, static or exception case, the M07 full resource matrix, OFF or P02/P04 ON. No E5 audited reuse is claimed.

## Residual obligations pending the owner

| ID | Remaining responsibility |
|---|---|
| R1 | Verified Replace only, conservative V1 and original physical boxing identity. Exclude raw Stage, arbitrary retained handles and paired open generics with explicit nonzero size. |
| R2 | One private Mac arm64 Development profile. Revalidate all other platforms, actual transport, expanded inputs, dynamic callbacks, handoff loss, concurrency, termination, restart, service readiness and P05 field semantics before broadening scope. |
| R3 | H1 RSS increase about 18–19 MiB, R02 first allocation about 24% slower, four failed warm certifications, unquantified boxing checks. No new startup performance or production SLA claim. |
| R4 | Preserve both original strict-signature failures and H3 history. Correct final resource mutation and signing order, then verify the unmodified final product under its intended authority. |
| R5 | Bounded real transactions, Consistent registration, ordinary image and initializer terminal paths are now evidenced. Page limits, nonempty reverse/calli, wider native layout and migration, all-thread poison containment and a complete current-native regression remain open. |
| R6 | Private development authority, local clock, trusted state and hash-checked disk paths only. No independent distribution custody, mapped-image proof, protected external floor, snapshot rollback protection or power-loss proof. H4-01 and H4-02 need repair within this scope. |

If retiring the experiment, disable the test startup route and restore the matching host, policy, baseline, runtime, metadata, ordinary provider and complete resources as one unit in a new process. Preserve failed materials. Before H4 re-review require PI disposition by finding, source and test pins, raw affected reruns, LV verification and independent IR closure. Only the owner may decide the gate or accept residual risk.

## Reproduction of this readback

From the assigned demo checkout use python3 -B with the absolute paths to audit.py, joins.py and boundaries.py in this review directory, in that order. Keep the original review immutable by running copies in a new reviewer directory. The first script writes per-process TSVs there. The latter two report Git and delivery joins and source counterfactuals respectively. Readback requires the original named pool jobs and Mac public verification tools. The scripts do not execute the reviewed apps. The first draft of the readback encountered the declared generated-file exceptions and an ambiguous substring in Interrupted BusinessStarted. The final checks restrict changes to declared generated paths and match phase starts. No project evidence or expected product result was changed.
