# Runtime plan validator R01 — implementation and exact-source evidence

**Current state: source implementation complete; independent review pending.** Request **D5B-P01-RUNTIME-PLAN-VALIDATOR-R01**. The accepted runtime-admission method explicitly permits this pure implementation in section 6. Current candidate binding still remains **BindingBlocked** and production remains **CLOSED_NO_LOCAL_EXECUTION**.

## What changed and why

Primary can implement deterministic checks while the actual provider artifacts remain unavailable. The new `runtime_plan_v1.py` library takes two bounded JSON byte strings and a separately supplied expected profile SHA-256. It checks exact input types and keys, raw-byte identity, the fixed R05 source/launch binding, declared provider/installation agreement, graph references and coverage, supported representations, lexical path consistency, one exact canonical operation sequence, and explicit numeric bounds.

`validate_candidate_plan` returns `StructurallyConsistentPlan` or a fixed-code `Refused` result. `provider_adapter_status` always returns `Unavailable`. Every result retains claim `SuppliedDeclarationsOnly`, candidateBound/runtimeAdmitted/callerQualified/readerInvocationAuthorized false, and CLOSED_NO_LOCAL_EXECUTION. Neither function observes a locator, resolves an import, starts a process, reads an environment or clock, contacts a provider, or emits output. The module imports only hashlib, json and re and has no executable entrypoint. Normal standard-library import behavior of the source-host test interpreter is outside that pure-call claim.

The format represents File acquisitions and abstract Container verification, with Source, Bytecode, ArchiveMember, BuiltIn, Frozen and NativeImage forms. Every file contributes expectedBytes plus one overflow probe, including distinct objects sharing a digest. Container byteLimit zero means zero **explicit file-acquisition bytes in this plan**, not zero provider-internal I/O. Provider-internal work and evaluator dependencies remain obligations of PE-01/PE-02.

PythonModule names use bounded ASCII dotted import names, including leading underscores. Opaque record IDs and other role names retain their separate grammar. Cyclic declared dependencies terminate under a bounded visited set. Ancestor records must be exactly the parent-prefix closure of File and absent paths; all operations and their order must match the derived declarations. Time fields are numeric requirements only; the library neither measures nor enforces a provider deadline.

## Immutable source and execution

Incoming commit **7e34273f69775ccf162a055b99e0c73e8fdc4ad3**. Source commit **b9296a3866ab42afdde55047d1f64278866dc161**, tree **2dabc16de58a756d0fb56c56d220a8813b31af3d**, is its single-parent child. Its complete delta is three additions: the module, its test file, and DESIGN.md. No earlier path is modified. `SOURCE_IDENTITY.json` records exact bytes, SHA-256 and Git blob IDs read back through the Connector.

The three files were fetched at immutable source commit b9296a3866ab42afdde55047d1f64278866dc161 into a fresh source-host directory before the recorded test run. All three matched before and after testing. The test evidence is tied to that commit; it is not a run against a mutable uncommitted source copy. The containing evidence publication is a documentation/evidence-only child of this source commit. Its exact SHA is supplied by the final verified handoff rather than an impossible embedded self-hash.

Fresh exact-source result: **101/101 tests passed, zero failures/errors/skips, normal exit 0** on Linux x86_64 CPython **3.12.16**. stdout and stderr were captured as separate complete byte streams; unittest normally writes its progress to stderr. This test-run stderr is not an R05 reader stream and is not evaluated under that reader's empty-stderr requirement. `REGRESSION_EVIDENCE.json` records the exact argv, source-host cwd, 60-second timeout, actual exit/signal distinction, direct-child completion, stream lengths/digests and source hashes. The test process was not the subject Mac interpreter or reviewed R05 caller.

| Test class | Methods |
| --- | ---: |
| `PublicContractTests` | 9 |
| `ParsingTests` | 15 |
| `BindingAndSchemaTests` | 12 |
| `GraphAndRepresentationTests` | 27 |
| `PathDeclarationTests` | 10 |
| `OperationTests` | 7 |
| `BudgetAndNumericTests` | 15 |
| `SchemaCeilingTests` | 6 |
| **Total** | **101** |

The principal fixture independently declares 16 components, six objects, 14 operations, 72 explicit acquisition bytes including four probes, and 65 metadata operations. Expected operations and counts are literal test expectations, not validator output reused as an oracle. The suite includes positive controls, malformed JSON and decoded duplicate keys, exact raw-byte pinning, mismatched reader/provider/installation bindings, dependency and representation errors, path conflicts, operation changes, budget boundaries, empty-source probes, equal-digest distinct objects, and fixed private-data-free output. The fabricated-profile positive control proves that structural success does not authenticate its supplier or omitted real dependencies.

Two metadata/record-count overflows and two duplicate-role/identity cases were tightened during internal review so unrelated failures do not mask the intended rule. The underscored module-name grammar received focused valid and invalid regressions. `REGRESSION_CASES.json` contains the exact method inventory; raw logs are `unittest.stdout.txt` and `unittest.stderr.txt`.

Both new Python files passed Python 3.9 grammar parsing. That establishes syntax compatibility only. No Python 3.9 execution, CPython 3.9–3.14 runtime matrix, Mac admission, actual provider capability, real filesystem behavior, caller qualification, R05 reader attempt, native build, Unity or Player result is claimed. Old reader tests and the old selfcheck were preserved rather than rerun for this independent pure-library increment.

## Reproduction for Independent Review

Use a fresh source-host directory populated from the immutable source commit and verify the three identities in SOURCE_IDENTITY.json. From the fetched repository root, run only the new pure suite:

```text
python -I -B -m unittest discover -s Tools/AssemblyShadow/R03IR/D5Local/P01RuntimePlanV1 -p test_runtime_plan_v1.py -v
```

The evidence used the source-host interpreter path and absolute start directory recorded in REGRESSION_EVIDENCE.json; the relative command above is its portable equivalent. Capture stdout, stderr and actual exit separately. A successful independent replay should run 101 test methods, report OK and exit 0. Any disagreement should retain the source identities and full separate streams. Do not execute the R05 reader, its launch literal, an actual provider adapter or a Mac fixture.

## Limits that remain material

The validator only compares supplied declarations. It does not authenticate the external expected pin, provider/reference digests, inventory completeness, import precedence, native loading, installed state, current binding, capability support, physical filesystem identities, read feasibility or deadline enforcement. The accepted design remains the authority for those later obligations. The ASCII/64-character module-name subset and other format ceilings must be assessed against a future actual candidate; values outside this format are refused rather than silently normalized.

No actual observer or caller is selected. PE-01, PE-02 and PE-03 remain unresolved; all 25 actual qualification rows remain open (20 Unknown and five Unsupported only by the historical R04 recipe). This increment closes zero RA/CQ rows and cannot produce CandidateBound. The existing same-session objects and all five private prior anchors remain established by the carried Local report; only the separately retained index byte length may be null. No private values were recollected or published.

R05 1.0.3, its reviewed launch, the accepted runtime/caller methods, all old evidence and both Local-owned records remain unchanged. Their source verdicts stand. Follow INDEPENDENT_REVIEW_REQUEST.md for the bounded next role; there is no Local execution assignment.
