# P01 preserved-record reader R02

Date: 2026-12-06, America/Los_Angeles. Request: **D5B-P01-RECONCILIATION-READER-R02**.

## Decision and current boundary

Implement the missing reader for the preserved P01 archive. Keep Capture 1.0.1, C01-R04, the historical comparison tuple, and the capture read policy unchanged. The current phase is source implementation, synthetic verification, publication, and independent source review. **No Local invocation is assigned. Production remains CLOSED_NO_LOCAL_EXECUTION.**

The R01 existing-record request allowed only already verified representations or an existing suitable reader. The returned capability gap establishes why an implementation is now useful. This packet publishes Primary's source design and verification; it does not publish a Local empirical result, private archive, actual prior-anchor values, or physical checkout observations. The complete Local return remains in its authorized channel.

Incoming authoritative documentation: demo `3a6ca1c6eb133d19350a215b72dda637e04acaca`. Retained capture source: `5d313a07b3713e9629b6bacc2f3f4de4e4eb93fb`. Retained R04: `91e580cdc0d2d7fa561c4f194f2e926980542026`. Source files used for this design are pinned in SOURCE_INPUTS.json. No existing capture or continuation file is changed.

## What the candidate does

The single standalone program selects exactly six files beneath `/Users/ah/GitHub/hybridclr/d5b-qualification-inventory-20261204-p01`:

1. ORIGINALS_INDEX.json
2. READ_OUTCOMES.json
3. CAPTURE_IDENTITY.json
4. LOCATION_OBSERVATIONS.json
5. GIT_METADATA.json
6. HOST_METADATA.json

The command line cannot change the root, names, owner, bounds, comparison tuple, operation, or output destination. The internal root/UID seams exist only for isolated source-host synthetic tests. Nothing is opened by a pathname taken from archive content. Index stream names are validated and cross-bound in memory but never opened. SUMMARY, admission/approval files, raw streams, current repository configuration, executables, the separate selfcheck report, and other evidence directories are outside this reader's read set.

The existing release, LOCAL_ADMISSION, APPROVED_SCOPE, verification tree, and evidence sink remain in place. The reader neither needs nor recreates the earlier absent-object state. It does not invoke verify-existing, selfcheck, inventory, Git, a host metadata command, or Unity. It imports no capture source and performs no deployment, checkout synchronization, cleanup, or application file write.

## Separate the four conclusions

The output distinguishes:

| Conclusion | Meaning |
| --- | --- |
| `readerResult=VerifiedSelectedRecords` | The selected archived bytes satisfied the bounded reader, strict JSON, index comparisons, source-schema checks and cross-record checks; retained descriptors passed final validation and closure. |
| `result=Complete` or `Partial` | Completeness of the requested projection, with explicit fixed gaps. A verified projection may remain Partial when the source never recorded a requested historical fact. |
| Archived inventory result | The original P01 disposition, preserved independently from reader success and archive completeness. |
| Provenance | Provided prior-session anchors were compared. The reader does not authenticate where those anchors came from, an installation, or continuous custody. |

The actual retained R04 continuation contains driver/selfcheck source pins, child-bootstrap pin, policy fields, and the eight-entry invocation ledger. It does **not** contain a digest of the whole R04 wrapper. A successful projection therefore retains `wrapperSourcePin=NotRecorded` and `WholeR04WrapperDigestNotRecorded`; under this source schema the top-level result remains Partial, while readerResult can establish successful verification. The reader cannot recover bytes or facts that were never retained.

A missing file, mismatched digest, contradictory recorded state, unsupported structure, or limit failure yields a fixed discrepancy result instead of a partial success projection. Fixed record and stage fields identify the affected part without returning OS messages or private paths. Native, Unity, Player, clean-worktree qualification and product acceptance are never established.

## Prior-session anchor input

ANCHOR_SCHEMA.json defines one bounded UTF-8 JSON object supplied on stdin followed by EOF. The mandatory inputs are independent prior SHA-256 anchors for the index, admission and approval, the prior indexed-original count, and the prior complete-archive total including the index. Each digest object's separate prior byte count can be an exact bounded integer or null. Null explicitly means that a separate length was not retained; it does not cause a prior length to be invented.

