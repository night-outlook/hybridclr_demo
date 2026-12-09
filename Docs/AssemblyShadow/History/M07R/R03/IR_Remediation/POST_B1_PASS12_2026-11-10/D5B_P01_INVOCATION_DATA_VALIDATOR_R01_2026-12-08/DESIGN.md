# D5B-P01 Invocation Data Validator R01 — source contract

Request: `D5B-P01-INVOCATION-DATA-VALIDATOR-R01`  
Date: 2026-12-08, America/Los_Angeles  
Base: `hybridclr_demo@4db97cb28bbb124946ee5d5c4f11d6a53affd100`  
Branch: `codex/assembly-shadow-r01b-h1`  
Next checkpoint: independent source review of this new component only.

## 1. Purpose and scope

The accepted runtime-plan validator checks supplied installation/profile and finite-read-plan declarations. It does not compare the R05 invocation arguments, separate input bytes, or caller-policy declaration. This component supplies that missing pure comparison. Caller method section 6 permits inspection of exact R05 request serialization without dispatch; runtime method section 6 permits bounded pure comparisons before a provider is bound. The new JSON format below is a source-review proposal for this comparator, not an existing provider API or an approved executable envelope.

`validate_invocation_data(declaration_bytes, stdin_bytes, expected_stdin_sha256)` compares already supplied in-memory values. It returns only a bounded disposition. It neither constructs nor returns a dispatch request. There is no CLI, provider argument, adapter implementation, runtime/profile discovery, private-anchor parser, receipt generator, actual stdout/stderr parser, or exit/receipt adjudicator. The literal is an inert string; it is never decoded, decompressed, normalized, compiled or executed. No filesystem, subprocess, shell, signal, clock, environment, network, or provider operation occurs in the module. Only `hashlib` and `json` imports are permitted. Source-host tests may read the immutable public launch fixture as data.

The adapter remains `Unavailable`. All positive and negative results preserve `BindingBlocked` outside this function, `CLOSED_NO_LOCAL_EXECUTION`, and false candidate/runtime/caller/invocation authority flags. No actual PE-01/02/03 evidence is supplied or assessed here. All 25 RA/CQ rows remain open. The prior Stage 1 discovery, R05 source verdict, runtime/caller method design pass, runtime-plan source pass, existing objects and five private-anchor facts are preserved.

## 2. API, input bounds, and parser

Public exports are exactly `validate_invocation_data` and `provider_adapter_status`. The latter takes no arguments and returns the fixed unavailable envelope described below. The former takes three required positional-or-keyword arguments:

1. `declaration_bytes`: exact built-in `bytes`, at most 131072 bytes; strict UTF-8 JSON, no BOM, duplicate decoded keys, trailing material, non-finite numbers or floating-point tokens.
2. `stdin_bytes`: exact built-in `bytes`, from zero through 4096 bytes, strictly decodable UTF-8. Empty data may be consistent data; that does not make it valid actual R05 anchor input.
3. `expected_stdin_sha256`: exact built-in `str`, exactly 64 lowercase ASCII hexadecimal characters. It is separate from the declaration and compared to SHA-256 of the exact supplied bytes. This expected value is an input assumption, not authenticated approval. The comparator cannot establish where it came from.

Reject subclasses before invoking their methods, comparisons or length operations. The JSON parser has a pre-decoding maximum container nesting of 8. A post-decoding iterative walk counts every value/container and every object key as one node, with a maximum of 1024 nodes. Every decoded string/key must encode as valid UTF-8 of at most 65536 bytes. Lone surrogates refuse. Integer tokens have at most 11 characters including any minus sign before conversion; this is a parsing bound, not schema acceptance. All schema numeric fields require exact built-in integers, so `true`, `1.0`, and strings are not integer substitutes. Exact boolean values are required for policy booleans. Object keys are exact at every level. Arrays are order-sensitive. No coercion, normalization, omitted-field defaults, extension fields, or unknown enum values are accepted.

