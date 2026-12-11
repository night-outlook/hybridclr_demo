# Reproduce the outer witness review

Use the Web Linux source environment with CPython 3.12.16 and Git objects for the reviewed commits and this return. The synthetic tests require no native build, installation, actual input or controller. Each test process has a fresh disposable directory, null stdin, separate captured streams and a 20-second timeout. The independent runner uses explicit checks in both configurations.

## Check the publication

Use the externally verified independent return as R. From the repository root, compare `git show -s --format='%H %T %P' REFERENCE` for R, H, P and B with the handoff and [identities](IDENTITIES.json). Confirm each sole parent. Use `git diff --raw --no-abbrev --no-renames` on each parent and child. Match B to P and P to H against the [original contract](../D5B_P01_OUTER_WITNESS_R01_2026-12-11/PUBLICATION_CONTRACT.json), and H to R against [this index](INDEPENDENT_EVIDENCE.json). Git binds the index through the return tree.

For each pin read the exact blob with `git cat-file blob COMMIT:PATH`. Compare its length and SHA-256, and its Git blob ID with `git rev-parse COMMIT:PATH`. Compare both entry points after dropping only the indicated H prefix lengths. Check the prior PE-02 index and command streams at B, preserving the original time text and compiler blank line. The two earlier packets stay read-only.

## Reproduce the six commands

In a disposable source checkout at R, run the following block from the repository root. It reads the three input blobs at P, validates the independent checker and the archived streams, then reruns the bounded checks. The exact process arguments, raw hashes and exit statuses are in [REPLAY.json](REPLAY.json) and [INDEPENDENT_CHECKS.json](INDEPENDENT_CHECKS.json). The two nonempty unit logs may differ only in their elapsed-time field.

```bash
python3 -I -S -B - <<'PY'
import hashlib, json, re, subprocess, tempfile
from pathlib import Path

root = Path("Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10")
here = root / "D5B_P01_OUTER_WITNESS_R01_INDEPENDENT_REVIEW_2026-12-11"
p = "baf256cb84de0afc8206cc67eedbbc0a678a05c8"
h = "da77707cd5dec107a1f6e97b07c2f0dd6affcfda"

def read(name):
    return json.loads((here / (name + ".json")).read_bytes())

def check(data, entry):
    assert len(data) == entry["bytes"]
    assert hashlib.sha256(data).hexdigest() == entry["sha256"]
    assert hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == entry["gitBlob"]
    return data

index = read("INDEPENDENT_EVIDENCE")
assert (index["sourceCommit"], index["evidenceCommit"]) == (p, h)
for name, entry in index["artifactPins"].items():
    check((here / name).read_bytes(), entry)
replay, extra = read("REPLAY"), read("INDEPENDENT_CHECKS")
inputs = {}
for name, entry in replay["sourceInputs"].items():
    data = subprocess.check_output(["git", "cat-file", "blob", p + ":" + name])
    inputs[Path(name).name] = check(data, entry)
single = {"outer_witness.py": check(inputs["outer_witness.py"], extra["subjectPin"]),
          "independent.py": check((here / "checks/independent.py").read_bytes(), extra["testPin"])}
unit = 'import sys,unittest;sys.path.append(".");unittest.main(module="test_outer_witness",verbosity=2)'
vectors = 'import sys,runpy;sys.path.append(".");runpy.run_module("check_vectors",run_name="__main__")'
duration = rb"(?m)^Ran 14 tests in [0-9]+\.[0-9]+s$"
for opt in range(2):
    for kind, cmd, suffix in (
            ("unit", replay["commands"][opt*2], ["-c", unit]),
            ("vectors", replay["commands"][opt*2+1], ["-c", vectors]),
            ("independent", extra["commands"][opt], ["independent.py"])):
        argv = ["python3", "-I", "-S", "-B"] + (["-O"] if opt else []) + suffix
        assert argv == cmd["argv"] and cmd["timeoutSeconds"] == 20
        with tempfile.TemporaryDirectory() as td:
            for name, data in (single if kind == "independent" else inputs).items():
                Path(td, name).write_bytes(data)
            result = subprocess.run(argv, cwd=td, timeout=20, stdin=subprocess.DEVNULL,
                                    capture_output=True)
        assert result.returncode == cmd["exit"] == 0
        for k in ("stdout", "stderr"):
            raw = (here / cmd[k+"File"]).read_bytes() if k+"File" in cmd else b""
            got = getattr(result, k)
            check(raw, cmd[k])
            if kind == "unit" and k == "stderr":
                assert re.sub(duration, b"TIME", got) == re.sub(duration, b"TIME", raw)
            else:
                assert got == raw
        print(opt, kind, "matched")
PY
```

## Interpret the independent checks

The [checker](checks/independent.py) constructs fixtures by field name, then writes explicit byte widths. It tests the declared API with ordinary typed objects and immutable wire bytes. The matrix takes waits in the order absent, unknown, exits 0/2/70 and signal 15. Output sizes are 0, 1, 4,096 and 4,097 with stderr varying fastest. Each mode digest hashes the concatenation of 96 raw record digests. Compare these with [H](../D5B_P01_OUTER_WITNESS_R01_2026-12-11/SOURCE_HOST_EVIDENCE.json).

The single-bit prediction applies only to this empty-output Call with its fixed binding. The timing check separately permutes the middle events with a fixed start, stdin end, submission, creation and final snapshot. The expected chain removes output terminals before testing input order and wait. Additional cases exercise boundary events, sparse clocks, tight limits, transfer failures, typed inputs and substituted context. Every independent success checks the full snapshot bytes, authority and all four unresolved obligations. The independent results are synthetic, with no claim of exhaustive state coverage or operational evidence.
