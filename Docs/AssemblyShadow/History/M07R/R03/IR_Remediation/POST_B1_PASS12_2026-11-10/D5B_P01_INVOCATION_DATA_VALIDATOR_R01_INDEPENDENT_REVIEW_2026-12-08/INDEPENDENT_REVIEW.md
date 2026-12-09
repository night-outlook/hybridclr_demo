# Independent source review — invocation-data comparator R01

**Verdict: PassInvocationDataValidatorSourceOnly**  
Request: **D5B-P01-INVOCATION-DATA-VALIDATOR-R01**  
Review date: **2026-12-08, America/Los_Angeles**  
Role: **Independent Source Reviewer**, separate from Primary Implementation and Local Validation.

No material implementation, contract, regression-oracle, or exact-source evidence defect was found. No source correction is required for this bounded pass. The independently replayed suite passed **62/62 methods**, with normal exit 0, complete separate streams, and unchanged source pins. **38 independently constructed pure-data probes** also passed. One nonblocking regression improvement is recorded below; its two additional counterexamples already refuse correctly in the submitted implementation.

This verdict establishes the reviewed comparator's supplied-data consistency behavior only. It supplies no actual caller qualification, runtime admission, provider capability, private-anchor authentication, executable envelope, or Local authority. **BindingBlocked; provider adapter Unavailable; CLOSED_NO_LOCAL_EXECUTION.** Return ownership to **Primary Implementation** with the existing PE-01/02/03 dependency unchanged.

## 1. Exact review identity and lineage

Repository: `night-outlook/hybridclr_demo`. Branch: `codex/assembly-shadow-r01b-h1`.

| Role | Commit | Tree / relationship |
| --- | --- | --- |
| Incoming base B | `4db97cb28bbb124946ee5d5c4f11d6a53affd100` | Sole parent of P |
| Reviewed implementation P | `8894cb8c464bc8629671d227c789f9fd0d227460` | `dec82eb2e8ed5c48edf8fc76fa3ce8c40a0a1bc4` |
| Submitted evidence H | `1f2054123e913664b77f091fbd3cbe71dd3559a5` | `df1e6d5bcaeb5d8eebdc5e47ea05ca95a1867f7e`; sole parent P |

GitHub Connector commit metadata and complete compare results independently establish both direct parent relationships. B→P adds exactly the new module, its tests, and the submitted DESIGN. P→H changes exactly the 18 contracted paths: 16 new packet files and prepend-only modifications to README and WEB_TO_LOCAL. The complete incoming bytes of both entry points were independently checked, including byte lengths, SHA-256 values, Git blob IDs, and exact prefix lengths. No source or fixture changes occur in H. The entire Tools tree is identical at P and H: `205334b5d79cd169d63f22914db3f1c2eb9b60ee`.

The review publication is a new documentation/evidence-only direct child of H. Its exact commit is supplied by the final external handoff after remote readback; this report does not attempt a self-referential commit hash. Its allowed additions are recorded in INDEPENDENT_EVIDENCE.json. README, WEB_TO_LOCAL, submitted source, submitted evidence, and all other existing paths are preserved by this review publication.

All four canonical repositories were accessible through the Connector with read/write permission reported. The following feature heads matched the request during review bootstrap:

| Repository | Verified submitted feature head |
| --- | --- |
| `night-outlook/hybridclr_demo` | `1f2054123e913664b77f091fbd3cbe71dd3559a5` |
| `night-outlook/hybridclr` | `c3c232023724cbad565b85e9b2c3beea8ce2789a` |
| `night-outlook/hybridclr_unity` | `948c0e3b4f8891481301770115e8ba4945eea6de` |
| `night-outlook/il2cpp_plus` | `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3` |

The supplied `/Users/ah/GitHub/hybridclr/assembly_shadow_h1r/...` paths were reference identities only. No Mac path was inspected or synchronized. The source-host materialization was a minimal set of immutable Connector-read files, not a Mac checkout or an authoritative local Git handoff.

## 2. Independent method and byte verification

