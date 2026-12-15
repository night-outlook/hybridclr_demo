# R03 main project Editor admission

Closed attempt on 15 Dec 2026. The named release was consumed and returned on inner pressure. No retry or current authorization. The details below describe the historical release.

One new task `65d0ded1-853d-487f-ad47-78788fa6f81f` for registered LV session `01a2697b-06b0-7371-a8fa-e770a89210bb`. Scope is one batchmode script compilation of the main project's tracked Editor inputs in a fresh bounded image. No native generation, IL2CPP, Player, installation, runtime claim, retry, cleanup credit, LV13 or human gate. Preserve all old evidence. Keep the new image detached after success or failure for reconciliation. Do not spend its unused allocation elsewhere. An additional build needs another plan with the actual retained inventory.

## Input proof

The December 15 PI [registry check](../../../../Tools/AssemblyShadow/Maintenance/resource_registry.py) retrieved the 20 exact versions over HTTPS from packages.unity.com. Each archive SHA-1 matched the advertised shasum. A second digest pins each archive with SHA-256. Ordered member paths, lengths and content SHA-256 matched the local package trees (12,539 files, 1,371,326,027 bytes). The [receipt](../../../../Tools/AssemblyShadow/Maintenance/editor_registry_receipt.json) has SHA-256 `2b3518ba3b8e8e72b00c129536cb74a8adb6d35840a132f26bac19e1a98dd25d`. No publisher signature claim. Recheck staged bytes. Record any post-import changes before making a claim.

Only tracked Assets, Packages and ProjectSettings trees and the sibling hybridclr_unity tree at the inventory pins. Keep the relative package layout. No existing Library, user settings or Tools copied. Seed only the verified registry files in the new Library/PackageCache. No hooks from paused source. Stop on package mismatch. Preserve manifest, lock, source and output identities, generated Bee events, all diagnostics and the image. Record changes Unity itself makes separately. Do not treat managed assembly output as native provenance.

## Storage and activation

Use a separate one-time limit of 23 GiB under the existing phased ceiling. The ordinary 16 GiB policy remains in force elsewhere. Under the exclusive lock require 86 prior rows, exact roster and raw 21,307,920,384 bytes plus 59,080,704 held. Additional pool allowance 3 GiB. Projected charge 24,588,226,560 bytes, leaving 107,835,392 under 23 GiB. Also check the 6 GiB reserve against 26 GiB at entry and 4 GiB against 26 GiB before Editor launch. Keep 24 GiB peak planning allowance, 77 GiB plus 8 MiB at entry and 74 GiB plus 8 MiB at launch and during operation. The 78 GiB scenario for later actions is not used as a substitute for fresh measurements.

One fixed logical 2,944 MiB sparse read/write HFS+ image in the new canonical pool root. No resizing, shadows, alternate pools or duplicated project. Short private mount outside the pool. The remaining 128 MiB covers host overhead and settlement. Store application output, temporary files, child logs and package cache inside the fixed image. Limit separate coordination evidence to 8 MiB including failure settlement. Restrict the child to image writes, the null device and narrowly scoped communication endpoints. Exclude preference and database writes on the host. Monitor backing allocation, inner free and volume pressure, stop on drift, timeout or exhaustion. Verify process settlement before detach. Preserve failures and occupied roots. No forced unmount. A new release must bind the exact reviewed code, quartet, operator and task, with irreversible single-use admission. Do not reuse earlier LV releases.

## Implementation candidate

The [admission module](../../../../Tools/AssemblyShadow/Maintenance/resource_editor_admission.py) requires a reviewed source SHA and an atomic one-use queue item. Only the named LV session in RUNNING state may invoke it, after claiming the exact task and with no active workspace lock. The module consumes the task before creating its own workspace lock. Use the pinned host Python from Maintenance with `python3 -I -B -S -c "import sys; sys.path.insert(0, '.'); import resource_editor_admission as a; a.main()"` only after release. Keep the queue, session and RUNNING status unchanged until the process returns. Reconcile failures under the lock on every unsuccessful return. Do not run the module twice.

The first free-space check also covers 3 GiB of potential growth before the 74 GiB plus 8 MiB check at launch. Previous eligible public download cleanups are recorded in the [capacity ledger](R03-resource-capacity.md). No further reclaim is assumed. Use only the fixed backing, separate 2 MiB preallocated journal including terminal space and the remaining coordination allowance. No write through any earlier pinned runner. The first boot has no pre-existing Bee outputs. Monitor image size, inner space and free bytes. Require clean detach and remeasurement even on failure. The full detached image remains available. If a volume is busy, never force detach.

Require exact registry and tracked source checks before import and no post-import drift. Bind 40 builtin package trees, Csc and dotnet at the installed Editor paths. Require successful Bee compilation and ordered response and copy events for AssemblyShadowDemo.Bootstrap, AssemblyShadowBaseline.Editor and HybridCLR.Runtime. Retain the image even if the strict acceptance checks reject valid Unity changes. This is a managed import observation, with no claim about native build identity or runtime behavior.

An independent review receipt with editorReleaseReady true and a subsequent exact PI queue release are both required. No grant follows from this design or an ordinary successful host test. The workspace lock must be vacant before the named attempt. Retain the spent marker and the complete result on all paths.

## Revised proposal after IR 94256515

LV 06fbe61e passed the earlier offline suite. IR withheld approval. That version omitted some settlement and actual resolution checks. The retained Unity ProjectCache records show all 40 builtins copied to Library/PackageCache in addition to the 20 registry packages. All 40 existing copies matched installed inputs. The previous 1,920 MiB proposal is withdrawn without execution. A disposable 2,944 MiB SPARSE geometry test gave 2,726,162,432 free bytes on HFS+ after format. The backing initially occupied 29,364,224 bytes. PI detached and removed the empty test.

Charge the full 3 GiB even for an empty backing, including 8 MiB for image metadata and 120 MiB unspent for root and settlement margin. Do not plan any second pool writer. Require at most 2 GiB actual use after staging and at least 960 MiB inside before launch. Keep the entire 24 GiB host envelope outstanding through detach, including 3 GiB image budget and 21 GiB unspent temporary and shutdown margin. The supervisor observes pressure from creation through detach. The driver reserves an additional 8 MiB of external logs including 2 MiB for its own journal. This is a sampled host floor, with a fixed filesystem limit for direct project and child writes. macOS service activity is outside the filesystem guarantee. Review this distinction before release.

Track the new process group, descendants and installed helpers. Require quiet process, socket and handle checks before examining outputs. Never signal an unidentified survivor. On uncertainty retain the lock and stop. Record final image facts and pool observations independently of admission. Only a clean return can archive the lock. No automatic retry or timeout reclamation.

Require the actual 62 package records including resolved paths and source kinds. Reject unexplained cache entries. Check exact Csc command, primary and secondary response files, compiler input list, reference roots, output names, optional IL postprocessing and final copy. Limit any positive conclusion to those three managed targets.

## Launch decision

IR 7e1cc3fd accepted the revised arithmetic and identified a race during launch preparation. LV ef12af03 passed 36 tests per mode after PI clarified the mocked offline entrypoint in a fresh assignment. The corrected supervisor checks for stops between staging batches and before each census. Recheck the staged budget after census. Serialize monitor stop publication with the synchronous final admission and process creation. A stop remains latched even if pressure recovers. Record reserved charge alongside actual charge and confirm adb identity again before signaling. No approval or live execution follows from the offline correction.

## Managed import return on 15 Dec 2026

IR 7cf80115 cleared the launch race on `37790bfa0440f5da2fff2f525a585a78e840de59`. LV c002dc5f passed 37 host tests per mode. The one-use queue and journal bind the quartet, runner, LV operator and review. Assignment SHA-256 was `bfe784bb34739266a7f352e28677a85adfa584a584e0ecec6d4e6ce2dd73e5f9`. The sole managed release ended with RETURN_REQUIRED. The task is spent.

| Recorded boundary | Observation |
|---|---|
| Creation | 83,748,233,216 bytes free |
| Staging | 1,894 tracked files and 20 registry trees, 1,469,063,168 pool bytes added |
| Last launch check | 82,277,076,992 bytes free, same pool charge |
| Editor | PID 1723, inner floor 64 MiB, minimum sample 26,226,688 bytes. Supervisor stopped the process after about 40 seconds, status -15 |
| Settlement | Quiet and detached. Image occupies 2,748,329,984 bytes. Host free 80,995,397,632 bytes at final inventory |
| Retained | 87 rows, 24,056,250,368 raw + 59,080,704 holds = 24,115,331,072 charged bytes. Reserve was 24,588,226,560 bytes. No reclaim |

PI verified the image, allocation, custody, device and stopped processes. LV 1a292151 independently checked settlement and archived its lock. PI mounted the image read-only under a new lock and confirmed the same SHA-256 after detach. The initial directory census encountered a protected .TemporaryItems directory. The second census excluded it. The reported directory sizes below are partial and the full backing remains charged.

- Library/PackageCache occupied 1,564,204 KiB. The separate UPM cache already used 1,054,580 KiB, including npm at 690,520 KiB and packages at 364,060 KiB. The two caches must be budgeted simultaneously.
- The staged source digest matched after shutdown. The lock and all 20 registry trees matched. No complete ProjectCache, usable Bee compilation record or script DLLs were established. Neither actual 62-package resolution nor managed compilation passed. No native generation, Player or acceptance.
- Local evidence in maintenance/editor-65d0ded1-853d-487f-ad47-78788fa6f81f includes receipt.jsonl SHA-256 `73fbfb986de54f011505b51e6ce0d59a3b5f3f5c60e1d08d8c3d4cd8e4db0f6d` and pi-inspection-2.json SHA-256 `8d29a1abfb9a7d2253db6ff4bbc0fd59f0b4e28d6854f93fa2ebac8255831f23`. The retained editor.sparseimage SHA-256 is `ce1d07e00fa738fd2fc2d2b99adc85619c1a718a34812ecc4928c22490818c20`.
- New allocation roster digest `91aac9dc953f9905b8eeebf402aabfe08360a436a82b8db2455dd8ae59740a08`. Preserve every old row and the new image. Earlier 86-row gates must fail. The 26 GiB ceiling has 3,801,956,352 bytes left, short by 2,640,494,592 for a 6 GiB reserve. No additional build fits the existing generation plan.

A future proposal must include both UPM and project caches, builtin expansion, temporary extraction, compilation and shutdown. PI rehashed all 20 local archives totaling 706,890,200 bytes. Existing builtin copies use at least 384,819,200 bytes rounded per file. Consider initializing the private npm cache with the exact archives instead of duplicating registry trees before launch. Require independent validation of the resulting source and fallback behavior. No change to the spent task.

