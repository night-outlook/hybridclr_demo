# Original evidence format and inert inspection

The text files in `archives/` carry two complete evidence bundles. Each bundle is LF-wrapped ASCII base64 of one XZ stream containing a tar archive. The larger CI bundle is split into ordered text parts for bounded Connector reads. Concatenate their exact bytes in the indexed order, adding no separator. `EVIDENCE_ARCHIVES.json` records each part, the complete concatenated text, compressed bytes, expanded tar bytes and every regular-file member by length, SHA-256 and Git blob identity. The CI `logicalPath` identifies the concatenated representation; only its listed `parts` are repository files. These wrappers are newly packaged evidence; the member contents preserve their original bytes.

## Bundle contents and references

- The ordered `CI_EVIDENCE.part*.tar.xz.b64.txt` files preserve all 250 prepared CI files, including complete Connector-issued decoded logs, run/job/step JSON, exact source/workflow originals, method inventories, emitted JSON substrings, reconstructed I2/I3 receipt originals and the auxiliary individual archives referenced by the original CI manifest. Paths in `CI_METADATA.json`, `CI_RECONCILIATION.json` and the CI portion of `METHOD_INVENTORY.json` refer to this bundle's root.
- `HOST_EVIDENCE.tar.xz.b64.txt` preserves the unchanged 45-member host packet: all 16 original stdout/stderr streams, per-command metadata, focused outcomes, old/new runtime and regression originals, pre/post checks, actual harness scripts and a nested `SOURCE_SNAPSHOT.tar.xz`. The nested archive contains exactly 94 source files; its compressed, expanded and member identities are also listed. Recorded absolute host paths describe where Primary ran; corresponding archive members use the suffixes `logs/`, `runs/` and `originals/`.

Provider and host timestamps remain inside the original metadata. Tar entry timestamps and ownership are packaging metadata and supply no execution or custody evidence. Connector metadata returned as structured JSON was stored as documented by the CI manifest; decoded job-log strings were encoded back to UTF-8 without newline or BOM normalization. No binary-provider ZIP identity is claimed.

## Bounded read procedure

Use an inert decoder, without importing project modules or executing archived scripts:

1. Read the archive index and verify the selected text file or every ordered part's exact length, SHA-256 and Git blob. For a multipart bundle also verify the exact concatenated text identity. Remove only ASCII wrapping whitespace for strict base64 decoding; verify the compressed identity.
2. Decompress one complete XZ stream with explicit memory and output limits. Refuse trailing streams/data, incomplete input and output beyond 128 MiB. Verify the expanded tar identity before inspecting members.
3. Open the tar in memory/read-only mode. Reject absolute names, `..` path components, duplicate names, links and every non-regular-file member. Limit to 2,000 members and 48 MiB per member. Compare the complete ordered member roster and every length/hash/blob with the index. Read members as data; extraction is unnecessary.
4. For the host source snapshot, apply the same read-only XZ/tar checks to the separately indexed nested archive. Its 94 member bytes must match `SOURCE_INPUTS.json` for that subset. The three additional planning documents in the 97-file input inventory remain committed repository inputs.
5. Inspect the preserved full logs and actual records. CI emitted JSON records preserve the exact substring bytes and log offsets, rather than a newly serialized approximation. Receipt chunk manifests retain names, contiguous offsets, advertised lengths and SHA-256 values. The eleven I3 streams use XZ; the three I2 streams use gzip. Their later auxiliary archival XZ wrappers do not change the reconstructed original bytes.

`ORIGINAL_BYTE_AUDIT.json` is a separate inert integrity audit over available base64/UTF-8 records in CI transcripts/receipts and 25 host transcript records. It records 465 distinct original byte sequences, 726 occurrences and exact checks where declared length, SHA-256, Git blob or commit identity exists. JSON originals are inspected recursively without reserialization for identity. `INERT_ORIGINAL_BYTE_AUDIT.py` is the actual bounded Primary audit utility, with the recorded Primary scratch paths; it is supplied for source inspection, not as a requested reviewer command. Host transcript record paths in the audit identify JSON substrings from the stated original stdout log and line, not additional external files needed to recover the bytes.

## Scope limits

The byte audit covers only its listed fields and original inputs. It neither supplies missing originals nor performs a full semantic replay of inherited controller executions. Captured stream prefixes retain their declared digest scope. Missing fixture signature keys, changed-plan after-mutation bytes, production origin/time, Mac state and continuous custody remain unavailable or unqualified as originally recorded.

The mixed RED packet is explicitly parent observation/collector runtime plus corrected new regression tests. Its two failing methods and two passing controls remain separate from the corrected-source GREEN run. Method totals, repeated method executions, modeled cases and partial instrumented subtest counters are distinct quantities. The final independent verdict is still required.
