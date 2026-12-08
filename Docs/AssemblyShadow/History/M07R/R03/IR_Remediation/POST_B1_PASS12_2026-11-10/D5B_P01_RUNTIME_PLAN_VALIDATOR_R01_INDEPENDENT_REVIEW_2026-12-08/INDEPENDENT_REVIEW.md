# Independent review — D5B-P01-RUNTIME-PLAN-VALIDATOR-R01

**Verdict: PassRuntimePlanValidatorSourceOnly.** No material defect was identified in the new pure runtime-profile/read-plan validator, its focused regressions or the exact-source evidence reviewed here. No Primary source correction is requested by this review.

Review date: **2026-12-08, America/Los_Angeles**. This verdict covers supplied-declaration validation only. Candidate binding remains **BindingBlocked**; the provider adapter remains **Unavailable**. Actual runtime admission and caller qualification remain **NotEstablished**, and the reader decision remains **NotReady**. **CLOSED_NO_LOCAL_EXECUTION** remains in force. This source pass closes zero actual RA/CQ requirements and authorizes no following Local action.

## 1. Exact reviewed identities and authoritative evidence

Repository: `night-outlook/hybridclr_demo`. Branch: `codex/assembly-shadow-r01b-h1`. Repository access and publication use GitHub Connector. The recorded `/Users/ah/...` paths are reference identities only; no Mac checkout, object, runtime or filesystem state was inspected.

| Role | Commit | Tree | Sole parent |
| --- | --- | --- | --- |
| Incoming B | `7e34273f69775ccf162a055b99e0c73e8fdc4ad3` | `a36fd35fe36a0d71058114db5da2192b7f2b7b58` | `836b172902ac703d3f85cd8d8a758ce2f2dfcaba` |
| Reviewed source P | `b9296a3866ab42afdde55047d1f64278866dc161` | `2dabc16de58a756d0fb56c56d220a8813b31af3d` | B |
| Reviewed evidence H | `041c8d38be2714fbe9273f8e37a02827730dedc7` | `7e72f29f574bedf484f1d5eb63bd60a69a04fe3d` | P |