## Dual-cache decision after settlement

IR f1acfde3 reconciled the pressure stop, detached image and archived lock at record scope. IR did not inspect the protected image. Seeding alone cannot prove that the second expanded copy is absent.

PI subsequently checked the retained image again under a new lock and read-only mount. The detached hash remained unchanged. Local pi-npm.json SHA-256 `2bf55aa38649c63c9112c5f86e9f8d71deb45737945b51112da015bff754392f` records all 57 files. Under upm/npm/packages.unity.com each name/version directory has package.tgz and package/package.json. Seventeen also have signature. All 20 archives match their verified SHA-256 digests. All 57 files match the corresponding local cache bytes. The presence of a signature file does not verify a publisher signature or establish a cache hit.

[Offline checker](../../../../Tools/AssemblyShadow/Maintenance/resource_editor_budget.py) and [tests](../../../../Tools/AssemblyShadow/Maintenance/test_resource_editor_budget.py) pin the new allocation, detached image and npm inventory. PI passed 39 checks per mode, including the admission and budget tests. No runner uses the new estimate.

| Planning item | Bytes |
|---|---:|
| npm with metadata, rounded per file | 707,092,480 |
| Each expanded registry tree, rounded | 1,409,363,968 |
| Builtin estimate | 384,819,200 |
| Concurrent cache subtotal with two copies | 3,910,639,616 |
| Including one extra Burst extraction | 5,093,851,136 |
| Including all extractions instead | 5,320,003,584 |
| Stress scenario including other allowances | 6,628,626,432 |

Assume 32 MiB project, 448 MiB filesystem and container overhead, 512 MiB compilation, 128 MiB temporary data and 128 MiB shutdown for sensitivity only. This scenario exceeds 6 GiB by 186,175,488 bytes. It already exceeds the current available pool margin before any temporary extraction. The locked host sample of 80,989,323,264 bytes leaves 1,524,039,680 above 74 GiB plus 8 MiB. Repeating the previous staging size would leave just 54,976,512 bytes above that threshold.

A 29 GiB planning ceiling would fit one 6.5 GiB scenario with 43,859,968 bytes of pool headroom. That requires a new owner decision and cannot authorize cumulative builds. Keep 16 GiB ordinary and 26 GiB phased planning until decided. No changed limits, image reuse or new execution. Do not assume any credit for cleanup. The next design must verify actual cache hits, preclude unverified fallback and establish the real extraction and compiler envelope before a separate reviewed release. Retain the 62-package and three-target checks.

## Private npm import

15 Dec 2026. New proposal `92f7bea4-b7d9-42c2-aa0a-9dbfd0494bf1` for registered LV `01a2697b-06b0-7371-a8fa-e770a89210bb`. The prior release remains spent. This diagnostic exclusively tests one cold managed import from the private archive inventory. No native generation, Player, LV13, retry, cleanup credit or acceptance. Retain the new image even on failure. Require fresh IR editorReleaseReady, proposedTask, operator and runnerSha256, then an exact PI queue item. The same isolated Python invocation and exclusive lock procedure apply.

- Bind the 87 rows and old image SHA-256 above. Charge 24,115,331,072 plus 6,656 MiB under the new 29 GiB planning ceiling. Reserved total 31,094,652,928 leaves 43,859,968 bytes. Only this reviewed task may use that limit. Preserve the external 8 MiB log budget. No change to ordinary gates.
- Use one 6,528 MiB logical SPARSE backing plus 8 MiB metadata limit and 120 MiB unspent. Empty test volume had 6,479,949,824 free bytes and 33,558,528 host bytes allocated. PI detached and removed the disposable geometry test. Stage at most 1 GiB. Require at least 5,260 MiB inner free before launch, exceeding three registry expansions, builtins and 768 MiB for compilation, transient and shutdown allowances. Keep 64 MiB stop. Stop on observed pressure. The volume enforces capacity even between samples.
- Entry requires 75 GiB plus logs to cover staging before launch at 74 GiB plus logs. Keep 50 GiB plus remaining 24 GiB peak plus logs during the operation. Subtract only current verified backing allocation within that peak, never anticipated cleanup. Decreases restore the outstanding reserve. Locked preflight had 83,194,626,048 free bytes. This is a sample. Keep prior settlement and lock retention rules.
- Stage only the pinned Git inputs and 57 verified files under upm/npm. Start without Library or an expanded UPM cache. Deny external IP connections, shared Unity cache and source checkout reads to the Editor and children. Permit local IPC. Compare the complete npm file inventory and file identities after exit, all 20 expanded package contents, 40 builtins, actual 62 package resolutions, source and Bee records. This supports a bounded offline observation. It cannot prove every read or cover arbitrary delegated macOS activity. Retain unresolved evidence without promotion.

## Private npm return and read-only inspection

IR 90c99125 cleared the scope at `2055ccd9156d673db3471e507c00ad4f54b88ae0`. LV 405f3528 confirmed 41 host tests per mode. Task 92f7bea4 is spent. Staging added 771,756,032 bytes. The inner minimum was 2,230,640,640 bytes. The Editor registered 62 packages and reported Bee success in 18.76 seconds. It then aborted during shader import. The macOS log at 05:06:00 local recorded a denied create for Unity-ShaderCompilerIPC-4867-8270503296.lock. The journal reported volume busy. UnityAutoQuitter and adb initially held files. After AutoQuitter exited, LV ddde14e5 settled only the identified adb, confirmed quiet, detached normally and archived the lock. Retain 4,281,356,288 bytes plus a conservative 5,242,880-byte hold for the attached maximum observed at return. No claim of a complete import.

PI remounted read-only and rechecked the detached SHA-256 `c755117362921064e8cbb1ccd05fabb94b74080b28cf575acf836d42372f8a27`. The two expanded caches existed concurrently. UPM packages occupied 1,376,332 KiB and Library/PackageCache 1,752,132 KiB. All 57 seeded files retained their content. Three extra 40-byte signature files for Burst, Visual Scripting and 2D Animation matched the corresponding local files. The original exact 57-file condition failed. No publisher signature or per-read trace claim.

The source digest matched staging. The 20 registry trees and all 62 resolved package records passed. The first graph verifier rejected an ILPP input outside its roots. The subsequent read-only verifier binds 478 installed ILPP paths and current digests, plus the exact graph payload bytes for both response files per target. All three managed chains joined, including ordered compilation, IL postprocessing and final copies. Installed ILPP hashes are retrospective. No launch-time proof for these files. No promotion to native provenance.

| Local record under maintenance/editor-92f7bea4-b7d9-42c2-aa0a-9dbfd0494bf1 | SHA-256 |
|---|---|
| receipt.jsonl | e7ac0dfad246f8cb7783afdc7d6139fd57da84ffce49cb71c8104fe26c99104a |
| pi-inspection.json | 87ff23853b2ad4a6a23f13f6cfa4705005cc296f10aeac96b88b9cc085384aa9 |
| pi-extra.json | 6075c2352c8ce3fc09702c1f912384c8bf566e53af805062c97db36daee28d75 |
| pi-managed.json | 0db309399a910e2a386c216654ad5128c25732e59bb9e9a6c7aef4c4844b3419 |

## Isolated shader checks

PI used independent empty 504 MiB fixtures with a small shader, no project dependencies and a 65 GiB host floor. The lock-only permission case shader-probe-1ae745b4 aborted with a denied socket create. Its cleanup hit a Python name error. PI confirmed the adb identity and quiet state, detached normally and retained the failed fixture. PI removed only its verified empty stale lock. The separate shader-probe-11d946b9 allowed creation and unlink of lock and socket names for the launched PID and decimal suffix only. The Editor loaded the shader, found no shader error, wrote its invocation marker and exited zero. All four identity joins held. After normal detach PI removed the disposable second fixture image. Record SHA-256 values in order were `22f979f302ad9fc9fd50ef9d4127268798386ea95a9e1f2cc1c41af3fce90482` and `3a64d93561c6321abb01322258c7b7136115c4b5167882aa013f9373c1d25421`.

## Managed shader import proposal

New task `ba299fda-0adf-4c8c-bad0-a5596ebebc66` for the same registered LV operator. One clean import through shader processing with a 60-file private cache from pi-extra.json, no expanded cache at launch. No prior output reuse. Preserve both older images by hash and require all 88 rows. Include the 5 MiB hold. Require 28,401,930,240 charged bytes before start and reserve 35,381,252,096, leaving 52,228,096 bytes under 33 GiB. Same 6,528 MiB logical backing, 6,656 MiB retained maximum, plus 8 MiB external logs. PI measured 78,820,257,792 free bytes before review.

Use a 22 GiB additional peak for this managed-only phase. The prior 24 GiB envelope was a planning allowance. Measured comparable backing was about 4 GiB and the independent fixture occupied under 20 MiB. Reserve the entire 6.5 GiB growth plus 15.5 GiB temporary and settlement margin. Require 73 GiB plus logs before staging, 72 GiB plus logs at launch, and keep 50 GiB plus outstanding peak and logs throughout. Preserve the independent 74 GiB starts for generation. No Player or native generation under this plan.

Allow only the fixture-tested PID-specific shader endpoint creation and removal, check absence before and after, wait for AutoQuitter before checking handles. Require the prior managed checks, graph payloads, ILPP inventory, clean exit and settlement. Stop on failure, retain the lock and evidence. No automatic retry. Require fresh independent review, operator and source binding and a separate one-use queue.

## Managed shader return and scope

IR d68a5f79 cleared the proposal at `c7b0809b8524ed0dd8f725d2b08a3b5043ca3950`. LV 84661ba8 passed 42 tests per mode. The release for ba299fda is spent. LV 683073ae verified settlement and archived its lock. The Editor exited zero and the driver returned failure on the npm identity check. No retry. Keep both results.

