# Implementation and exact-source evidence

**D5B-P01-INVOCATION-DATA-VALIDATOR-R01: ready for independent source review.** The new comparator and tests are published at source **8894cb8c464bc8629671d227c789f9fd0d227460**, tree **dec82eb2e8ed5c48edf8fc76fa3ce8c40a0a1bc4**, sole parent **4db97cb28bbb124946ee5d5c4f11d6a53affd100**. Evidence publication H is the containing documentation-only direct child of P; the external handoff supplies its exact remote identity. See PUBLICATION_CONTRACT.json. Independent verdict remains Pending.

## Completed behavior

The pure module compares supplied bytes only: strict bounded JSON and exact types; fixed R05 reader digests; the seven arguments including unchanged literal length/hash and canonical argv hash; exact cwd and declared replacement environment; separate synthetic UTF-8 input bytes against both embedded binding and separate expected digest; and fixed caller-policy declarations. It refuses extra/missing fields, numeric coercions, modified arguments, policy drift and mismatched input expectations. Every return is a fixed ASCII envelope with counts null, no input or exception content and all four authority flags false.

Only validate_invocation_data and provider_adapter_status are exported. Imports are hashlib/json. No CLI, provider API, actual caller, dispatch builder, filesystem/process/clock/network operation, receipt adjudication or anchor-semantic parser is supplied. The R05 literal is never decoded, decompressed, compiled or executed. Adapter status remains Unavailable.

Success means SuppliedDataOnly consistency. Empty or arbitrary synthetic UTF-8 input can be consistent without being approved reader input. The separate expected digest is an input assumption, not authenticated approval. Declared policy proves no actual transport, privacy, EOF, capture, clock behavior, exit/signal, ownership or cleanup.

## Fresh evidence

Immutable P readback preceded the source-host run. All three new source/contract files and the unchanged public launch fixture were checked before and after. **62 test methods passed**, zero failures/errors/skips, actual normal exit 0. Complete separate stdout/stderr are retained with byte lengths, SHA-256 and Git blob IDs. Unit-test progress on stderr is expected; this is not R05 output or its stderr-admission rule.

REGRESSION_CASES.json records methods; REGRESSION_EVIDENCE.json records source identity, exact command/runtime, actual exit/signal, completeness and unchanged pins. SOURCE_HOST_STATIC.json records Python 3.9 grammar compatibility and limited AST checks. Only the recorded Linux Python runtime was executed; no Python 3.9 runtime or 3.9–3.14 matrix, Mac admission or caller qualification is claimed.

Tests independently pin the unchanged LAUNCH_SPEC.json before parsing its public data. Expected contract values are independently authored; private implementation constants/helpers are not the oracle. All stdin is synthetic. Fault injection checks fixed exception dispositions only; it establishes no real process interruption or cleanup behavior.

SOURCE_HOST_CAPTURE_UTILITY.py records the exact source-host utility used with sibling source_commit.json and exact_source inputs. It is an evidence artifact, not a Local caller. The portable review command from immutable P after SOURCE_IDENTITY verification is:

~~~text
python -I -B -m unittest discover -s Tools/AssemblyShadow/R03IR/D5Local/P01InvocationDataV1 -p test_invocation_data_v1.py -v
~~~

## Preserved state

R05 1.0.3/source pass b03c3bad8f87c864298b6593f036578da3ed36e7, method pass b27158cc414092432cca149c06ea98c8178da33c and runtime-plan pass 49f277a318521cc6d6d403f7fce2ade3c959b961 stand. Prior source, launch, evidence and Local-owned records are unchanged. README/WEB_TO_LOCAL preserve all incoming bytes as suffixes. Stage 1 discovery is not reissued.

All 25 actual RA/CQ requirements remain open: 20 Unknown; five Unsupported only by the unchanged R04 recipe. PE-01 authenticated actual facility contracts, PE-02 finite installation/selection/dependency profile and PE-03 exact caller supervision/capture/retention evidence remain the same bounded dependency. No provider outreach, actual binding or Local observation is authorized.

Existing same-session objects and five private prior anchors remain established by Local's carried report; the underlying private values were not read or republished. Only separate prior index byte length may be null.

BindingBlocked; adapter Unavailable; CLOSED_NO_LOCAL_EXECUTION. Executable admission Pending, approvedEnvelopeGitBlob null, Local execution/validation NotAuthorized, R03Accepted/H2Passed/ReadyForHumanReviewGate false, native/Unity/Player NotRun and all 18 real Player cells NoCoverage. Next checkpoint: independent review of this isolated component.
