# R03-M07-MODIFIER-R01 · Independent Review

12 December 2026 · Web source review · Return to Primary Implementation

**PassModifierPreservationSourceOnly.** No material correction is required for the two archived direct Keep signatures, the reviewed cache keys or the enabled five-bit limit. The old target inherited the plain return descriptor. The new target retains one modifier and fails local logical-key construction exactly as required. The original Mac result remains **ReturnRequired** on its own inputs. The corrected Player has yet to be observed.

**Scope limit.** I reproduced a loss of modifier information at the unchanged VM generic argument comparer. The direct M07 path never enters that comparer. Do not extend this pass to constructed signatures, general CLI identity, target capacity, build identity or runtime acceptance.

## Immutable inputs

The four remote heads matched H, N and the two unchanged pins on `codex/assembly-shadow-mainline`. [Replay records](REPLAY.json) include every tree, sole-parent delta, suite roster and output. The source-host runs used clean pinned sibling checkouts, with the required Git objects present and lazy fetch disabled. H supplies the exact P test and fixture bytes.

| Repository and role | Commit | Tree |
|---|---|---|
| hybridclr_demo Mac return M | `b86fba6ed648d439562c86253cd8a8e3a1b91a35` | `71a2803982bedb7198ca6d0c5e105c473c3d5d93` |
| hybridclr_demo tests P | `7d81f7f8aca328f342a472a8447298e820529e01` | `4d7a2f42fa8233f87fe8359667984fa894e3bbfc` |
| hybridclr_demo request H | `609cc85d99585c4fe27cb9b0b7d226233f55e630` | `1e75070c51c0ede0fc8686806a7788102adcba1a` |
| hybridclr previous B | `c3c232023724cbad565b85e9b2c3beea8ce2789a` | `49a93f813700f18e05151f0abbdb34c071c89b08` |
| hybridclr corrected N | `9f1ad6f1bffea17a3afe6df87ac531261b0dac08` | `f8e8b4d49e18e67766b583bee6339e2c157d13eb` |
| hybridclr_unity | `948c0e3b4f8891481301770115e8ba4945eea6de` | `2e1d5e6e250810294914b6e32f5f21c5b1c9e5fa` |
| il2cpp_plus | `e8cf62aab9ccac7f65783c2a89cd40e0efd4cc44` | `171386a5db98d6c25428bfe473ca79bf7e7b6c09` |

Raw commit headers and Git diffs confirm H → P → M and N → B, each with a sole parent. H changes only Handoff/WEB_TO_LOCAL.md and Plan/{CURRENT_STATUS.md, PROGRESS.md, stages/R03-H2-evidence.md}. P adds only R03IR/test_modifier_cache.py and NativeDiagnostics/ModifierCacheHost.cpp. N modifies only Image.cpp, MetadataPool.cpp and MetadataUtil.h under hybridclr/metadata. All three whitespace checks passed. The [compact evidence](../contracts-17ae69d6c450/) tree stays `523dd82b25160466317496e4ff8d288623863e99` at M, P and H. This report is an additive sibling. No implementation, oracle, Local-owned record or canonical handoff changed.

## Historical evidence

[Independent reconciliation](RECONCILIATION.json) binds all three SHA-256 digests to the [Local report](../../../../Handoff/LOCAL_VALIDATION.md). [reconcile.py](reconcile.py) joins each ordered method case to its indexed observation by ID, PID, run ID, semantic data, raw and exit digests, with a common supervised receipt and 20 distinct recorded births. It checks all 20 selected S DLL digests, reads Module.Mvid from the CLI tables and independently locates both Keep MethodDef rows. No cross-process pointer comparison is used.

| Active definition | PID | MethodDef 2 payload | Blob length offset | Observed parameter modifiers | Observed key |
|---|---:|---|---:|---:|---|
| M07-baseline, mode 107 | 50343 | `20 01 08 08` | 1009 | 0 | Plain, code 0 |
| M07-target, mode 207 | 50360 | `20 01 08 1f 09 08` | 1057 | 0 | Same plain key, code 0 |

