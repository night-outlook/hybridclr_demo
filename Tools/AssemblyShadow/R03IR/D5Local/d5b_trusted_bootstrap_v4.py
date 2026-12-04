"""Run the V4 dry writer in a fresh process under a separately installed controller.

The shipped CLI is closed. This trusted-host API consumes an independently
provisioned fixture controller. Physical providers and production administration
are unqualified here. Its issued state and product outcomes are separate records.
"""
from __future__ import annotations

import base64
from contextlib import contextmanager
import hashlib
import io
import json
import math
import os
from pathlib import Path
import secrets
import selectors
import socket
import stat
import subprocess
import sys
import time
from types import ModuleType


HERE = Path(__file__).absolute().parent
LOCAL = "Tools/AssemblyShadow/R03IR/D5Local/"
ADMISSION = "Tools/AssemblyShadow/R03IR/D5Admission/"
ENVELOPE = LOCAL + "d5b_executable_envelope_v3.json"
LIMIT = 1024 * 1024
CONTRACT_BLOB = "c73d140bd0299c0e1b8243374c14c053ee875327"
CONTROLLER_BLOB = "a9a25327b08d105811f95e666082be16d57dfd06"
RUNTIME_FILES = {
    "entry": ("runner", LOCAL + "run_d5_local_v4.py"),
    "writer": ("runner", LOCAL + "d5b_local_admission_v4.py"),
    "client": ("runner", LOCAL + "d5b_controller_client_v4.py"),
    "receipt": ("runner", LOCAL + "d5b_local_admission_v2.py"),
    "compiler": ("runner", LOCAL + "d5b_plan_authority_contract_v2.py"),
    "legacyPlan": ("runner", LOCAL + "d5b_local_admission_plan_v1.json"),
    "adapter": ("runner", LOCAL + "d5b_plan_authority_adapter_v2.json"),
    "profile": ("runner", ADMISSION + "d5b_rr5_source_preflight_v1.json"),
    "preflight": ("runner", ADMISSION + "d5b_rr5_source_preflight.py"),
    "bootstrap": ("trustedHost", LOCAL + "d5b_trusted_bootstrap_v4.py"),
    "controller": ("trustedHost", LOCAL + "d5b_authority_controller_v4.py"),
    "publication": ("trustedHost", LOCAL + "d5b_executable_publication_v4.py"),
    "recordParser": ("trustedHost", LOCAL + "d5b_executable_admission_contract.py"),
    "ap1": ("trustedHost", LOCAL + "d5b_activation_publication.py"),
    "ap2": ("trustedHost", LOCAL + "d5b_runner_closure.py"),
    "ap5": ("trustedHost", LOCAL + "d5b_five_identity.py"),
    "identityContract": ("trustedHost", LOCAL + "d5b_identity_configuration_v2.py"),
    "treeFacts": ("trustedHost", LOCAL + "d5b_runner_closure_v2.py"),
}
IMPORTS = {
    ("entry", "writer"), ("writer", "receipt"), ("writer", "preflight"),
    ("writer", "client"), ("receipt", "preflight"), ("receipt", "compiler"),
    ("bootstrap", "controller"), ("bootstrap", "publication"), ("bootstrap", "recordParser"),
    ("bootstrap", "ap5"), ("bootstrap", "identityContract"), ("bootstrap", "treeFacts"),
    ("bootstrap", "ap2"), ("bootstrap", "ap1"), ("controller", "recordParser"),
    ("publication", "ap1"), ("publication", "recordParser"), ("ap5", "ap2"), ("ap2", "ap1"),
}
DEPENDENCIES = {
    ("writer", "compiler"), ("writer", "legacyPlan"), ("writer", "adapter"),
    ("receipt", "legacyPlan"), ("receipt", "adapter"),
    ("compiler", "legacyPlan"), ("compiler", "adapter"), ("preflight", "profile"),
    ("client", "controller"), ("bootstrap", "entry"), ("bootstrap", "client"),
}
WATCHED = {"entry": {"main"}, "writer": {"seal", "read_bound_plan"},
           "receipt": {"read_bound_plan", "inspect_dry_receipt_structure"},
           "compiler": {"compile_plan_contract"}, "preflight": {"checked_profile"},
           "client": {"consume"}}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def pin(raw):
    require(type(raw) is bytes and 0 < len(raw) <= LIMIT, "Bounded original bytes required")
    return {"gitBlob": hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest(),
            "sha256": hashlib.sha256(raw).hexdigest()}


def _read(path):
    path = Path(path)
    require(path.is_absolute() and path.resolve(strict=True) == path, "Canonical runtime file required")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as stream:
        info = os.fstat(stream.fileno())
        require(stat.S_ISREG(info.st_mode) and not info.st_mode & 0o111
                and info.st_nlink == 1 and 0 < info.st_size <= LIMIT, "Ordinary bounded runtime file required")
        raw = stream.read(info.st_size + 1)
    require(len(raw) == info.st_size, "Runtime file changed size")
    return raw


def _source_path(path):
    return HERE.parents[3] / path


def runtime_catalog():
    """Inventory the independently installed source distribution for fixture preparation."""
    return {path: pin(_read(_source_path(path)))["gitBlob"] for _, path in RUNTIME_FILES.values()}


def _edges(pairs):
    return [{"from": left, "to": right} for left, right in sorted(pairs)]