- The Editor reported registration of 62 packages, successful Bee compilation in 16.54 seconds, three shader compiler connections and successful batchmode exit. The script assembly directory contained 87 DLLs. The source digest stayed unchanged. The inner minimum was 2,188,328,960 bytes. The final inventory gave 74,494,545,920 free on the host, below native generation admission.
- PI mounted the settled image read-only, verified the detached digest before and after and rechecked all 60 private files by size and SHA-256. All matched. The 20 signature file timestamps were after Editor launch. The 20 archive and 20 manifest timestamps were before launch. The prelaunch identity tuples were compared in memory but not journaled. No assertion of inode continuity or per-read attribution. Preserve the original failed identity check.
- PI verified registry content, 40 builtin copies, actual 62 package records and all three compile, IL postprocess and copy chains. These three DLL hashes differ from 92f7bea4. No claim of repeatable output. No native build, Player, controlled execution, R03 acceptance or H2.
- Under maintenance/editor-ba299fda-0adf-4c8c-bad0-a5596ebebc66, receipt.jsonl SHA-256 is `773098069f8169d7ec8f84d3c0ac5702c55d52c808b5205a81889365dee8a7bf`. The pi-inspection.json digest is `fd1e31b75fbf777742206b147a7ec1bc5dc0bcab921fa81f25bc15ba0dab5fd2`. The detached image digest is `38863768f0b1642a381d0bb3cc88684ee4681b4354503cc0401ce7bfdf954e5a`.
- The 89-row digest is `0c434c7ba68fe029e54dc181fa8ff01e38ff3e67215fd1471820c82372dba863`. Charge 32,660,905,984 plus five holds = 32,725,229,568 bytes. Keep all evidence. No active build release.

## Lossless storage feasibility

PI read the three settled images in chronological order, verified all three SHA-256 digests, deduplicated 4 KiB blocks by SHA-256 and ran zstd level 3 in memory only. 687,591 unique blocks remained. Compressed data alone measured 1,488,255,433 + 155,731,854 + 12,650,536 bytes. This excludes ordering indexes, checksums and metadata. No files changed. No projected savings count toward admission. Preserve the 86 earlier roots without any change. A future archive must validate byte-for-byte reconstruction of all three separate images, retain independent access to each, and preserve all journal and failure records. Require separate review before any migration.

## Pack-only proposal

IR 1ed0f705 reconciled the shader return at record scope. It accepted the feasibility of a separate lossless storage design only. No archive or migration authority followed. PI assigned proposal ID `d6f9b5de-82e6-49cc-9324-504348ef88d5` for LV `01a2697b-06b0-7371-a8fa-e770a89210bb`. The only proposed output is images.pack under that fresh UUID. Use a separate queue after a positive review. Preserve all inputs and partials, including on failure. No automatic retry, extraction to disk, release of custody or removal.

PI counted the exact output in memory under lock using [the encoder](../../../../Tools/AssemblyShadow/Maintenance/resource_editor_pack.py). All 89 rows and five holds remain. Reserve 2 GiB in the pool during overlap, including partial writes. Total worst charge 34,872,713,216 bytes. The incremental 12 GiB volume peak includes 2 GiB pack, 4 GiB process and swap allowance, 6 GiB additional margin. Require 64 GiB plus 8 MiB at each sample, above 50 GiB plus 12 GiB plus logs. Ordinary plan rejected 33,196 MiB under 16 GiB. The reviewed exception must be task-specific. No generation or Editor operation. [Driver](../../../../Tools/AssemblyShadow/Maintenance/resource_pack_phase.py) uses isolated Python with site, bytecode and optimization disabled. It must retain the lock on failure.

The deterministic count is 1,667,932,888 bytes, SHA-256 `414023afd29e1bd7cfdc4679cf34b7e5a6867b2036ebdbba8bb0987aa1adf457`. Version R03PACK1 starts with that ASCII magic followed by the NUL-terminated codec string zstd-1.5.7-level3-no-dictionary. Each independent frame has two little-endian uint32 lengths (raw, stored), two binary SHA-256 digests (raw, stored), then compressed bytes. Full frames are 8 MiB raw, the last is a multiple of 4096 bytes. A 72-byte zero header terminates frames. All 687,591 blocks are integral, so no partial tail. Equal hash candidates are also compared byte for byte. No input overlaps another physical record.

After 336 frames, each mapping in chronological order has a 36-byte UUID, little-endian uint64 exact length, binary image SHA-256, the same header layout for an uncompressed index, and the index. Each little-endian uint32 selects the block at that number times 4096 in the decoded table. EOF must immediately follow the third mapping. Check every frame, index and whole file. The original local path for each mapping is canonical pool / UUID / editor.sparseimage. The driver pins all three digests and index digests, stable input metadata and the 89-row allocation. A fresh readback must compare every byte and exact EOF. The decoder can stream a specified image independently of its originals via unpack with output=(key,stream), compare=None, expected equal to the fixed pack hash. No such materialized recovery is authorized here. A restore would require a separate capacity check and vacant path.

Require separate independent decoding and custody review after production. Shared blocks imply shared failure risk. This is not a backup. Before considering a different representation of the three originals, audit all consumers and literal historical paths, prove exact restoration capacity and separately review each proposed transition. Do not touch the original 86 roots.

## Pack return and independent readback

At 008674c27, IR c4cc0a21 approved creation only, LV 8b275b5c passed 39 tests in each mode and LV d6f9b5de wrote the predicted 1,667,932,888 bytes. Pack SHA-256 is `414023afd29e1bd7cfdc4679cf34b7e5a6867b2036ebdbba8bb0987aa1adf457`. The producer journal digest is `563e7e341c6eba70af7ab9975e9578e2da75a4caea02fb8c868ce9de356223f3`. LV reopened and compared all images to EOF. IR 1bc3d3c5 used a separate implementation and matched all 336 frames, 672 frame hashes, three indexes, 2,771,725 references and 11,352,985,600 reconstructed bytes. Independent receipt SHA-256 `dcf243c86d4484ac50ac37657599d3d331fff019a687fdc1c29b43d45ef0a911`. All originals still present. 90 roots charged 34,405,269,504 bytes with holds. No cleanup credit.

## Custody decision

The 86 earlier roots and all coordination records remain fixed. Under the owner's continuing authorization PI proposes one distinct LV task `88001007-210b-4747-be79-839b9f86f544` to migrate the physical representation of exactly these three detached files in chronological order. Each row binds the pool UUID and filename editor.sparseimage to its own compressed mapping. Keep the UUID directories even when empty. Never remove the pack.

| UUID | Exact length | SHA-256 |
|---|---:|---|
| 65d0ded1-853d-487f-ad47-78788fa6f81f | 2748329984 | ce1d07e00fa738fd2fc2d2b99adc85619c1a718a34812ecc4928c22490818c20 |
| 92f7bea4-b7d9-42c2-aa0a-9dbfd0494bf1 | 4281356288 | c755117362921064e8cbb1ccd05fabb94b74080b28cf575acf836d42372f8a27 |
| ba299fda-0adf-4c8c-bad0-a5596ebebc66 | 4323299328 | 38863768f0b1642a381d0bb3cc88684ee4681b4354503cc0401ce7bfdf954e5a |

PI checked the complete Git delta since 411523464, references in project inputs, Maintenance and Plan, and the local queue and results. All four repository pins match. References are local review, custody and evidence records, tests, the historical 65d0 budget, spent one-use admissions and pack tools. No current activation or baseline executable depends on the uncompressed paths. The first image lacks resolved packages and the second captures the shader failure. The third captures npm identity drift. All three remain independent logical reproducers in the pack. There is shared physical failure risk. Prior scripts retain their historical paths and remain spent. Never rewrite old receipts to imply raw files are still present.

The [migration driver](../../../../Tools/AssemblyShadow/Maintenance/resource_pack_migration.py) binds the exact four returns, producer journal, independent reader, task and image list. Require separate independent migrationReady and exact PI release. Repeat full streaming comparison, then check each digest and the pack afresh before each unlink. Verify object identity, single link, quiet processes, empty handle check, absent devices, approved assignment and rollback capacity. Preserve per-file intent and completion, flush directory changes and resample the whole roster after each file. Stop on any discrepancy, preserve the surviving files and lock and reconcile under separate authority. Never automatically retry. Require a full reconstruction check without the originals after migration.

The ordinary 1 MiB placeholder plan for a 12 GiB peak rejected the 16 GiB cap. Locked free was 72,819,941,376. Require 64 GiB plus logs throughout, additional external journal only, no new pool data. The prior 90-row digest is `e6d088341d652386e454222fea11d94e6ed73c41da6c2cf5cd46dc6eb78fbb03`. Every stage must match the same roster after substituting the exact migrated lengths. With all three migrated the physical projection is 23,052,283,904 charged bytes. Only actual postflight measurements may be credited.

Recovery is separately scoped under a fresh lock after reviewing capacity and the vacant original path. Verify the pinned pack and decoder first. Select a UUID, open only its absent editor.sparseimage using exclusive creation, and use resource_editor_pack.unpack with output=(key,stream) and compare=None. Flush and fsync, close, reopen, require exact length and full original digest, then remeasure before use. Never overwrite a partial. Even reconstructing all migrated bytes at their former paths returns at most to the original 34,405,269,504 charge plus rounding, with 1,028,210,688 bytes under 33 GiB. Require fresh host space for 12 GiB peak plus all requested restored bytes and the 50 GiB floor, at least 64 GiB plus logs. No live restoration here. Nine synthetic tests per mode passed including exact-path restoration.

### Cumulative restoration reserve

IR e129857a withheld release at 3de3aae6c. The 64 GiB minimum alone was insufficient. IR also recorded rounding of three pairs of nanosecond timestamps in the prior readback JSON. Use the original integer fields from the producer journal, confirmed in e129857a. Digests and full readback remain unchanged.

Before each intent and again immediately before unlink, require the greater of 64 GiB or 62 GiB plus all lengths through the proposed step plus 32 MiB per restored image. Add 8 MiB external logs. Keep this reserve after that change and recheck the next boundary with fresh observed free bytes. Required bytes in order are 69,362,266,112 then 73,677,176,832 then 78,034,030,592. The 72,819,941,376-byte sample covers only the first boundary. No grant for anticipated reclamation. Stop and retain any surviving representations, pack and lock if reclamation is delayed. Recovery is independently authorized and checked. PI passed eleven tests in each mode, including equality, one byte below, delayed reclamation and interruption just after unlink. No live action yet.

### Reconciled pack allocation

IR aac36d63 and LV 1624ab6d passed at d1cf42e40. Release 88001007 stopped at the initial roster with no intent or removal. Journal SHA-256 df94996541f29515379402048b8626388c529b3918ea56874f465f7e4767b4b8. LV archived the spent lock under 8f9d0e5a. PI compared both 90-row observations with the original journal. Only the pack changed allocation from 1,680,039,936 to 1,667,936,256. Cause unknown. PI checked producer metadata of all originals, verified pack digest and seal before and after comparing all 11,352,985,600 bytes against the originals. The device and inode agree with 1bc3d3c5. Use live integer timestamps for the pack. Locked PI measurement again matched the seal and 90 rows at 34,328,842,240 raw.

New proposal 756fa977-1abd-4ac1-bd28-6ffa360fdf3a binds this exact roster and pack metadata. Hold the full 12,103,680 difference in addition to 64,323,584. Six holds total 76,427,264, with unchanged charged overlap and projected charge. No general drift allowance. Same cumulative recovery checks, scope and stop rules. Require fresh IR and LV checks before separate PI release. PI tests passed 11 per mode including metadata rejection after fixing synthetic setup order.