The DLL hashes and GUIDs differ. Both observations concern `active.shape.parameters[0].mods`. The outer `active.mods` describes the return, and the retained installed method has zero parameters. Both processes reported state 6, generation 1, ActiveShadow, without a terminal failure, remap or invocation of Keep. Only M07-target records M07RequiredModifierLost. Applying method_contracts.compare (226–245) to the original matrix returns ReturnRequired. That comparison consumes the recorded finding. The separate shape and byte checks establish the discrepancy independently.

- The other M rows give three successful mappings with two results of 41 each, five guarded terminal failures with code 13 and state 9, and five other separate definition pairs. M14 was outside this matrix. The indexed summary records 283 compiles and two PCH actions, one link, three signing actions, 22 app files and 60 sampled mappings.
- G00–02 give 42 by reflection and delegate at generation 1. G03–04 give 41 at generation 0. The order, invoked owners, rebuilt fixture digests and GUIDs agree, including the A field normalization in cumulative_player.py 43–95. All five bind the earlier K receipt. All 25 M/G PIDs and run IDs are distinct. Only G00–02 contain warm summaries. Retain G at its original scope.
- The Local report describes 20 zero Player exits and exit 2 for capture and both indexed replays. The compact files cannot independently establish the exit files, original action streams, source snapshots, live samples, second replay, continuous mapping or historical compiler reads. The old Mac did not instrument the cache hit. Its Unity 2022.3.62f2 (7670c08855a9) arm64 Development, Release ON, diagnostics 2 probe used B. Neither the signed app nor trial `ed30ac5a-6da5-499e-85e6-33fa514735d2` (SHA-256 `433f38638b4876751b0ba57a7ca86a1619bc4ca8b6fdb4ac5d2ab08c38dfe121`) establishes N.

## Source adjudication

Line numbers below refer to N under hybridclr/metadata, the pinned VM under libil2cpp and the pinned Editor sources under Editor/AssemblyShadow/Metadata.

