# Runtime plan validator R01 — source-only implementation design

Request: **D5B-P01-RUNTIME-PLAN-VALIDATOR-R01**. Incoming source basis: **hybridclr_demo@7e34273f69775ccf162a055b99e0c73e8fdc4ad3**.

The user requested continued Primary work until an independent-review or Local-validation checkpoint. The accepted [runtime method section 6](../D5B_P01_RUNTIME_CALLER_QUALIFICATION_R01_2026-12-07/RUNTIME_ADMISSION_METHOD.md) explicitly permits pure profile/read-plan validation and synthetic source-host tests before a provider is bound. This increment implements that permitted work and stops for **independent review of the new validator implementation**. It does not reopen the accepted method or R05 reader review.

The implementation is two new source files under Tools/AssemblyShadow/R03IR/D5Local/P01RuntimePlanV1: runtime_plan_v1.py and test_runtime_plan_v1.py. No old implementation is changed or wired to this library. No deployed runtime, provider API, observer or caller is selected. The existing [BindingBlocked disposition](../D5B_P01_CANDIDATE_BINDING_DISPOSITION_R01_2026-12-08/BINDING_DISPOSITION.md), PE-01/PE-02/PE-03 dependencies, twenty Unknown rows and five recipe-only Unsupported rows remain unchanged.

The validator accepts bounded byte data and an externally supplied expected digest. Success establishes only the documented consistency of those supplied declarations. A fabricated but internally consistent profile may therefore return structural consistency; it still returns false admission/authorization fields and an Unavailable provider adapter. This limitation is intentional and must be covered by a positive limitation regression.

No Mac file observation, runtime self-admission, process fixture, reader launch, provider contact, deployment, checkout synchronization, archive/anchor read or Local publication belongs to this increment. New tests execute only the new pure logic on synthetic in-memory source-host fixtures. They are not the 25 actual runtime/caller qualification cases and close no RA/CQ qualification row. R05, its exact launch, private prior anchors/objects, prior evidence and Local-owned records remain preserved. Production stays **CLOSED_NO_LOCAL_EXECUTION**.

The implementation ceilings below bound this format and library work. They are not numeric budgets for the current Mac. Actual profile authenticity/completeness, import selection, provider internal I/O, current binding, observation feasibility and runtime admission remain external obligations. The result does not establish CandidateBound or a ready reader decision.

## Public API

Module: runtime_plan_v1.py. Python 3.9-compatible standard-library-only source, no entrypoint or side effects. Public function:

`validate_candidate_plan(profile_bytes, plan_bytes, expected_profile_sha256) -> dict`

Both payload arguments must be exact bytes objects. The external digest must be an exact str object (reject subclasses before calling methods/comparing it), with exactly 64 lowercase hex ASCII characters; otherwise ExpectedProfilePinInvalid. Check it against the exact profile input bytes, not reserialized JSON. An embedded/updated plan digest cannot override this separate input. This argument is only an expected-value input: the function does not authenticate who supplied it.

Public `provider_adapter_status() -> dict` returns only the fixed Unavailable disposition and the same false admission/authorization gates; accepts no provider/mock parameter and performs no observation. It is an explicit unavailable adapter contract, not a stub that a mock can turn into admission.

`validate_candidate_plan` returns a fixed-key, ASCII-serializable dictionary with result `StructurallyConsistentPlan` or `Refused`, fixed reasonCode, claim `SuppliedDeclarationsOnly`, providerAdapter `Unavailable`, candidateBound false, runtimeAdmitted false, callerQualified false, readerInvocationAuthorized false, production `CLOSED_NO_LOCAL_EXECUTION`. Include no input values, paths, exceptions or arbitrary strings in the result. Counts may be returned on structural success only; no public path/byte echo. Always bound canonical serialized output to 2048 ASCII bytes. Output is a library return value; the module writes nothing.