The R03Completion source catalog selects 542 files (2,889,843 bytes). Its dependency profile selects 44 roots with no missing dependency names in the pinned lock. PI rechecked six registry tarballs and extracted trees (1,203,516,228 file bytes) against the existing registry receipt, the builtin tool digest and versions. The 37 selected builtins and local sibling still require actual fixture resolution. No fixture build or runtime acceptance here.

### Completed representation change

At 44a0a6c5f IR 51706aab and LV b68abc44 passed. LV 756fa977 compared the pack against all original bytes, migrated only the three reviewed files and reconstructed all three digests from the pack alone. PI verified the closed journal d0e30b80b134ea75168e4403eda4e4acc5e313f444a5d371f67e5f08cb65f3dd, all roster samples, cumulative reserve, seal and archived lock. The original UUID directories are empty. Retain the pack as the sole stored representation of these three trials. Recovery procedure and common failure risk above still apply.

PI remeasured under exclusive lock. 90 rows total 22,975,856,640 bytes, roster 8f340d2855466504751a00afbfbf3cda19f6eca1c43ccdd616be75ff54981df7. Charged 23,052,283,904 with all six holds. Free 84,200,624,128. Ordinary plan rejected the 16 GiB cap.

### Resource generation proposal

A new [one-shot driver](../../../../Tools/AssemblyShadow/Maintenance/resource_fixture_admission.py) for bee922f2-5e57-40b1-a70a-1a8e9ec98dfe uses the previous Editor supervision scheme with a new 10 GiB sparse volume. Require 78 GiB plus 8 MiB free on entry and 72 GiB plus 8 MiB before each launch under a 22 GiB peak. During execution subtract only charged backing from that latter threshold. Inner preflight requires 5 GiB for first import, 4 GiB for install, 2 GiB for each remaining phase. Monitor the 64 MiB inner floor. This bounds the directly writable filesystem. It cannot prove delegated service writes, transients between samples or native action provenance. Reserve 10,368 MiB pool growth, total 33,923,919,872 bytes charged at maximum. Keep previous failure and settlement rules.

The [fixture checks](../../../../Tools/AssemblyShadow/Maintenance/resource_fixture_inputs.py) use the actual completion catalog and manifest, committed frozen archive origin, 44 direct roots and exact lock, closed npm seed of 18 files (608,866,237 bytes) and post-resolution project cache. Require exact content even for the six signature metadata files. Permit logged metadata change only on these signature files. Check the other identities, package copies and resolved paths. Verify clean tracked siblings and pins with no writes. Only read access to the three sibling source roots, four Git metadata roots and directory traversal is added under the workspace. No demo source access by Editor beyond the directory entry and Git metadata. PI dry-run verified sandbox Git HEAD for all four, status for three siblings and provisioned a temporary copy with all 542 selected files. No Unity in that check. 34 tests passed per Python mode.

Execute the existing production source-pin check, pinned install, capability and fixed-image checks, compiler preflight and baseline resources in order once each. Stop on any failed command, evidence or capacity check. Preserve all outputs and external journal. Validate installation inventory and each consumer before proceeding. This is local generation evidence only. The mainline local tuple and selected fixture are the scope. No remote authority, original completion acceptance, Player, runtime, native action witness, LV13 or H2. A subsequent native build requires a distinct decision.

### Generation stop and settlement

IR ca696d7d and LV 83b4f5ba passed at 40d81f264. Release bee922f2 completed the first five commands including the production consumer, pinned installation, capability, fixed-image and compiler checks. All five matched 44 package records (ProjectCache SHA-256 02457e88bb17fe0a5a8319de0d768a830ff0b00dae9ac9cf89deeb0698d8e5d0). Resources reached the 600 second timeout. The driver terminated the leader (-15). PI counted 48,563 GI cache creation failures in the Resources log. No proof of exclusive cause, no completed resource baseline or build acceptance. Inner free stayed at least 5,657,407,488 bytes at samples.

The shared temporary adb log started with an earlier PID. The driver refused to signal or detach. PI and LV verified the sixth startup record, binary, birth, task-only open handles and absence of clients. LV settlement a32c3a76 sent one SIGTERM to PID 47826, verified quiet, detached normally and archived its lock. Preserve journal 731a2bb9254aaedf87cf21d66c82c88a38de41509905e4fe19c4632dbe4f7743 and image 17dc0c2046647d5839f3b2c941a96c1a0b347d18e206f2f914c677ff74a6ea0a at the original root. PI matched the detached digest and 91 rows. Carry the 2,097,152-byte allocation reduction independently as a seventh hold. Raw 27,723,829,248 plus 78,524,416 held equals 27,802,353,664 charged. No retry.

### Isolated GI cache proposal

PI tested Foundation path resolution. HOME alone returned the user cache. CFFIXED_USER_HOME redirected both home and cache to the test directory. Under PI lock a separate empty Unity project built a new scene into light.bundle with strict rebuilding and compression. Editor exited zero after 8.14 seconds. GI cache directory present in the 504 MiB test volume, no recorded default-cache error. Bundle hash 3d388a3ab99ea5a0e0081fbba5b9020f697bfcfcc5c74d87107d3dd3b418d6ec. Removed only the successful test volume after detach. Local coordination script maintenance/gi-bundle-17157a29-5601-44de-a857-b4e5f6d86b68.py and record maintenance/shader-probe-eede7d45-a992-4183-b2fe-041bc3e51e48/record.jsonl (84e2b14c88f9ca43fe8ab4e91af404a5a7cc7ba1de1acfea22ef1f07ced78d95).

The separate a8e47d42-c55a-43de-a3a5-97540efe4292 proposal uses CFFIXED_USER_HOME on Resources only, unique phase TMPDIRs and additional executable and socket checks. Recreate all six phases on a new volume. Require a new IR verdict, LV tests and separate PI release. Independently verify resourceRoot, exact seven bundles, receipts, compiled files, ABI and script index after Editor exit using m07_results. Record generated AOTGenericReferences.cs identity if present. No Player, private work, paused work, runtime or remote authority.

The earlier measured backing was 3,617,603,584 before installation, 4,600,123,392 before Resources and 4,750,069,760 before detach. With 7,040 MiB logical and 7,168 MiB maximum growth the total reserved charge is 35,318,546,432. Require 5 GiB inner free on initial import, 3 GiB for install and 2 GiB subsequently. This leaves more than 10 GiB beyond possible direct image growth within an 18 GiB host peak. Require 73 GiB plus external journal on entry, 68 GiB plus journal at each launch and subtract only present backing during each run. The ordinary plan rejected the 16 GiB cap. PI measured 79,466,196,992 free under lock. No credit for future cleanup. Unknown actual peak, service activity and the remaining generation step remain risks. Preserve all outputs on any stop.

### Resource baseline verified

IR 90b44856 and LV a1678962 passed at 535d3229b. All 35 checks passed per mode. LV a8e47d42 completed all six phases and the independent post-Editor bundle verification. Journal 37efafea0b967e630fabbbec1ed6cba85926f4e6b4b18e546c52a010d4c0e8e0. Inner minimum sampled 2,359,050,240. Host minimum sampled 74,757,120,000. Terminal issues empty. PI reattached read-only at the recorded mountpoint, verified read-only flags, repeated fixture, package and production bundle verification, then detached. SHA-256 before and after 86dc0da0c9f4765c8cd7e7261625dc223be70274587dc4c9d395d21a9de7b64e. Retain this 4,689,252,352-byte baseline unchanged.

All six phases recorded the same 44-package ProjectCache 81b165dd89371eaee5022a415d3e2eaafd2934368fc52efeb34636e4383dbbe7. All 542 selected sources checked under the configured mutation list. No AOTGenericReferences.cs present. GI cache present inside the image and zero default GI cache creation errors in six Editor logs. The bundle directory has exactly seven declared .bundle files with sidecars, Bundles and Bundles.manifest. All individual digests matched, no symlinks. Resource receipt 3e8d55812846f96e5d9a76f43ef4dc5c1869d2b318cc1c17d8c41acc2fff5bac. Snapshot 448b030e30749b0e84df7ef7b46bc6cab60b3ecef284c1629086f7071a277b5a. ABI sha256:bd3ae1cc1adc603cd1553dc22f0d9b06fc4c8889b7f333d4234828ae04a33751. Semantic analysis relies on the Unity reader. No runtime proof.

### Native ON build proposal

PI verified 92 roots at 32,413,081,600 plus seven holds, charged 32,491,606,016. Free 74,761,109,504. Two fresh 96 MiB HFS+ test volumes exercised a disk image shadow file inside the second volume. The first digest was unchanged after writing and after replay. The modified sentinel and 1 MiB file replayed correctly. Both disposable volumes detached and were removed. Local record maintenance/overlay-7ccbad48-8a7d-43b8-807e-9dd6b8b42f07/observation.jsonl.

The [new runner](../../../../Tools/AssemblyShadow/Maintenance/resource_native_on.py) proposes one R03CompletionBuild.PlayerOn execution under 9f0bd450-0d01-4108-a39e-c4faba71a29f. Bind 535d3229b as the project pin. Only subsequent Maintenance and Plan changes permitted. Recheck local tuple, selected catalog, installation, npm, 44 packages and all resource evidence before reuse. Mount at the same path with a new shadow in a 2,432 MiB HFS+ volume. Check inner and outer identities and pressure. Require 2 GiB available on both for launch. Original volume has 2,359,050,240 bytes free. The uncompressed historical OFF sample had 425 objects of 310,127,704 bytes, two PCH files of 13,937,284 and a 96,485,088-byte link output. ON may exceed the estimate. Preserve everything on failure. Never continue to OFF or execute the app.

Require separate review and PI release. The 16 GiB host peak includes 2,560 MiB pool growth, external activity allowance and 8 MiB external journal reserved separately. Entry 69 GiB plus journal. Launch 66 GiB plus journal. Subtract only charged backing after launch. At maximum charge 35,175,960,576 under 33 GiB. Ordinary plan still rejected. Preserve original and shadow, graph, outputs and receipt for independent verification. This generation can establish retained build facts only. It cannot establish pre-action dependencies, intermediate signing bytes or process mappings. Require an independently witnessed clean native build before runtime acceptance. The two High findings, replay and human review remain open.

### Native ON custody adjustment

