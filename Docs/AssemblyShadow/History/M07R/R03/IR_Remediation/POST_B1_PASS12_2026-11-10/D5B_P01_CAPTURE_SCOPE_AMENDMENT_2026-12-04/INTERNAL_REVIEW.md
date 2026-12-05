# Internal review — proposed P01 Capture 1.0.0

**Disposition: no remaining blocking defect found in the reviewed changed paths.** This is collaborating-agent source review of an unpublished proposal, not formal project independent acceptance, a deployment attestation or a Local execution handoff. No source-publication or deployment decision is inferred from the existing P01 approval. The proposal and its separate C01-A/C01-B decisions are in [C01_SCOPE_AMENDMENT.md](C01_SCOPE_AMENDMENT.md).

## Exact subject and review method

The subject is the four-file release bound by `RELEASE_MANIFEST.json`: 1,412 bytes, SHA-256 `5384dd2c48fe21b97dd726312902b3ec6b9b99d169fceb72ed334696e7b72b26`, Git blob `a3486aee72663e229afaa096a3464b5862b7ffe0`. The source roster totals 129,092 bytes; exact per-file SHA-256/Git-blob identities are retained in [VERIFICATION.json](VERIFICATION.json), and the amendment reproduces the SHA-256 roster. The manifest's base `d579a8893958b0031fc63ccd99579c1b2a8e4e08` is the existing demo branch head, not an invented commit containing this facility.

Review read the original fixed `PRELIMINARY_INVENTORY.md` and `SCOPE_PROPOSAL.json`, then traced the driver, filesystem helper, process helper and selfcheck. It focused on authority, installed-runtime admission, Git startup and read scope, capture deadlines, private UUID handling, bounded writes and truthful partial outcomes. Material findings were returned to the implementing agents, and the changed paths were reread after correction. This reviewer executed no project code or tests, made no Mac or repository operation, and changed no implementation file.

## Material findings and resolved behavior

| Reviewed area | Resolution checked in source |
|---|---|
| Late failure and interruption | `Inventory.safe_status`, `safe_capture`, `safe_archive` and `main` preserve bounded completed-command, stream and cleanup facts while excluding original streams, argv and selected UUIDs from public failure output. Interrupted captures attach their metadata before unwinding. |
| Missing command originals | `Inventory.query` emits no stream originals when no launch handle was acquired. Acquired empty streams remain distinguishable from failed launches. |
| Nonzero exit cleanup | `run_command` requests owned-group cleanup on a nonzero exit and preserves its original exit status. Unknown launch ownership and cleanup failures remain explicit. |
| Executable shape | Filesystem `_read` now rejects zero-length executables alongside unsafe type, links, size and path conditions. |
| Candidate and available space | Descriptor-based `lookup_child` classifies symlink/dangling-symlink collisions. `available_space` reads the held directory descriptor. Unsafe candidate separation stops sink creation. |
| Git identity and observations | Admission binds selected Git path/hash/selection path. Each Git invocation rechecks its executable. Supported credential-bearing URL forms receive a private repository comparison; source/ref/branch, Original-S, sparse, expected-location and space differences become findings. |
| Selfcheck failure | Returned failures retain sanitized root/report archive effects. A filesystem-stage `KeyboardInterrupt` attaches the accumulated report and stage, requires reconciliation, and re-raises without a report-write retry. |

The private process path retains bounded `ioreg` buffers only in memory, rejects duplicate UUID key tokens and supplies no raw originals to the archive. The sink helper uses exclusive flat-file creation, checks the aggregate ceiling before mutation and preserves partial objects. Its sequential checks explicitly avoid claims of continuous custody. The proposed selfcheck confines its named fixtures and report to the specified verification subtree; its roster and 525,500-byte reservation are in [FIXTURE_ROSTER.json](FIXTURE_ROSTER.json).

## Verification evidence and limits

The implementing team's frozen-package record reports exit zero and **76 distinct passing test methods**: **21 driver + 27 filesystem + 16 process + 12 selfcheck**. The recorded command used `unittest discover` against `review/tests`, with `-B`, on Linux x86_64 and Python **3.12.16**. The test stderr original is 12,451 bytes, SHA-256 `aa546552d31e7a9e450de45a2933d1ec57c05009ed0af1e72491aada82093cfb`; stdout is empty. These observations come from [VERIFICATION.json](VERIFICATION.json) and its retained transcript originals, not a new reviewer run.

Eight source/test files passed Python 3.9 syntax parsing. That adds no executed methods and proves no multi-version runtime compatibility. The 76-method count is neither a subprocess count nor real Player coverage. Tests use disposable Linux processes, temporary filesystem fixtures and mocks; actual Mac execution, installation provenance and filesystem behavior remain unverified.

## Remaining trust and authority boundary

The added administrative reads must be approved explicitly. The configuration subset is not complete confinement of Git object/ref/alternate reads. Installed Python, standard library, Git, OS behavior and provenance remain independent Local trust inputs; hashes and textual admission references do not authenticate themselves. Process and filesystem deadlines cannot preempt stalled kernel calls or guarantee scheduling, and cleanup does not prove descendant extinction.

[REMOTE_STATE.json](REMOTE_STATE.json) records read-only remote observations and no accessible current Mac session. Existing P01 approval is preserved; the new release is neither published nor deployed. The normal Primary handoff must eventually supply actual committed source pins. This review adds no new independent-acceptance gate and changes no production execution, custody, origin/time or product-qualification status.
