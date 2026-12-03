"""Trusted, source-host observation of the closed V3 runner in a fresh isolated interpreter."""
import base64
from contextlib import redirect_stdout
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
from types import ModuleType

LOCAL = "Tools/AssemblyShadow/R03IR/D5Local/"
ADMISSION = "Tools/AssemblyShadow/R03IR/D5Admission/"
ENVELOPE = LOCAL + "d5b_executable_envelope_v3.json"
LITERAL = "APPROVED_EXECUTABLE_ENVELOPE_BLOB"
FILES = {
    "adapter": LOCAL + "d5b_plan_authority_adapter_v2.json",
    "boundary": LOCAL + "d5b_closed_authority_v3.py",
    "compiler": LOCAL + "d5b_plan_authority_contract_v2.py",
    "entry": LOCAL + "run_d5_local_v3.py",
    "legacyPlan": LOCAL + "d5b_local_admission_plan_v1.json",
    "preflight": ADMISSION + "d5b_rr5_source_preflight.py",
    "profile": ADMISSION + "d5b_rr5_source_preflight_v1.json",
    "writer": LOCAL + "d5b_local_admission_v3.py",
}
# The writer pins refer to H. A is checked by reversing the single declared replacement.
FIXED = {
    "adapter": ("109b79368e6a4924e1f2c4bd70e8e35112c0b2eb", "5d503e64bc0cf04e67ee2bdefd18cc3ae24a66bcdcebf7114b2191ee7f456ad8"),
    "boundary": ("ea144daf2e3c08f4cde91ef03914633d1b47c464", "d5d280f4c8baf5ff707f7bb86ab70b415ce9fa8442a40a8e2c80c1bf02878c27"),
    "compiler": ("8d19e67aaff8896cd98af4e5102fc2c265b83fd0", "1bfab8ecd01bc3daea42e23112310950dab3f0f498f0c701be1204fd66654d81"),
    "entry": ("8d43d7bb45d6a9d91b5636e22a620de85cfd1483", "4b3f7a84ba0a218cb9a4f9b6ccfc5e25bf37f4d5b2be0dfb68bc6679a0f11816"),
    "legacyPlan": ("5c0ab7a6d788ebd5adf57f1fddc567ba700632e9", "5f9b95430d5f163b24aa6bca222ac7fffe54835e110bad21bbb60f8fc48068d5"),
    "preflight": ("81e7c3a2eaccb77bff2515c91b173558e4eeba2f", "de00a8b3fbdfd772bb5d932df9c55963b0616cefd2b6cd36a2accb2e370d8797"),
    "profile": ("9956ea49656dc8337f9ab177c40faf29ea20c397", "cf4370bb5cbe34d345491c9e5f4e52ec5fdab9889798f6152e413e2d6d45dcd7"),
    "writer": ("5137dc0426b0c482784fdb88fad0998f018c420d", "9092e25de79d0cda9242e8e42d0e59295ecc4f775b21b5412f2a9741bb289dd7"),
}
IMPORTS = {("entry", "writer"), ("writer", "compiler"), ("writer", "preflight"),
           ("writer", "boundary")}
DATA_EDGES = {("writer", "legacyPlan"), ("writer", "adapter"), ("compiler", "legacyPlan"),
              ("compiler", "adapter"), ("preflight", "profile")}
CONSUMERS = (("writerReader", "writer", "read_bound_plan"),
             ("nestedCompiler", "compiler", "compile_plan_contract"),
             ("profileConsumer", "preflight", "checked_profile"))
LIMIT = 1024 * 1024
COMPILER_REPORT = "03e47a8b09a182a0165953646d381f99328dad08bdafddb25c31b1df7121c2a3"
PROFILE_VALUE = "f994531abad662bd701aa4077b48955ec4d16a04e460f1cf9bdef17bb0930ffa"
OPERATION = "af424a20a803e69eef738c74e35033cdf1251062b33af823562d461c044180be"


def _need(condition, why):
    if not condition:
        raise ValueError(why)