Input checks occur in this order: exact argument types; declaration byte ceiling; stdin byte ceiling; expected digest syntax; stdin UTF-8; strict JSON/bounds; top-level schema; reader binding; launch; stdin declaration and external digest equality; caller requirements. First refusal in that order is returned. Nested parser errors may be encountered before later structural limits. A bounded syntactically invalid JSON document is never a success. Failure codes are deliberately finite and contain no user values.

## 3. Exact declaration

Except for the two explicitly described stdin placeholders and the unchanged literal string, every value below is exact. This illustration is documentation, not an executable request or fixture. The caller `limits` and `expectedNormalReaderResult` are copied without value changes from the passed qualification profile. The additional `supervision` names express caller-method sections 3 and 5 as declarations for this new comparator; they are not claimed to be a real provider interface.

```json
{
  "schemaVersion": 1,
  "kind": "P01InvocationDataV1",
  "readerBinding": {
    "sourceSha256": "921d61a49f3a9636d0d46e70760e0e130b865982a399401aa009620778f30ba8",
    "launchSha256": "fa57315150a7165b79d3773df0f16ec3c0b73d12c6887ec3b9e5a8be0a55e076",
    "literalSha256": "bc3aae9dd09389f7eb3a151a98c7903dce9d4076ffd15eb19aaed18912bf3ddc",
    "canonicalArgvSha256": "7250ef9c11a1afe36042e5f474d757fba9a14565c8e109838571ecc49e69bde2"
  },
  "launch": {
    "argv": [
      "/usr/bin/python3",
      "-I",
      "-S",
      "-B",
      "-c",
      "<EXACT UNCHANGED R05 LAUNCH_SPEC.json argv[5], NOT THIS PLACEHOLDER>",
      "--anchors-stdin"
    ],
    "cwd": "/",
    "environment": {
      "LANG": "C",
      "LC_ALL": "C",
      "PATH": "/usr/bin:/bin:/usr/sbin:/sbin"
    },
    "environmentMode": "Replace",
    "dispatch": "DirectArgv",
    "shell": false
  },
  "stdin": {
    "byteLength": "<integer length of the separate supplied bytes>",
    "sha256": "<same lowercase SHA-256 as the separate expected value and actual bytes>",
    "encoding": "UTF-8",
    "delivery": "OnceThenEof",
    "private": true
  },
  "callerRequirements": {
    "stdinMaximumBytes": 4096,
    "stdinEofRequired": true,
    "limits": {
      "proposedNotExistingReaderGuarantees": true,
      "totalProcessDeadlineSeconds": 300,
      "deadlineStarts": "ImmediatelyBeforeProcessCreation",
      "includes": [
        "spawn",
        "startupImports",
        "stdinAndEof",
        "archiveRead",
        "stdoutAndStderrDrain",
        "directChildTerminationAndReap"
      ],
      "cleanupAdditionalSeconds": 10,
      "termGraceSeconds": 5,
      "killReapDrainSeconds": 5,
      "kernelCallPreemptionOrDescendantExtinctionGuaranteed": false,
      "stdoutBytesMaximum": 32768,
      "stdoutOverflowProbeBytes": 1,
      "stderrPrivateBytesMaximum": 4096,
      "stderrOverflowProbeBytes": 1,
      "anyStderrRefusesProjectionAdmission": true,
      "privateCallerReceiptAsciiBytesMaximum": 8192,
      "receiptIsSeparateFromReaderStdout": true,
      "separateConcurrentRawStreamCapture": true,
      "bothEofAndReapedDirectChildRequired": true,
      "anyTimeoutOverflowInterruptionOrUncertainCleanupInvalidatesAttempt": true,
      "automaticRetry": false
    },
    "expectedNormalReaderResult": {
      "readerResult": "VerifiedSelectedRecords",
      "result": "Partial",
      "exitCode": 2,
      "mandatoryGap": "WholeR04WrapperDigestNotRecorded",
      "completeExitZeroAccepted": false
    },
    "supervision": {
      "attemptConsumed": "BeforeProcessCreation",
      "privateInputDelivery": "OnceThenEof",
      "privateSessionOrProcessGroupRequired": true,
      "retainedDirectChildHandleRequired": true,
      "uncertainCreationMaySearchOrInferTargets": false,
      "cleanupStarts": "FirstInvalidatingEvent",
      "cleanupMayBorrowUnusedTotalBudget": false,
      "cleanupMayRestart": false,
      "unownedSignallingAllowed": false,
      "invalidityPermanent": true,
      "actualWaitRequired": true,
      "exitAndSignalDistinct": true,
      "ownedPipeCloseRequired": true,
      "incompletePrefixMayClaimCompleteDigest": false,
      "receiptPrivate": true,
      "receiptMayIncludeRawStderrOrAnchors": false,
      "receiptMayIncludeExceptionTextOrLiteral": false,
      "receiptMayTruncate": false
    }
  }
}
```