def make_inventory(runner_root, publication, trusted_root=None):
    trusted_root = HERE if trusted_root is None else Path(trusted_root)
    require(trusted_root == HERE, "The installed bootstrap chooses the trusted distribution")
    rows = []
    for role, (scope, source_path) in RUNTIME_FILES.items():
        path = Path(runner_root) / source_path if scope == "runner" else _source_path(source_path)
        identities = pin(_read(path))
        rows.append({"module": role, "kind": "code" if source_path.endswith(".py") else "data",
                     "scope": scope, "path": source_path if scope == "runner" else str(path),
                     "mode": "100644", "blob": identities["gitBlob"], "sha256": identities["sha256"]})
    return {"transformation": {"kind": "ReplaceClosedLiteralWithEnvelopeGitBlob",
            "writerPath": publication["sourceWriter"]["path"], "literal": "APPROVED_EXECUTABLE_ENVELOPE_BLOB",
            "sourceValue": None, "replacementCount": 1, "envelopePath": ENVELOPE, "envelopeMode": "100644"},
            "runtime": sorted(rows, key=lambda row: row["module"]), "imports": _edges(IMPORTS),
            "dependencies": _edges(DEPENDENCIES), "entry": {"module": "entry", "callable": "main"},
            "consumers": [{"role": "writerReader", "module": "writer", "callable": "read_bound_plan"},
                          {"role": "nestedCompiler", "module": "compiler", "callable": "compile_plan_contract"},
                          {"role": "profileConsumer", "module": "preflight", "callable": "checked_profile"}],
            "authorityCallables": [
                {"role": "authorityReader", "module": "controller", "callable": "read_grant"},
                {"role": "recordParser", "module": "recordParser", "callable": "validate_admission_records"},
                {"role": "controllerClient", "module": "client", "callable": "consume"},
                {"role": "trustedBootstrap", "module": "bootstrap", "callable": "execute"}],
            "controller": {"module": "controller", "callable": "dispatch",
                           "endpoint": "FixtureControllerV4", "principal": "fixture-controller"}}


@contextmanager
def _module(path, raw, role):
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "Use Python -I -S -B")
    module = ModuleType("_d5b_i3_" + role + "_" + secrets.token_hex(8))
    module.__file__ = str(path)
    sys.modules[module.__name__] = module
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True), module.__dict__)
        yield module
    finally:
        require(sys.modules.get(module.__name__) is module, "Trusted module registration changed")
        del sys.modules[module.__name__]


@contextmanager
def _contract():
    path = HERE / "d5b_executable_admission_contract.py"
    raw = _read(path)
    require(pin(raw)["gitBlob"] == CONTRACT_BLOB, "Installed immutable contract differs")
    with _module(path, raw, "contract") as contract:
        yield contract


def _capture(originals, pins, catalog):
    with _contract() as contract:
        structural = contract.validate_admission_records(originals, pins)
        basis = contract._parse(originals["basis"])
    runner = Path(basis["locations"]["runnerRoot"])
    inventory = make_inventory(runner, basis)
    require(canonical(inventory) == canonical(basis["closure"]), "Executable inventory differs from independent C")
    raw, paths = {}, {}
    for row in inventory["runtime"]:
        path = runner / row["path"] if row["scope"] == "runner" else Path(row["path"])
        data = _read(path)
        require(pin(data) == {"gitBlob": row["blob"], "sha256": row["sha256"]}, "Runtime original differs")
        raw[row["module"]], paths[row["module"]] = data, str(path)
    with _module(Path(paths["publication"]), raw["publication"], "publication") as publication:
        published = publication.verify_publication(
            Path(basis["locations"]["workspace"]) / "hybridclr_demo", runner,
            basis["sources"], basis["runner"]["ref"], basis["runner"]["commit"], basis["locations"],
            originals["envelope"], pins["envelope"], runtime_catalog=catalog)
    require(canonical(published["runner"]) == canonical(basis["runner"]), "Observed runner publication differs")
    return basis, inventory, raw, paths, structural, published


def _frame_owner(role, frame, modules, raw, paths):
    """Bind an executing code object to the inventoried namespace and original path."""
    namespace = frame.f_globals
    require(frame.f_code.co_filename == paths[role] and namespace.get("__file__") == paths[role],
            "Executed callable file differs")
    if role == "compiler":
        require(namespace.get("__name__") == "_r03_d5b_s1_compiler_" + hashlib.sha256(raw[role]).hexdigest(),
                "Nested compiler namespace differs")
    else:
        require(role in modules and namespace is modules[role].__dict__,
                "Executed callable namespace differs from inventory")
    if role == "client" and "self" in frame.f_locals:
        function = namespace["_Session"].consume
    else:
        function = namespace[frame.f_code.co_name]
    require(function.__globals__ is namespace and function.__code__ is frame.f_code,
            "Executed callable owner differs")


@contextmanager
def _runner_modules(raw, paths, imports, calls, *, trace_enabled=True):
    """Initialize captured code and preserve the exact retained reader's private compiler path."""
    modules, installed = {}, []
    original_path = list(sys.path)
    alias = "d5b_rr5_source_preflight"
    require(alias not in sys.modules, "Ambient profile-reader module is occupied")
    def load(role):
        if role in modules:
            return modules[role]
        if role == "receipt":
            sys.modules[alias] = load("preflight")
            imports.append({"from": "receipt", "to": "preflight"})
        require(role in {"entry", "writer", "receipt", "preflight", "client"}, "Unknown runner import")
        module = ModuleType("_d5b_worker_" + role)
        module.__file__ = paths[role]
        require(module.__name__ not in sys.modules, "Runner module namespace is occupied")
        sys.modules[module.__name__] = module
        installed.append(module.__name__)
        exec(compile(raw[role], paths[role], "exec", dont_inherit=True), module.__dict__)
        modules[role] = module
        if role in {"entry", "writer"}:
            require(module._attested_import is None, "Runner import loader is already installed")
            def attested(target):
                require((role, target) in IMPORTS, "Undeclared executable import")
                imports.append({"from": role, "to": target})
                return load(target)
            module._attested_import = attested
        return module
    role_by_path = {path: role for role, path in paths.items() if role in WATCHED}
    def trace(frame, event, _value):
        role = role_by_path.get(frame.f_code.co_filename)
        if event != "call" or role is None or frame.f_code.co_name not in WATCHED[role]:
            return
        _frame_owner(role, frame, modules, raw, paths)
        if role == "compiler":
            imports.append({"from": "receipt", "to": "compiler"})
        calls.append({"module": role, "callable": frame.f_code.co_name,
                      "file": frame.f_code.co_filename, "ownerVerified": True})
    if trace_enabled:
        require(sys.getprofile() is None, "Trusted worker requires an unused profile trace")
    try:
        if trace_enabled:
            sys.setprofile(trace)
        yield load
    finally:
        if trace_enabled:
            sys.setprofile(None)
        sys.path[:] = original_path
        sys.modules.pop(alias, None)
        for name in installed:
            del sys.modules[name]