The review began with the current README and WEB_TO_LOCAL prefixes, then the request, DESIGN, SOURCE_IDENTITY, IMPLEMENTATION_AND_EVIDENCE, and SCOPE_STATE. All 17 submitted packet files were retrieved and their Git blob IDs recomputed. The actual module and complete test source were inspected. Focused independent reviews covered parser/result handling, launch/input/policy and test expectations, and retained evidence/capture-utility consistency. The reviewer also checked the accepted caller method and profile, and runtime method section 6, without reopening their prior passes.

Before execution, these four immutable P inputs matched every recorded byte count, SHA-256, and Git blob pin:

| Input | Bytes | SHA-256 |
| --- | ---: | --- |
| `invocation_data_v1.py` | 13,153 | `3b7801e6409e86969f5b31048889ff75d76fd6b738cdcb892cea9432a460d8e9` |
| `test_invocation_data_v1.py` | 46,960 | `c7ac8cc32de41dd37b75a9f43d3d33be379356b1e9e64747d82103b0c53eb145` |
| Submitted `DESIGN.md` | 15,761 | `ce05b0157b4ac99664083ae9263e040cb8ebef6436777ed6381c170eb419f5fe` |
| Unchanged public `P01ReconcileV1/LAUNCH_SPEC.json` | 54,191 | `fa57315150a7165b79d3773df0f16ec3c0b73d12c6887ec3b9e5a8be0a55e076` |

All four pins were also verified at H. They were checked again after the replay and the independent probes. The old R05 reader was read solely for opaque byte-pin verification: 156,028 bytes, SHA-256 `921d61a49f3a9636d0d46e70760e0e130b865982a399401aa009620778f30ba8`, Git blob `fd28e4eacd3aa8548786c9594b7b34e2bb729265`. It was never imported or executed, and its whole-source review was not reopened.

Independent data-only calculation confirmed the literal's 51,953-byte length and SHA-256 `bc3aae9dd09389f7eb3a151a98c7903dce9d4076ffd15eb19aaed18912bf3ddc`, and the canonical argv's 52,168-byte length and SHA-256 `7250ef9c11a1afe36042e5f474d757fba9a14565c8e109838571ecc49e69bde2`. The literal remained inert data throughout.

Evidence: [SOURCE_IDENTITY_VERIFICATION.json](SOURCE_IDENTITY_VERIFICATION.json), [PRESERVATION_CHECKS.json](PRESERVATION_CHECKS.json), [RETRIEVED_EVIDENCE_INDEX.json](RETRIEVED_EVIDENCE_INDEX.json), and [SOURCE_AUDIT.json](SOURCE_AUDIT.json).

## 3. Source assessment

### 3.1 Strict parsing, types, and finite bounds

