# M09 engineering checkpoint · 2026-12-17

**H4 held.** The owner requested implementation through H4. The [H3 decision](../../M08B/H3/2026-12-17-round-2/H3-Decision.json) permits M09 development and leaves activation disabled. No H3 application or patch was activated. No gate decision, release, M10 or X02.

## Scope and reproduction

Use the [development guide](../../../../../Tools/AssemblyShadow/M09/README.md) and the exact revisions below. Paths to retained jobs are relative to the shared .assembly-shadow-outputs directory. The projects are isolated on macOS arm64 with Unity 2022.3.62f2. The original H3 ON signature failure remains intact. A stock IL2CPP probe with a test transaction and test host exercises the real verifier, coordinator and filesystem. Its strict code signature is evidence about that probe alone. The headless logs contain unsupported shader messages and allocator teardown warnings. These runs make no graphics, memory or stability claim.

| Revision | Job | Observation |
| --- | --- | --- |
| 436a146e2 | 1ad92c0c-b881-460b-bf19-8a48172fe642 | Player child 69 failed to self-terminate. NotSupportedException and exit 3. No crash credit. |
| cec5ec9e7 | 7b02ce6f-5150-4f05-9ea7-73790ec9c1f5 | Supervisor waited for an acknowledged checkpoint. 93 runs, including termination and restart. |
| 25e13d7b6 | c75911df-642f-4e97-9c88-f11cf7c1d4aa | 101 processes per target. Bound the actual files on disk, recovered interrupted baseline, restarted after clean Abort. |
| de89387dc | da31e126-1abc-4b7a-8e0b-f3b418915719 | Profile 2 parser correction, admitted subset, reorder and mixed payload refusals. |
| 51bc2fbce | Same job, separate checks | Opt-in scene and generated policy compile only. Historical delivery readback and local storage checks. |

Package 5ee5c3b6b6819c0ce41ec07080b241489340315d. Native source pins hybridclr 722a7736edf39094d76759aab1b0c1c6039c3870 and il2cpp_plus c029e431527cc4da89c6bb373397d465f9da738b. The 498 standalone checks compile the native recovery classifier. The seven managed capacity predicates use synthetic reports. Neither calls the native transaction in a Player.

## Actual data and limits

The historical input job 07699da3-c76b-4757-a833-e7d3b2d3a40c is read-only. Readback first encountered an incorrect demo path, distinct per-patch build evidence IDs, and P05's seven shipped replacements versus five minimum requirements. The corrected resolver pins each original manifest individually and keeps all seven replacements. It includes fixed ordinary, Consistent providers, the catalog and the delivery manifest. Five ephemeral offline envelopes round-tripped 76 members. A same-length bundle mutation in each was rejected. The signing domain excludes Player use. No load occurred.

The offline fixture uses a private local root and process termination. The extra 17 launches cover contention, a symbolic link, corrupt state, missing slots, incomplete downloads, rename failure, bounded retry and previous healthy selection. Hardware power loss, hostile rollback of private state, a real full disk and production networking are untested. The journal floor is meaningful only while that state remains trusted.

## Next controlled work

Preserve H3 R1–R6, the paused R03IR edits and all failures. Require an independently approved policy and a fresh isolated ON build with final registry and resources sealed before strict signature readback. Close trust in the actual loaded images and build identity, startup ownership and provider eligibility. Check ordinary image identity, duplicate handling, initializer ordering, actual page limits and final capacity. Exercise native registration, each Stage, Validate, publication, initializer failures, warmup, real catalog and prefab dispatch, health, terminal exit and matching next-process fallback. Repeat independent review against those pins before handing back H4. Revert as a paired host, toolchain, baseline and complete resources. Never use older evidence as a replacement for a new executable.

## Latest matrix

[Exact executable, source and process hashes](current/check.json) join the [IL2CPP trace](current/player4-results.jsonl) and [Mono trace](current/mono3-results.jsonl). Each target ran 103 child processes across 46 roots, with 76 normal exits, 18 required stops and 9 child terminations by the supervisor. Every termination has a successor process. The corrupt-slot line names a different header digest per platform. Both digests were recomputed from the respective original headers before comparing behavior. The [first failed trace](player1-failed.jsonl) remains separately archived.

| Boundary | Evidence | Remaining limit |
| --- | --- | --- |
| Download, signature, expiry, target, invalid keys, header, closure and same-size corruption | Both managed campaigns and [offline data](current/input-checks/roundtrip.json) | Local bounded streams, ephemeral test authority |
| Reserve, registration, Stage 0/1, Validate, Abort failure | Injected returns plus [native classifier](current/native.json) and [managed budget cases](current/budget-result.txt) | No native activation |
| Before publish, initializer after publish, ordinary, warmup, resources, entry, poison, health write | Explicit injected branches and next-process traces | No real module initializer or business effects |
| Verified, complete, ready, attempt, commit boundaries, entry and health | External process kills and [private root cases](current/storage.jsonl) | No physical power-loss or protected monotonic floor |
| FixedScene | Missing policy rejected, wrong profile pin refused, synthetic policy compiled | No authorized distribution policy or real campaign |

The first two disposable Library caches were retired under V2 after comparison with their committed sources and a clean replacement build. The original failed Player and all retained trace identities are unchanged.

## Independent review and disposition

* IR-M09-IMPL-01 and IR-M09-FIXED-SCOPE-01 remain open for actual activation. FixedScene supplies an opt-in startup hook. After IR review, the synthetic policy is blocked at Unity compile time and before startup effects. A relabelled test profile was rejected. This last guard is PI-tested. Exclusive startup ownership and an authenticated development policy remain unproved.
* IR-M09-IMPL-02 and 03 have source and process-fixture corrections. Baseline interruption now permits a clean manual restart. Abort never returns to business in the same process. Existing native guards remain unchanged. Real terminal behavior is outstanding.
* IR-M09-IMPL-04 is partially implemented. The ordinary image joins the preliminary budget and the offline set. Actual loading, ordering and final native effects need validation.
* IR-M09-IMPL-05 remains bounded to private local storage. No claims about hostile snapshot restoration or physical power loss.
* IR-M09-IMPL-06 was fixed with the profile 2 parser and tested using the real managed predicate. IR-M09-IMPL-07 was fixed with signed subset, reorder and same-length mixed data under the admitted ID.
* IR reviewed the fixed call site and the earlier compiler fixture independently. LV checked the initial self-kill failure and subsequent supervisor correction. Their signed-off scopes are in the local [review receipts](review/). Neither agent grants gate credit.

[Final LV readback](review/e79ba03a-ee87-4f8a-b616-ed2ef2a0c329.json) reconciles both 103-child suites, the nine distinct successor launches per suite, offline verification and 17 storage launches. The 94 normally terminated Unity logs have matching process telemetry. For the nine killed children, attribution uses the supervisor PID ledger and checkpoint markers. [Final IR delta](review/a03c5bb5-7035-44cd-8285-1b8a5753b4c1.json) covers the opt-in call site before the added compile-only refusal.