def _join_identity(rows, report):
    """Join every actual AP5 checkout directly to its original I row."""
    roles = {"hybridclr_demo", "hybridclr", "hybridclr_unity", "il2cpp_plus", "runner"}
    require(type(rows) is list and len(rows) == len(roles)
            and all(type(row) is dict for row in rows)
            and {row.get("role") for row in rows} == roles, "Original identity roles differ")
    expected = {row["role"]: row for row in rows}
    fields = ("role", "repository", "root", "commit", "ref", "tree")
    require(type(report) is dict and type(report.get("checkoutObservations")) is dict
            and set(report["checkoutObservations"]) == {"before", "after"}, "Missing identity observations")
    for phase, observations in report["checkoutObservations"].items():
        require(type(observations) is dict and set(observations) == roles, "Observed identity roles differ")
        for role, declared in expected.items():
            observed = observations[role]
            require(type(observed) is dict and all(field in declared and field in observed
                    and canonical(observed[field]) == canonical(declared[field]) for field in fields),
                    "Observed identity differs from original I: " + phase + "/" + role)


def _identity(originals, basis, publication, inventory, raw, paths):
    """Use retained AP5 and its complete S4 validator over the current V4 identities."""
    from contextlib import ExitStack
    with ExitStack() as stack:
        modules = {role: stack.enter_context(_module(Path(paths[role]), raw[role], role))
                   for role in ("ap1", "ap2", "ap5", "identityContract", "treeFacts")}
        rows = json.loads(originals["identity"])["checkouts"]
        require(all(row["ref"] == modules["ap1"].SOURCE_REF for row in rows[:-1]),
                "Original I declares a source ref outside retained AP5")
        for row in rows[1:-1]:
            accepted = modules["identityContract"].SIBLING_OBJECTS[row["role"]]
            require(all(row[field] == accepted[field] for field in ("commit", "tree")),
                    "Original I declares an unpinned sibling identity")
        locations = basis["locations"]
        proposal = {"schemaVersion": 1, "kind": "R03D5BFiveIdentityProposalV1",
                    "sourceRef": rows[0]["ref"], "sourcePins": {row["role"]: row["commit"] for row in rows[:-1]},
                    "runner": {key: basis["runner"][key] for key in ("repository", "ref", "commit")},
                    "locations": {key: locations[key] for key in ("workspace", "runnerRoot", "historicalRoots", "evidenceParent")},
                    "authorization": dict(modules["ap1"].CLOSED_AUTHORITY),
                    "scope": "CheckoutAndLiveRefObservationOnly_NoExecutionAuthority"}
        projection = dict(proposal)
        facts = {}
        for row, prefix in ((rows[0], "source"), (rows[-1], "runner")):
            git = modules["ap1"]._Git(Path(row["root"]))
            tree, parents = git.commit(row["commit"])
            require(tree == row["tree"], "Declared immutable tree differs")
            projection[prefix + "Tree"], projection[prefix + "Parents"] = tree, list(parents)
            facts[row["role"]] = modules["treeFacts"]._checkout_tree_facts(modules["ap2"], git, tree)
        projection["checkoutTreeFacts"] = facts
        runner_git = modules["ap1"]._Git(Path(rows[-1]["root"]))
        selected = {row["path"]: row["blob"] for row in inventory["runtime"] if row["scope"] == "runner"}
        selected[ENVELOPE] = pin(originals["envelope"])["gitBlob"]
        projection["selectedRegularFileBytes"] = sum(len(runner_git.object(oid, "blob")) for oid in selected.values())
        for path, oid in selected.items():
            require(runner_git.entry(rows[-1]["tree"], path) == ("100644", oid), "Selected immutable runner file differs")
        proposal_raw = canonical(proposal) + b"\n"
        oid = pin(proposal_raw)["gitBlob"]
        observed = modules["ap5"].observe_five_identities(proposal_raw, oid).report
        modules["identityContract"].validate_identity_report(observed, projection, oid)
        _join_identity(rows, observed)
        return {"proposalOriginal": proposal_raw.decode(), "proposalPins": pin(proposal_raw),
                "projection": projection, "report": observed}


def read_grant(controller, q_commit):
    """Retrieve expected originals from the independently installed controller witness."""
    return controller.read_grant(q_commit)


def _directory(path):
    path = Path(path)
    require(path.is_absolute() and path.resolve(strict=True) == path, "Fixture directory alias")
    info = path.stat()
    require(stat.S_ISDIR(info.st_mode), "Expected fixture directory")
    return {"device": info.st_dev, "inode": info.st_ino}