At cefa45610 IR 42fd8abb and LV cdc0cb5e passed. LV 9f0bd450 stopped before root creation, mounts or launch. Journal dd8a8340930606add2dffa91f0c9f0f93a8cef32232219a6cf622bdc1dc71792. LV archived the old lock under 1d8f3279. PI rehashed the complete original, replayed the generation journal and compared all 92 rows. Only a8e47d42 changed allocation, from 4,689,252,352 to 4,688,429,056. The device, inode, length and digest agree. Both modification and change times are 1797345082940581463 ns, matching the pre-attempt PI observation. No cause inferred. Preserve 823,296 as an eighth hold, total 79,347,712. PI under lock rechecked raw 32,412,258,304 and free 74,755,080,192. Charged 32,491,606,016 unchanged.

New proposal 42170f04-fded-4ad2-b407-b460f96e48e6 binds this exact allocation, timestamps and roster. Same ON-only limits and independent review requirements. After generation repeat the resource comparison against the frozen journal. Require the same paths, receipt digest, ABI and names across the Player receipt and applicable baseline fields. Test a mismatched digest. Keep the need for full independent native graph, signing and runtime evidence.

### ON receipt path correction

IR 40f99de6 withheld at 2df1bd204 despite LV d50c88f1 passing 39 tests per mode. The proposed task remains unissued. PI checked Pinned BuildBaselineManifest, ProjectSettings and the historical da2848f1 ON receipt. The manifest reference is project-relative. Require the exact configured path including target and baseline ID before resolving under the absolute project. Require the separate Player receipt at its absolute M07 snapshot path. Check phase resourceRoot, relative ResourceInputs, matching copied receipt, index hash, seven manifest names, hashes, assets and complete original versus copied tree digests. The same helper passed on the historical ON schema from Maintenance, independently of the project working directory. No historical runtime credit.

Synthetic controls now exercise the emitted path form and reject traversal, absolute substitution, different baseline, missing, reordered and changed bundle records, redirected copy, changed bundle bytes and wrong journal digest. Corrected a test setup variable collision in the new cases. Preserve all limits and require new checks before release.

### Overlay pressure and split output

IR 1088e23b and LV a4f7e1ea passed at 154a1b727. LV 42170f04 verified the original and mounted its shadow. The Editor reached native generation and the Builds directory measured 479,636 KiB. The 64 MiB outer floor tripped. Leader terminated (-15), adb settled and both volumes detached. The original hash was unchanged. No successful build or runtime claim. PI independently matched the base, journal 73477734bac3d1cc205f3221fe30a350056b0f6133b5f56010a84a4570339893 and retained partial cf775c51f4991b02c82995c703779c81806a9dacfd79cfbdc085801e3e856527. LV archived the spent lock under 46ef1faa. Locked 93 rows measured 34,569,191,424 plus eight holds for 34,648,539,136 charged. Host free 72,579,096,576.

The previous project minimum sample was 68,816,896. Increasing the outer volume alone would leave little inner margin. A separate 29a8ec2c-65c6-423a-8709-319bb77aa060 proposal creates a fresh 4,096 MiB sparse outer image for the project shadow and a separate 1,280 MiB sparse image inside it mounted at the previously absent project Builds directory. Neither is written inside the original. The extra device changes filesystem boundaries. A synthetic sandbox touch succeeded through this nested mount. PI checked the file on read-only remount and original digest on overlay replay, then detached and removed the test volumes. Record maintenance/overlay-d6409967-5e92-4d86-bc17-c3d104f4bb9f/observation.jsonl. This does not prove Unity cross-device behavior.

The driver checks all three mount identities, free floors and backing bounds. Launch requires 3 GiB outer, 2 GiB project and 768 MiB Builds free. Sample 64 MiB minima on each. Detach Builds before the project and outer mounts. Bind both nested files and the sole outer backing. Preserve all prior evidence and stop on any discrepancy. PI passed 40 tests per mode. Maximum charge including 4,224 MiB growth is 39,077,724,160. The ordinary plan rejected the cap. Preserve 16 GiB host peak and 8 MiB external journal. Require 67 GiB plus journal at entry and 66 GiB plus journal for launch. Only present backing allocation reduces the later sampled host floor. No activation without independent review, a new single PI release and locked checks. Same generation-only evidence limits.

### Burst move boundary and baseline volume

At 837fb2c83 IR 78343bda and LV 0ef40902 passed. Correction to the earlier partial record: 42170f04 retained overlay.sparseimage. The sampled minima can omit the triggering sample. LV 29a8ec2c ended with Editor status 1, all three volumes detached and terminal issues empty. PI confirmed 94 rows and original and partial digests. LV archived its lock under 64cb1401. Journal 8f06df2b93069268c78bf0c5a24ea69876ffb34cfe4734dcc2dedc47db7af858. Preserve outer SHA-256 41bff84e090d5f7cfbd5176a060064e89d355ed8bab9776a905ec2f49bfe50ad. The prior attempt remains failed.

PI tested read-only shadow replay on disposable images (overlay-dfcbd52a-c6d4-435e-be51-53748340225d). PI then verified the retained shadow digest, nested image digest, base and outer hashes and read both trials via read-only overlays with no backing digest change. The 29a8ec2c Editor log b58cdc948fb3b93f5a078dd372fb214a06eec59e9bf8c6697b9fe17241108ef0 shows System.IO.IOException Cross-device link in BurstAotCompiler.CollateMiscFiles, line 1021. Burst 1.8.21 calls Directory.Move. Keep Builds on the same volume as Bee. The 42170f04 Editor log 8e7d6f421aad239ef6053cbf8e3c231eff0755a15ce10f8fa054cc81b17097bc reached Player input capture. Its interrupted Baselines tree already held 69,323,894 logical bytes.

New e1a959d0-7b78-41af-8b29-7bd7211b25c5 puts only HybridCLRData/AssemblyShadow/Baselines on the nested volume. PI checked this path and parent are absent in the original. ShadowArtifactWriter creates a staging sibling of its destination, copies evidence, and moves the sibling on that same filesystem. Keep the original untouched. The near-limit project free space is a remaining risk. The three launch reserves, image sizes, sampled stops, preservation and generation-only restrictions remain. Report separate sampled minima. Tests passed 41 per mode.

Locked free 71,326,916,608. Raw 35,805,470,720 plus eight holds equals 35,884,818,432. Maximum charge 40,314,003,456. Ordinary admission rejected. The fresh 15 GiB host peak includes 4,224 MiB pool growth and over 10 GiB allowance beyond the bounded outputs. The previous two observed backing allocations were under 2.1 GiB each. No assertion of true transient peak. Entry requires 66 GiB plus 8 MiB journal, launch 65 GiB plus journal. Count only actual backing during execution. Require separate IR and LV checks and sole PI release.

### Native ON generation verified

IR 2fa3df5e and LV b3c9049d cleared the generation-only driver at b01fd435e. LV e1a959d0-7b78-41af-8b29-7bd7211b25c5 completed the single Editor build in about 162 s. Journal d7e57fbf5300d0ee20d57781629e460fe76eebb3f16566e746892dbf39a9385e. Detached outer b8eaf53c0bc08d6ce2ea7bb45b52e35f766d9c28237538d1c5caf2cc39e0dd91. PI mounted all three volumes read-only and checked both nested backing files, original digest before and after, bundle journal, baseline and M07 Player verification. Build GUID 098efbf6a1aa4a13bda697fb7f981762. All detached again.

| Set | SHA-256 |
| --- | --- |
| Application (27 entries) | c98d5bd1e670077de6bfbe10024c21a4ffd1d86eccb0b8da4067e4e918fcbc0a |
| Bee (1,578 entries) | 8f520a2c5d1892f347a68bbd0cfeb4a39b526888bd08cede0468872730d5a92f |
| GameAssembly | 8a5859e19f461ccdd41231c3d134f904daf29c15f9e9b4449b8d9180c62d904c |
| Playeraa14284c.dag.json | 8b094574d69de6c9df8f1a6edfcc2864990db27dcf9e0c97620427eb597c73b3 |

Strict deep codesign verification exited 1. GameAssembly, UnityPlayer and Burst validated. Comparing the files2 hash2 entries in CodeResources against Contents identified Resources/Data/ScriptingAssemblies.json as the sole mismatch. This is consistent with HybridCLR PatchScriptingAssemblyList postprocessing. Preserve the original and verify any separately authorized derived package independently. No Player launch.

The graph declares 1,051 nodes, 425 object actions, two PCH actions and one link with baselib and no -map. The 2,818-line tundra log ends at signing node 1049. These records do not establish pre-action header identity, selected archive members or signing intermediates. Neither High finding closes. Preserve the ON inputs before OFF. Pinned PlayerOff uses the frozen resource baseline and has no dependency on the ON output in run_completion.py.

PI measured 95 roots at 37,989,666,816 plus eight holds for 38,069,014,528 charged. Host free 69,145,075,712. The 38 GiB generation release is spent. Ordinary admission remains blocked.

### Three failed images, preservation only

IR f09b4927 reconciled the generation release, journal, settlement, counts and detached original and outer hashes. Signature and nested observations are PI readback only. Timing and cause of the resource change are unproved. LV b0d40fb1 verified three separate failed images offline. The actual 42170f04 filename is overlay.sparseimage. Spent fixture and native drivers require original paths. Preserve those mappings, all journals, base and original directories. Future drivers need explicit archive bindings or separate canonical restoration.

Under owner authority PI adopts one local preservation phase 9e10981b-89da-48b9-a656-a293fa106677. No retirement, build, mount or retry. The [encoder](../../../../Tools/AssemblyShadow/Maintenance/resource_cold.py) uses independent concatenated Zstandard frames. Dry results total 2,911,993,715 bytes for 8,141,185,024 input bytes. Require exact bytes and digests, full stream comparison, 3 GiB allocation limit and 8 MiB journal. Locked ordinary plan blocked on retained cap. For this operation only allow 39 GiB charged including overlap (41,290,240,000 maximum), 8 GiB additional host peak with 64 GiB plus journal at entry and 60 GiB plus journal sampled during streaming. No cleanup credit. PI verified 20 tests per mode. Stop on discrepancy. Any retirement requires separate recovery planning, independent comparison, review and release.

### Seal record and independent reconstruction

PI recorded a repeatable read-only inspection under coordination maintenance/pi-seal-f82fae81. check.sh SHA-256 512f7f297379b870f47d149491021c4670357367519861ca15f2b6dfd41dd052, result c71a6d04ae3dc280b21c9af068f26434741ce1f32416b84a4af8856f47d674eb. The files2 entry for ScriptingAssemblies.json requires 985eabbf1c0a63743ca76d5dc0fda75ba8e46c9baf11cf80a99822fa3aa68a07. Observed 4ae924dcd165be8a331392dd2c9365ae971bfd53947ac574a3e70c89006abf95. All three nested components passed separate strict checks. All 427 declarations contain -O0 and the feature definition set to 1. No original was repaired or launched.

