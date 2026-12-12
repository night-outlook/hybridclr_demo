"""Replay six fixed Web R01 checks from Git objects. Run at the repository root."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


BASE = "528bfe6e1ece7629931275db7092d8c20e66cf93"
HISTORY = Path("Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10")
G1 = Path("Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1")
G2 = HISTORY / "D5B_P01_NATIVE_SUPERVISOR_G2_PREPARATION_R01_2026-12-10"


def packet(name):
    return HISTORY / f"D5B_P01_{name}_R01_2026-12-11"


MATRICES = {
    "EFFECTS_LEDGER": ("ledger", "CHECKS.json", "ledger.py"),
    "BUILD_COMPARISON": ("comparison", "COMPARISON.json", "build_comparison.py source_set.py"),
    "BUILD_CUSTODY": ("custody", "CUSTODY.json", "custody.py interval_cases.py"),
    "ATTEMPT_ELIGIBILITY": ("eligibility", "ELIGIBILITY.json", "eligibility.py history_cases.py"),
}
STORE = packet("ATTEMPT_STORE")
WITNESS = packet("OUTER_WITNESS") / "reference"


def blob(path):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "--no-lazy-fetch", "cat-file", "blob",
         f"{BASE}:{path.as_posix()}"], timeout=30)


def inputs():
    # G1 files (including the Makefile) are literal data for the comparison only.
    units = ("driver backend_darwin control hash json launch packet request fixture "
             "observer private_io store").split()
    for name in ["Makefile", "main.c", "r05_literal.inc",
                 *(u + ext for u in units for ext in (".c", ".h"))]:
        yield G1 / name
    for name in ("BUILD_INPUTS", "EFFECTS", "MISSING_INPUTS", "REQUIREMENTS"):
        yield G2 / (name + ".json")
    for name in ("ATTEMPT_STORE", "OUTER_WITNESS", "PRIVATE_IO_BUDGET"):
        yield HISTORY / f"D5B_P01_{name}_R01_INDEPENDENT_REVIEW_2026-12-11/FINDINGS.json"
    yield STORE / "STATE.json"
    yield STORE / "STORE.tsv"
    yield STORE / "checks/oracle.py"
    for name in ("check_vectors.py", "outer_witness.py", "test_outer_witness.py"):
        yield WITNESS / name
    for name, (stem, _, modules) in MATRICES.items():
        for file in [f"check_{stem}.py", *modules.split()]:
            yield packet(name) / "checks" / file


def match(cwd, expected, *args):
    flags = [] if __debug__ else ["-O"]
    proc = subprocess.run([sys.executable, "-I", "-S", "-B", *flags, *args], cwd=cwd,
                          stdin=subprocess.DEVNULL, capture_output=True, env={}, timeout=30)
    if proc.returncode or proc.stderr or proc.stdout != expected:
        raise RuntimeError(f"replay mismatch for {args} (exit {proc.returncode}, "
                           f"stdout {sha256(proc.stdout).hexdigest()}, "
                           f"stderr {sha256(proc.stderr).hexdigest()})")
    return sha256(proc.stdout).hexdigest()


def matrix(root, name, stem, summary):
    folder = packet(name)
    script = folder / "checks" / f"check_{stem}.py"
    raw = blob(folder / summary)
    digests = {summary: match(root, raw, script),
               "MATRIX.tsv": match(root, blob(folder / "MATRIX.tsv"), script, "matrix")}
    data = json.loads(raw)
    if name == "EFFECTS_LEDGER":
        digests["LEDGER.json"] = match(root, blob(folder / "LEDGER.json"), script.with_name("ledger.py"))
        counts = {k: data[k] for k in ("matrixRows", "conditionalRosterCases", "nearIntegerLimitCases",
                                      "countRefusals", "inputRefusals", "rosterRefusals")}
    elif name == "BUILD_COMPARISON":
        counts = dict(rows=data["rows"], expectedRefusals=data["expectedRefusals"],
                      Unadjudicated=data["counts"]["Unadjudicated"])
    else:
        counts = dict(cases=data["cases"], **data["counts"])
        if name == "BUILD_CUSTODY":
            counts["intervalChecks"] = data["intervalChecks"]["total"]
        else:
            counts["histories"] = data["exhaustive"]["histories"]
    return dict(label=name + "_R01", counts=counts, matchedSHA256=digests)


def run():
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        for path in inputs():
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            (root / path).write_bytes(blob(path))
        checks = [matrix(root, name, stem, summary)
                  for name, (stem, summary, _) in MATRICES.items()]
        table = blob(STORE / "STORE.tsv")
        store = match(root, table, STORE / "checks/oracle.py")
        rows = [r.split(b"\t") for r in table.splitlines()]
        counts = dict(cases=len(rows), complete=sum(r[2] == b"0" for r in rows),
                      prepareFailures=sum(r[1] == b"P" and r[2] != b"0" for r in rows),
                      finalFailures=sum(r[1] == b"F" and r[2] != b"0" for r in rows))
        checks.append(dict(label="ATTEMPT_STORE_R01_ORACLE", counts=counts,
                           matchedSHA256={"STORE.tsv": store}))

        # The vector bytes are embedded in the publication. Never consume its argv.
        evidence = json.loads(blob(WITNESS.parent / "SOURCE_HOST_EVIDENCE.json"))
        expected = evidence["commands"][1]["stdoutText"].encode("ascii")
        vectors = match(root / WITNESS, expected, "-c", "import runpy, sys\n"
                        "sys.path.append('.')\nrunpy.run_path('check_vectors.py', run_name='__main__')")
        data = json.loads(expected)
        counts = {k: data[k] for k in ("originalPinRefusals", "freshPinRefusals", "freshPinEvidenceOnly")}
        counts["modeCases"] = sum(mode["cases"] for mode in data["modes"].values())
        checks.append(dict(label="OUTER_WITNESS_R01_VECTORS", counts=counts,
                           matchedSHA256={"vectorStdout": vectors}))
        return dict(baseCommit=BASE, checks=checks)


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("No arguments accepted")
    print(json.dumps(run(), sort_keys=True, indent=2))
