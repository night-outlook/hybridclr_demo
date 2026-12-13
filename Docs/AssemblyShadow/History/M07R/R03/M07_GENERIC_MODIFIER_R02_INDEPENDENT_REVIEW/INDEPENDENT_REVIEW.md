# R03-M07-GENERIC-MODIFIER-R02 — Independent Review

## Disposition

**PassGenericModifierIdentitySourceOnly. GM-IR-01: ClosedAtSourceContract.**

The original size-5/size-6 false match and missed match are reproduced with historical N2/V2 production function bodies. The corrected N3/V3 bodies refuse unproven shapes at logical-key construction with code 13 (UnprovenTypeShape), including through the actual FindMethodDefinition body. No new material source defect identified in the reviewed correction. This is NOT a runtime, installed-build, H2 or stage acceptance. No implementation changes, Local Validation, Unity execution, storage retirement or stage advancement are authorized or performed.

## Immutable input identity

Branch for all four repositories: codex/assembly-shadow-mainline. GitHub connector verified the four remote heads before review and read the Git commit objects and diffs.

| Role | Commit | Tree |
|---|---|---|
| Demo evidence H | 67e78441f6be1458db42612d35aa8b43a0d18356 | f7b6fd0a560117578b8ef6d6a148cd5679e7ad96 |
| Demo tested P | fe15369b1f6769d33c34b73c0fa0505a463f0f30 | 5084bca89a07633c1e46def332d95f224eb88aa2 |
| R01 return | 8122408734205877e970d452d63c3dd0c3f774e4 | 64ed9724c2cca0fa2576e1ebcc85ed838cdcc13d |
| HybridCLR N3 | 44dac41db5a110623f9cac7754eb2d3969628023 | 94e49c03bc866f055bbc9b0e1103f6fed62ae3fc |
| Unity U | 948c0e3b4f8891481301770115e8ba4945eea6de | 2e1d5e6e250810294914b6e32f5f21c5b1c9e5fa |
| IL2CPP V3 | ba2dd0d2ed0e4ebb24a6f1935ca0ec14579c5fbe | 0d4213302a8a9704a299c6db7681abc37f688821 |

H has sole parent P and changes only the four handoff/evidence/status documents. P has sole parent R01 and changes five regression files. N3 has sole parent b4a01098ad8409b4a67076e97329b28f78b24253 (N2), modifying BlobReader.h, Image.cpp, InterpreterImage.cpp. V3 has sole parent abd8adb01a3693a3d0ba85e54324c5899afd5b31 (V2), modifying only AssemblyShadowTypeResolver.cpp. No comparer, hash, physical getter or logical-key serialization change. Read README, current WEB_TO_LOCAL request, R01 report, R03-H2-evidence generic array shape correction, current dashboard and Local Validation return.

## Source review