### Reader and launch bindings

The four fixed digests identify reviewed targets; checking declared digests alone does not authenticate or acquire their files. This comparator receives a narrower invocation declaration, not the raw complete `LAUNCH_SPEC.json`, so it does not claim to hash that entire supplied launch document. Tests independently pin the public fixture's raw bytes before taking its argv as test data.

The seven argv values must be strings in the displayed order. `argv[5]` must have exactly 51953 UTF-8 bytes and SHA-256 `bc3aae9dd09389f7eb3a151a98c7903dce9d4076ffd15eb19aaed18912bf3ddc`. Canonicalize the complete argv array with Python `json.dumps(argv, ensure_ascii=True, allow_nan=False, sort_keys=True, separators=(",", ":")) + "\n"`, encoded as ASCII. It must have exactly 52168 bytes and SHA-256 `7250ef9c11a1afe36042e5f474d757fba9a14565c8e109838571ecc49e69bde2`. These are the already recorded canonicalization and pins; no shell command reconstruction is permitted. Equivalent JSON spelling in the surrounding declaration is allowed if decoded values and all bounds agree. Any newline or other change in the literal itself refuses.

`environment` is the exact three-key replacement map and cwd is `/`. `Replace`, `DirectArgv` and `shell=false` describe requested behavior only. Their acceptance proves no actual environment replacement or argument delivery.

### Input binding

The embedded stdin length must equal the length of the separate input bytes and its embedded SHA-256 must equal both the separate expected digest and the digest computed from the exact bytes. A self-consistent embedded pair cannot override a different external expected value. The comparator does not expose the input, its digest, length or anchor contents in its output. It does not parse anchor semantics, authorize the supplied input, write it, or close an EOF. Arbitrary synthetic UTF-8, including empty bytes, may be consistent. Once-only delivery, privacy and EOF are declarations only.

### Caller-policy interpretation

The fixed policy uses the accepted 300-second total budget and a separate maximum 10 seconds of cleanup, split 5 and 5. This exact-declaration comparator intentionally accepts only the displayed maximum policy even though an actual separately reviewed implementation might enforce tighter bounds. Comparing these numbers does not read a clock or establish supervision. The cleanup start is the first invalidating event, cannot borrow unused total budget, and cannot restart. Actual creation uncertainty, owned handles, capture completeness, wait outcome, reap, and permanent invalidation all still require provider-specific evidence and actual integration under a later scope. A consistent normal-result declaration is neither actual reader output nor a successful reader observation.

## 4. Return envelope and refusal vocabulary

All returns have exactly these eleven keys and no input-derived values. `counts` is always null. `reasonCode` is null for consistency or unavailable status and otherwise one of the fixed codes below.

```json
{
  "schemaVersion": 1,
  "result": "ConsistentInvocationData",
  "reasonCode": null,
  "claim": "SuppliedDataOnly",
  "providerAdapter": "Unavailable",
  "candidateBound": false,
  "runtimeAdmitted": false,
  "callerQualified": false,
  "readerInvocationAuthorized": false,
  "production": "CLOSED_NO_LOCAL_EXECUTION",
  "counts": null
}
```

