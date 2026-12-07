# P01 preserved-record reader output

This source-only candidate emits one ASCII JSON record, capped at 32,768 bytes. A later admitted caller must capture stdout, stderr, and the actual process exit. The current packet assigns no Local invocation.

## Dispositions

| Exit | Result | Meaning |
| --- | --- | --- |
| 0 | Complete | Selected-record verification and requested projection completed without gaps. |
| 2 | Partial with readerResult VerifiedSelectedRecords | All selected records and source relationships were verified, with explicit unavailable historical facts. The retained schema has no whole-R04 wrapper digest, so this known gap remains. |
| 3 | StoppedRecordDiscrepancy | A bound, schema, integrity or consistency requirement failed. No partial success projection is emitted. |
| 4 | Unavailable | Required anchor input or admitted Mac runtime is unavailable. |
| 130 | Interrupted | An interrupted operation or output cannot be accepted as normal completion. |
| 74 | Output failure | No accepted complete result is promised. |

A failed output attempt can leave a prefix or even a complete-looking JSON record. Exit 130/74 never establishes completion. Bootstrap failure uses the same fixed disposition envelope, `record=StandaloneReaderSource`, `stage=DecodePinnedSource`. Ordinary failures identify an admitted fixed record/record set and fixed operation stage. No OS error text or private path is returned.

Top-level sections are schemaVersion, toolVersion, requestId, readerResult, result, integrity, provenance, inventory, locations, repositories, host, captureIdentity, gaps and production. The recorded inventory disposition remains separate from readerResult. Integrity flags describe indexed selected records and supplied prior anchors; they do not claim a fresh check of every original. A missing separate anchor length appears as NoSeparateLengthAnchor; its required SHA-256 comparison still occurs.

## Lossless command field table

`inventory.commands` uses FieldTableV1 to keep the complete validated command projection within the existing byte limit:

- `columns`: ordered arrays of field-name components, such as `["capture", "exitCode"]`.
- `count`: number of command outcomes.
- `rows`: one object per outcome, in original sequence.
- Each row has `present`, a lowercase hexadecimal bit mask, and `values`, its ordered present values.
- Bit zero (the least significant bit) corresponds to column zero. Traverse columns in ascending index order; consume one value for every set bit.
- Reconstruct nested objects using the column's field-name components. Lists and empty dictionaries are leaves.
- An absent bit differs from a present `null`, `false`, zero, empty list, or empty dictionary. No command field is dropped.

The field paths come from the reader's validated public projection, never from arbitrary recorded keys. The table contains all of that projection's sequence/group/stage, attempted/capture presence, launch, exit, timeout, output-limit, interruption, completeness, stream counts and cleanup facts. It contains no raw argv/environment, stream digests, UUIDs or original streams.

Repository identities and their comparisons, exact findings, locations, host presence/equality and capture-identity checks remain named JSON objects. Reconciliation can therefore report the most useful facts directly while retaining every command outcome for review. The command table's lossless round trip and absent/null/false distinctions have focused tests. Output over the cap still refuses; the encoding does not permit truncation or a higher limit.
