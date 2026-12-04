"""Verify the V4 writer publication against an independently supplied code catalog.

The accepted V3 immutable envelope schema and contract remain unchanged. The
caller obtains the complete reviewed source catalog outside the candidate. This
read-only verifier authenticates H/A objects and the exact two-leaf delta; it
neither imports candidate code nor authenticates a decision or dispatches a writer.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import stat
import sys
from types import ModuleType


LOCAL = "Tools/AssemblyShadow/R03IR/D5Local/"
ADMISSION = "Tools/AssemblyShadow/R03IR/D5Admission/"
WRITER_PATH = LOCAL + "d5b_local_admission_v4.py"
ENVELOPE_PATH = LOCAL + "d5b_executable_envelope_v3.json"
LITERAL = "APPROVED_EXECUTABLE_ENVELOPE_BLOB"
AP1_BLOB = "ecf36a7a51f1750c6e8425ee79e9ac8938102b54"
CONTRACT_BLOB = "c73d140bd0299c0e1b8243374c14c053ee875327"


def _installed(filename, expected):
    """Execute only the exact helper bytes from beside the trusted verifier."""
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode):
        raise ValueError("Use isolated Python -I -S -B for executable publication")
    path = Path(__file__).absolute().with_name(filename)
    if path.parent.resolve(strict=True) != path.parent:
        raise ValueError("Expected a canonical trusted installation")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as f:
        info = os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > 1024 * 1024:
            raise ValueError("Expected a bounded regular trusted helper")
        raw = f.read(info.st_size + 1)
    oid = hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
    if oid != expected:
        raise ValueError("Trusted helper blob differs: " + filename)
    module = ModuleType("_i2_pinned_" + path.stem)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


CONTRACT = _installed("d5b_executable_admission_contract.py", CONTRACT_BLOB)
AP1 = _installed("d5b_activation_publication.py", AP1_BLOB)
Rejected = CONTRACT.ContractError
pin = CONTRACT._pin

# These accepted inputs remain byte-for-byte fixed. New runtime leaves are
# supplied by independent trusted configuration, avoiding a code-pin hash cycle.
FROZEN_SOURCE_BLOBS = {
    LOCAL + "d5b_local_admission.py": "99746fe64976da313cbd0e1625f0fcc5a67bca62",
    LOCAL + "d5b_local_admission_v2.py": "443ce5c9662a478797637f0913900b565e329c1d",
    LOCAL + "d5b_local_admission_v3.py": "5137dc0426b0c482784fdb88fad0998f018c420d",
    LOCAL + "run_d5_local_v3.py": "8d43d7bb45d6a9d91b5636e22a620de85cfd1483",
    LOCAL + "d5b_closed_authority_v3.py": "ea144daf2e3c08f4cde91ef03914633d1b47c464",
    LOCAL + "d5b_executable_admission_contract.py": CONTRACT_BLOB,
    LOCAL + "d5b_activation_publication.py": AP1_BLOB,
    ADMISSION + "d5b_custody_authority.py": "185c1bd6603a8c43e4222d30ed8bb057ab94824a",
    ADMISSION + "d5b_rr5_source_preflight.py": CONTRACT._PROFILE_READER_BLOB,
    **{path: blob for _, path, blob in CONTRACT._SEMANTIC_PINS},
}
REQUIRED_RUNTIME_FILES = tuple(LOCAL + name for name in (
    "d5b_local_admission_v4.py", "run_d5_local_v4.py",
    "d5b_controller_client_v4.py", "d5b_authority_controller_v4.py",
    "d5b_trusted_bootstrap_v4.py", "d5b_executable_publication_v4.py",
))


def checked_catalog(runtime_catalog):
    """Check caller-supplied pins, without treating their presence as provenance."""
    CONTRACT.require(type(runtime_catalog) is dict and 1 <= len(runtime_catalog) <= 128,
                     "Independent reviewed runtime catalog is required")
    result = dict(runtime_catalog)
    CONTRACT.require(set(REQUIRED_RUNTIME_FILES) <= set(result),
                     "The final entry, writer, client, controller, bootstrap or publication verifier is missing")
    for path, blob in result.items():
        CONTRACT.repo_path(path)
        CONTRACT.git_id(blob)
        CONTRACT.require(path != ENVELOPE_PATH and path.endswith((".py", ".json")),
                         "Expected a code or configuration source path")
        if path in FROZEN_SOURCE_BLOBS:
            CONTRACT.exact(blob, FROZEN_SOURCE_BLOBS[path])
    CONTRACT._separate_paths(sorted(result))
    CONTRACT.require(result[WRITER_PATH] not in FROZEN_SOURCE_BLOBS.values(),
                     "The executable V4 writer must be separately versioned")
    return result


def _expected_envelope(sources, source_writer_blob, locations):
    CONTRACT.require(type(sources) is list and len(sources) == len(CONTRACT._SOURCE_ROLES),
                     "Expected four ordered source identities")
    for row, role in zip(sources, CONTRACT._SOURCE_ROLES):
        CONTRACT.keys(row, "role", "repository", "ref", "commit", "tree")
        CONTRACT.exact(row["role"], role)
        CONTRACT.exact(row["repository"], "night-outlook/" + role)
        CONTRACT.head_ref(row["ref"])
        CONTRACT.git_id(row["commit"])
        CONTRACT.git_id(row["tree"])
    CONTRACT.git_id(source_writer_blob)
    CONTRACT._check_locations(locations)
    value = {
        "schemaVersion": 3, "kind": "D5BExecutableAdmissionEnvelope",
        "sources": [{k: r[k] for k in ("role", "repository", "ref", "commit")} for r in sources],
        "sourceWriter": {"path": WRITER_PATH, "mode": "100644", "blob": source_writer_blob},
        "semanticInputs": [{"role": role, "path": path, "mode": "100644", "blob": oid}
                           for role, path, oid in CONTRACT._SEMANTIC_PINS],
        "policy": {
            "normalizedPolicySha256": "333d51e4b4a964b0ec4e007df834d06141323e11664149f2996554f39b09cb6d",
            "operationSpecSha256": "af424a20a803e69eef738c74e35033cdf1251062b33af823562d461c044180be",
            "digestCanonicalization": "JSON_SortKeys_Compact_EnsureASCII_NoNewline",
            "combination": "AllRequired", "requirements": list(CONTRACT.REQUIRED_OBLIGATIONS),
            "requiredBindings": list(CONTRACT.REQUIRED_BINDINGS), "nonSubstitutes": list(CONTRACT.NON_SUBSTITUTES),
        },
        "operation": {"name": "OneUseDryAdmissionReceiptOnly", "limit": 1},
        "target": {
            "platform": "macOS", "architecture": "arm64", "unity": "2022.3.62f2",
            "scriptingBackend": "IL2CPP", "cppConfiguration": "Release", "featureOn": True,
            "featureOffControl": True, "diagnosticsLevel": 2, "managedStripping": "Low",
            "developerPlayerMode": True, "minFreeGiB": 20, "actualUnityVersionObserved": "NotRun",
        },
        "locations": locations,
    }
    CONTRACT._check_semantics(value)
    return value


def make_envelope(sources, source_writer_blob, locations):
    """Prepare E from four previously frozen source rows and independent location facts."""
    return CONTRACT.canonical_bytes(_expected_envelope(sources, source_writer_blob, locations)) + b"\n"


def transform_writer(source_bytes, envelope_blob, *, source_writer_blob):
    """Compute the unique permitted new writer from the reviewed closed source."""
    CONTRACT.require(type(source_bytes) is bytes and pin(source_bytes)["gitBlob"] == source_writer_blob,
                     "Source writer is not the independently pinned closed V4 writer")
    CONTRACT.git_id(envelope_blob)
    anchor = (LITERAL + " = None\n").encode("ascii")
    CONTRACT.require(source_bytes.splitlines(keepends=True).count(anchor) == 1 and
                     source_bytes.count(anchor) == 1, "Expected exactly one closed assignment")
    replacement = (LITERAL + ' = "' + envelope_blob + '"\n').encode("ascii")
    return source_bytes.replace(anchor, replacement, 1)


def _compare_delta(source, runner, source_tree, runner_tree):
    # Equal subtree IDs cover every descendant, including empty trees and modes.
    # The two changed leaves share a directory. Walk every changed ancestor.
    before, after = source_tree, runner_tree
    for name in LOCAL.rstrip("/").split("/"):
        old, new = source.tree(before), runner.tree(after)
        key = name.encode("ascii")
        changes = {k for k in old.keys() | new.keys() if old.get(k) != new.get(k)}
        CONTRACT.require(changes == {key}, "Unexpected change outside the publication directory")
        CONTRACT.require(key in old and key in new and old[key][0] == new[key][0] == "40000",
                         "Publication ancestor must remain a directory")
        before, after = old[key][1], new[key][1]
    old, new = source.tree(before), runner.tree(after)
    changes = {k for k in old.keys() | new.keys() if old.get(k) != new.get(k)}
    CONTRACT.require(changes == {Path(WRITER_PATH).name.encode("ascii"), Path(ENVELOPE_PATH).name.encode("ascii")},
                     "Runner must change only the writer and executable envelope")


def _attached(git, ref, commit):
    CONTRACT.require(git.read("symbolic-ref", "--quiet", "--no-recurse", "HEAD").strip() == ref.encode("utf-8")
                     and git.ref(ref) == commit, "Checkout branch or commit differs from its external pin")


def verify_publication(source_root, runner_root, sources, runner_ref, runner_commit, locations,
                       envelope_raw, envelope_pin, *, runtime_catalog):
    """Read H and A, verify original E against independent pins and return their observed joins."""
    CONTRACT.require(type(envelope_raw) is bytes and 0 < len(envelope_raw) <= CONTRACT.MAX_BYTES,
                     "Expected bounded original E bytes")
    actual_pin = pin(envelope_raw)
    CONTRACT.exact(envelope_pin, actual_pin)
    catalog = checked_catalog(runtime_catalog)
    source_writer_blob = catalog[WRITER_PATH]
    expected = _expected_envelope(sources, source_writer_blob, locations)
    CONTRACT.exact(CONTRACT._parse(envelope_raw), expected)
    h = sources[0]
    CONTRACT.head_ref(runner_ref)
    CONTRACT._separate_paths([h["ref"], runner_ref], "Source and runner refs overlap")
    CONTRACT.git_id(runner_commit)
    CONTRACT.require(runner_commit != h["commit"], "Runner must be a distinct commit")
    source_root, runner_root = Path(source_root), Path(runner_root)
    CONTRACT.require(str(source_root) == locations["workspace"] + "/" + h["role"] and
                     str(runner_root) == locations["runnerRoot"], "Checkout path differs from E")
    try:
        CONTRACT.require(source_root.resolve(strict=True) == source_root and
                         runner_root.resolve(strict=True) == runner_root, "Checkout root must be canonical")
        source, runner = AP1._Git(source_root), AP1._Git(runner_root)
        _attached(source, h["ref"], h["commit"])
        _attached(runner, runner_ref, runner_commit)
        source_tree, _ = source.commit(h["commit"])
        CONTRACT.exact(source_tree, h["tree"])
        runner_tree, parents = runner.commit(runner_commit)
        CONTRACT.require(parents == (h["commit"],), "Runner must have H as its sole parent")
        for path, blob in {**FROZEN_SOURCE_BLOBS, **catalog}.items():
            CONTRACT.require(source.entry(source_tree, path) == ("100644", blob),
                             "Frozen source path, mode or blob differs: " + path)
            source.object(blob, "blob")
        CONTRACT.require(source.entry(source_tree, ENVELOPE_PATH) is None, "E must be absent from H")
        _compare_delta(source, runner, source_tree, runner_tree)
        oid = actual_pin["gitBlob"]
        CONTRACT.require(runner.entry(runner_tree, ENVELOPE_PATH) == ("100644", oid) and
                         runner.object(oid, "blob") == envelope_raw, "A must add the exact regular E bytes")
        writer_raw = transform_writer(source.object(source_writer_blob, "blob"), oid,
                                      source_writer_blob=source_writer_blob)
        writer_blob = pin(writer_raw)["gitBlob"]
        CONTRACT.require(runner.entry(runner_tree, WRITER_PATH) == ("100644", writer_blob) and
                         runner.object(writer_blob, "blob") == writer_raw,
                         "A must contain exactly the one designated writer replacement")
        _attached(source, h["ref"], h["commit"])
        _attached(runner, runner_ref, runner_commit)
    except (AP1.Rejected, OSError, UnicodeError) as error:
        raise Rejected(str(error)) from error
    return {
        "source": dict(h), "sourceWriter": expected["sourceWriter"],
        "runner": {"role": "runner", "repository": h["repository"], "ref": runner_ref,
                   "commit": runner_commit, "tree": runner_tree, "parent": h["commit"],
                   "writer": {"path": WRITER_PATH, "mode": "100644", "blob": writer_blob}},
        "envelope": {"path": ENVELOPE_PATH, **actual_pin},
        "deltaPaths": sorted((WRITER_PATH, ENVELOPE_PATH)),
        "allOtherTreeEntriesPreserved": True, "candidateImported": False, "canDispatch": False,
        "runtimeCatalog": catalog,
    }
