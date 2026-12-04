# Evidence format and independent inspection

This packet contains source-host fixture evidence. Decoding an archive does not authorize a project run or establish independent acceptance. Inert JSON/AST/hash/Git inspection is permitted; importing or executing project modules, rerunning tests and dispatching CI are outside this handoff.

## Raw logs and original archives

`i3_ci_evidence/CI_I3.log`, `CI_I2.log`, `CI_S4.log` and `CI_RETAINED.log` preserve the final jobs' decoded UTF-8 log bytes, including the original BOM. `CI_METADATA.json` separately records job/run conclusions, exact source SHAs and URLs. The intermediate I3 logs retain their own source identities and are excluded from final-source reconciliation. Host aggregate and individual logs are under `i3_host_evidence/`; individual copies do not count as additional executions.

The I3 workflow prints `I3_RECEIPT <name> <decoded-byte-length> <sha256> xz`, followed by `I3_BYTES <name> <base64-offset> <chunk>`. Original timestamps remain in the logs. The reconciler strips only logging prefixes for parsing, requires contiguous offsets and canonical base64, decodes exactly one XZ stream, and checks the original byte length and SHA-256 before parsing JSON. It preserves deliberately malformed fixture objects; a negative input is not silently repaired.

`EVIDENCE_ARCHIVES.json` indexes separately armored copies of those original JSON bytes, the host controller ledger, controller RED/GREEN ledgers and the intermediate controller-death receipt. Stored `.json.xz.b64` files wrap base64 at 76 columns with a final LF. Recompression is only a publication transport; decoded original bytes are unchanged. Each row records stored, compressed and decoded lengths, SHA-256 values and Git blob identities.

For example, the following standard-library arithmetic checks an indexed archive without importing project code. Use an isolated evidence workspace and the exact pushed packet. It does not write or execute the decoded content.

```python
import base64, hashlib, json, lzma
from pathlib import Path

packet = Path("path/to/copied/evidence-packet")
index = json.loads((packet / "EVIDENCE_ARCHIVES.json").read_bytes())
for row in index["archives"]:
    stored = (packet / row["path"]).read_bytes()
    encoded = b"".join(stored.splitlines())
    compressed = base64.b64decode(encoded, validate=True)
    assert base64.b64encode(compressed) == encoded
    raw = lzma.decompress(compressed)
    for stage, data in (("stored", stored), ("xz", compressed), ("decoded", raw)):
        expected = row[stage]
        assert len(data) == expected["bytes"]
        assert hashlib.sha256(data).hexdigest() == expected["sha256"]
        header = b"blob " + str(len(data)).encode("ascii") + b"\0"
        assert hashlib.sha1(header + data).hexdigest() == expected["gitBlob"]
    json.loads(raw)
```

## Method and byte reconciliation

`EVIDENCE_RECONCILIATION.json` is the complete output of `analyze_i3_evidence.py`; `METHOD_INVENTORY.json` presents the method identities and overlap arithmetic. The script uses only Python's standard library. It parses source ASTs without importing project code, derives ordered suites from the actual workflows, reconciles emitted `__main__.Class.method` identities and suite outcomes, verifies the first checkout commit in every final CI log, and authenticates the available original records and Git object bytes. Its limitations are stated in its output: it does not independently authenticate acquisition, verify provider signatures, reconstruct all H/A repository trees from the partial capture, replay runtime semantics or establish physical authority.

The script's expected review workspace has this packet's `SOURCE_INPUTS.json`, `i3_host_evidence/` and `i3_ci_evidence/`, plus the 84 exact fetched files rooted at `connector_source/hybridclr_demo/`. Obtain those files through the Connector at the tested source commit listed in the manifest. `--root` can point to that isolated copied workspace. Running the optional reconciler there is inert evidence arithmetic, not a project test; it writes a new reconciliation summary and decoded originals only in the copied workspace. The committed script is a readable statement of Primary's checks, not an independent verdict.

`PRIMARY_HOST_RUNNER.py` is the harness used for the Primary disposable host run. It is archived for provenance and is not assigned for execution by the independent reviewer. Its absolute paths in issued logs identify the Primary scratch snapshot, not Mac checkout verification.

## Original-versus-projection boundaries

`CASE_OUTCOMES.json` is a selected projection of the final original receipts. Null retains a recorded unknown; absent fields were not recorded. The originals remain authoritative for complete facts. Command exit, response delivery, writer return, filesystem existence and structure are separate observations. A later duplicate-attempt report in the controller-death case is not a return from the terminated bootstrap.

`PROJECTION_CORRECTION.json` retains the exact intermediate discrepancy and its original byte identity. Its immutable sidecar recorded 11 events and 30 queries; the old parsed projection incorrectly accumulated later follow-up entries. Final source detaches those lists and asserts full equality before and after subsequent checks. The corrected final receipt remains an in-progress predeath observation. No archived intermediate bytes were rewritten to conceal the discrepancy.

One supplied pin pair remains unresolved by the reconciler: `/failureInjection/after` in the changed-input receipt names mutated legacy-plan bytes without separately archiving those bytes. It remains a pin-only observation, not a verified captured after-original. The eight original authorization records and runtime originals remain available. See the exact row in the full reconciliation output and Primary evidence summary.

Provider principals, decision/review origin, clock and custody are fixture claims. Git/process mechanisms and pinned sibling checkout contents were exercised in disposable hosted fixtures using private-file transport. Production HTTPS/ref administration, continuous custody, real Mac/toolchain facts, real Player coverage and production grant/dispatch remain unqualified.