PI completed archive 9e10981b at 44086ab26. Producer journal c11c05abe6be5bce7378d1ce7abedfeb219d1f72b9243a301e4f530cf420549f. Minimum sampled free 66,202,349,568. LV db5e8cc7 independently streamed all three with standalone zstd and compared 8,141,185,024 bytes with the originals. Both representations retained. Locked 96 rows 40,934,391,808 plus 79,347,712 held. Allocation includes 2,944,724,992 archive bytes. No credit taken.

### Failed image representation transition proposal

PI proposes one reviewed LV transition 3d6b209a-7ccc-4e31-803a-cc4396a198d4. This completes the preservation operation. It does not start a new build. Locked initial free was above 64 GiB plus journal before encoding. For this in-flight transition only, keep 39 GiB cap, 60 GiB plus journal minimum, 10 GiB host reserve including contingency, zero pool growth and 8 MiB external journal. Ordinary policy stays unchanged. No other release.

Require exact mounts absent, ownership and roster, journal and input bindings, no handles or active workers, all compressed and uncompressed hashes, metadata, byte comparisons before any unlink. Transition 29a8ec2c then 42170f04 then bee922f2 by descriptor inside the three original directories. This supersedes the earlier physical retention instruction for only these three files upon reviewed execution. Keep empty directories, metadata, original diagnoses, journals, previous pack, a8e47d42 and e1a959d0. Keep eight holds. Verify after each change and decode all again. A discrepancy spends the assignment. Preserve any partial state and lock for reconciliation, never retry.

Reserve at least 56 GiB plus cumulative logical lengths of this transition with 32 MiB per restored stream and journal, including the next proposed removal before crediting any returned space. Restoration is a separate operation. Under a fresh lock and budget verify producer, independent comparison and archive hashes. Stream zstd -dc of each UUID.zst to its original directory and filename from resource_cold.FILES using exclusive creation and no follow. Verify lengths and hashes before use, fsync file and directory, record new identities, retain archives and remeasure. This recovers byte streams, not original inode metadata. Recheck base digest before replaying an overlay. Older archive recovery remains separately budgeted. No simultaneous restoration claim. Future admission must check archives directly instead of invoking spent generation drivers.

PI passed seven tests each in standard and optimized mode including interruption and reconstruction on temporary files. Require independent review, offline validation and a separate one-use release.

### Exact nanosecond and allocation correction

IR 03be9a03 withheld at f60519308 despite LV 77a3c4dd passing both test modes. PI transferred integers through a floating-point JSON reader which rounded all six timestamps. No live transition issued. Preserve integer text end to end. Check the exact producer timestamps, sizes and inodes before the first transition. Reject a one-nanosecond mutation and an uncharged allocation change.

PI matched the three compressed SHA-256 values and exact stamps against producer identities under lock. Only 9e10981b changed in 96 rows. Its allocation fell from 2,944,724,992 to 2,911,997,952. No cause inferred. Charge three new holds of 13,983,744, 14,880,768 and 3,862,528 respectively. Eleven holds total 112,074,752. Raw 40,901,664,768 and charged 41,013,739,520. The corrected history, seal, custody and initial roster checks passed against actual records. Free 66,229,100,544. Stages zero to two require 64,432,898,048, stage three 68,379,779,072 before the final unlink. Stop if actual space fails to return. Seven synthetic tests passed per mode. Same unissued proposal and recovery conditions with eleven holds. Require new review and tests.

### Three archived streams verified

IR 2a1b8f39 and LV 6b3c83bc passed at cf3a48587. LV completed 3d6b209a once, journal 3e83b0e21386f539c1b8f2a7973bf4bb87ebbe26e09d07734feb1e255b9e5798. Before the last transition 69,612,019,712 bytes were free. The three named originals are now represented solely by their UUID.zst streams under 9e10981b-89da-48b9-a656-a293fa106677. Preserve them. LV and PI both reconstructed all hashes after the transition. PI checked all 96 rows, allocation 32,760,479,744, eleven holds 112,074,752, charged 32,872,554,496. Net saving against the pre-archive allocation 5,229,187,072. The separate archive scope is closed.

### Native action replay proposal

PI read-only record maintenance/pi-native-graph-6019e616/result SHA-256 abf7642a838e788ffa2e510c4286b68c28bd5457883e6c19279584f049fb2a0e. All 425 object declarations join the linker exactly once. PCH consumers 221 and 67. Package chain 631, 633, 638, 1049. The retained log has 589 distinct noderesult entries, only 288 ordinary compile results and one PCH result. No claim about the other 138 actions. Neither the log nor existing objects prove pre-action inputs.

Propose 37675366-e2b9-4b83-a7ed-84cbeaf64fda, one [bounded reconstruction](../../../../Tools/AssemblyShadow/Maintenance/resource_native_replay.py) by LV. Independently produce a new native library without a separate signing step from the frozen graph. No Editor, Player, OFF, packaging or acceptance. Mount the exact ON overlay and original with its shadow read-only. Require original hashes, graph pin, prior archives, no unrelated workers, fixed compiler and SDK configuration. Use a separate 2,048 MiB HFS+ image and sandbox the children there with no network. All output paths, TMPDIR and HOME point into that volume. Retain direct invocation, diagnostics, header hashes, action outputs and a separate external settlement journal. Stop on first discrepancy. Never alter the Unity products.

The [recorder](../../../../Tools/AssemblyShadow/Maintenance/resource_native_actions.py) makes an independent dependency pass with -MD before each measured compilation. Remove only its dedicated scratch product. Redirect PCH references to the newly recorded producers. Check dependency sets, pin path identity and timestamps at use, hash at first use and rehash all at settlement. Link twice with map and trace to capture selected members and SDK stubs before the measured link. Require maps to agree on member and stub selection and each object exactly once. No assertion of original build execution or byte reproducibility, full SDK closure, archive member content validation or signing. PI tested a synthetic PCH, two consumers, static archive selection and a dead object under the same sandbox. The initial suites passed 35 tests per mode and the extended replay tests passed five per mode.

Ordinary plan rejected the cap. PI measured free 74,353,487,872 under lock. Only after separate review, offline validation and sole release allow 33 GiB charged (35,154,255,872 maximum), 2,176 MiB pool growth, 15 GiB additional host peak, 8 MiB journal, 66 GiB plus journal at entry, 65 GiB plus journal at launch and thereafter less actual backing. Require 1,536 MiB inside before starting, 64 MiB sampled floor. Sampling cannot exclude transient pressure. Retain failure, unresolved devices and owned lock for PI if needed. No retry.

### Native replay supervision correction

IR d726586e withheld 9fc51c181. LV cf97e760 passed 36 tests per mode. The old callback recorded one host reading and enforced a second. A recovered reading could mask pressure. The assignment and competing worker checks were too far apart. No live release issued.

Require a single recorded and enforced free value against observed backing after image creation and throughout child supervision. Pressure latches on first breach. Immediately before each Popen after journaling, while the leader runs and after exit, check the relevant worker census, lock digest, current LV role and session, exact active task set, queue and workspace bindings, running status and absence of return. Full quartet and release checks remain at barriers. The checks are sampled. They do not prevent a change after the last check. Added regressions for pressure then recovery, pressure on second check, assignment withdrawal, task or session change and competing Unity. Seven replay tests passed per mode. Require fresh review and tests for the same unissued task.

### Compiler evidence and link map boundary

IR 2e91d591 and LV ebb85b16 passed at 8d9fc4a41. LV 37675366 completed compilation and a probe link. The reader failed decoding byte 0x80 at offset 29,195,196 in scan.map. The measured link never started. Minimum host and inner samples 73,730,805,760 and 1,407,807,488. All three devices detached. Journal a884c3c328961d64635e7f6437e51c0fa6ebcb563a4a418a75f57e14ef2b544a, partial image 2cbcd92388c531bdc9f44956220cc925a3b6e9700494d68127f0a4d8a04a0a9b. LV 8fdf9803 settled the lock after PI verification. This failure is permanent.

PI independently mounted all three read-only and verified before and after hashes. Coordination maintenance/pi-native-read-37675366/result 633196cbecbca486213b8f51c3c2548f3b5df9c02445caf3a7e25e9e67ba55d0. Ledger b163bc21a3d84577fa296cd322d80a683c8164f510e0712428f27dd38e58d2ab. Reconciled all 855 pairs of intent and successful exit records with the graph, dependency records, diagnostics, 3,224 distinct input or product paths and 427 products. Two new PCH files feed 67 and 221 consumers. All 425 objects appear in the probe link. The probe SHA-256 is e0429590946a2dbc7c6b8717bd7df5599adf9f0a76a42108bb915c61133d0672. Its install name follows the temporary output path.

426 products match the retained declarations byte for byte. Object 234 differs in four bytes within the Unity IL2CPP time string, 07:58:16 versus 07:17:34. Same 149,024-byte length. See maintenance/pi-native-lump-37675366/result 2da4463e56941f737e93d0e1363abc199a080f19bc7109f7c8ec726c5f000cf2. Keep the difference. No substitution of original objects.

The 45,400,362-byte map hashes to 4b1f78bd398c0d06ff7a32c0e630af206f69ecdedfb9bf0f44ea89f40de75383. The object table ends before offset 18,582. A later literal string contains a raw non-UTF-8 byte. Parse only the exact object table as strict UTF-8 and retain every byte of the map. PI checked the corrected parser on the read-only original. It binds 425 objects, 18 SDK stubs, three baselib members and libclang_rt.osx.a(divdc3.c.o). Both arm64 archive slices were parsed and four member payloads hashed.

### Measured link only

New proposal 86b47ee8-b69e-4eb9-938a-ec68911d9749. Preserve the compiler driver at 8d9fc4a41. Use the revised runner only for the pending measured link with its own ledger. Three input mounts read-only including 37675366, new 768 MiB writable image. No compilation, scan, Editor, signing command, application or retry. Preserve the original relative install name explicitly. Require all rebuilt product hashes, exact graph, probe and ledger pins. Record tool, SDK stub, object, archive and selected member hashes at the boundary and compare map selection. Original Unity link identity, signed copy and execution remain separate.

PI under lock measured 97 rows, raw 33,374,949,376, eleven holds 112,074,752 and free 73,735,946,240. Ordinary plan blocked. Keep 33 GiB cap only under review and sole release, maximum 34,426,548,224 charged including 896 MiB growth. Keep 15 GiB host peak, 8 MiB journal and the same 66/65 GiB entry and launch floors plus journal, observed backing adjustment and 64 MiB inner floor. Require 512 MiB inner launch margin. PI passed seven tests per mode including malformed table and binary payload cases.

