# I4 evidence format and inert verification

This packet preserves source-host evidence for independent source inspection. Reading JSON, source AST, original bytes and Git objects is distinct from executing project modules, tests, a controller, a writer or a physical collector. No runtime replay is assigned by this handoff.

## Source, workflow and tree identities

`SOURCE_INPUTS.json` binds 96 captured source/workflow/document inputs to exact tested source `ec37ebe69fd98d21fdf92c6b4b561e099c5c3f56`, tree `7a221e353fa7e5921369b1c39a517547586fff7f`. The 84 earlier inputs retain their accepted blobs; 12 additions were uploaded and independently read back at that exact source. This file inventory is not represented as the entire repository.

`SOURCE_TREE_DELTA.json` supplies original Connector responses for both commits and 29 complete nonrecursive trees. Its frontier comparison reconstructs every captured tree ID and covers unchanged subtrees by their equal IDs/modes. It verifies exactly 12 added blobs and no changed existing entry. Git SHA-1 uses the ordinary object header: `b'blob ' + decimal_byte_length + b'\0' + original_bytes`. Tree IDs require actual Git entry ordering, directory ordering as if a trailing slash were present, mode without leading zero, UTF-8 name, NUL and the 20 raw object-ID bytes. The archived inert verifier's exact text is available for inspection.

The evidence-containing commit is a separately resolved documentation-only commit with the tested source as its sole parent. Verify that relation and the complete child comparison externally. `CANONICAL_PREFIX_PRESERVATION.json` records each prepended canonical header and original suffix identity. LOCAL_VALIDATION and RETURN_TO_WEB must remain unchanged. No file tries to embed its own future containing commit.

[EVIDENCE_PUBLICATION_FILES.json](EVIDENCE_PUBLICATION_FILES.json) lists all evidence-child files except that inventory itself, with mode, byte count, SHA-256 and Git blob identity. Its own identity is supplied by the containing Git tree, avoiding a self-hash cycle. The complete tree comparison must match those files plus the inventory and must preserve all other source paths.

## Raw logs and method arithmetic

`logs/HOST_TESTS.log` contains the four final source-host suite invocations and combined original stdout/stderr. `HOST_METADATA.json` records actual argv, exit codes, environment description and before/after source identity. `logs/CI_I4.log`, `CI_I3.log`, `CI_I2.log`, `CI_S4.log` and `CI_RETAINED.log` preserve the Connector-issued decoded log text, including original BOM/newlines. The raw HTTP transfer encoding is not claimed archived. Provider run/job/step metadata and exact source heads are in `CI_METADATA.json`.

The AST/log reconciliation binds each class/method to its source file and actual workflow invocation order. A unittest docstring may produce a second display line; that line is checked against the source AST before normalization, and original line numbers are retained. The actual raw log is never rewritten. Method identity is source path plus class and method, not merely the displayed function name.

The five scoped CI groups total 880 executions / 841 distinct methods. The extra 39 executions are the same retained V1 plan methods appearing in two workflows. The 121-method local run repeats I4 methods, yielding 1,001 combined executions / 841 distinct methods. Individual suite copies, intermediate RED/GREEN runs and the analyzer's own execution are not extra product-test successes. Subtest telemetry is separate: 376 reported rows in two instrumented I4 suites per host/CI run, with the total across all four suites unknown.

An `OK` transcript records a fixture outcome; it does not independently authenticate the producer or qualify a production actor. Run/job success is separately recorded, and cancelled ancillary workflows are never counted as passed. The full logs, exact source and original fixture descriptions remain the evidence to inspect.

## Original archives

`EVIDENCE_ARCHIVES.json` indexes 29 ASCII files under `archives/`. Each is base64 of exactly one XZ stream, followed by a newline. The index records the archived file's byte length, SHA-256 and Git blob, the compressed-byte identity and the decoded original's byte length, SHA-256 and Git blob. Full original JSON bytes remain available; their hash is not replaced by a hash of reserialized JSON.