`provider_adapter_status()` uses `result="Unavailable"`; refusals use `result="Refused"`. The finite refusal vocabulary is:

| Code | Meaning |
|---|---|
| `InputTypeInvalid` | At least one argument is not the exact required built-in type. |
| `InputTooLarge` | The JSON byte ceiling is exceeded. |
| `StdinTooLarge` | Separate input exceeds 4096 bytes. |
| `ExpectedStdinDigestInvalid` | Separate expected digest has invalid length or characters. |
| `StdinUtf8Invalid` | Separate input is not strict UTF-8. |
| `JsonInvalid` | Invalid JSON/UTF-8/BOM, non-finite or float token, lone surrogate, or oversized integer token. |
| `JsonDuplicateKey` | Duplicate decoded object key. |
| `JsonDepthExceeded` | Pre-decoding container depth exceeds 8. |
| `JsonStructureExceeded` | Decoded node or per-string byte ceiling is exceeded. |
| `SchemaInvalid` | Root keys/type/schemaVersion/kind are not exact. |
| `ReaderBindingMismatch` | Reader-binding keys/types/values are not exact. |
| `LaunchMismatch` | Launch keys/types/values/literal or canonical argv binding differs. |
| `StdinBindingMismatch` | Input declaration keys/types/values, actual digest, external expected digest or byte length disagree. |
| `CallerRequirementsMismatch` | Caller-requirement keys/types/order/values differ. |
| `ComparisonInterrupted` | KeyboardInterrupt or SystemExit arose during comparison. |
| `ComparisonFailure` | Any other unexpected internal exception prevented comparison. |

All output is fixed ASCII data bounded to 2048 canonical JSON bytes. No printing, logging, exception interpolation, chaining to output, or raw input is permitted. Ordinary exceptions and interrupt exceptions are converted to the respective fixed refusal envelope; this is not a promise of kernel preemption, termination of externally interrupted Python, or success after resource exhaustion. No caller is admitted by exception handling in this pure module.

## 5. Source-host verification and review request

Tests must use their own expected contract values, not import private implementation constants/helpers as an oracle. The sole public source fixture is the unchanged R05 `P01ReconcileV1/LAUNCH_SPEC.json`: 54191 bytes, SHA-256 `fa57315150a7165b79d3773df0f16ec3c0b73d12c6887ec3b9e5a8be0a55e076`, Git blob `c7b576d78162ac99b6f5e8d4da4fbe5984afca68`. Loading it is a source-host test data read, never an R05 invocation. All stdin bytes are synthetic. Tests should cover exact success, allowed JSON spelling differences, actual literal mutation, argv/env/cwd mismatches, external-vs-embedded digest disagreement, strict types and bounds, every fixed policy leaf and unknown/missing keys, output privacy, interruption/ordinary failures, and permanently false authority. Positive arbitrary/empty synthetic input cases document the lack of anchor admission. No test result is caller H/A integration evidence or RA/CQ row closure.

The implementation must be compatible with Python 3.9 syntax and standard-library APIs. A grammar parse on the source-host runtime is not a Python-version execution matrix. Run the focused unit suite from immutable published source P and archive separate complete stdout/stderr plus actual source-host test-process return code under evidence descendant H. The test process is not the R05 reader or a future qualified caller. Pin the new module, tests, this contract, and unchanged fixture to P before the run. Do not regenerate or replace the accepted R05 launch specification.

Independent review should assess this component's parser/bounds, exact launch and stdin bindings, policy comparison, narrow claims, pure behavior, tests, and P-to-H provenance. Requested verdict: `PassInvocationDataValidatorSourceOnly` or `ReturnRequired`. A source pass supplies no PE evidence or Local authorization. Preserve R05, the two accepted methods, the passed runtime-plan validator, all evidence, the complete incoming README/WEB_TO_LOCAL history, and both Local-owned handoff records byte-for-byte.