def _fixture_inspection(controller, basis, session, request, expect_output_present, dispatch_commit):
    """Fresh namespace samples and explicitly synthetic host facts for this fixture backend."""
    q = basis["authorization"]["externalHandoff"]["commit"]
    controller.check_session(q, session, dispatch_commit=dispatch_commit)
    locations = basis["locations"]
    expected_request = {"workspace": locations["workspace"], "historicalRoots": locations["historicalRoots"],
                        "evidenceParent": locations["evidenceParent"], "oneuseName": locations["candidateBasename"],
                        "unity": locations["unityPath"], "sourcePins": {row["role"]: row["commit"] for row in basis["sources"]}}
    require(canonical(request) == canonical(expected_request), "Writer requested another destination or tuple")
    candidate = Path(locations["evidenceParent"]) / locations["candidateBasename"]
    if expect_output_present:
        _directory(candidate)
    else:
        require(not candidate.exists() and not candidate.is_symlink(), "Candidate already exists")
    # The enrolled backend is explicitly a disposable host fixture. These
    # target strings retain their receipt scope and never qualify an actual Mac.
    source_pins = expected_request["sourcePins"]
    host = {"unityExecutable": locations["unityPath"], "unitySha256": locations["unitySha256"],
            "platform": "macOS", "architecture": "arm64", "xcodeVersionOutput": "Fixture provider; Xcode not executed",
            "macosSdkPath": str(Path(locations["unityPath"]).parent),
            "macosClangPath": locations["unityPath"], "xcodeLicenseChecked": True}
    require(hashlib.sha256(Path(locations["unityPath"]).read_bytes()).hexdigest() == locations["unitySha256"],
            "Inert Unity fixture identity changed")
    return {"schemaVersion": 2, "kind": "R03D5BLocalAdmissionInspectionV2",
            "result": "ReadOnlyLocalAdmissionInspectedV2_ExecutionStillUnauthorized",
            "sourcePins": source_pins, "candidate": str(candidate), "workspace": locations["workspace"],
            "source": {"remoteHeads": source_pins, "result": "LocalExactGitAndLiveRemoteSourceOnly"},
            "host": host, "originalS": {"path": locations["historicalRoots"]["originalS"]},
            "historicalRootCount": 6, "historicalRoots": locations["historicalRoots"],
            "custodyIdentity": {"parent": _directory(locations["evidenceParent"]),
                                "history": {role: _directory(path) for role, path in locations["historicalRoots"].items()},
                                "sources": {row["role"]: _directory(Path(locations["workspace"]) / row["role"])
                                            for row in basis["sources"]}}}


def _compare_identities(first, later):
    for field in ("checkoutObservations", "locationObservations", "remoteObservations"):
        for phase in ("before", "after"):
            require(canonical(later["report"][field][phase]) == canonical(first["report"][field]["after"]),
                    "Five-identity observation changed: " + field)


def _send_worker_startup(process, raw, *, timeout=120):
    """Send exact bounded bytes through fresh stdin under one transfer deadline.

    The caller has not written through this stream's Python buffer. Direct
    nonblocking writes leave no buffered bytes for close to flush. Detach first
    so later communicate/cleanup never retries this stdin, including on failure.
    """
    stream = process.stdin
    process.stdin = None
    try:
        require(stream is not None, "Worker startup stdin is unavailable")
        require(type(raw) is bytes and 0 < len(raw) <= 24 * LIMIT,
                "Bounded original worker startup bytes required")
        require(type(timeout) in (int, float) and math.isfinite(timeout) and timeout > 0,
                "Positive finite worker startup timeout required")
        descriptor = stream.fileno()
        os.set_blocking(descriptor, False)
        deadline = time.monotonic() + timeout
        view, offset = memoryview(raw), 0
        with selectors.DefaultSelector() as writable:
            writable.register(descriptor, selectors.EVENT_WRITE)
            while offset < len(view):
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError("Worker startup pipe transfer timed out")
                if not writable.select(remaining):
                    continue
                try:
                    written = os.write(descriptor, view[offset:offset + 65536])
                except (BlockingIOError, InterruptedError):
                    continue
                require(written > 0, "Worker startup pipe made no progress")
                offset += written
    finally:
        if stream is not None:
            stream.close()


def _worker_main(channel_fd):
    """Private trusted-host entry, passed only captured inputs over inherited descriptors."""
    startup_raw = sys.stdin.buffer.read(24 * LIMIT + 1)
    require(len(startup_raw) <= 24 * LIMIT, "Worker startup packet is oversized")
    startup = json.loads(startup_raw)
    require(os.getppid() == startup["parentPid"], "Worker parent changed")
    originals = {role: base64.b64decode(value, validate=True) for role, value in startup["originals"].items()}
    basis, inventory, raw, paths, structural, publication = _capture(originals, startup["pins"], startup["catalog"])
    require(canonical(inventory) == canonical(startup["inventory"]), "Worker closure changed after initial observation")
    supplied = {**originals, **{role: raw[role] for role in ("legacyPlan", "adapter", "profile")}}
    calls, imports = [], []
    outcome = {"result": "WorkerOutcomeUnknown", "entry": startup["entry"], "calls": calls,
               "imports": imports, "returned": None, "entryExitCode": None, "exception": None}
    with socket.socket(fileno=channel_fd) as channel, _runner_modules(raw, paths, imports, calls) as load:
        channel.settimeout(120)
        client = load("client")
        session = client._bootstrap_session(channel, bytes.fromhex(startup["key"]), startup["nonce"], startup["bindings"])
        try:
            if startup["entry"] == "cli":
                from contextlib import redirect_stdout
                captured = io.StringIO()
                with redirect_stdout(captured):
                    status = load("entry").main(["--execute"], originals=supplied, session=session)
                returned = json.loads(captured.getvalue())
                outcome["entryExitCode"] = status
            else:
                require(startup["entry"] == "direct", "Unknown writer entry")
                returned = load("writer").seal(originals=supplied, session=session)
            outcome.update(result="WorkerReturned", returned=returned)
        except BaseException as error:
            fields = {}
            for name in ("attempted", "preexisting", "collision_reported", "commit_visible", "commit_uncertain",
                         "path_identity_uncertain", "cleanup_errors", "failure_diagnostic_attempted",
                         "failure_marker_available", "failure_marker_validated", "inventory_observation", "files", "ledger"):
                if hasattr(error, name):
                    fields[name] = getattr(error, name)
            if hasattr(error, "root"):
                fields["root"] = str(error.root)
            outcome.update(result="WorkerRaised", exception={"type": type(error).__name__,
                           "message": str(error)[:2000], "observations": fields})
    print(json.dumps(outcome, sort_keys=True, allow_nan=False), flush=True)
    if outcome["result"] != "WorkerReturned":
        return 2
    return 0 if outcome["returned"].get("result") == "DryAdmissionWriterReturnedV4" else 1