### Measured ON link verified

IR ca72631b and LV 59b52340 passed at bf954af9a. LV completed 86b47ee8, journal 612a40d0c88b3f09e0dc5bc4610303d1f7572af927a14ecaed3a33b16be00a69. Four devices detached. Minimum host and output samples 73,549,537,280 and 642,572,288. Image 1b4f6bfe5ddca46c5b5d960a02c33ea3860fa13882e038a19b7e942ade4393ad, ledger aa12b6f0425865d9450183eb3f8692a63e3f17402b0906db884cabd3b0aaae2e, map 07b44687ffba4fd14f79fb25aa8afdda8c05e5e8d51d467e26935d20283e7b4b, linked product a04507558ee57b012b6a22bec1f2d46cd7763ecb765c39aea53470c28d7a70d8. PI readback maintenance/pi-measured-86b47ee8/result f5d8965423ed15cbbe9520084ea90eb883414314ab159bc163f34e784ae2c76a. Rehashed all 447 recorded inputs and matched map, object paths, four member hashes, install name and strict library signature. No runtime claim.

PI separately compared the linker trace to the probe trace. Same set in different order. Both contain 758 unique lines including 425 objects, 288 archive member references (three baselib and 285 compiler runtime), and 45 SDK stubs. The map retains only four members and 18 stubs. Full archives were pinned but 27 traced SDK stubs lacked individual pre-link hashes. Preserve that limitation. Do not infer completeness from the map.

### Trace-bound ON package proposal

New 4d788423-8634-4d6d-95b4-7966455317dd proposes one derived link with all 45 observed stubs and 288 arm64 archive member payloads bound before invocation, plus the same objects and tools. Check both trace set and map selection. Previous link and all source evidence retained. No compilation or original mutation. Make one new copy of the 27-file application, substituting only the new library. Preserve the invalid original signature. Record library before and after ad hoc signing, then sign only the new bundle with no timestamp. Verify deep and strict. Check every file, path and mode. Permit content changes only to the library at replacement and native signing, then launcher and CodeResources at bundle signing. Keep the standalone link unmodified. No Editor, Player launch or acceptance.

PI checked original inventory digest and 192,277,502 bytes read-only. An isolated synthetic executable passed sandboxed ad hoc signing and strict verification. Nine tests per mode. Locked 98 rows 33,543,774,208 plus eleven holds equals 33,655,848,960 charged. Free 73,553,723,392. Ordinary plan blocked. Require separate IR, LV and sole release at 33 GiB with maximum charge 34,595,373,056, same 768 MiB image, 896 MiB growth, 15 GiB peak and 8 MiB journal. Keep 66/65 GiB reserves plus journal, 640 MiB inner launch minimum and 64 MiB sampled stop. Preserve all errors and stop without retry.

### Package custody correction

IR e6238f50 withheld at 1058a1d63 despite LV 5338cd4b passing offline tests. Runtime archive membership could refer to a different read than the first ledger observation. Require the pinned whole-archive digest in the ledger before and after parsing each pinned arm64 selection, with identity checks through final rehash. Reject a changed runtime digest on the second read.

The earlier inventory omitted directories. PI rechecked the source read-only. Pin all 44 entries including the root and 16 other directories with full modes and 27 regular files. Digest cb532c41c3fac9a1ef6c4e9bd073703cf8b7562934e321c7b3c0943d96550fe0. The old file-only digest also matches. Create directories explicitly and apply modes bottom up. Check empty directory addition and permission change. Eleven tests passed per mode. No claim about extended attributes. Same unissued proposal, fresh review required.

### Derived ON package verified

IR e5bcb53d and LV 9a8f54e4 passed at c4c65642e. LV completed 4d788423. Journal b5851ff2c8292835944e5d7ad73499520fd78825f398d3c49b5d26e51e0780a1. All four volumes detached. PI independently verified the read-only package, signature, recorded invocations and stages, 474 paths, trace and map. Local coordination maintenance/pi-signed-4d788423/check.sh 1bfff6eb6e409cfcc6a79ca19ae28635c27a7e23001f328a91f66721a9490c38, result 3cae53740effb4275358b718b31f7fc1e13dc2c7b9a32e1941b575d3ce7abc8c.

The new link bound all 45 observed SDK stubs and 288 archive payloads. The map named 18 stubs and four members. Inventory differences were confined to GameAssembly on copying and native signing, then launcher and CodeResources on bundle signing. Deep strict check passed. Do not claim trust distribution, original repair, full toolchain closure or runtime results.

| Item | SHA-256 |
| --- | --- |
| Image | cfd07305de9c4195c025d16430b8c1fa8fc7dc125ee5e07304179828008ef353 |
| Action ledger | ba6e56a4ec4d6218947a322565f218783bf9fb1621a5fd8c48223868c434086c |
| Map | 39f37d96035cb01f6c60dab932fa6de803b2950637b0d3b7686a23a21506b8b7 |
| Link | 2a0b79f827be35450027e84e15b479bd206ded0ce30f6d30ec0b184198f36263 |
| Derived package | 0b56222e037b04658e21e1070372a0ebfe9181b41279390d1dcaed472a685768 |
| Signed GameAssembly | 71c6339ed96b11bf76d9128c076c4df42bc0d3096d339efd2a4387e887c7eea2 |
| Launcher | 98ce1411c9bef1bba463a4c117e06c810d6ef1af49276fd1149471b7b1720417 |
| UnityPlayer | 417339d1c2d2b7bff00e30ac0f7cf0f25ed8918e1511c2340ca756090bb92c5f |

### Native OFF generation proposal

The [OFF driver](../../../../Tools/AssemblyShadow/Maintenance/resource_native_off.py) proposes b8e2b8e6-ee84-430f-baef-e639b1bdd1bb. Preserve all ON inputs and verify the new signed image before and after. PlayerOff has no ON manifest dependency. Use the same a8e47d42 original, exact 535d3229b205 source lineage, seven bundles and a fresh isolated shadow. Keep Bee and Builds together. No Baselines volume for this phase. Retain the new phase and Player digests, native identity, bundle join and app and Bee inventories. Generation only. OFF provenance, signing, shared fixture integration and runtime need subsequent verification. No Player launch.

PI measured 99 rows 34,002,006,016 plus eleven holds for 34,114,080,768. Free 73,724,178,432. Ordinary plan blocked. Proposed one-use 36 GiB scope with 3,072 MiB sparse outer, 3,200 MiB maximum additional pool allocation and 37,469,523,968 maximum total charge. Keep 15 GiB host peak, 8 MiB journal, 66/65 GiB plus journal entry and launch, subtract observed backing during execution. Require 2 GiB initially free on both mounted volumes, 64 MiB stops. PI passed four OFF tests per mode. Require separate review and tests before release. Preserve all prior stops and retain any failure without retry.

### OFF setup interruption correction

IR 8c9aeace withheld at b19db9b9b despite LV acbafeee passing offline tests. The watcher could publish a stop during the wait and the main thread could still attach both devices. No live attempt. The revised setup serializes the final stop and pressure check with each disk utility launch under the watcher lock. Release that lock during the device operation. Gate directory creation and validate again after the pair. Keep observed bindings for supervised detach. Synthetic tests reject a stop before the outer attach and after the first launch but before shadow attachment. PI passed six tests per mode. Same unissued proposal subject to fresh independent checks.

### OFF generation and independent readback

IR 5db8f951 and LV f8d8882f passed at 9e67eedde. LV completed b8e2b8e6 in 107.67 seconds, original preserved and both mounts detached. Host minimum 71,540,838,400, inner 485,613,568, outer 818,528,256. Journal e4f081e4b0fc5d445cf56582fe9b0b5d814ba029a43a93c997a51d1a6dfd4032. Outer 8a835a65117c36b113dc307e2ab2b37b4bfdc5850dfa2272fe082352f763b08a. Shadow 5266e380a6f3e93174d9d792a508cdd25068c07994ece927df7e0de3fd610642.

PI readback maintenance/pi-off-b8e2b8e6/result 6e5244fdacfee9df02a32fedc745aa70c0e7e9ea52a73b33e85ac955bbd330e3. Independent read-only mounts of ON then OFF, matched full resource trees, M07 OFF verification against the ON baseline and the exact OFF snapshot, build GUID c5275056ce804bfdac2b6a03d376a6dd. Player receipt 814cfea9bf3954bd72e366a7ab232e2de538d49ec813c86cc99a55a4f981815f. GameAssembly b76296af17e9a632039ad02d01fcf42787bc1b975cc9f8860b5fd1da2da6443f. Application 27 files, Bee 1,578 entries. Strict signature verification exited 1 on the original. No application execution.

Player673a83c5.dag.json ce5209893f2a4bd6f7e05d98237a6e4f028f7bba558c5f41363c30beb64dfd23. All 427 compiler declarations and link set feature flag zero. 425 object inputs and PCH uses 67 and 221. Original application including directories 5b4139bdb129e9c9e65a2d820cdb849fea6cc378151fb7edce339c0dce716db2.

### Full OFF reconstruction proposal

One new e176b364-cdca-4498-bdfd-c86955e855c1 [OFF reconstruction](../../../../Tools/AssemblyShadow/Maintenance/resource_off_replay.py) on the retained OFF graph. Read-only original and OFF outer with explicit shadow. Fresh 2,048 MiB writable image. The shared recorder selects only the pinned OFF graph and OFF original application when the driver passes no prior compile directory. Produce fresh dependency and measured passes as in ON, a probe link and measured link with explicit original install name, bind all trace and selected map evidence with both archive pins. The same 758-line census is a checked expectation. Stop on mismatch. Preserve native signing, bundle signing and deep strict verification records for a new OFF copy only. No Unity or Player launch. No reuse of ON outputs as OFF inputs. Keep all originals, both ON link records, archives, holds, and prior failures. No retry.

PI passed 12 tests per mode and checked custody. Locked 100 rows, raw 36,071,903,232 plus eleven holds equals 36,183,977,984. Free 71,544,406,016. Ordinary plan blocked. Propose 36 GiB ceiling only after separate review, validation and sole LV release. Maximum 38,465,679,360 charged with 2,176 MiB growth. Same 15 GiB host peak, 8 MiB journal, 66/65 GiB entry and launch plus journal, backing-adjusted live stop and 64 MiB inner stop. Require 1,536 MiB initial inner free. Use the same sampled pressure, execution authority and worker checks including setup guards.

### Derived OFF package verified