1. **Decode.** Image.cpp 245–273, 286–304, 366–408, 423–444 and 531–552 initialize one descriptor per ReadType, retain prefixes across the loop and recurse for elements. Both Keep signatures have one parameter and an Int32 return. The target adds required prefix `1f` and coded token `09` (tag 1, TypeRef row 2, System.Runtime.CompilerServices.IsVolatile) before Int32. Required tokens still resolve. Only the recognized InteropServices In, Out and Optional attributes set the corresponding flags. IsVolatile adds none. Optional `20` consumes a compressed token without resolution. BlobReader.h 117–131 and BlobReaderBounds.h check structural availability. This establishes neither optional-token identity nor semantic validity of every encoding.
2. **Shared pool.** MetadataPool.cpp 43–100, 127–223, 257–287 and 318–393 already keep modified, pinned and attributed shapes out of the primitive singleton path. The plain Int32 singleton and the modified descriptor were distinct even on B. The general pool could still conflate two nonzero counts or equally attributed types. N includes the count in full hash and equality, including recursive PTR/SZARRAY keys and ranked element comparisons. NeedCache excludes ARRAY and GENERICINST. Equal separately allocated array payloads may compare equal structurally yet get distinct shallow indices.
3. **Image indexing.** InterpreterImage.cpp 1798–1851, 2208–2213 and 3050–3067 index the return first. InterpreterTypeCacheInsertion.h 21–46 returns the existing encoded index on a hit. B ignored the count in both shallow operations. Reversing the signature contaminates a plain parameter in the other direction. MetadataUtil.h 425–465 now includes the count in both operations alongside data, kind, attrs, byref, pinned and the versioned value flag. Equal descriptor copies still reuse an index. A nonzero Param row replaces attrs on a full shallow clone, preserving the count. No change to attribute precedence. The eager lookup map is swapped out at InterpreterImage.cpp 302–303, while the vector persists.
4. **Physical definition.** VM vm/GlobalMetadata.cpp 1358–1394 and 1763–1773 resolve both type indices. MetadataModule.h 96–103 and InterpreterImage.h 304–309 decode interpreter coordinates and fetch the stored pointer under lock. VM vm/MetadataCache.cpp 1460–1468 and vm/Class.cpp 1209–1244 copy the return and parameter pointers into non-inflated MethodInfo. This production link is source-traced. The Web adapter builds a MethodInfo directly.
5. **Contract.** LogicalMethodIdentity.cs 17–37 and EvolutionSignature.cs 52–77 retain the element kind, modifier identity and nested signature. R03EvolutionContractCases.cs 69 specifically constructs this modreq. The unchanged VM il2cpp-runtime-metadata.h 65 stores five count bits. Equal-count modreq and modopt can share a descriptor when other fields agree. VM vm/AssemblyShadowLogicalMethod.h 13–33, 48–84 and 131–147 rejects any visible modifier or pinned node. No full identity, ABI extension or key format change is implied. R03IR/PlayerProject/R03MethodContracts.inc 34–59 and 100–139 catches the error locally for these shape-only rows. The unchanged expected shape is in method_contracts.py 116–140, 186–223.
6. **Overflow and ordinary loads.** Before incrementing or reading token 32, the enabled decoder calls RaiseBadImageException. MetadataUtil.h 415–422 routes staging to StagedMetadataFailure. For an eagerly staged method, StagedAssembly.cpp 476–518 maps this to ReferenceResolutionFailed (13) with the assembly name and `Image::ReadType too many custom modifiers`. VM vm/AssemblyShadow.cpp 1386–1397 sets Failed (8) before publication. Ordinary enabled loads reach the VM BadImageFormatException path. Assembly.cpp 147–169 and 201–238 place eager initialization before sealing, registration and module initialization. These are separate from a representable count causing a local key refusal in state 6. The flag applies to every image in an enabled binary. Keeping comparison stable across staging and ordinary use matters for the shared pool. OFF preserves the old aliasing and wrap behavior in the tested cases. It offers no modifier guarantee.

## Reproduced results and limits

[Replay](REPLAY.json) · [Control and probe output](CHALLENGE.json) · [Commands and scope](REPRODUCTION.md)

Linux, Python 3.12.16, GCC 14.2.0, C++11. Inventory verified 35 S cases and 70 DLL identities. Its 17 source pairs exclude HybridCLR and differ only at vm/AssemblyShadow.cpp. The archived dnlib binary is unavailable. Both ON/OFF profiles passed normally and with ASan/UBSan (leak detection disabled). The focused suite passed **192/192** both normally and under Python `-O`. The 12 portable observers, four space-policy checks and BlobReader bounds executable passed.

| Enabled source combination | Target entries | Return / parameter counts | Result |
|---|---:|---|---|
| B | 1 | 0 / 0 | Same plain key as the Mac, original test fails with M07 count lost |
| N shallow only | 2 | 0 / 1 | Original test fails with pool key |
| N caches, B decoder | 2 | 0 / 1 | Original test fails with modifier counter wrapped |
| N | 2 | 0 / 1 | Local 13, empty key, `ShadowMethodSignatureUnsupported CustomModifierOrPinned` |
| N reversed synthetic return and parameter | 2 | 1 / 0 | Same local refusal, plain parameter remains plain |

The plain baseline retains one entry and its exact historical key on both B and N. The additional reverse B control gives one entry and counts 1 / 1. Both OFF builds produce identical supplemental output. With a one-modifier descriptor already pooled, OFF returns 1 for a later 31-prefix Int32 and wraps 32 to 0. Enabled N keeps 31 and refuses 32. All **1,024 ordered count pairs** passed on N with equal-copy, comparer, insertion and key checks. Mixed prefixes, independent 31+31 nested counts, both overflow-before-token branches, optional long tokens, eight malformed reads, synthetic attribute names, byref, class, pointer placement and ranked nested vectors also passed.