The reviewed implementation is [runtime_plan_v1.py at P](https://github.com/night-outlook/hybridclr_demo/blob/b9296a3866ab42afdde55047d1f64278866dc161/Tools/AssemblyShadow/R03IR/D5Local/P01RuntimePlanV1/runtime_plan_v1.py), with its [test_runtime_plan_v1.py](https://github.com/night-outlook/hybridclr_demo/blob/b9296a3866ab42afdde55047d1f64278866dc161/Tools/AssemblyShadow/R03IR/D5Local/P01RuntimePlanV1/test_runtime_plan_v1.py). The [Primary packet at H](https://github.com/night-outlook/hybridclr_demo/tree/041c8d38be2714fbe9273f8e37a02827730dedc7/Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_RUNTIME_PLAN_VALIDATOR_R01_2026-12-08) supplies the design, review request, scope, identity, regression, preservation and publication records.

README.md and WEB_TO_LOCAL.md at H were read first, followed by the review request and packet. The 20 incoming references named by SOURCE_INPUTS.json were acquired at B and checked against original bytes, SHA-256 and Git blob identities. They include the accepted runtime/caller methods, qualification profile and cases, prior independent method review, Stage 1 binding record, BindingBlocked disposition and provider-evidence proposal, unchanged reader/launch, and the four canonical handoff records. Prior recorded facts were not reconstructed from chat.

### Complete deltas and original-byte proof

The source delta B → P consists of exactly **three additions**: the new module, its test file and the packet's DESIGN.md. It contains no modification or deletion. The evidence delta P → H consists of exactly **17 paths**: **15 packet additions**, plus prepend-only changes to README.md and WEB_TO_LOCAL.md. It contains no source change or deletion.

These conclusions do not rely only on the compare API's file listing. The review acquired **42 complete nonrecursive Git tree objects**, independently reconstructed and matched all 42 Git tree IDs, traversed changed tree branches to obtain both complete deltas, and resolved **81 full repository paths** across B, P and H. The tree-derived deltas agree with the Connector comparisons and PUBLICATION_CONTRACT.json. Unchanged subtree IDs account for every path outside the explicit deltas. See [GIT_TREE_EVIDENCE.json](GIT_TREE_EVIDENCE.json), [GIT_PROVENANCE.json](GIT_PROVENANCE.json) and [SOURCE_HOST_STATIC.json](SOURCE_HOST_STATIC.json).

| Source original | Bytes | SHA-256 | Git blob |
| --- | ---: | --- | --- |
| runtime_plan_v1.py | 23,528 | `7debe43437098df97fb9b4bee5f8d7cad136090bae34931e1e2ade02dd0ce0b5` | `bad94c52144ca0f1cbbc04966141ae56488d0c08` |
| test_runtime_plan_v1.py | 72,962 | `c3e6d5c207f17eee320cdf92983f3c82f154231f1ee67491a286664cc6618775` | `6f7aaaeed4eea587f07e70137a3b4412bb58909c` |
| DESIGN.md | 17,379 | `0fa6564602cb9f9125a0feb2f7b3f79a788048e2330e52b4ae965d327e70f3a6` | `a616f1b3694492a42037e48715c20b4c6e407b75` |

All **20 source/evidence-publication originals** and all **20 incoming reference originals** matched their immutable pins. They represent **38 distinct repository paths**, because the two canonical prefix paths occur at both revisions. All fetched copies still match those identities after review. Both source-host execution records identify the same three source files and matching before/after pins. These counts describe repository copies and source-host evidence, not physical Mac inputs. The complete per-file inventory is [RETRIEVED_ORIGINAL_PINS.json](RETRIEVED_ORIGINAL_PINS.json).

## 2. Review dispositions

| Review area | Disposition | Material result |
| --- | --- | --- |
| Pure API, fixed gates and redacted output | Pass, source only | Both public APIs return bounded fixed envelopes and confer no authority. |
| Parser and structural bounds | Pass, source only | Exact types, byte/depth limits, duplicate handling, Unicode rules and schema ceilings enforce the declared finite input contract. |
| Profile, reader, provider and installation binding | Pass, supplied declarations only | Exact-byte external profile pin and the four unchanged reader/launch digests are enforced; provider/installation declarations must match exactly. |
| Declared graph and representations | Pass, supplied declarations only | Closed/reachable bounded graph, required roles/import seeds, object coverage and all six representation rules agree with DESIGN.md. |
| Paths, ancestors and absences | Pass, lexical declarations only | Exact parent-prefix closure and shared uniqueness reject inconsistent declared paths without observing a filesystem. |
| Exact operations and budgets | Pass, arithmetic only | One canonical sequence, one probe per File and exact integer accounting; no runtime I/O or clock guarantee is inferred. |
| Regressions and retained/fresh evidence | Pass, source-host only | 101 distinct methods reconcile across source, manifest and both complete logs; the fresh authorized replay passed all 101. |
| Preservation and ownership | Pass | Existing source/evidence and Local-owned records remain preserved; this publication adds review files only. |

### Pure API, parser and output

The only public functions are `validate_candidate_plan(profile_bytes, plan_bytes, expected_profile_sha256)` and `provider_adapter_status()`. Direct imports are exactly `hashlib`, `json` and `re`. Inspection found no CLI entrypoint, input-directed import/evaluation, filesystem/process/environment/network/clock operation or stdout/stderr write in the module. The provider status API accepts no injected provider or mock and unconditionally returns Unavailable. Source evidence: imports at lines 9–11, result construction at 86–109, and public APIs at 582–612.

Both payloads require exact `bytes`, and the separate expected profile digest requires exact `str` and lowercase 64-hex syntax before comparison. Input subclasses cannot supply custom decoding or equality through this interface. The exact original profile bytes are hashed against the separately supplied pin before JSON parsing. A matching digest inside the plan cannot override a stale external pin.

Each input is at most 131,072 bytes. Strict UTF-8 decoding, BOM rejection and a quote/escape-aware nesting scan enforce the 24-level limit before JSON parsing. Decoded object pairs reject duplicate keys, including escaped aliases. Integer tokens are limited before conversion; nonfinite constants and float overflow are refused. The decoded tree counts keys, values and containers against 16,384 nodes, requires every string/key to encode as UTF-8, and bounds each at 2,048 bytes. Exact schemas and exact `int` checks reject missing/extra keys and bool/float numeric substitutions. The initial byte and depth limits bound work before the later node/string checks. See source lines 112–259 and [parser_api_review.md](parser_api_review.md).

Every normal return is a fresh 11-key envelope. Its claim remains SuppliedDeclarationsOnly, the adapter remains Unavailable, and `candidateBound`, `runtimeAdmitted`, `callerQualified` and `readerInvocationAuthorized` remain false. Refusal and unavailable counts are null; successful counts are bounded derived integers. Fixed reasons replace input values and ordinary exception messages. Canonical ASCII serialization is checked against 2,048 bytes, with a fixed fallback. The contract does not promise a result after asynchronous cancellation, arbitrary interpreter failure, inability to allocate the result, or caller mutation of module internals; this review adds no such promise and does not reopen R05 terminal behavior.

### Exact bindings, graph and representation coverage

The four `_READER_BINDING` constants were extracted as AST literals and independently compared with retained R05 bytes. The old reader and launch were hashed as data; the literal argument was UTF-8 encoded as stored, and the seven-element argv was canonically JSON encoded with a final LF. The launch JSON was parsed only as inert data; its embedded reader payload was not decoded, compiled or executed, and the old reader/launch was not executed.

| Binding | Independently matched SHA-256 |
| --- | --- |
| R05 standalone source | `921d61a49f3a9636d0d46e70760e0e130b865982a399401aa009620778f30ba8` |
| R05 LAUNCH_SPEC.json | `fa57315150a7165b79d3773df0f16ec3c0b73d12c6887ec3b9e5a8be0a55e076` |
| Literal argv[5] | `bc3aae9dd09389f7eb3a151a98c7903dce9d4076ffd15eb19aaed18912bf3ddc` |
| Canonical complete argv | `7250ef9c11a1afe36042e5f474d757fba9a14565c8e109838571ecc49e69bde2` |

Validated provider and installation fields are exact bounded strings/digests, and plan bindings must equal the complete validated profile declarations. This checks equality and format; it does not authenticate a supplier, review, inventory, selection or current installation.

The declared graph allows at most 256 components, 256 roots and 4,096 dependency edges. It enforces unique component IDs and PythonModule names, required Launcher/Interpreter/Startup roles, the twelve fixed import seeds and required coverage tags. Every edge and root resolves, every component is reachable from declared roots, and every object is referenced. Iterative traversal expands each component once, including cycles. Multiple roots and declared supersets are allowed by the design. They do not prove that undeclared real dependencies are absent.

All six forms follow the declared File/Container rules. Source and Bytecode use Files with null container/member. ArchiveMember uses an Archive Container; BuiltIn and Frozen use an Image Container. Container ID equals object ID and member names follow the bounded relative grammar. NativeImage uses a positive-length File or an Image Container, while the Launcher specifically requires a NativeImage File at `/usr/bin/python3`. Logical roles may explicitly share one object. Distinct Container locators and shared record IDs are checked, and equal digests do not collapse distinct File objects. Python import names have their own bounded dotted-name grammar. See source lines 237–259, 297–455 and [graph_plan_review.md](graph_plan_review.md).

### Paths, exact operations and budgets

File, ancestor and absence declarations share exact-string uniqueness checks. Absolute paths enforce a 1,024-byte bound, reject control characters, backslashes, empty/dot/dotdot segments, and allow `/` only as an ancestor. Container member names enforce the separate 512-byte relative grammar. These are lexical checks: case, Unicode normalization, symlinks, physical identity and provider resolution are not observed or normalized.

The declared ancestors must equal the complete set of parent prefixes required by every File and absence. This rejects missing and extra ancestors. A File or absent leaf used as another leaf's parent cannot both satisfy closure and avoid shared path conflicts. Ancestor plus absence records are bounded to 1,024. No exploratory or recursive filesystem discovery follows from these declarations. Source: lines 262–362 and 498–507.

There is exactly one accepted operation sequence: ancestors by depth/path, objects by ID, then absences by path. Each record must have exact keys, kind, target and integer limits. Each File requires `expectedBytes + 1`; every distinct File retains its own overflow probe even if hashes match. Container verification has zero **explicit File acquisition bytes** in this format. It does not establish zero provider-internal I/O. Missing, reordered, repeated, retry, fallback and discovery operations fail full sequence equality. Source: lines 467–524.

Exact integer arithmetic derives operation, metadata and File acquisition totals. Declared budgets must meet those requirements and stay within the format ceilings: 256 objects, 2,048 operations, 65,536 metadata operations, 1 GiB per acquisition including the probe, and 4 GiB aggregate File acquisition. Chunk size is positive, at most 1 MiB and no larger than the per-object budget. Total time is 1–600 seconds, cleanup 1–30 seconds and no larger than total; private-result size is 2,048–65,536 bytes. These are checked declarations, not implemented clocks, acquisition feasibility or supervision guarantees. Source: lines 527–579.

## 3. Independent counterexample assessment

No material counterexample to the declared pure contract was found. The following are inert source traces reconciled with existing focused tests, not extra executed probes or Local observations. Detailed traces and exact positions are retained in the parser and graph subreviews.

| Counterexample considered | Source-derived disposition |
| --- | --- |
| Hostile bytes/string subclass attempts to override decoding or pin comparison. | Exact public types refuse it before invoking subclass behavior. |
| Profile whitespace changes; the plan embeds the new digest, but the external expected pin is unchanged. | ProfilePinMismatch; semantic JSON equivalence does not replace exact-byte binding. |
| Two escaped spellings decode to the same object key. | JsonDuplicateKey, including nested objects. |
| Bool or float equals the intended integer numerically. | Exact-int checks refuse the substitution before operation equality or budget accounting. |
| A graph cycle attempts repeated traversal; an unreachable component or unresolved edge is declared. | Visited-node traversal bounds the cycle; unresolved or unreachable declarations are refused. |
| `/a` is a File or absent leaf while `/a/b` is another declared leaf. | Parent closure requires `/a` as an ancestor, which conflicts with shared path uniqueness; omitting it also fails closure. |
| A retry, larger overflow probe or extra discovery operation preserves the same broad budget. | PlanOperationMismatch because the complete canonical sequence must match. |
| Two distinct Files have the same digest and a budget counts only one read or omits a probe. | Both acquisitions remain in the derived totals; the under-budget plan is refused. |
| Fabricated but internally consistent provider/profile data omits an undeclared real dependency. | Structural success is permitted, with all authority flags false and the adapter Unavailable. Actual authenticity/completeness remains unproved. |
| Real Container verification requires additional I/O or a supervisor cannot enforce the time bound. | The pure result makes neither operational claim. Actual qualification remains open. |

## 4. Regression independence and exact-source replay

The principal fixture and expected plan are literal test data. Expected result keys, bindings, reasons and counts are written independently of implementation-private derivation helpers. Inert extraction confirms **6 objects, 16 components and 14 operations**. Four File acquisitions total **16 + 16 + 8 + 32 = 72 bytes**, including four probes. Metadata totals **21 ancestors + 27 objects + 17 absences = 65**. The fixture includes all six forms, shared roles, separate equal-digest Files, Image/Archive Containers and unsorted declarations.

The test AST accesses only the subject's two public APIs and `subject.json`. The single mock replaces `json.loads` with a sentinel to verify it is not called after a pre-parse size/depth refusal. It does not fabricate successful validation. Boundary controls cover positive maxima and nearby refusals, including exact 1 GiB per acquisition and 4 GiB aggregate accounting. Cases with multiple applicable limits assert refusal without falsely claiming an isolated rejection order. See [tests_evidence_review.md](tests_evidence_review.md) and [tests_evidence_audit.json](tests_evidence_audit.json).

| Test class | Distinct methods |
| --- | ---: |
| PublicContractTests | 9 |
| ParsingTests | 15 |
| BindingAndSchemaTests | 12 |
| GraphAndRepresentationTests | 27 |
| PathDeclarationTests | 10 |
| OperationTests | 7 |
| BudgetAndNumericTests | 15 |
| SchemaCeilingTests | 6 |
| **Total** | **101** |

There are **101 distinct class-qualified methods**, agreeing exactly across the AST, Primary manifest, retained raw log and fresh independent raw log. There are **100 distinct normalized method bodies**: two baseline-positive methods both call `self.assert_success(self.submit())`. This is a count distinction, not a defect in the stated 101 executions. Subtests are not additional methods.

The coordinating review performed the single authorized fresh execution on immutable-source copies:

```text
python -I -B -m unittest discover -s Tools/AssemblyShadow/R03IR/D5Local/P01RuntimePlanV1 -p test_runtime_plan_v1.py -v
```

The resolved executable, actual argv, source-host cwd, complete method rows and before/after pins are in [SOURCE_HOST_EXECUTION.json](SOURCE_HOST_EXECUTION.json). The host was **Linux x86_64, CPython 3.12.16**. stdin was DEVNULL; the source-host environment was inherited; separate byte pipes captured both streams under a 60-second source-host timeout. The process exited normally with **exit 0**, no signal or timeout, direct child reaped and complete untruncated capture. **101 passed; zero failures, errors or skips.** The three source files were unchanged before/after. No other project suite or probe was executed in this review.

| Stream | Primary retained bytes / SHA-256 | Independent fresh bytes / SHA-256 |
| --- | --- | --- |
| stdout | 0 / `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0 / `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| stderr | 16,638 / `095792f1c475292588a8a8de72a94536b6b62f228e2fab0d646c1b74fb3338e5` | 16,638 / `e175279592d86b77b8926b6ebd17659c8543ca72bbfaae0376b9c97edd4f62a7` |

The raw stderr streams differ only in unittest's elapsed line: **0.798s retained**, **0.772s fresh**. Fresh whole-process elapsed time was 0.9725335580001229 seconds; Primary recorded 1.0016995710002448 seconds. Suite and whole-process durations describe different intervals. Primary's historical exit/capture facts remain its recorded evidence; the independent process observation is separately retained here. Unittest progress on stderr is expected and is not reader output or an R05 stderr-admission result.

Both exact Python files also passed **Python 3.9 grammar parsing**. No Python 3.9 runtime execution or broader interpreter-version matrix is claimed. Source-host CPython execution establishes no installed Mac runtime or outer-caller qualification. The three delegated subreviews performed inert source/AST/hash/log analysis only; their work does not add further test executions.

## 5. Preservation and publication boundary

README.md at B/P contains 515,425 bytes and remains the exact suffix of H's 519,536 bytes; the prefix is 4,111 bytes. WEB_TO_LOCAL.md at B/P contains 621,987 bytes and remains the exact suffix of H's 630,682 bytes; the prefix is 8,695 bytes. Original, prefix and combined byte/SHA/blob checks all matched the publication record.

| Local-owned record | Unchanged bytes | Unchanged Git blob at B/P/H |
| --- | ---: | --- |
| Handoff/LOCAL_VALIDATION.md | 1,328,869 | `152930a2e75d6db8a5cb84285ac315056caa610e` |
| Handoff/RETURN_TO_WEB.md | 731,751 | `c071b44c9fd6429fafa3bb4707c0a0a5837bdc4a` |

The full byte/hash proof is [CANONICAL_PRESERVATION.json](CANONICAL_PRESERVATION.json). Complete tree deltas preserve all prior implementation, tests, evidence and accepted method objects beyond the new additions and two explicit prefixes. This review adds files only under its fresh independent-review directory. It does not prefix a canonical document, modify an implementation, overwrite prior evidence, or edit either Local-owned record.

The four branch heads were freshly checked through Connector at acquisition and again before publication. Demo matched H; hybridclr matched `c3c232023724cbad565b85e9b2c3beea8ce2789a`; hybridclr_unity matched `948c0e3b4f8891481301770115e8ba4945eea6de`; il2cpp_plus matched `1268dd417ffe9090fcd9ea2d49542c97ed3cccb3`. See [REMOTE_STATE_BEFORE_PUBLICATION.json](REMOTE_STATE_BEFORE_PUBLICATION.json).

This report deliberately contains no self-commit hash. Its authoritative identity is its containing immutable Git commit, returned after publication. [PUBLICATION_CONTRACT.json](PUBLICATION_CONTRACT.json) lists the exact review additions, requires sole parent H and a non-forced expected-H branch update, and requires post-publication byte/blob/delta and four-head readback. That final readback is reported externally after it occurs, avoiding a self-referential receipt or a prepublication claim of later success.

## 6. Remaining assumptions and return to Primary

The **R05 PassPreservedRecordReaderSourceOnly** at `b03c3bad8f87c864298b6593f036578da3ed36e7` remains preserved: INV-05 closed, OUT-01 preserved within its accepted boundary. The generic method **PassRuntimeCallerQualificationDesignOnly** at `b27158cc414092432cca149c06ea98c8178da33c` remains preserved. Neither is reopened by this new implementation review.

The established Local report still supplies source/launch agreement, same-session existing-object facts and all five mandatory private prior anchors. This review neither reacquired nor published their values. Only the separate prior index byte length may remain unavailable/null; the other anchor obligations are not weakened. **WholeR04WrapperDigestNotRecorded** remains an explicit historical gap; selected-record verification may coexist with Partial.

The remaining material dependencies are unchanged:

- **PE-01:** authenticated identities, contracts, independent review/evaluator closure and current applicability of the actual facilities.
- **PE-02:** an authenticated finite profile of the exact installed build, selection, startup/import/native dependency closure, representations and observation capabilities.
- **PE-03:** actual outer-caller API and exact launch/input transport, separate complete stream capture, normal exit versus signal, ownership/reap, process-creation and 300+10 deadline behavior, permanent invalidity, cleanup and private retention evidence.

All **25 actual qualification requirements remain open**: **20 Unknown**, and **5 Unsupported only for the unchanged historical R04 recipe** (CQ-03, CQ-05, CQ-06, CQ-09 and CQ-10). The underlying facilities' other possible APIs are not proved unsupported. No provider adapter, actual candidate profile, runtime observer, new caller or executable admission is supplied by this increment. No source-host result is promoted to those evidence levels.

Primary's next dependency is the existing bounded provider-evidence proposal and assessment of the specific missing artifacts when supplied through an admitted channel. The completed Stage 1 Local-discovery questionnaire should not be repeated as if its result were missing. This review assigns no provider outreach, Mac observation, diagnostic, fixture, reader/selfcheck invocation, private-anchor read, deployment, synchronization, cleanup or Local publication.

**Return to Primary with PassRuntimePlanValidatorSourceOnly and no material source correction request. Stop at this review verdict.** D5BLocalExecution and D5LocalValidation remain NotAuthorized; approvedEnvelopeGitBlob remains null; independentlyReviewedExecutableAdmission remains Pending; R03Accepted, H2Passed and ReadyForHumanReviewGate remain false. Native/Unity/Player remain NotRun and all 18 real Player cells remain NoCoverage.