IR e11a959b and LV cfac9b88 cleared e1607b247. LV e176b364-cdca-4498-bdfd-c86955e855c1 completed 859 processes and detached three mounts. Journal 81e3aea426fb884d382b54e2d823625497eb433926647399c9e439ba874298f9. Image 6496d6288ff1fa533b21ef2496d9127580cc66ea10da5e5992ae43275b5179f7.

The first PI readback stopped on a missing subprocess import after trace verification. Corrected readback maintenance/pi-signed-e176b364-2/result f67bba8a7608a152d110d7441a92c45a99f2a3e83d526932d8404099569ea78a. Rehashed 3,253 paths and checked exits. Of 427 compiler products, 426 matched Unity exactly. Object 234.o differed at three bytes of the IL2CPP time string, 08:45:20 versus 08:35:51. Only GameAssembly changed during replacement and native signing, then the executable and CodeResources during bundle signing. Deep strict verification passed. GameAssembly da69f45034447a8abfecbf2ebed2cf062b19f97ff3ee097a66fc6289138a587b, UUID 76823175-EBA1-4AED-9F22-B1C4944BC17D. Neither derived application has run.

PI maintenance/pi-pair-60f0d529/result 4b65b0fde123378f0d2ff8c050bfb8d3aceb765b8e87819531a242f16145bbfe matched managed_player_inputs and resource trees across separately mounted ON and OFF originals. Separate local generations do not establish a shared checkout, upstream authority or runtime acceptance.

### Structural fixture proposal

PI measured 472,248,320 bytes free in the copied project. A three-image small-scale test preserved the original and its first shadow across nested writes and readback. Use [a fresh transaction](../../../../Tools/AssemblyShadow/Maintenance/resource_structural.py) 60f0d529-07ba-4dd6-9cef-fc7dd2cb9456. Only after IR and LV checks and a separate PI assignment, LV may invoke prepare, compile, restore and finalize once each in sequence. Scope includes standard M07 fixture controls. No Player launch, production integration or paused work. Retain any failure with no further launch or automatic retry. Settings changes confined to the copy. Back up settings before prepare and verify the production restore receipt before exact byte restoration. Preserve reserialized bytes. On failure retain isolated state for separate reconciliation.

One 2,048 MiB HFS+ image contains a shadow over the ON outer and a dedicated 640 MiB run volume. The ON shadow inside that overlay receives project writes. Mount the baseline read-only. Use five distinct mounts, verify bindings before launches, detach in reverse and rehash original backings. Keep 384 MiB initial free in project and run, 128 MiB at each Editor launch, 256 MiB on both outer layers at launch and 64 MiB live on each. Same sandbox, worker checks, pressure sampling and bounded journal as OFF. This bounds campaign files, without claiming global operating system write control.

Locked 101 roots 37,099,511,808 plus eleven holds 112,074,752. Ordinary plan blocked. Free 70,502,072,320. Propose 37 GiB only for this task, 2,176 MiB growth, maximum 39,493,287,936 charged. Host peak 14 GiB above 50 GiB floor. Entry 65 GiB, launches 64 GiB, both plus 8 MiB journal. Live floor subtracts only verified backing allocation. PI passed 76 offline tests per mode and reran six focused tests per mode after strengthening the receipt and package checks.

### Structural restoration guard

LV 37d3e9e6 passed 76 offline tests in both modes on 1b5793401. IR 629a517a withheld release. Withdrawal published during receipt verification could precede an unauthorized rewrite in the isolated copy. The driver now checks pressure, authority and ownership under the monitor lock immediately before the restoration operation. Backup, command preparation and console creation also observe published stops. PI passed seven tests per mode including simulated withdrawal during receipt verification, no call to restore_bytes and unchanged files. No live assignment issued. Require fresh review for the same proposal.

### Structural fixtures and replay verified

IR 9ff8f2a4 and LV b3a18675 cleared 422288279, including 77 tests per mode. LV 60f0d529 completed four Editor launches with zero exits in 26.57, 122.48, 16.99 and 700.85 seconds. Exact settings restored 2ff53cd79e303df0aadaf95aeb436938d55281246b63ade13464775b66504c26. All five volumes detached. Minimum free bytes host 69,890,072,576, project 246,419,456, run 432,148,480. No settlement issues.

Journal 562b33a8bf63422a185cb904e9c95bf1c6c300277b17eb59b926760ba7428671. Image 90b07734b432605f4659fe232472ee1d64382d5803e519cd678ea3640cbcc265. Generation shadow c923ab98bbc50ef1a897de360b36cc3e0853eda6df16fddcb4a9fcf1d427f9a7. Run 7c829fdd46be7fae9844cb657d50fb2187313a139ea8d22c515e7d90b4e23318.

PI independently reattached read-only, checked phase receipts and settings, verified P01 through P05 and the three rejected fixtures P05-DllOnly, P14-ClassRename and P15-SerializeReferenceRename with the native codec source context. Verified seven bundles, ON Player inputs and replay. Manifest 7d71195c7139a4c11596e82abf3487c399427445d13a9ab6e3dd2914cf893b7d. Replay 5feb7f38ab0981096e1782ee942a39c01ea1aa3f219eca0e6775a48152b486a4. Readback maintenance/pi-structural-60f0d529/result 1c22acd35c39723d0ddc6e44fbd2d407b2190415e75b7c65a3d4c51298aba8c7. No Player launch.

### Production integration proposal

One [integration transaction](../../../../Tools/AssemblyShadow/Maintenance/resource_integration.py) aa64399c-3d8e-420d-86bd-f3fdc87f111e, only on fresh review, validation and assignment. First read the OFF project through its original shadow with both mounts read-only. Stage its original application and snapshot with full mode and content comparisons and detach both. Create a new shadow over the structural outer, then mount ON with the structural generation shadow, project with its ON shadow, and both baseline and structural run read-only. In the isolated copy only, preserve the old Builds and receipt directories under new names and mount 1,024 and 640 MiB volumes at their paths. Copy back the trees, add the OFF snapshot and original app at their exact receipt paths and verify both variants through the existing graph verifier. This explicitly assembles two local generations. No simultaneous checkout or remote claim. Prehash graph inputs, run VerifyProductionEntries once, recheck inventory, settings, qualification, policy domains and empty return closure. No runtime launch or acceptance. Stop on discrepancy, retain all evidence, no retry.

Locked 102 roots 37,693,009,920 plus eleven holds 112,074,752. Ordinary plan blocked. Free 69,955,653,632. Propose only for this transaction 38 GiB charged, 2,560 MiB fresh outer, 2,688 MiB growth and maximum charge 40,623,656,960. Peak 13 GiB above 50 GiB floor, 64 GiB entry and 63 GiB launch plus 8 MiB journal. Subtract only backing allocation during active monitoring. Require 192 MiB project before staging, 128 MiB at launch, 64 MiB all mounted volumes live. PI passed 83 tests per mode and seven focused tests per mode including an added explicit read-only plus shadow argument check.

### Integration input inventory correction

LV 81c700df passed both offline suites on b73cf07ae. IR 042bc615 withheld release because the original launcher inventory omitted parts of the staged OFF snapshot. Recollect all graph paths and include both receipt-bound snapshot trees in graph-files.json. Compare full application and snapshot modes, membership and hashes before and after the Editor, including the staged OFF source. Eight focused tests passed per mode. Cases cover changes to assembly-snapshot.json, linked-player-receipt.json, DLL bytes and modes, absent and new entries, and unchanged inputs. No live assignment issued. Same one-shot proposal subject to fresh checks.

### Integration pressure stop and input recovery

IR 793206bf and LV 2e76e18c passed at a6169c294, 85 tests in each mode. LV aa64399c-3d8e-420d-86bd-f3fdc87f111e staged 10,023 inputs and launched the Editor. The host pressure monitor stopped the run. PID 33026 exited -15. Minimum host free 65,613,275,136. The project retained at least 216,088,576 free. Host free fell by more than the new backing explains. APFS VM occupied 4 GiB after the stop. No unique cause attributed. Final backing allocation 1,132,470,272. Ten mounts detached across both phases. Terminal monitor issue retained. Neither integration nor runtime passed. PI verified accounting, absence of devices and processes and original custody. LV 607dcf05 archived only the matched lock.

Image 5b2c23a4c55a1d5baf669b0e49d1637bf9ff47bdb407140ec7fc942336131ed2. Journal aa3bd04e45049a3a3f0e08a2da7eefaa349daf112a18d44b7196910035a71471. The first PI readback expected a normal return. The second compared the intermediate ON directory with a later directory also containing OFF. Corrected readback verified the -15 stop, the original subtree separately from the later OFF addition, every copy, exact restored settings, all 10,023 graph files, both Player snapshots and apps, codec source and replay. Only P01 had an eligibility report. No integration.json. All readbacks detached. maintenance/pi-integration-aa64399c-3/result eff02f454637dbdc9261ef2caf3fe833511a14d896a9245f940140dd69b6b116.

### Read-only paired inputs and fresh integration

Propose 0eb6c65b-d996-444c-acbf-412c5712e97c only. No retry of the stopped driver. Reuse only the individually verified inputs from the failed image mounted read-only. The paired Builds image 64b5edc21827936dab1a14690c380bb34f18e3558921307ec8a59db49c54e342 mounts read-only. Copy the staged OFF snapshot with inventory a612d92ae47a8846be53d7154605e38a70523051a51e49a28934cce31ec2962c. Start a fresh shadow over 60f0d529 and new report volume, without mounting the interrupted reports or interrupted project shadow. Require both prior staged inventory ab363c46dada5d29cc743ac65fee993aca8dff9d51282a9e414964cf84e2acee and graph f646208c1b2de7c0b54a664123c524b523d198923e0a37cc33af07a9021be949 before the single Editor launch. Recollect both after it. Preserve all failed outputs and settings evidence.

Under continuing owner authorization PI proposes a single reviewed exception to the ordinary 64 GiB initial floor and 16 GiB pool cap. Locked 103 roots 38,825,480,192 plus eleven holds 112,074,752. Free 66,639,745,024. Public Homebrew and npm caches together under 200 MiB and NuGet empty, insufficient for the ordinary initial threshold. No shared cleanup or credit. Keep 38 GiB ceiling. Maximum charge 40,413,949,952. Fresh outer halved to 1,280 MiB, allow 1,408 MiB growth and 8 MiB separate journal. Host peak 9 GiB includes more than 7 GiB additional contingency, above the prior observed total free decline of about 4.04 GiB. Entry 60 GiB, launch 59 GiB, both plus journal. Active floor 59 GiB plus journal minus verified backing only. Never below 50 GiB. All existing layer checks and shutdown rules remain. PI passed ten tests per mode. Require independent review, fresh offline tests, separate assignment and locked measurement. No runtime release.