def _reconcile_failure(receipt, candidate, bound, worker, released, process_exit):
    """Read existing products without recovering a release or inferring writer ownership."""
    writer = receipt._writer_observation(candidate=str(candidate))
    if not released:
        writer.update(outputCreated=False, creationOutcome="NotAttempted", candidateOwnership="NotAcquired",
                      commitVisible=False, commitOutcome="NotCommitted", finalUnlinkAttempted=False,
                      cleanupOutcome="NotNeeded", writerReturnedSuccessfully=False)
    if type(worker) is dict and type(worker.get("exception")) is dict:
        error = worker["exception"]
        fields = error["observations"]
        cleanup = list(fields.get("cleanup_errors", []))
        if error["type"] == "CreationFailure":
            attempted = fields["attempted"]
            creation = ("CollisionReported" if attempted and fields["collision_reported"] else
                        "UnknownAfterMkdirAttempt" if attempted else
                        "PreexistingCandidate" if fields["preexisting"] else "NotAttempted")
            writer.update(outputCreated=None if attempted else False, creationOutcome=creation,
                          candidateOwnership="Unproven" if attempted else "NotAcquired",
                          commitVisible=False, commitOutcome="NotCommitted", finalUnlinkAttempted=False,
                          cleanupOutcome="Failed" if cleanup else "Complete", cleanupErrors=cleanup,
                          writerReturnedSuccessfully=False)
        elif error["type"] == "PartialOutput":
            visible, uncertain = fields["commit_visible"], fields["commit_uncertain"]
            writer.update(outputCreated=True, creationOutcome="Created", candidateOwnership="Owned",
                          commitVisible=True if visible else None if uncertain else False,
                          commitOutcome="Visible" if visible else "UnknownAfterFinalUnlink" if uncertain else "NotCommitted",
                          finalUnlinkAttempted=visible or uncertain,
                          outputPathIdentity="Uncertain" if fields["path_identity_uncertain"] else "NotObserved",
                          cleanupOutcome="Failed" if cleanup else "NotObserved", cleanupErrors=cleanup,
                          writerReturnedSuccessfully=False)
    called = any(row.get("module") == "writer" and row.get("callable") == "seal"
                 for row in (worker or {}).get("calls", []))
    normal_exit = type(process_exit) is int and 0 <= process_exit <= 255
    command = receipt._command_observation(invocationObserved=True,
        writerInvocationObserved=True if called or released else None,
        writerReturnObserved=False if worker and worker.get("result") == "WorkerRaised"
            and worker["exception"]["type"] in ("CreationFailure", "PartialOutput") else None,
        commandReturnObserved=True if normal_exit else None,
        noBuildOrLaunchObserved=True if called or released else None,
        exitCode=process_exit if normal_exit else None,
        responseDelivery="NotObserved")
    return receipt.project_completion(candidate, writer, command, bound)