In the [reviewed module](https://github.com/night-outlook/hybridclr_demo/blob/8894cb8c464bc8629671d227c789f9fd0d227460/Tools/AssemblyShadow/R03IR/D5Local/P01InvocationDataV1/invocation_data_v1.py), lines 315–353 implement the documented refusal order. Exact built-in argument types are required before length, iteration, equality, or decoding can invoke input behavior. The declaration and stdin byte ceilings precede parsing; the external digest must be an exact lowercase ASCII hexadecimal string; stdin must be strict UTF-8.

Lines 141–234 enforce pre-decoding container depth eight, duplicate decoded-key rejection, strict JSON/UTF-8/BOM handling, refusal of float and non-finite tokens, and an eleven-character integer-token limit before conversion. The iterative decoded walk counts keys as well as values/containers, enforces 1,024 nodes, and checks every key/string against the 65,536 UTF-8-byte ceiling. Lone surrogates refuse. Remaining JSON grammar, including trailing material and invalid controls, is checked by the strict decoder. These are the documented pre- and post-decoding limits; the review does not promote them to a hard external execution-time or memory-preemption guarantee.

Lines 237–260 require exact object keys, exact scalar types, and ordered arrays. Boolean/integer aliases cannot satisfy each other. No coercion, normalization, extension-field acceptance, or omitted-field default was found.

### 3.2 Exact launch and separate input

Lines 263–297 check exact launch keys, cwd `/`, the three-entry replacement environment, `Replace`, `DirectArgv`, and `shell=false`. The argv must be a seven-element list of strings, with all six nonliteral arguments in the exact positions. The literal length/hash and the specified canonical argv encoding, trailing newline, length, and hash are all checked. There is no shell reconstruction or literal decoding, compilation, decompression, or dispatch.

Lines 300–312 bind the embedded stdin length to the separate actual bytes, the embedded digest to the separately supplied expected digest, and the computed digest of the actual bytes to that same expected digest. Matching embedded values cannot override a different external expectation. The separate expected digest remains an input assumption; the comparator does not authenticate its issuer or approve anchor semantics. Empty, NUL-containing, and arbitrary valid synthetic UTF-8 inputs can be consistent under this intentionally narrow contract.

### 3.3 Fixed caller-policy declaration

The complete policy at lines 50–108 matches DESIGN. Its stdin fields, limits, and expected normal reader result also match the preserved accepted qualification profile. The final comparison at lines 352–353 requires exact types, keys, values, and array order across the policy.

This preserves the creation-inclusive 300-second declared total budget, first-invalidation cleanup with at most 10 additional seconds split 5+5, no borrowing or reset, permanent invalidation, owned-target requirements, distinct actual exit/signal/wait/reap declarations, concurrent separate streams, private separate receipt, no retry, and `VerifiedSelectedRecords / Partial / 2` with `WholeR04WrapperDigestNotRecorded`. Tighter numeric declarations intentionally refuse under this exact-format contract. No clock, delivery, capture, supervision, or receipt observation is performed by accepting these declarations.

### 3.4 Fixed results, false authority, and pure operation

The envelope constructor at lines 119–133 creates a fresh dictionary with exactly the eleven documented keys. Every result has `claim=SuppliedDataOnly`, `providerAdapter=Unavailable`, all four authority flags false, `production=CLOSED_NO_LOCAL_EXECUTION`, and `counts=null`. No input, computed digest, exception content, or dispatch request is returned. Mutating one returned envelope cannot alter later results.

Lines 357–375 map interruptions and other unexpected comparison failures to the fixed refusal vocabulary. The tests and reviewer probes checked the full result shape, exact value types, silence, and the 2,048-byte canonical serialization ceiling. All sixteen refusal categories were exercised by the independent probes; the unavailable-status result was also checked.

AST and manual review found only `hashlib` and `json` imports and the two declared public functions. The module has no CLI, top-level entry-point condition, acquisition, filesystem/process/clock/environment/network operation, provider adapter implementation, output/receipt adjudicator, or private-anchor parser. This purity assessment applies to the reviewed module's behavior, not to the source host as an admitted Mac runtime.

## 4. Regression independence and test evidence

### Submitted expectations

The [submitted test source](https://github.com/night-outlook/hybridclr_demo/blob/8894cb8c464bc8629671d227c789f9fd0d227460/Tools/AssemblyShadow/R03IR/D5Local/P01InvocationDataV1/test_invocation_data_v1.py) independently writes its reader bindings, caller contract, synthetic expected digests, and result envelope. It accesses the validator's public APIs; no private implementation constant or helper supplies the semantic oracle. Fixture byte count, SHA-256, and Git blob are checked before JSON parsing or argv extraction. AST extraction confirmed that the test's policy matches DESIGN and the implementation without importing either as the test's oracle.

The suite contains 62 distinct test methods and 62 distinct normalized bodies. The published registry exactly matches their source order. Coverage includes strict parser boundaries, each fixed policy leaf, boolean/integer distinctions, missing/unknown keys, actual literal changes, argv/environment/cwd differences, external-versus-embedded stdin disagreement, fixed failure/interruption handling, privacy, and independent returned envelopes. The caller-policy traversal covers all 49 scalar leaves, including the six ordered `includes` elements.

### Retained Primary evidence

Both retained streams match their recorded byte counts, SHA-256 values, and Git blob IDs. Every one of the 62 source methods appears exactly once as `ok` in Primary's stderr, followed by the 62-test summary and `OK`. The recorded before/after source pins also match.

The submitted capture utility was inspected, not executed. Its successful path is consistent with the recorded command, separate byte pipes, normal return, count, and preservation checks. Its provenance/authorship annotations are retained assertions; they are not self-authenticating process observations. Its documented original directory layout is not a portable replay entry point. Neither limitation conflicts with the retained successful result or with this review's fresh replay.

### Fresh independent replay

After SOURCE_IDENTITY verification, the reviewer ran the authorized command:

```text
python -I -B -m unittest discover -s Tools/AssemblyShadow/R03IR/D5Local/P01InvocationDataV1 -p test_invocation_data_v1.py -v
```

The actual executable was `/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python`, Linux x86_64 CPython 3.12.16. The process used the minimal immutable-source materialization as cwd, closed stdin, separate byte pipes, and a 60-second source-host limit. It returned normally with exit 0, no signal, no timeout, and complete capture after direct-child reap.

| Evidence | Independent result |
| --- | --- |
| Unit methods | 62 passed; zero failures, errors, or skips |
| Verbose method inventory | Exact match to all 62 source methods, each once |
| Stdout | 0 bytes; SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| Stderr | 10,463 bytes; SHA-256 `fa8a52692894202c8116ae160c5cc5e6b5fa6ad6c720f8863f2aca736af23d4d` |
| Source/contract/fixture after replay | All four byte/hash/blob pins unchanged |
| Grammar check | Both Python files parse with Python 3.9 grammar |

The grammar check is not Python 3.9 runtime execution. No multi-version matrix, Mac execution, actual R05 caller qualification, or real process-timeout behavior is claimed. Unit progress on stderr is test output, not R05 output subject to its stderr-admission rule.

Raw streams and complete command/process/source metadata are retained in [REPLAY_RESULT.json](REPLAY_RESULT.json), [replay.stdout.txt](replay.stdout.txt), and [replay.stderr.txt](replay.stderr.txt).

### Independent counterexamples

The additional probe program constructed its positive declaration directly from DESIGN's JSON plus the independently pinned public launch literal. It used neither the submitted test factory nor private implementation constants. It cross-checked the accepted caller profile and verified source pins before importing the comparator.

All **38 named cases passed**. They cover the isolated boolean length cases below, valid empty/NUL controls, external/embedded/actual stdin disagreement, hostile subclasses, byte and decoded-structure boundaries, escaped duplicate keys, floats, Unicode, same-length literal modification, cwd/environment changes, cleanup/invalidity/wait declaration changes, tighter budgets, exit-zero substitution, fixed internal failure/interruption results, and envelope independence. The probe process returned exit 0; its detailed expected/observed cases are in [PROBE_RESULT.json](PROBE_RESULT.json). Separate raw probe-process streams were not archived; the source, result JSON, and tool-observed exit are retained. The suite's separate complete raw streams are the process-capture evidence above.

The archived [SOURCE_HOST_REPLAY_UTILITY.py](SOURCE_HOST_REPLAY_UTILITY.py) and [REVIEWER_PROBES.py](REVIEWER_PROBES.py) are the exact source-host utilities used. Their sibling-layout assumptions are recorded in INDEPENDENT_EVIDENCE.json. They are review evidence, not Local callers or authorized Mac entry points.

## 5. Findings and nonblocking observation

**Material findings: none. Required source corrections: none.**

**N-01 — optional regression improvement: isolate stdin boolean length aliases.** Submitted test lines 817–825 try `false` and `true` against the default three-byte input. Those cases do not isolate ordinary equality's zero/one aliasing because neither boolean equals three. Two more precise otherwise-valid cases are:

| Case | Expected and independently observed result |
| --- | --- |
| Empty bytes, correct empty digest, embedded `byteLength=false` | `Refused / StdinBindingMismatch` |
| One NUL byte, correct digest, embedded `byteLength=true` | `Refused / StdinBindingMismatch` |

The current implementation rejects both through exact type identity in `_matches_exact`; the corresponding valid inputs succeed. Reviewer cases `empty_length_false_refuses` and `one_byte_length_true_refuses` demonstrate that behavior. This is a coverage refinement for future test maintenance, not an implementation defect or a condition on this pass. The reviewer did not modify the submitted tests.

The literal and canonical argv pins are intentionally overlapping checks. Source inspection confirms both; ordinary mutation tests do not establish that every redundant check is independently indispensable. No stronger mutation-coverage claim is made.

## 6. Preservation and unchanged gates

Nineteen pre-existing reviewed input paths were independently matched to their immutable H Git blob IDs and byte sizes. Complete B→P and P→H deltas establish their preservation. The two entry-point modifications preserve complete incoming suffixes: 2,078 new bytes for README and 7,033 for WEB_TO_LOCAL. The entire Tools tree and every other root subtree outside Docs are unchanged from P to H.

The accepted R05 source pass at `b03c3bad8f87c864298b6593f036578da3ed36e7`, accepted runtime/caller method pass at `b27158cc414092432cca149c06ea98c8178da33c`, and runtime-plan source pass at `49f277a318521cc6d6d403f7fce2ade3c959b961` remain in force. INV-05 and OUT-01 dispositions are preserved. Existing objects, previous evidence, package/native/build identities, and both Local-owned records are unchanged. In particular, LOCAL_VALIDATION retains blob `152930a2e75d6db8a5cb84285ac315056caa610e`, and RETURN_TO_WEB retains blob `c071b44c9fd6429fafa3bb4707c0a0a5837bdc4a`.

The already-reported same-session objects and all five private prior anchors remain established within Local's carried evidence limits. No underlying private values were read, reauthenticated, disclosed, reset to unknown, or recollected. Only the separate prior index byte length may remain null; the admission and approval byte lengths remain established by the prior report.

PE-01 authenticated actual facility contracts, PE-02 authenticated finite installation/selection/dependency profile, and PE-03 exact-caller supervision/capture/retention evidence remain open. The existing private index ceiling remains 16,384 ASCII bytes with six existing-record references total. Completed Stage 1 discovery is not repeated. All 25 actual RA/CQ rows remain open: 20 Unknown and five Unsupported only by the unchanged R04 recipe (CQ-03/05/06/09/10). Other facility APIs remain Unknown. This review closes zero actual qualification rows.

CandidateBound remains false; actual runtime admission and caller qualification remain NotEstablished; reader decision remains NotReady. Executable admission remains Pending and approvedEnvelopeGitBlob remains null. Local execution/validation remain NotAuthorized. R03Accepted, H2Passed, and ReadyForHumanReviewGate remain false. Native/Unity/Player remain NotRun; all 18 real Player cells remain NoCoverage.

No Mac operation, reader/literal execution, provider outreach, checkout synchronization, existing-object cleanup, or Local publication occurred or is authorized by this verdict.

## 7. Publication and return

The Connector blob/tree/commit/ref publication path was verified on disposable branch `codex/ir-invocation-data-r01-smoke-20261208-47b2e548`. Its created commit `a894917ea3edb78699e489fbd394ee826a2499f1` was read back from that exact branch. It contains one harmless smoke file on its own branch; it is not acceptance evidence and is not included in the feature-branch review delta. The branch remains intact because no delete-ref capability is exposed. The three other repositories received no writes.

This publication adds only the twelve files listed in INDEPENDENT_EVIDENCE.json under the requested fresh independent-review directory. It does not alter any incoming source, evidence, README, handoff, or Local-owned record. Final commit/tree/path and four-repository feature-head readbacks are performed before the external handoff.

**Return to Primary Implementation.** Accept this bounded source verdict and retain the existing PE-01/02/03 dependency. No new Local assignment, provider contact, or generic Stage 1 discovery follows. The independent review stops here.