The index's SHA-256 always matches its supplied prior anchor. A supplied index length is also compared. The indexed original count and sum of indexed original lengths plus actual bounded index bytes must equal the separately supplied prior count and total. The indexed APPROVED_SCOPE entry must match its supplied prior SHA-256 and any supplied prior length. CAPTURE_IDENTITY.localAdmission must match the prior admission SHA-256 and any supplied prior length, while its embedded approval digest must match the prior approval SHA-256.

The five selected indexed JSON records require exact byte count, SHA-256 and Git blob comparisons against the anchored index. The index excludes itself: no independent index Git-blob comparison is claimed. The historical all-original check remains historical. No fresh all-original verification is claimed, and no stream payload is read to create such a claim.

Missing independent digests/count/total stop the operation before archive access. It is not acceptable to create an allegedly prior anchor by reading the current subject. Source publication does not supply the user's private anchors. Later Local use requires their actual independent session basis and the applicable concrete scope decision.

## Filesystem and parser implementation

FileSetReader opens and holds the no-follow descriptor chain from `/`, the fixed private archive root, and each selected file. Named and held identities are compared before and after reading and at final validation. Endpoints must be regular, single-link files owned by the current Local session UID with mode 0600; the archive root must have that owner and mode 0700. Ancestors retain ordinary system-directory modes. Endpoint opens include O_NONBLOCK so a substituted FIFO cannot block before file-shape refusal. No directory enumeration or mode repair is performed.

Fingerprints include device, inode, mode, owner/group, link count, size, mtime and ctime. Access time is excluded because an authorized read may update it. The complete held ancestry is checked conservatively; unrelated concurrent namespace changes in a shared ancestor can cause refusal. These are point checks, not continuous custody or proof against an undetectable change-and-restoration interval.

Limits are enforced by implementation:

| Boundary | Limit |
| --- | --- |
| Index | 65,536 bytes, or a smaller supplied prior length |
| Each selected indexed JSON | Its indexed length and 524,288 bytes |
| Aggregate acquired archive bytes, including index | Minimum of 1,048,576 and supplied prior complete-archive total |
| Chunk | 65,536 bytes, with no file EOF over-read |
| Archive operation | One 120-second deadline checked around operations/reads and before result release |
| Anchor stdin | At most 4,096 accepted bytes; at most 4,097 acquired including an overflow probe; EOF required within a separate 120-second deadline |
| Output | One complete ASCII JSON record, at most 32,768 bytes |
| Source-index constraints | At most 151 originals, 72 commands, 1 MiB per stream, 28 MiB aggregate retained streams, 32 MiB complete archive |

Deadlines do not preempt a blocked kernel syscall. Every owned descriptor is closed on success or failure. Fixed failure causes distinguish missing input, denied access, symlink/component refusal and other failures. No raw exception text is returned.

Strict JSON rejects invalid UTF-8, duplicate keys, NaN/infinity including overflowing exponent forms, overlong integers, excessive nesting/collections and excessive decoded strings. It bounds depth and tokens before the standard decoder allocates its tree. Bounds: depth 32, nodes 20,000, string/key length 262,144, array/object entries 4,096, integer decimal digits 20. Boolean values do not satisfy integer fields.

## Semantic verification and projection

The inventory validator checks fixed source schemas and effects/gates, the command roster/order, repeated global and per-role command copies, typed capture and cleanup facts, location observation chains and fixed path-role bindings. It checks precisely the before/after `paths` and `candidateLookup` equalities required before the original driver archives. Free-space variation remains possible. The earlier precheck can account for a candidate role omitted before later sampling; an earlier parent finding is not erased by a later sampled state.

Git head, tree, source-ref, branch, origin-equivalence and sparse outcomes remain distinct. Accepted optional exit 1 can be complete capture while commandSucceeded is false. Completed comparisons and their findings agree in both directions. Values that must have been assigned before a later query cannot disappear from a blocked row. The last returned query may still fail its post-query admission or parse before its own value is assigned. A repository's inherited failure stage cannot refer to a future host stage.