def _validate_worker(worker, entry, paths, candidate):
    """Validate the entire returned child observation before projecting any outcome."""
    require(type(worker) is dict and set(worker) == {
        "result", "entry", "calls", "imports", "returned", "entryExitCode", "exception"},
        "Worker outcome fields differ")
    require(worker["entry"] == entry and worker["result"] in ("WorkerReturned", "WorkerRaised"),
            "Worker entry or outcome differs")
    require(type(worker["calls"]) is list and type(worker["imports"]) is list,
            "Worker trace must be original lists")
    for row in worker["calls"]:
        require(type(row) is dict and set(row) == {"module", "callable", "file", "ownerVerified"},
                "Worker call fields differ")
        role = row["module"]
        require(type(role) is str and role in WATCHED and type(row["callable"]) is str
                and row["callable"] in WATCHED[role] and row["file"] == paths[role]
                and row["ownerVerified"] is True and (entry == "cli" or role != "entry"),
                "Worker call contradicts the executable inventory")
    for edge in worker["imports"]:
        require(type(edge) is dict and set(edge) == {"from", "to"}
                and type(edge["from"]) is str and type(edge["to"]) is str
                and (edge["from"], edge["to"]) in IMPORTS
                and RUNTIME_FILES[edge["from"]][0] == "runner"
                and (entry == "cli" or edge["from"] != "entry"), "Worker import contradicts the inventory")
    if worker["result"] == "WorkerReturned":
        require(type(worker["returned"]) is dict and worker["exception"] is None,
                "Returned worker carries contradictory exception evidence")
        require((entry == "direct" and worker["entryExitCode"] is None)
                or (entry == "cli" and type(worker["entryExitCode"]) is int
                    and worker["entryExitCode"] in (0, 1)), "Worker entry return differs")
        return
    require(worker["returned"] is None and worker["entryExitCode"] is None,
            "Raised worker carries a successful return")
    error = worker["exception"]
    require(type(error) is dict and set(error) == {"type", "message", "observations"}
            and type(error["type"]) is str and 0 < len(error["type"]) <= 200
            and type(error["message"]) is str and len(error["message"]) <= 2000
            and type(error["observations"]) is dict, "Invalid worker exception")
    observed = error["observations"]
    if error["type"] not in ("CreationFailure", "PartialOutput"):
        require(not observed, "Unknown exception carries ownership evidence")
        return
    booleans = ({"attempted", "preexisting", "collision_reported"} if error["type"] == "CreationFailure"
                else {"commit_visible", "commit_uncertain", "path_identity_uncertain", "failure_diagnostic_attempted"})
    keys = booleans | {"cleanup_errors", "root"}
    if error["type"] == "PartialOutput":
        keys |= {"failure_marker_available", "failure_marker_validated", "inventory_observation", "files", "ledger"}
    require(set(observed) == keys and observed["root"] == str(candidate)
            and all(type(observed[key]) is bool for key in booleans)
            and type(observed["cleanup_errors"]) is list
            and all(type(value) is str for value in observed["cleanup_errors"]),
            "Worker failure ownership fields differ")
    if error["type"] == "PartialOutput":
        require(all(observed[key] is None or type(observed[key]) is bool
                    for key in ("failure_marker_available", "failure_marker_validated"))
                and observed["inventory_observation"] in (
                    "Unavailable", "SnapshotBeforeFailureDiagnostic", "SnapshotAfterFailureDiagnostic")
                and type(observed["files"]) is list and type(observed["ledger"]) is list,
                "Worker partial snapshot types differ")
        names = {"ADMISSION.json", "CELLS.json", "POSTFLIGHT.json", "MANIFEST.json", "LOCAL_BATCH_RESULT.json",
                 "INCOMPLETE.json", "LOCAL_BATCH_STAGING.json", "FAILURE.json"}
        for row in observed["ledger"]:
            require(type(row) is dict and set(row) == {"path", "bytes", "sha256"}
                    and type(row["path"]) is str and row["path"] in names
                    and type(row["bytes"]) is int and 0 <= row["bytes"] <= LIMIT
                    and type(row["sha256"]) is str and len(row["sha256"]) == 64
                    and all(char in "0123456789abcdef" for char in row["sha256"]), "Invalid failure ledger row")
        ledger_names = [row["path"] for row in observed["ledger"]]
        require(observed["files"] == ledger_names and len(set(ledger_names)) == len(ledger_names),
                "Failure filenames and snapshot disagree")


def _worker_json(raw):
    require(type(raw) is bytes and 0 < len(raw) <= 8 * LIMIT, "Worker response byte bound")
    def object_pairs(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "Duplicate worker response key")
            result[key] = value
        return result
    def invalid_constant(_value):
        raise ValueError("Non-finite worker response number")
    def finite_float(value):
        result = float(value)
        require(math.isfinite(result), "Non-finite worker response number")
        return result
    return json.loads(raw.decode("utf-8"), object_pairs_hook=object_pairs,
                      parse_constant=invalid_constant, parse_float=finite_float)


class BootstrapRejected(ValueError):
    def __init__(self, reason, report):
        super().__init__(reason)
        self.report = report