1. BlobReader.h (SignatureKind, BeginDefinitionSignature, NoteShapeMismatch, NoteIndirectType, NoteDecoration) and InterpreterImage.cpp (ReadMethodDefSig): classification belongs to the single original MethodDef reader; other readers start Missing. Plain is established explicitly at entry. A lost shape cannot be restored by later clean nodes. A subsequent decoration may replace the failure category, but both outcomes refuse a key. Capture remains after successful signature parsing and before publication. The original one-byte per method row record remains.
2. Image.cpp (ReadArrayType): rank/count narrowing and invalid count/rank relationships are recorded; the signed lower-bound width test covers legacy sign-extension loss. Ordinary load retains legacy decoded values. Noncanonical wide negative representations can be conservatively refused even if the numerical value happened to decode correctly. No claim of universal malformed-CLI rejection or changed ordinary load semantics.
3. Image.cpp (SameGenericMethodShape, SameMethodTypeShape, ReadGenericClass): compares original parsed descriptors against the final returned class after BOTH tuple and class lookup. Checks base/argument counts, kind, byref, valuetype, pinned, exact type/parameter handles, recursive pointer/vector/generic children, and rank/count/every size and signed lower bound. Only modifier count and irrelevant nested attributes may differ. The pointer-equal shortcut is compatible with the bottom-up proof: a nested generic has already been compared when read; malformed dimensions have already been classified. The final formatter independently checks representability/depth. The bounded recursive comparison does not alter the global caches or static storage. Existing metadata pool comparison preserves the relevant array values; no general recovery of arbitrary CLI signatures is implied.
4. InterpreterImage.h (GetDefinitionSignatureKind): unchanged physical binding requires exact method and class handles, tokens, encoded image and raw indices, owner method range, slot pointer and parameter count. Borrowing a row by matching token alone or copying a MethodInfo is not sufficient. Independent host exercises the actual getter with synthetic index codec and routing, not the production metadata index runtime. PI cross-image test uses two real index reservations, but its observed pass remains PI evidence.
5. AssemblyShadowTypeResolver.cpp (RequireRepresentableDefinition, FindMethodDefinition): new ShapeMismatch case refuses before logical formatting. The actual definition search filters unrelated method families and invokes logical key and compatibility checks. A known plain row with exact retained shape may still format a local copy without borrowed modifiers; the retained descriptor is not rewritten. Conflicting shape refuses regardless of old lookup being size 5 or size 6. Conservative denial of an otherwise legitimate stale reference whose target has lost shape is intentional. No change to ordinary replacement, recompiled callers, or outer terminal policy; no claim of an actual Player remap.
6. OFF excludes the additional classification/comparison. AOT descriptor-only, TypeSpec, FNPTR and generic constraints remain distinct limitations. FNPTR-normalized value-type alias checked in the reduced host; true generic parameter handle lookup and constraints remain unmeasured. No persistent new shape records, bounded extra decode work; no throughput, memory or startup benchmark.

## Independent execution and coverage

Environment: Linux, GCC 14.2.0 (Debian 14.2.0-19), Python 3.13.5, Git 2.47.3. Original sibling checkout paths unavailable. Direct Git transport failed DNS resolution (exit 128); no full immutable sibling checkout available. Used GitHub connector immutable file reads. Independently matched normalized source-fragment lengths and FNV-1a fingerprints to local transcriptions (21 fragments; four historical variants also matched; other historical fragments unchanged). SHA-256 of the verified local fragments is recorded in fragments.json. Actual executed host and wrapper are included byte-for-byte. This is a reduced source-body execution, not the original PI test suite, complete production translation units or a Unity binary.

Historical and current hosts compile the actual decoder, reader, MethodDef signature reader, pool, shallow comparisons, VM hash/comparers and tuple/class lookup bodies, physical row getter, logical-key provider and definition search. Stand-ins: ABI, allocation/locks, synthetic index codec, image and method routing, type formatting, row capture adapter and shallow index insertion. Search tests use a single live matching-family target plus unrelated-family entries; no end-to-end multi-overload Unity test.

| Check | Independent result |
|---|---|
| Historical N2/V2 wrong size-6 match and size-5 miss | Both reproduced |
| Current N3/V3 stale lookup of either size | Both refused: code 13 UnprovenTypeShape |
| Empty cache | 864 cases, 432 refusals, 432 preserved plain keys |
| Tuple-only preseed | 1728 cases, 864 refusals, 864 preserved |
| Class-only preseed | 1728 cases, 864 refusals, 864 preserved |
| Both preseeded | 1728 cases, 864 refusals, 864 preserved |
| Total | 6048 cases; 3024 expected refusals; 3024 preserved |
| Extra negative/positive cases | Invalid dimensions; normalized FNPTR/pin; repeated positions; second argument; cross-image getter, copied and borrowed handles/starts; valid signed width |
| Signed-width sweep | 16581 inputs, 16424 accepted, 157 conservatively refused; zero accepted numerical mismatches |
| OFF, historical and current, both first-writer orders | Same legacy sharing observations, 1 then 0 |
| ASan/UBSan | Same current stdout as normal; exit 0; leak detection disabled |

