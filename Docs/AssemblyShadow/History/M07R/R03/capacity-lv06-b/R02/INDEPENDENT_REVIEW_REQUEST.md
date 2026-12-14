# R03-M07-VARIANT-CAPACITY-R02 · Focused independent re-review

**Return `PassFocusedVariantCapacitySourceOnly` or `ReturnRequired`.** Review VC-IR-01 closure and predecessor-result integration. No executable Local assignment. Owner option B remains approved, with the 16 GiB default still operative.

## Immutable basis

Incoming R01 independent return `265dc3bc42764b5f6f4108515a5a4b8363820c14`, tree `e77ccbed0053bea37beae0c412b9ff1bb7d9c401`: [INDEPENDENT_REVIEW.md](../INDEPENDENT_REVIEW.md), [INDEPENDENT_EVIDENCE.json](../INDEPENDENT_EVIDENCE.json), [boundary-results.json](../boundary-results.json) and [settlement-results.json](../settlement-results.json). R01 source `8acfeab4332a636cf909c20054209ea6fa48ac7c` remains historical. Corrected P8 `50a8b889f6892fcb680bf9e3cde610ecc59f50f5`, tree `aea1b350757d2dc1368e3c726c37ab1c141b5336`, has sole parent the independent return. This handoff publication changes documentation only. [PRIMARY_EVIDENCE.json](PRIMARY_EVIDENCE.json) records all nine cumulative source blobs, three R02 changes, tested copies and exact old/new probe hashes. All three sibling pins remain unchanged.

## Review obligations

1. Confirm `variant_capacity.check_allocations` derives 16/640/512 MiB audit/control/run limits from the existing named phase policy. Bounds include zero and exact limit; +1 KiB, negative and non-integer values refuse. Every present named root is checked in `verify_snapshot`. Preserve all 71 prior allocation rows, no unexpected root, independent whole-pool accounting, zero cleanup credit and same cap. Allocation equality is not byte identity, custody or a successful phase.
2. Confirm `variant_validation.execute` checks the phase-specific root roster and predecessor before native load, audit, compilation or Player work, and checks the closing roster and release/workspace/predecessor identities before reporting `phaseCompleted=True`. A failed live monitor close cannot yield this result. An acceptable later allocation alone is insufficient. Phase outputs are ordinary local evidence records and not independent process authentication or an additional authorization mechanism.
3. Review the named successor chain: inspect -> build -> audit -> play -> replay. Only the scoped driver accepts `--previous-sha256`; inspect has no predecessor. Build requires preserved inspect.json; audit requires build.json; play requires audit.json; replay requires play.json, all under the fixed new audit root. A missing/changed digest, incomplete result, wrong release, workspace, binding, control/run, inventory/package/matrix or missing monitored close blocks continuation. Audit can be repeated read-only from the same completed build record after separately permitted task-owned retirement, if any. Existing historical/default driver and original binding paths remain unchanged. No historical mutation or arbitrary cap override. The actual successful command exit, locked invocation and retained prior reports must also be verified by the later exact LV handoff; the report convention does not replace those requirements.
4. Reproduce the original IR probe scripts against old and corrected exact modules. R01 reproduces the original two mismatches byte-for-byte. R02 has 9/9 boundary comparisons and 18/18 planner agreements, and both live/settlement cases refuse. Each probe's normal and optimized outputs are identical. Run `python3 -B -m unittest test_variant_settlement` and `python3 -B -O -m unittest test_variant_settlement` from Tools/AssemblyShadow/R03IR with the real source dependency graph when available. Also independently assess the unchanged R01 tests and binding paths. PI ran 10/10 new methods each mode against exact corrected driver/policy modules using isolated dependency stand-ins and mock native/Player operations; full legacy suites and actual Mac behavior were not rerun. Review real imports and data shapes separately. Report any additional material contradiction.
5. For a pass, publish the exact passing REVIEW.json at the original packet root (../REVIEW.json relative to this R02 folder), with the corrected source and tree. A return must not publish a passing marker. Preserve R01 evidence. Do not publish RELEASE.json or activate the scope. PI owns the subsequent reviewed release and exact Local handoff. That handoff must require successful command exit and hash of each preserved predecessor, reject retries after failures, retain failed outputs, and distinguish replay semantic equality from changing capacity samples. No removal, relocation, new build, launch, acceptance or gate advancement in this review.

Passing record, only after independent acceptance:
```json
{
  "kind": "R03VariantCapacityIndependentReviewV1",
  "source": "50a8b889f6892fcb680bf9e3cde610ecc59f50f5",
  "tree": "aea1b350757d2dc1368e3c726c37ab1c141b5336",
  "verdict": "PassFocusedVariantCapacitySourceOnly",
  "materialFindings": []
}
```

Both High findings remain open; H2 pending, 5+1 preserved, M08A closed, X02 deferred. D5B/P01 BindingBlocked, adapter Unavailable, CLOSED_NO_LOCAL_EXECUTION.