Host observations must respect source assignment order. Missing capture is ordinarily NotRecorded. Only the exact source-consistent xcodeVersion/unsafe_read_target executable-before refusal establishes the prelaunch boundary. A successfully returned xcode query cannot subsequently claim the executable-read failure it already passed. Before-only observations retain paired equality NotEstablished. No executable or installation provenance follows from an archived hash or link count.

Identity verification checks the exact manifest pin, runtime/admission relationships, embedded approval digest, eight process fixtures, three filesystem checks, fixture roster and source hashes, actual privately hashed wrapped argv, bootstrap/body composition, recorded continuation policy and invocation ledger. The separate selfcheck report was serialized earlier; its equality with the later embedded report is neither required nor claimed. The source-defined embedded report length relationship is checked without opening that separate file.

Integration cross-binds selected Git and every captured Git query's executable-before observation to CAPTURE_IDENTITY's admitted Git, using exactly the original path/digest/typed-identity relationship. An attempted admission mismatch without a capture may retain a different observation. Global stream references must match their index entries and capture byte/digest metadata, with no private-machine streams or unreferenced index streams.

Only validated source IDs, fixed enums, booleans, counts and comparisons leave the program. Unknown recorded finding codes become a fixed unknown-code projection and gap; structural contradictions refuse. Full records, argv, environment values, config contents, paths/origins, machine/boot UUIDs, host-identifying digests and raw/encoded ioreg bytes are excluded. OUTPUT_FORMAT.md specifies lossless command table encoding; it removes repeated field names without omitting an outcome or weakening the output cap.

## Packaging and future invocation

Five readable parts concatenate in fixed order into p01_reconcile_v1.py. build_bundle.py checks Python 3.9 grammar and deterministically generates that artifact and LAUNCH_SPEC.json. The generator is source-host tooling, not a proposed Local command.

A direct full-source `-c` argument exceeded the source host's argument limit during preparation. The literal launch therefore contains a bounded zlib/base85 encoding of the exact standalone source. Before compile it verifies the expected byte count, SHA-256 and one complete compressed stream, with no trailing/unconsumed data. Decoded source is capped at 262,144 bytes; the entire code argument is capped at 65,536. The readable standalone file remains authoritative and its byte-for-byte relationship to the launch is tested. Archive and anchor data never supply executable source.

The proposed launcher is exactly `/usr/bin/python3 -I -S -B -c <pinned literal> --anchors-stdin`, cwd `/`, with the published environment. It creates one Python process and no children. The reader requires a supported CPython Mac runtime, the isolated/no-site/no-bytecode flags, a non-root unchanged session UID and cwd `/`. It does not interpret or project environment values. Installed interpreter and stdlib provenance, same-session attribution, trustworthy caller handling of stdout/stderr/exit, and an applicable Local scope decision remain external requirements. Source tests do not establish them.

Bootstrap import/decode failures are sanitized without relying on a working JSON import. Output-phase interruption returns failure without appending another JSON record. The caller must require a complete record and the documented matching exit status; a truncated stream or interrupted write is not an accepted result.

## Verification and next checkpoint

New tests cover real source-host filesystem behavior, malformed/contradictory synthetic records, source-derived fixture composition, end-to-end fixed-record reads, cross-record bindings, privacy, bounded output, packaging integrity, and launch failure behavior. Synthetic fixtures are labeled as invented and use the original pure fixture definitions where useful; they do not reconstruct a Mac archive. Python 3.9 syntax checks are not a runtime matrix.

After the exact source commit is published, read it back and run the focused suite against those exact bytes. Publish raw source-host output, per-file pins, review resolutions, complete publication delta and canonical-history preservation in a documentation-only handoff child. Independent review may assign PassPreservedRecordReaderSourceOnly or ReturnRequired. It does not authorize Local invocation, publish Local results, change capture policy, admit production, or advance a milestone.