Matrix denominator: six shape pairs x two directions x four nesting forms x three signature positions x three modifier choices x two insertion orders = 864; each preseeded mode doubles for two seed values. Includes plain/plain differences, modreq/modopt/absent, exact same-bound key preservation, target search acceptance/refusal, and unchanged sharing. Signed sweep enumerates 128 one-byte + 16384 two-byte payloads and 69 four-byte samples near boundaries, using width/sign numeric oracle. Four-byte domain is sampled, not exhaustive.

The PI regression sources were inspected, including ModifierBounds.inc, ModifierRemap.inc, ModifierGenericHost.cpp, ModifierCacheHost.cpp and test_modifier_generic.py. PI's reported 271/271 suite, original 6048 matrix, 18 sanitizer checks and additional checks are retained PI results; NOT independently rerun as the original suite. The independent matrix above is a separate execution of equivalent focused cases. No full checkout, installed ABI, actual loader publication or Unity runtime measurements.

## Reproduction and evidence

From this review directory, with both historical/current Git objects present in equivalent sibling repositories:
```sh
python3 -B reproduce.py /path/to/hybridclr /path/to/il2cpp_plus
```
The wrapper extracts immutable fragments using git show with GIT_NO_LAZY_FETCH=1, checks every SHA-256, builds in a temporary directory, checks each subprocess exit and expected stdout hash. Normal C++11 -O2; ASan/UBSan -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=undefined -fno-omit-frame-pointer. ASAN_OPTIONS=detect_leaks=0. Both current and old ON and OFF variants. Actual run in this environment: python3 -B reproduce.py --prepared /tmp/r02ir (normalized connector-derived fragments). Exit 0. Git-object transport mode not executed here. wrapper.stdout is the actual output; exact hashes in EVIDENCE.json. No production sources modified. Review harness, extraction manifest and results are added under this directory only.

Disclosed test-harness corrections: initial normalized reader transcription had a fingerprint mismatch, corrected before final tests. Initial signed sweep expected acceptance for numerically correct noncanonical wide negative encodings; corrected oracle to allow the documented conservative refusal while still prohibiting every wrong successful numeric value. Initial shell pipeline lacked pipefail; final commands used set -eo pipefail and the wrapper uses checked subprocesses. No change to implementation or production semantics in response to these test issues. Reduced host chosen because the original workspace/Git transport was unavailable.

## Preserved evidence, storage, and next gate

The prior R01 kernel correction and direct LV02 historical evidence are retained; LV02 remains Reconciled/NativeMethodsOnly at B/N/V generation, 20 cases, only M07-target changed, 60 sampled mappings only; M07 local key rejection distinct from M05 terminal remap failure. No fresh N3/V3 Mac/Player validation, no historical evidence promotion. R01/LV02 replay reported by PI is not a fresh independent LV02 replay here. Continue to retain original failure, LV02, G and protected records.

Remaining Mac headroom 783036416 bytes under 16 GiB pool cap. Full methods/ON/OFF pool deficits 7270027264/7806898176/8343769088 bytes; additional free-volume deficit 2480988160 bytes each, overlapping. Preserve 64 GiB initial free / 50 GiB peak, no assumed future cleanup credit; replan under existing workspace lock before any later build proposal. No removal or Local assignment.

GM-IR-01 source contract closed; separate candidate preparation may resume in PI, with fresh installation, direct M controls, nested cache orders, real image/owner/parameter handling, ordinary Assembly.Load ON and separate OFF as outstanding. Both High IR-R03-01/02 remain open. Build/runtime acceptance false; R03Accepted=false, H2Passed=false, ReadyForHumanReviewGate=false. H2 pending human review, M08A closed, X02 deferred. D5B/P01 BindingBlocked / adapter Unavailable / CLOSED_NO_LOCAL_EXECUTION. Preserve all 5+1 human gates. Independent Review stops here.
