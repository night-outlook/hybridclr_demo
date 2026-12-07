# R05 bounded cleanup-interruption correction

Request: **D5B-P01-RECONCILIATION-READER-R05**. Incoming handoff: **04da2f9aec00e122dc4f59a638b6d9a05bbf929e**. Reader candidate: **1.0.3**. Production: **CLOSED_NO_LOCAL_EXECUTION**.

The user reports Independent R04 **ReturnRequired**, with **OUT-01 closed** and **INV-05 open** for `PipeCloseInterrupted` and `LeaderWaitInterrupted` records carrying `interrupted=false`. This packet records that supplied verdict; it does not invent a separately committed reviewer report or claim R05 acceptance.

## Objective and completed design decisions

Reject the contradictory retained cleanup interruption markers at the archived-record boundary. Keep ordinary cleanup failures readable as failed captures. Preserve the closed terminal fallback correction, existing evidence, Local-owned records, fixed application-read roster, bounds and all execution gates.

1. Authenticate the incoming source and required inputs through the GitHub Connector; record four repository identities, branch heads, permissions and disposable write-smoke readbacks.
2. Derive the predicate from the retained producer. Every known interruption error is emitted only after `_cleanup.interrupt()` sets `interrupted=true`, and the producer raises before archive construction.
3. Reproduce the reported gap with two fully sealed synthetic archives and pair them with `PipeCloseFailed` / `LeaderWaitFailed` controls. Cover the same implication for the two signal-interruption labels without trusting their separate signal-state fields.
4. Add one bounded predicate, change only version/request metadata elsewhere, and regenerate the standalone reader and launch specification. All six focused methods pass after correction; no existing test file changes.
5. Publish source **P** with sole parent incoming handoff. Fetch P's immutable files and retained inputs, verify byte lengths/SHA-256/Git blobs, run the full source-host suite and deterministic build check, and verify the inputs again.
6. Publish a documentation-only child **H** containing the fresh evidence and independent review request. Prefix README and WEB_TO_LOCAL while preserving their complete prior bytes as suffixes. Verify the complete P/H deltas, exact readbacks, Local-owned records and all four final remote heads.

The exact P and H identities belong in the publication receipt and final external handoff once the commits exist. The containing H commit cannot embed its own object ID; reviewers verify its sole parent and complete declared documentation delta.

## Review checkpoint and rollback

The next role is **Independently Review**, requested to return `PassPreservedRecordReaderSourceOnly` or `ReturnRequired` against exact P and the containing documentation-only H. Local validation and publication are unassigned. A return requires another scoped Primary correction and fresh source/evidence; the earlier evidence remains immutable. No actual capture replay, filesystem-policy revision, repository synchronization, cleanup or Local publication is part of this task.

The only candidate is the fixed-code archival exclusion. Unknown future cleanup codes retain the existing bounded-gap behavior. No runtime-dependent alternatives or permanent test switches are introduced.