def execute(descriptor, q_commit, *, entry="cli"):
    """Bind a new process to two confirmed controller transitions and inspect its actual output."""
    require(entry in ("cli", "direct"), "Unknown writer entry")
    report = {"result": "ControllerWriterRejected", "entry": entry, "attempted": [], "completed": [],
              "identities": {}, "transitions": [], "worker": None,
              "scope": "DisposableSourceHostFixtureOnly", "physicalQualification": False,
              "productionAuthority": "Unavailable", "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
              "D5LocalValidation": "NotAuthorized", "retryAllowed": False}
    stage = "controller"
    process = None
    controller_path = HERE / "d5b_authority_controller_v4.py"
    controller_raw = _read(controller_path)
    require(pin(controller_raw)["gitBlob"] == CONTROLLER_BLOB, "Installed controller differs from trusted bootstrap")
    with _module(controller_path, controller_raw, "controller") as authority:
        controller = authority.Controller.from_descriptor(descriptor)
        try:
            report["attempted"].append(stage)
            bundle = authority.read_grant(controller, q_commit)
            originals, pins = bundle["originals"], bundle["pins"]
            report["completed"].append(stage)
            stage = "originalsAndPublication"
            report["attempted"].append(stage)
            catalog = runtime_catalog()
            basis, inventory, raw, paths, structural, published = _capture(originals, pins, catalog)
            report.update(structural=structural, publication=published, inventory=inventory,
                          originalPins=pins, catalog=catalog)
            require(basis["authorization"]["externalHandoff"]["commit"] == q_commit, "Wrong external Q pin")
            report["completed"].append(stage)
            stage = "initialIdentity"
            report["attempted"].append(stage)
            initial = _identity(originals, basis, published, inventory, raw, paths)
            report["identities"]["initial"] = initial
            report["completed"].append(stage)
            stage = "worker"
            report["attempted"].append(stage)
            nonce, key = secrets.token_hex(32), secrets.token_bytes(32)
            supplied = {**originals, **{role: raw[role] for role in ("legacyPlan", "adapter", "profile")}}
            bindings = {"q": q_commit, "subjectSha256": pin(originals["subject"])["sha256"],
                        "originalPins": {role: pin(value) for role, value in sorted(supplied.items())}}
            server, child = socket.socketpair()
            server.settimeout(120)
            with server, child:
                program = "\n".join((
                    "import sys, types",
                    "module = types.ModuleType('_d5b_verified_worker')",
                    "module.__file__ = " + repr(str(HERE / Path(__file__).name)),
                    "sys.modules[module.__name__] = module",
                    "exec(compile(" + repr(raw["bootstrap"]) + ", module.__file__, 'exec'), module.__dict__)",
                    "raise SystemExit(module._worker_main(" + str(child.fileno()) + "))", ""))
                process = subprocess.Popen([sys.executable, "-I", "-S", "-B", "-c", program],
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, pass_fds=(child.fileno(),),
                    cwd="/", env={"PATH": os.defpath, "LC_ALL": "C"})
                child.close()
                session = controller.register_session(process.pid, nonce)
                report["workerSession"] = session.descriptor()
                startup = {"parentPid": os.getpid(), "entry": entry, "key": key.hex(), "nonce": nonce,
                           "bindings": bindings, "catalog": catalog, "inventory": inventory, "pins": pins,
                           "originals": {role: base64.b64encode(value).decode() for role, value in originals.items()}}
                _send_worker_startup(process, canonical(startup))
                with _module(Path(paths["client"]), raw["client"], "hostChannel") as channel:
                    sequence, claim, dispatch, released = 0, None, None, False
                    while True:
                        try:
                            request = channel.receive(server, key, nonce, process.pid, sequence)
                        except (channel.ChannelError, OSError) as error:
                            report["channelEnd"] = str(error)[:500]
                            break
                        response = {"result": "Rejected", "value": "Unknown request"}
                        try:
                            require(type(request) is dict, "Expected a worker request")
                            operation = request.get("operation")
                            if operation == "inspect":
                                stage = "postDispatchInspection" if released else "preDispatchInspection"
                                require(set(request) == {"operation", "request", "expectOutputPresent"}
                                        and type(request["expectOutputPresent"]) is bool, "Invalid inspection request")
                                check_record = {"stage": stage, "expectOutputPresent": request["expectOutputPresent"],
                                                "completed": False}
                                report.setdefault("namespaceChecks", []).append(check_record)
                                observed = _fixture_inspection(controller, basis, session, request["request"],
                                    request["expectOutputPresent"], dispatch.commit if dispatch else None)
                                check_record["completed"] = True
                                response = {"result": "Confirmed", "value": observed}
                            elif operation == "consume":
                                require(set(request) == {"operation", "originalPins", "configuration"} and not released
                                        and claim is None and dispatch is None, "Repeated worker consumption")
                                require(canonical(request["originalPins"]) == canonical(bindings["originalPins"]),
                                        "Worker original pins differ")
                                stage = "configuration"
                                report["attempted"].append(stage)
                                with _runner_modules(raw, paths, [], [], trace_enabled=False) as load:
                                    expected_config = load("writer").prepare_configuration(supplied)
                                require(canonical(request["configuration"]) == canonical(expected_config),
                                        "Actual worker configuration differs")
                                report["configuration"] = request["configuration"]
                                report["completed"].append(stage)
                                stage = "postIdentity"
                                report["attempted"].append(stage)
                                post = _identity(originals, basis, published, inventory, raw, paths)
                                _compare_identities(initial, post)
                                report["identities"]["post"] = post
                                report["completed"].append(stage)
                                stage = "claim"
                                report["attempted"].append(stage)
                                attempt = secrets.token_hex(32)
                                claim = controller.claim(q_commit, attempt, session)
                                report["transitions"].append(claim.descriptor())
                                require(claim.status == "confirmed", "Claim confirmation unavailable")
                                report["completed"].append(stage)
                                stage = "releaseIdentity"
                                report["attempted"].append(stage)
                                fresh = _identity(originals, basis, published, inventory, raw, paths)
                                _compare_identities(initial, fresh)
                                report["identities"]["release"] = fresh
                                report["completed"].append(stage)
                                stage = "dispatch"
                                report["attempted"].append(stage)
                                dispatch = authority.dispatch(controller, claim.commit, attempt, session)
                                report["transitions"].append(dispatch.descriptor())
                                require(dispatch.status == "confirmed", "Dispatch confirmation unavailable")
                                report["releaseObservation"] = controller.verify_dispatch(dispatch, session)
                                report["completed"].append(stage)
                                released = True
                                response = {"result": "Confirmed", "value": {"kind": "D5BWorkerReleaseV4",
                                    "q": q_commit, "subjectSha256": bindings["subjectSha256"], "nonce": nonce,
                                    "pid": process.pid, "limit": 1, "claimCommit": claim.commit,
                                    "dispatchCommit": dispatch.commit}}
                            else:
                                raise ValueError("Unknown worker operation")
                        except Exception as error:
                            report["failedStage"], report["reason"] = stage, str(error)[:2000]
                            if hasattr(error, "report"):
                                report["rejectedChild"] = error.report
                            response = {"result": "Rejected", "value": str(error)[:1000]}
                        try:
                            channel.send(server, key, nonce, process.pid, sequence, response)
                        except OSError as error:
                            report["releaseDelivery"] = "Unknown" if released else "NotReleased"
                            report["channelEnd"] = str(error)[:500]
                            break
                        sequence += 1
                        if released:
                            report["releaseDelivery"] = "ChannelSendCompleted"
                stdout, stderr = process.communicate(timeout=120)
            report["command"] = {"processExitCode": process.returncode, "stdoutBytes": len(stdout),
                                 "stdoutSha256": hashlib.sha256(stdout).hexdigest(), "stderrUtf8": stderr.decode("utf8", "replace")[-4000:],
                                 "responseDelivery": "Received" if stdout else "Unavailable",
                                 "stdoutBase64": base64.b64encode(stdout).decode("ascii"),
                                 "stderrBytes": len(stderr), "stderrSha256": hashlib.sha256(stderr).hexdigest()}
            candidate = Path(basis["locations"]["evidenceParent"]) / basis["locations"]["candidateBasename"]
            if stdout:
                try:
                    observed_worker = _worker_json(stdout)
                    _validate_worker(observed_worker, entry, paths, candidate)
                    report["worker"] = observed_worker
                except (ValueError, KeyError, TypeError, RecursionError) as error:
                    report["workerResponseInvalid"] = str(error)[:2000]
            worker = report["worker"]
            returned = worker.get("returned") if type(worker) is dict else None
            accepted_success = False
            if (process.returncode == 0 and worker and worker["result"] == "WorkerReturned"
                    and type(returned) is dict and returned.get("result") == "DryAdmissionWriterReturnedV4"):
                try:
                    require(released and dispatch is not None, "Writer returned without the bound release")
                    require(canonical(returned["configuration"]) == canonical(report["configuration"]),
                            "Returned writer configuration changed")
                    closed = {"schemaVersion": 4, "kind": "R03D5BControllerWriterResultV4",
                        "result": "DryAdmissionWriterReturnedV4", "outputCreated": True, "canDispatch": False,
                        "canWrite": False, "retryAllowed": False, "physicalQualification": False,
                        "D5BLocalExecution": "NotAuthorized", "D5LocalValidation": "NotAuthorized", "R03Accepted": False,
                        "H2Passed": False, "ReadyForHumanReviewGate": False, "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION"}
                    require(set(returned) == set(closed) | {"configuration", "receipt", "physicalObservation", "writerObservation"}
                            and canonical({key: returned[key] for key in closed}) == canonical(closed),
                            "Returned writer fields or authority scope differ")
                    expected_imports = {(left, right) for left, right in IMPORTS
                                        if RUNTIME_FILES[left][0] == "runner" and (entry == "cli" or left != "entry")}
                    require({(edge["from"], edge["to"]) for edge in worker["imports"]} == expected_imports,
                            "Actual worker import graph is incomplete")
                    for role, callable_name in (("writer", "seal"), ("writer", "read_bound_plan"),
                            ("receipt", "read_bound_plan"), ("compiler", "compile_plan_contract"),
                            ("preflight", "checked_profile"), ("client", "consume"),
                            ("receipt", "inspect_dry_receipt_structure")):
                        require(any(row["module"] == role and row["callable"] == callable_name and row["ownerVerified"] is True
                                    for row in worker["calls"]), "Missing actual executable consumer")
                    if entry == "cli":
                        require(worker["entryExitCode"] == 0 and type(worker["entryExitCode"]) is int
                                and any(row["module"] == "entry" for row in worker["calls"]), "CLI completion differs")
                    with _runner_modules(raw, paths, [], [], trace_enabled=False) as load:
                        receipt = load("receipt")
                        bound = receipt.read_bound_plan(supplied["legacyPlan"], supplied["adapter"],
                                                       expected_adapter_blob=pin(supplied["adapter"])["gitBlob"])
                        candidate = Path(basis["locations"]["evidenceParent"]) / basis["locations"]["candidateBasename"]
                        physical = receipt.inspect_dry_receipt_structure(candidate, bound)
                        require(canonical(physical) == canonical(returned["physicalObservation"]), "Physical result differs")
                        require(canonical(json.loads(_read(candidate / "LOCAL_BATCH_RESULT.json"))) == canonical(returned["receipt"]),
                                "Returned receipt differs from the actual final product")
                        command = receipt._command_observation(invocationObserved=True, writerInvocationObserved=True,
                            writerReturnObserved=True, commandReturnObserved=True, noBuildOrLaunchObserved=True,
                            exitCode=0, responseDelivery="WrittenAndFlushed")
                        report["completion"] = receipt.project_completion(candidate, returned["writerObservation"], command, bound)
                    require(report["completion"]["completionEstablished"] is True, "Writer completion is incomplete")
                    report["completed"].append("worker")
                    report["result"] = "FixtureControllerWriterCompleted_NoLocalAuthority"
                    accepted_success = True
                except (ValueError, KeyError, TypeError, OSError) as error:
                    report.update(failedStage="workerOutcome", reason=str(error)[:2000])
                    report["workerResultRejected"] = True
            if not accepted_success:
                report.setdefault("failedStage", "workerOutcome")
                report.setdefault("reason", "Writer or response delivery did not complete")
                with _runner_modules(raw, paths, [], [], trace_enabled=False) as load:
                    receipt = load("receipt")
                    bound = receipt.read_bound_plan(supplied["legacyPlan"], supplied["adapter"],
                                                   expected_adapter_blob=pin(supplied["adapter"])["gitBlob"])
                    candidate = Path(basis["locations"]["evidenceParent"]) / basis["locations"]["candidateBasename"]
                    report["completion"] = _reconcile_failure(receipt, candidate, bound, worker,
                                                               released, process.returncode)
            report["controller"] = controller.audit()
            return report
        except Exception as error:
            report.update(failedStage=stage, reason=str(error)[:2000])
            if hasattr(error, "report"):
                report["rejectedChild"] = error.report
            report["controller"] = controller.audit()
            raise BootstrapRejected(str(error), report) from error
        finally:
            if process is not None and process.poll() is None:
                process.kill()
                process.communicate(timeout=30)


if __name__ == "__main__":
    raise SystemExit("Trusted controller bootstrap required")
