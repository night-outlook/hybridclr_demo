# C01-R04 — exact child environment after observed CF startup addition

**The returned R03 verifier succeeded; the first synthetic child then refused an extra `__CF_USER_TEXT_ENCODING` entry.** The correction must establish the original exact four-entry environment inside each synthetic Python child before it executes its original fixture body. The five existing Capture 1.0.1 files stay unchanged.

## Evidence and inference

The current Local return reports that all four remote heads, R03 source/command pins, and five deployed release hashes matched. Parent normalization completed and the original verifier exited 0. Python and Git observations matched the independent Mac checks. The metadata child found all four expected entries unchanged plus only the CF key, confirmed cwd `/` and stdin EOF, then exited 17. Capture completed without timeout, truncation or interruption; the child was reaped and pipes closed. The outer process exited 2 with empty stderr. The original environment fixture, full selfcheck and P01 did not run. Admission, approval, verification and P01 sink remain absent. No Local report was published.

These facts are the user's returned prerequisite state, not new Primary Mac measurements. R03 reports key names/counts without CF values, so this return does not establish the child's CF numeric form or current-UID match. Both remain R04 checks.

The pinned [R03 source](https://github.com/night-outlook/hybridclr_demo/blob/a902f52e1b63a2183973a25a62b73945e560c10b/Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/resume/p01_resume_r03.py) compares the child's complete mapping with its expected mapping. One additional entry makes that predicate false and leads to `ChildEnvironmentMismatch`. Parent normalization and child startup occur in separate Python processes. A clean environment supplied to a new process does not establish that its mapping remains unchanged through interpreter startup.

Historical Apple CoreFoundation sources show a possible mechanism: the user-default encoding routine can populate a UID-prefixed cache entry, and runtime initialization invokes it early. See exact commit/blob references in [RESEARCH_REFERENCES.json](RESEARCH_REFERENCES.json). This supports the diagnosis of a startup addition without identifying the installed producer. Source shape and key recognition do not authenticate installation provenance.

## Chosen correction

C01-R04 supplies an explicitly composed, pinned inline continuation. A shared child bootstrap snapshots the mapping, checks that the original four required entries are present with their exact values, and admits at most one additional exact name: `__CF_USER_TEXT_ENCODING`. If present, its value must be an exact string of at most 32 characters containing exactly three uint32 components. Each component is `0`, unambiguous nonzero decimal, or explicit `0x` hexadecimal. The first must equal `os.getuid()`. Signs, whitespace, leading-zero decimals, overflows, malformed fields, wrong UID and other extras refuse.

After validation, the bootstrap deletes only that optional CF key and requires exact equality with the original four-entry environment. It never repairs a missing or changed required value. The unchanged fixture body runs in the same Python process, after that exact check. No second interpreter launch follows normalization. The parent-only CPATH, LIBRARY_PATH, MANPATH and SDKROOT allowance does not apply to any child.

The metadata probe reports bounded startup and final key observations, CF validation/removal predicates, cwd and EOF, without raw values or value hashes. Original fixtures emit no additional bootstrap output. Their stream contents, expected exits, deadlines, capture caps and private UUID behavior are preserved. A captured bootstrap refusal cannot authorize Inventory; R04 rejects reserved exit 86 even if an original timeout row reports Passed.

## Why the full selfcheck must use the same composition

Changing only the metadata probe would leave the original environment fixture and the later full selfcheck launching fresh Python processes without the correction. R04 passes a narrow process adapter explicitly to the original selfcheck. It recognizes only the exact eight fixed fixture bodies and invocation parameters, allows each once in the declared order, and delegates to the original capture helper without changing its results or exception semantics.

The original `_run_fixture` stores the same argv list in its report that it passes to `run_command`. The adapter deliberately replaces that list's final `-c` argument before delegation. Therefore the unchanged selfcheck archives the complete command actually launched. The archived fixture file remains the original body; it is not the whole executed command. The source-hash ledger and command record make that distinction explicit. This shared-list dependency is covered by regression tests against the pinned original implementation.

The read-only `verify-existing` path still runs the original verifier once, followed by the new metadata probe and original environment fixture through the adapter. The admitted `run-p01` path uses new explicit orchestration: unchanged driver definitions, original release/runtime/admission checks, original full selfcheck with the adapter, then original Inventory with the original process helper. No original function is rebound. The source files and fixture bodies are unchanged; the orchestration and actual synthetic Python command have changed. Git/host/ioreg commands do not use the adapter.

The on-disk selfcheck report already records actual argv. The returned selfcheck additionally carries continuation provenance into the existing P01 CAPTURE_IDENTITY record if inventory is reached. No new evidence filename or sink directory is introduced, and all original archive ceilings still apply.

R04 additionally refuses reserved bootstrap exit 86 before inventory even if an original timeout row is Passed. The original timeout check accepts an observed integer exit with timeout/empty-stream/cleanup predicates; a refusal coinciding with its deadline can satisfy that row. The additional gate preserves the actual archived metadata and prevents this coincidence from admitting P01. Timeout evidence establishes deadline behavior and does not prove that the original timeout body had begun before termination.

## Alternatives and remaining limits

Allowing CF in the fixture's expected environment would change its exact contract. Correcting only the read-only probe would leave a known later failure. A new interpreter, replacement deployment, function rebinding or second Python launch is unnecessary for this dependency-based composition. The selected path retains the original predicate and the existing five-file deployment while disclosing the new executable source.

The exact environment claim applies at the Python fixture-body boundary after removal, and to the fixed environment supplied to process creation. It does not claim that startup never had an extra entry, undo earlier effects, prove continuous native-environment equality, erase in-memory snapshots, or prove future behavior. Actual CF validation and R04 fixture success remain Local requirements. Source-host tests use synthetic values and temporary Linux files and cannot substitute for Mac verification.

Any changed required entry, unknown extra, invalid CF, incomplete capture, failed cleanup, failed fixture, changed deployment or changed session stops continuation. Preserve the existing files and all partial effects. C01-A/C01-B and the current-session P01 approval remain in force. Local publication remains a separate decision. Production is CLOSED_NO_LOCAL_EXECUTION.
