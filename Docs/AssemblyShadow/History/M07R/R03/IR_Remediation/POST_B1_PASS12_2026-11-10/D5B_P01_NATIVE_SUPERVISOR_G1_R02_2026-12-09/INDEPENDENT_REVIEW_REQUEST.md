# Independent source review request — G1 R02

**Next role: Independently Review. No Local assignment.** Request: **D5B-P01-NATIVE-SUPERVISOR-G1-R02**. Review the corrected exact source in `SOURCE_IDENTITY.json`, its source/evidence manifests, and the containing handoff publication. Requested verdict: **PassNativeSupervisorSourceOnly** or **ReturnRequired**. G1-IR-01 closure remains an independent determination.

## Read order

1. Current README and WEB_TO_LOCAL prefixes.
2. `SOURCE_IDENTITY.json`, `CORRECTION.md`, `SOURCE_RELEASE.md`, `STATE.json`, and `CONSUMED_REVIEW_CHECKS.json`.
3. R01 independent review at `3ea26709728167277e271d2e1703eb03187e8ad3`: INDEPENDENT_REVIEW.md, FINDINGS.json and exact clock probes/results. Its 48-command replay passed while four negative clock expectations failed.
4. Exact corrected source directory `Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1/`, especially driver.c, scripted-clock regression source and test_source_host.py. Compare its bounded delta with source `8fcfa02154d0d5337345923181415c7f328a8ce2`.
5. R02 `OBSERVER.md` and the immutable architecture/build/protocol/retention documents listed in `RETAINED_DOCUMENTS.json`.
6. `SOURCE_HOST_EVIDENCE.md`, current raw `source_host/SUMMARY.json` and streams, focused before/after evidence, `PRESERVATION.json`, `PUBLICATION_CONTRACT.json` and `REMOTE_STATE.json`.

## Required correction assessment

Assess every orchestration sample affecting completion, evidence, deadline or fault attribution: valid range, same-thread monotonic watermark, original active cutoff, and permanent invalidity after recovery. Confirm that make_snapshot uses checked time, invalidates stale or fault-changing snapshots, and cannot publish a complete zero-fault snapshot after receiving a rollback/expiry. Confirm that finish_process recomputes clean process/packet eligibility after its completion and snapshot checks. Cleanup-capable success must not imply fault-free success.

Review private-I/O completion and retained acknowledgement as directly related completion boundaries. Keep ownership of the main-controller and store-worker clocks separate. Verify first fault and the original tau+10 / min(tau+10,kappa+5) cutoffs do not extend after later samples, and that Observe's own fixed cutoff remains effective. Confirm no unrelated backend, protocol, storage or operational-policy change.

Require finite regressions for the four published sequences (200,195,202; 185,200,201,202; 210,200,201,202; 405,200,201,202), monotone controls, invalid zero/MAX samples, no resurrection, snapshot-final faults and the directly related private-I/O completion case. Compare old-source failures and corrected-source results without treating scripted clocks as observed Darwin behavior. The full bounded source-host replay and exact source pins must agree.

N-01 is clarified in R02 OBSERVER.md: held/named identity is checked after each complete file acquisition including its EOF probe and again after all acquisitions. The observer source and seven-metadata-call budget remain unchanged. No new per-read check is claimed.

The R01 report's other source dispositions remain useful retained analysis; they were not a partial G1 pass. Assess whether this correction introduces any material regression in the existing source contract. Preserve the conditional evidence-only receipt interpretation and actual platform/bootstrap/PE-02 dependencies.

## Return and boundaries

Publish the independent verdict against the exact corrected source commit/tree and handoff identity, with findings, raw replay/probe evidence and precise S/H/A/M limits; then return to Primary and stop. Internal Primary code checks are preparation, not this verdict. A pass permits later separate G2 package preparation only; it adopts no trust root and authorizes no Local effect.

Keep BindingBlocked, adapter Unavailable, CLOSED_NO_LOCAL_EXECUTION, all 25 actual RA/CQ rows open, PE-02 independently required, runtime/caller NotEstablished and reader decision NotReady. No Mac/Darwin build, actual API fixture, installed-runtime observation, private-anchor/archive access, synchronization, cleanup/reuse, provider outreach, Local publication or R05 attempt is assigned.