### Generic argument limitation confirmed

Image.cpp 227–242 delegates to MetadataCache::GetGenericInst. VM vm/MetadataCache.cpp 63–64, 177–180 and 481–505 reuses the first matching tuple, potentially preseeded by registration. metadata/Il2CppGenericInstHash.cpp 18–24 and Il2CppGenericInstCompare.cpp 27–42 use Il2CppTypeHash.cpp 19–36 and Il2CppTypeCompare.cpp 21–39, 83–93, which omit the count even inside vectors. GenericMetadata.cpp 178–201 receives that retained tuple.

The [supplement](probe.cpp) linked those four real VM hash and comparison units. A one-argument tuple containing `1d 08` and one containing `1d 1f 09 08` compared equal and hashed equally despite distinct decoded elements. With the same set type as the VM, a plain first insert retained count 0 on modified lookup. Reversing the order retained 1 on plain lookup. The key for the retained vector followed that count. This measured comparer behavior can hide a modifier or reject a plain use in a constructed type. Full generic class construction and registration remain untested. Require both orders with fresh and preseeded VM tuples before widening the claim. Also keep function-pointer normalization (Image.cpp 312–323) and decorated TypeSpec alias behavior outside this direct result.

### Capacity and remaining Mac checks

More distinct descriptors can grow the pool, shift later indices and consume pages. InterpreterImage.cpp 174–178 and 309–360 includes the actual type vector plus potential constraint, interface and custom-attribute growth alongside table, heap and synthesized extents. InterpreterMetadataIndexRuntime.cpp 82–105 and 176–195 starts with one credit per image and allows eager growth before sealing. InterpreterMetadataIndexCodec.h 27–35 and 263–330 bounds the raw domain below 2³¹, with 8,192 images and 393,215 chargeable pages. Final demand is ceil(lowEnd / 4,096) plus previously mapped pages based at or above lowEnd. Larger extents can mask a type increment. Abort does not refund credits.

The real insertion helper and codec with synthetic offsets gave 1, 1 and 2 pages at lowEnd 4,095, 4,096 and 4,097. A larger floor of 8,192 also required two. Denying a second page left one map and vector entry and one charge after abort. These are bounded kernel checks. No target footprint or installed runtime was measured.

**Return to PI.** Preserve the first failure, the old trial, G controls, protected evidence, prior passes and earlier failed warm certificates. Under the shared lock, replan all concurrent outputs using the [storage policy](../../../../Plan/STORAGE_POLICY.md). The last 15,821,196 KiB pool sample leaves 956,020 KiB under 16 GiB, short by 92,556 KiB against the earlier 1,024 MiB growth allowance before a generation. Apply the initial 64 GiB and peak 50 GiB free-space floors and stricter checks. Take no future retirement credit.

PI must prepare a fresh N installation, source-to-action and role-specific replay evidence, then a separate Local assignment. Require the full 20-case M matrix on a newly bound build. Observe distinct baseline and target processes in state 6, generation 1, no terminal failure and no incompatible call or remap for this pair. Require the unchanged plain key and exact target rejection above, all positive and terminal controls, enabled ordinary loads, OFF and near-capacity/denied growth regressions. Confirm real TypeRef and Param handling, staging errors, locking and installed containers. Preserve the oracle. Any rollback is a separate revision restoring B and reopening M07.

IR-R03-01 (build identity) and IR-R03-02 (runtime behavior) stay High and open. Build-role reconciliation, variant reflection and delegate controls after initializer 19 and captured-generic 15, RC5 and independent stage review remain outstanding. All 5+1 human gates stand. H2 is pending, M08A closed, X02 deferred and timing observational. D5B/P01 remains BindingBlocked, adapter Unavailable and CLOSED_NO_LOCAL_EXECUTION. No Local assignment, Mac operation, private inspection, generation or executable approval occurred. Independent Review stops here.