The archives contain 15 distinct decoded I4 fixture/telemetry records (21 references in logs), all 11 original I3 receipt records, the 2,065-object decoded byte bundle, the fifth finding's RED source/test originals and the exact text of three inert analysis utilities. The complete I3 receipt originals retain their shared inputs even when a separate byte index deduplicates equal originals. The raw CI log also contains the original `I3_RECEIPT` and `I3_BYTES` XZ/base64 blocks from which they were decoded.

`DECODED_ORIGINALS.json` retains each original's archive/log pointer and available verified length/hash/completeness metadata. It has 3,919 record references to 2,065 unique byte sequences. A captured prefix remains a prefix when the source reports truncation. A hash with no supplied raw original remains pin-only. The decoded byte bundle uses base64 for each original so arbitrary binary bytes survive losslessly.

The two I4 acyclic-archive references preserve six actual originals in construction order: collection request, observation, fixture review, fixture subject, later assessment basis and claims. Fixture review/subject syntax does not authenticate them or claim that the pure assessor semantically validates their contents. The whole-collector records explicitly identify the substituted historical-S pin, private file transport and host metadata. Receipt fixture identity is separately labeled from disposable AP5 identity; they are not joined into a fictional production qualification.

## Bounded lossless decoding example

Use only a new disposable output directory for decoded data. The following standard-library arithmetic illustrates a single archive check without importing project code. Replace `packet` and `row` with the independently inspected packet directory and one index row; preserve the original bytes before any JSON parsing.

```python
import base64, hashlib, lzma
from pathlib import Path

def identity(raw):
    return {
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "gitBlob": hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest(),
    }

relative = Path(row["path"])
assert not relative.is_absolute() and ".." not in relative.parts
encoded = (packet / relative).read_bytes()
assert len(encoded) <= 16 * 1024 * 1024
assert identity(encoded) == row["archivedFile"]
compressed = base64.b64decode(b"".join(encoded.split()), validate=True)
assert len(compressed) == row["compressedBytes"]
assert hashlib.sha256(compressed).hexdigest() == row["compressedSha256"]
limit = row["original"]["bytes"]
assert type(limit) is int and 0 <= limit <= 256 * 1024 * 1024
decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=128 * 1024 * 1024)
original = decoder.decompress(compressed, max_length=limit + 1)
assert decoder.eof and decoder.unused_data == b""
assert identity(original) == row["original"]
```

For each object in the decoded byte bundle, decode its base64 and compare exact byte length, SHA-256 and Git blob before inspecting content. Names derived from a validated digest can be used in the new output directory; do not extract untrusted path strings into source, history, candidate or production namespaces. No archived script or product needs to execute to perform these checks.

## Analysis provenance and limits

`EVIDENCE_RECONCILIATION.json` records complete supported byte/AST/log/tree/known-join checks with zero mismatches and no missing required inputs. The exact text of `analyze_i4_evidence.py`, its pinned unchanged `analyze_i3_evidence.py` parser, and `verify_source_tree_delta.py` is archived as analysis provenance. They are not product runtime dependencies or a new executable Local handoff. Primary's analysis did not import project modules, rerun a writer or replay authority semantics; original logs and runtime fixtures supply those separate observations.

The first four internal findings' RED log is preserved as `logs/INTERNAL_SCHEMA_RED_UNARCHIVED_SOURCE.log`, with an explicit missing exact pre-fix source original. It is not a reproducible original-code package. `logs/ACYCLIC_RED.log` has the fifth finding's full source/test originals in `archives/acyclic_red_source.xz.b64`; the failure/error describes the old ordering issue. The final exact-source tests are the acceptance evidence, and no draft run is added to their totals.

One retained I3 after-mutation plan entry remains pin-only at `/failureInjection/after`; the report identifies its hashes. It is not upgraded by deriving plausible bytes. Provider signatures, actor origins, actual Mac/volume properties, production HTTPS/ref administration, continuous namespace exclusion, trusted time and physical acceptance remain outside inert byte reconciliation. `CLOSED_NO_LOCAL_EXECUTION` and all closed production flags remain unchanged.