def _json(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def _pins(raw):
    return (hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest(),
            hashlib.sha256(raw).hexdigest())


def _read_regular(path):
    _need(path.is_absolute() and path.resolve(strict=True) == path, "Aliased input: " + str(path))
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(fd)
        _need(stat.S_ISREG(info.st_mode) and not info.st_mode & 0o111 and info.st_size <= LIMIT,
              "Expected bounded 100644 input: " + str(path))
        raw = stream.read(LIMIT + 1)
        _need(len(raw) == info.st_size, "Incomplete input: " + str(path))
        return raw


def _edges(pairs):
    return [{"from": left, "to": right} for left, right in sorted(pairs)]


def _verified_rows(raw, publication):
    _need(set(raw) == set(FILES) | {"envelope"}
          and all(type(data) is bytes and len(data) <= LIMIT for data in raw.values()),
          "Incomplete or oversized runtime snapshot")
    envelope_blob, envelope_sha = _pins(raw["envelope"])
    _need(publication["envelope"] == {"path": ENVELOPE, "gitBlob": envelope_blob, "sha256": envelope_sha},
          "Original envelope differs from verified publication")
    writer_path = FILES["writer"]
    source_writer = {"path": writer_path, "mode": "100644", "blob": FIXED["writer"][0]}
    _need(publication["sourceWriter"] == source_writer, "Wrong source writer")
    assigned = (LITERAL + ' = "' + envelope_blob + '"\n').encode("ascii")
    _need(raw["writer"].count(assigned) == 1, "Wrong transformed runner literal")
    restored = raw["writer"].replace(assigned, (LITERAL + " = None\n").encode("ascii"), 1)
    _need(_pins(restored) == FIXED["writer"], "Wrong executable writer source")
    runner_blob = _pins(raw["writer"])[0]
    _need(publication["runner"]["writer"] == {**source_writer, "blob": runner_blob},
          "Runner writer differs from verified publication")
    rows = []
    for role, path in FILES.items():
        oid, sha = _pins(raw[role])
        _need(role == "writer" or (oid, sha) == FIXED[role], "Fixed input differs: " + role)
        rows.append({"module": role, "scope": "runner", "kind": "code" if path.endswith(".py") else "data",
                     "path": path, "mode": "100644", "blob": oid, "sha256": sha})
    return rows


def _capture(runner_root, publication):
    root = Path(runner_root)
    trusted = Path(__file__).absolute()
    _need(root.is_absolute() and root.resolve(strict=True) == root and root not in trusted.parents,
          "Expected a distinct canonical runner and independently installed trusted host")
    trusted_raw = _read_regular(trusted)
    raw = {role: _read_regular(root / path) for role, path in FILES.items()}
    raw["envelope"] = _read_regular(root / ENVELOPE)
    rows = _verified_rows(raw, publication)
    writer_path = FILES["writer"]
    oid, sha = _pins(trusted_raw)
    rows.append({"module": "bootstrap", "scope": "trustedHost", "kind": "code", "path": str(trusted),
                 "mode": "100644", "blob": oid, "sha256": sha})
    inventory = {
        "transformation": {"kind": "ReplaceClosedLiteralWithEnvelopeGitBlob", "writerPath": writer_path,
                           "literal": LITERAL, "sourceValue": None, "replacementCount": 1,
                           "envelopePath": ENVELOPE, "envelopeMode": "100644"},
        "runtime": sorted(rows, key=lambda row: row["module"]), "imports": _edges(IMPORTS),
        "dependencies": _edges(DATA_EDGES),
        "entry": {"module": "entry", "callable": "main"},
        "consumers": [{"role": r, "module": m, "callable": f} for r, m, f in CONSUMERS],
        "authorityCallables": [{"role": "trustedBootstrap", "module": "bootstrap", "callable": "observe_runner"}],
        "controller": None,
    }
    return inventory, raw, trusted_raw


def make_inventory(runner_root, publication):
    """Prepare C before review. Actual consumption requires the separately bound inventory."""
    return _capture(runner_root, publication)[0]


def _run_entry(which, runner_root, raw, publication, evidence):
    # The worker is itself an invocable entry. Check every code original before
    # compile, even if someone supplies its input protocol outside the host.
    _verified_rows(raw, publication)
    loaded, calls, imports = {}, [], []
    originals = {r: raw[r] for r in ("legacyPlan", "adapter", "profile", "envelope")}
    watched = {"entry": "main", "writer": "seal", "compiler": "compile_plan_contract",
               "preflight": "checked_profile", "boundary": "deny_admission"}

    def load(role):
        if role in loaded:
            return loaded[role]
        path = str(runner_root / FILES[role])
        name = "_d5b_attested_" + role
        _need(name not in sys.modules, "Occupied project module")
        module = ModuleType(name)
        module.__file__ = path
        sys.modules[name] = module  # dataclasses needs its defining module during initialization
        exec(compile(raw[role], path, "exec", dont_inherit=True), module.__dict__)
        loaded[role] = module

        def attested_import(target):
            _need((role, target) in IMPORTS, "Undeclared project import")
            imports.append((role, target))
            return load(target)

        if role in ("entry", "writer"):
            _need(module._attested_import is None, "Expected unbound project loader")
            module._attested_import = attested_import
        return module

    def trace(frame, event, arg):
        if event != "call":
            return
        namespace = frame.f_globals
        name = namespace.get("__name__", "")
        if not name.startswith("_d5b_attested_"):
            return
        role = name[len("_d5b_attested_"):]
        func = frame.f_code.co_name
        if watched.get(role) != func and (role, func) != ("writer", "read_bound_plan"):
            return
        owner = loaded[role]
        _need(namespace is owner.__dict__ and getattr(owner, func).__code__ is frame.f_code
              and frame.f_code.co_filename == str(runner_root / FILES[role]), "Unexpected callable owner")
        if role == "compiler":
            _need(frame.f_locals["legacy_plan_raw"] is originals["legacyPlan"]
                  and frame.f_locals["adapter_raw"] is originals["adapter"], "Compiler originals changed")
        if role == "preflight":
            _need(frame.f_locals["raw"] is originals["profile"], "Profile original changed")
        calls.append(role + "." + func)

    sys.setprofile(trace)
    try:
        # These stand-ins exercise the actual refusal. Neither path interprets them as authority.
        substitutes = evidence
        if which == "cli":
            argv = ["--execute"]
            for proof in substitutes:
                argv.extend(["--evidence", _json(proof).decode("ascii")])
            out = io.StringIO()
            with redirect_stdout(out):
                status = load("entry").main(argv, originals=originals)
            _need(status == 1, "CLI did not deny")
            report = json.loads(out.getvalue())
        else:
            _need(which == "direct", "Unknown runner entry")
            status = None
            report = load("writer").seal(originals=originals, evidence=substitutes)
    finally:
        sys.setprofile(None)
    expected_calls = ["writer.seal", "writer.read_bound_plan", "compiler.compile_plan_contract",
                      "preflight.checked_profile", "boundary.deny_admission"]
    if which == "cli":
        expected_calls.insert(0, "entry.main")
    _need(calls == expected_calls, "Incomplete executable call trace")
    expected_imports = IMPORTS if which == "cli" else IMPORTS - {("entry", "writer")}
    _need(set(imports) == expected_imports and len(imports) == len(expected_imports),
          "Incomplete project imports")
    config = report["configuration"]
    _need(hashlib.sha256(_json(config["compiler"])).hexdigest() == COMPILER_REPORT
          and hashlib.sha256(_json(config["profile"])).hexdigest() == PROFILE_VALUE
          and hashlib.sha256(_json(config["operation"])).hexdigest() == OPERATION == config["operationSpecSha256"]
          and config["envelopeGitBlob"] == _pins(raw["envelope"])[0], "Configuration result differs")
    denial = {k: v for k, v in report.items() if k != "configuration"}
    expected = {"result": "DryAdmissionDenied", "missing": [
        "ExternallyPinnedQ", "AuthenticatedUserDecision", "IndependentExecutableReview",
        "PhysicalCustody", "LiveControllerSession"], "canDispatch": False, "canWrite": False,
        "outputCreated": False, "D5BLocalExecution": "NotAuthorized", "D5LocalValidation": "NotAuthorized",
        "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION"}
    _need(_json(denial) == _json(expected), "Incomplete closed authority result")
    return {"report": report, "imports": _edges(imports), "calls": calls, "exitCode": status,
            "presentedSubstitutes": substitutes}


def observe_runner(runner_root, publication, *, expected_inventory, evidence=None):
    """Consume an externally authenticated C inventory after full publication verification."""
    inventory, raw, trusted = _capture(runner_root, publication)
    _need(_json(inventory) == _json(expected_inventory), "Externally pinned closure inventory differs")
    # Each path gets a fresh Python, fresh compiler and private module namespace.
    # Pass the originals themselves. Nothing on an ambient import path selects project code.
    data = {k: base64.b64encode(v).decode("ascii") for k, v in raw.items()}
    worker = "__file__ = " + repr(str(Path(__file__).absolute())) + "\n" + trusted.decode("utf8")
    substitutes = [publication["envelope"]["gitBlob"]] if evidence is None else list(evidence)
    entries = {}
    for which in ("cli", "direct"):
        result = subprocess.run([sys.executable, "-I", "-S", "-B", "-c", worker],
                                input=_json([which, str(runner_root), data, publication, substitutes]), capture_output=True,
                                cwd="/", timeout=30, check=False)
        _need(result.returncode == 0, "Trusted closure worker failed: " +
              result.stderr.decode("utf8", errors="replace")[-1200:])
        entries[which] = json.loads(result.stdout)
    return {"result": "ClosedRunnerConfigurationObserved", "inventory": inventory, "entries": entries,
            "authority": {k: v for k, v in entries["direct"]["report"].items() if k != "configuration"}}


if __name__ == "__main__":
    _need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "Use isolated Python -I -S -B")
    entry, root, data, publication, evidence = json.load(sys.stdin)
    print(json.dumps(_run_entry(entry, Path(root), {k: base64.b64decode(v, validate=True)
                                                   for k, v in data.items()}, publication, evidence), sort_keys=True))