Exact result keys: schemaVersion (1), result, reasonCode, claim, providerAdapter, candidateBound, runtimeAdmitted, callerQualified, readerInvocationAuthorized, production, counts. counts is null on refusal/unavailable; on success it has exactly objects, components, operations, acquisitionBytes, metadataOperations, all nonnegative exact integers. provider_adapter_status uses the same keys with result Unavailable, reasonCode null, counts null and all the same false gates. No mock/provider parameter is accepted.

## Parsing and implementation ceilings

Each JSON input <=131072 bytes; depth <=24; total parsed nodes <=16384; any string <=2048 UTF-8 bytes (reject lone surrogates). Root container depth is 1; parsed-node count includes containers, scalar values and decoded object keys. Exact keys at every schema level. Duplicate decoded keys forbidden, invalid UTF-8/BOM refused, NaN/Infinity refused, and integer fields reject bool/float. Bound bytes and nesting before json.loads. No file, process, environment, network or clock access; imports limited to json, hashlib and re (plus harmless future annotations if desired). Internal failure reasons are fixed strings. Malformed input must not leak input content or error text. Where an input has multiple defects, no particular refusal priority is promised; all results remain fixed-code refusals.

Schema ceilings: <=256 components, <=256 objects, <=1024 ancestor/absence records combined, <=2048 operations; <=4096 dependency edges; identifiers match [A-Za-z][A-Za-z0-9_.:-]{0,63}. Provider/build/API/install strings use this identifier grammar. SHA-256 values are lowercase 64-hex. Each metadataOperations is an exact positive int <=1024. Total metadata ceiling 65536. File expectedBytes is 0..1073741823; each file acquisition includes one overflow probe. A File backing a NativeImage must have positive expectedBytes; empty source modules are supported. Aggregate acquisition ceiling 4294967296; per-object acquisition ceiling 1073741824; chunk ceiling 1048576; totalSeconds 1..600; cleanupSeconds 1..30; privateResultBytes 2048..65536. These are implementation format ceilings, not a concrete Mac plan or a claim of provider capability. Per-plan bounds are explicitly supplied; no reader or caller time budget is inherited.

## Exact profile schema

Root keys exactly:
schemaVersion, kind, readerBinding, provider, installation, roots, coveragePaths, components, objects, ancestors, absences.

schemaVersion is exact integer 1; kind is `P01RuntimeProfileV1`.

readerBinding has exactly these four keys and values:
- sourceSha256: 921d61a49f3a9636d0d46e70760e0e130b865982a399401aa009620778f30ba8
- launchSha256: fa57315150a7165b79d3773df0f16ec3c0b73d12c6887ec3b9e5a8be0a55e076
- literalSha256: bc3aae9dd09389f7eb3a151a98c7903dce9d4076ffd15eb19aaed18912bf3ddc
- canonicalArgvSha256: 7250ef9c11a1afe36042e5f474d757fba9a14565c8e109838571ecc49e69bde2

provider keys: identity, build, api, contractSha256, independentReviewSha256, evaluatorClosureSha256. First three are IDs, last three SHA-256 declarations. No true/false authentication field is accepted.

installation keys: identity, build, architecture, osBuild, selectionSha256, inventorySha256. First four are IDs, last two digest declarations. Identity/reference presence is not evidence of authenticity, completeness, freshness or current installation. Actual import precedence and selection are not resolved by this increment; the supplied selection pin is compared exactly with the plan.

coveragePaths is a duplicate-free list containing exactly startup, transport, normal, fallback, refusal, finalization. These are declared scope tags only, not proof those paths are fully inventoried.

components: nonempty bounded list. Each exact keys id, role, name, form, objectId, containerId, member, dependencies.
- role is Launcher, Interpreter, Startup, PythonModule or Native.
- form is Source, Bytecode, ArchiveMember, BuiltIn, Frozen or NativeImage.
- id/objectId use ID grammar. PythonModule names instead use bounded ASCII dotted import-name grammar [A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)* with total length 1..64 characters, so _io, _frozen_importlib and package._child are representable. Other roles retain ID grammar for name. This format deliberately supports an ASCII/64-character subset; it is not a full Python import resolver. Component IDs unique. Module names unique for PythonModule components. Exactly one Launcher and one Interpreter; at least one Startup.
- Launcher and Interpreter forms NativeImage. Native role also NativeImage. Other roles may use supported forms.
- Each referenced object exists. Source/Bytecode require File, containerId=null, member=null.
- ArchiveMember requires Container of containerType Archive; BuiltIn/Frozen require Container of containerType Image. containerId must equal objectId; member is a nonempty canonical relative name <=512 UTF-8 bytes (no leading/trailing slash, empty/dot/dotdot component, controls or backslash).
- NativeImage may use File (containerId/member null) or Image Container (containerId==objectId and valid nonempty member).
- Launcher object must be File at the exact locator /usr/bin/python3. This binds a declared role, not a filesystem observation. Interpreter may share that object if declared; distinct component roles must remain present.
- dependencies is a duplicate-free ID list. Every edge target exists. Cycles are allowed; bounded traversal must terminate. Every component must be reachable from the declared duplicate-free nonempty roots list; every root must exist. roots may contain multiple independent declared closure roots, including an authenticated-superset declaration, but the validator does not authenticate that superset.
- Every object must be referenced by at least one component. Distinct objects with equal digests remain distinct and each contributes an acquisition. Distinct component roles can share one object.
- All twelve source import seeds must have PythonModule components reachable from roots: base64, errno, hashlib, json, math, os, re, select, stat, sys, time, zlib. Their presence and declared graph closure do not establish real dependency completeness.

objects: unique IDs. Container locators must also be unique across Container objects; multiple logical roles may share one object, but conflicting duplicate locators cannot describe separate seals/types. Two exact-key forms:
- File: id, kind='File', locator, expectedBytes, sha256, metadataOperations.
- Container: id, kind='Container', locator, containerType (Archive or Image), sealSha256, metadataOperations. Locator is a bounded ID-like opaque ASCII string <=256 characters allowing [A-Za-z0-9_.:-], first character alphabetic; it is not a path or fetch URL. No invented ordinary-file bytes/hash required for a sealed container. Verification remains an abstract intent requiring a real provider.

ancestors/absences: each record exact keys id, path, metadataOperations. Each list duplicate-free by ID and path. IDs are globally unique across objects/ancestors/absences (component IDs are a separate namespace). File locators and all ancestor/absence paths are mutually unique. Paths must be canonical absolute UTF-8 strings <=1024 bytes, no controls/backslash/empty/dot/dotdot components; only root '/' may end in '/'. For both paths and relative members, controls means U+0000..U+001F and U+007F..U+009F. A File or absence path cannot be '/'. Every parent prefix, including '/', of every File and absence path must be declared in ancestors. Every ancestor must be such a parent prefix; extra ancestors refused. Thus a declared absent path cannot also be a present object or required ancestor. This is lexical declaration consistency only; no symlink, Unicode/case normalization or actual metadata observation occurs.

## Exact plan schema and operation derivation

Root keys exactly schemaVersion, kind, profileSha256, readerBinding, providerBinding, installationBinding, operations, budgets. Version exact integer 1; kind `P01RuntimeReadPlanV1`. profileSha256 equals the separate expected digest and actual exact profile bytes. readerBinding is the fixed binding above. providerBinding equals the profile's provider object; installationBinding equals the profile's installation object. Stale/conflicting declarations are refused, without any claim of current host freshness.

Operation records exact keys kind, target, byteLimit, metadataLimit. All counts exact nonnegative integers; metadataLimit positive. Derive one exact canonical sequence:
1. Ancestors sorted by path depth then lexicographic path: InspectAncestor, target=id, byteLimit=0, metadataLimit=declared metadataOperations.
2. Objects sorted by id: ReadFile with byteLimit=expectedBytes+1, or VerifyContainer with byteLimit=0; metadataLimit=declared metadataOperations.
3. Absences sorted by path: VerifyAbsent, target=id, byteLimit=0, metadataLimit=declared metadataOperations.

Plan operations must equal this sequence exactly, with exact types. Reject missing/extra/reordered/duplicate/unknown operations, changed targets or limits, discovery, recursion, retry and fallback intents. This is an abstract operation plan, not an executable provider API.

VerifyContainer byteLimit=0 means no explicit file bytes are acquired by this abstract intent. It does not claim a real provider's verification reads zero internal bytes. acquisitionBytes counts only declared explicit File acquisitions plus probes. Actual provider internal I/O, evaluator dependencies and enforcement require separately complete PE-01/PE-02 evidence before a concrete candidate plan can be bound; this structural validator cannot close those obligations.

budgets exact keys: objectCountMaximum, operationCountMaximum, metadataOperationsMaximum, perObjectReadBytesMaximum, aggregateReadBytesMaximum, chunkBytesMaximum, totalSeconds, cleanupSeconds, privateResultBytes.
- objectCountMaximum >= number of objects and <=256.
- operationCountMaximum >= number of derived operations and <=2048.
- metadataOperationsMaximum >= sum of metadataLimit across all derived operations, <=65536.
- perObjectReadBytesMaximum >= maximum byteLimit, <=1073741824.
- aggregateReadBytesMaximum >= sum byteLimit across all derived operations, <=4294967296. Includes every distinct acquisition and all overflow probes; do not deduplicate equal hashes. At least one File exists due to launcher binding.
- chunkBytesMaximum exact positive integer <= min(1048576, perObjectReadBytesMaximum).
- totalSeconds includes the normal attempt and normal closure. cleanupSeconds is an additional failure-only allowance beginning at the first invalidation; it cannot borrow unused total time or reset. Require cleanupSeconds <= totalSeconds as well as the listed maxima. Worst-case declared elapsed ceiling is totalSeconds + cleanupSeconds. These are numeric declarations only; this validator does not observe time or implement supervision.
- other explicit bounds as listed above. No silent clamping, defaulting or unbounded values. Acquisition/duration feasibility and actual enforcement remain external provider obligations.

## Fixed refusal vocabulary

Use stable reasons drawn from: InputTypeInvalid, InputTooLarge, InvalidUtf8, JsonDepthExceeded, JsonDuplicateKey, JsonInvalid, StructureLimitExceeded, SchemaInvalid, ExpectedProfilePinInvalid, ProfilePinMismatch, ReaderBindingMismatch, ProviderBindingMismatch, InstallationBindingMismatch, ReferenceInvalid, RepresentationInvalid, DeclaredCoverageInvalid, PathDeclarationInvalid, PlanOperationMismatch, BudgetInvalid, BudgetInsufficient. Unreachable declared components use DeclaredCoverageInvalid; unresolved identity references use ReferenceInvalid. For success use None (JSON null) reasonCode. Document any needed additional fixed reason before adding it. Do not return input snippets, exception strings, provider receipts or runtime paths.

## Required test scope

Only source-host synthetic byte inputs. No Mac reads, provider operations, subprocess fixture, reader execution or real anchors. Test positive file/container/multi-role/equal-digest and cyclic declared graphs; exact input/digest/reader/provider/install binding; malformed JSON including decoded duplicate names and nesting/size/node/string ceilings; bad types and booleans; missing roots/seeds/edges/objects; representation/container/member inconsistencies; conflicting/extra/missing ancestors and absent/present paths; omitted/extra/reordered/repeated/unknown operations and changed acquisition bounds; every budget lower/upper boundary, aggregate including probes and equal-digest distinct objects; fixed redacted refusal; adapter always unavailable; all authorization flags false even for internally consistent synthetic declarations that omit an undeclared real dependency.

Independent review verdict target is `PassRuntimePlanValidatorSourceOnly` or `ReturnRequired`. No RA/CQ qualification row closes solely from this source increment. The R05 source, launch, accepted methods, prior evidence, private anchors and Local-owned records remain unchanged. Production remains CLOSED_NO_LOCAL_EXECUTION.
