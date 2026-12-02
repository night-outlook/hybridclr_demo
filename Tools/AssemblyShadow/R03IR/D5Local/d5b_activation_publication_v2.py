#!/usr/bin/env python3
"""Read-only S3 audit of a closed V2 publication in local SHA-1 Git objects.

The caller supplies the source and runner identities. The only executed helper
is the byte-pinned, retained AP1 Git reader beside this verifier. Candidate
trees, the proposal and writer are data throughout the audit. A successful
observation grants no execution, remote-ref, custody or configuration claim.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
from types import ModuleType


LOCAL = "Tools/AssemblyShadow/R03IR/D5Local/"
ADMISSION = "Tools/AssemblyShadow/R03IR/D5Admission/"
WRITER_PATH = LOCAL + "d5b_local_admission_v2.py"
ENTRY_PATH = LOCAL + "run_d5_local_v2.py"
COMPILER_PATH = LOCAL + "d5b_plan_authority_contract_v2.py"
ADAPTER_PATH = LOCAL + "d5b_plan_authority_adapter_v2.json"
PLAN_PATH = LOCAL + "d5b_local_admission_plan_v1.json"
ENVELOPE_PATH = LOCAL + "d5b_activation_publication_proposal_v2.json"
AP1_NAME = "d5b_activation_publication.py"
AP1_BLOB = "ecf36a7a51f1750c6e8425ee79e9ac8938102b54"
AP8_REVIEW_PATH = (
    "Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/"
    "D5B_PLAN_AUTHORITY_CONTRACT_AP8_INDEPENDENT_REVIEW_2026-11-30.md")
SOURCE_BLOBS = {
    AP8_REVIEW_PATH: "105131f710a561e00582b36742d54f8b3ff23bb0",
    WRITER_PATH: "443ce5c9662a478797637f0913900b565e329c1d",
    ENTRY_PATH: "a84d459bd183fdd3b4100ed34103c23d5628cd13",
    COMPILER_PATH: "8d19e67aaff8896cd98af4e5102fc2c265b83fd0",
    ADAPTER_PATH: "109b79368e6a4924e1f2c4bd70e8e35112c0b2eb",
    PLAN_PATH: "5c0ab7a6d788ebd5adf57f1fddc567ba700632e9",
    LOCAL + "d5b_local_admission.py": "99746fe64976da313cbd0e1625f0fcc5a67bca62",
    LOCAL + "run_d5_local.py": "519e6a4a8a11e3c821adb02fe1bf9e9d5b685b39",
    LOCAL + "d5b_plan_authority_contract.py": "26dc13684c3a2cb44a67f28b306ba56f9ef7361c",
    LOCAL + "d5b_plan_authority_adapter_v1.json": "82c1832dad544f33f7213ffef371e1b2999a5dcc",
    LOCAL + AP1_NAME: AP1_BLOB,
    ADMISSION + "d5b_custody_authority.py": "185c1bd6603a8c43e4222d30ed8bb057ab94824a",
    ADMISSION + "d5b_rr5_source_preflight.py": "81e7c3a2eaccb77bff2515c91b173558e4eeba2f",
    ADMISSION + "d5b_rr5_source_preflight_v1.json": "9956ea49656dc8337f9ab177c40faf29ea20c397",
}
POLICY_BINDINGS = {
    "legacyPlanGitBlob": SOURCE_BLOBS[PLAN_PATH],
    "adapterGitBlob": SOURCE_BLOBS[ADAPTER_PATH],
    "compilerGitBlob": SOURCE_BLOBS[COMPILER_PATH],
    "consumerSourceFileGitBlob": SOURCE_BLOBS[WRITER_PATH],
    "normalizedPolicySha256": "333d51e4b4a964b0ec4e007df834d06141323e11664149f2996554f39b09cb6d",
    "operationSpecSha256": "af424a20a803e69eef738c74e35033cdf1251062b33af823562d461c044180be",
    "digestCanonicalization": "JSON_SortKeys_Compact_EnsureASCII_NoNewline",
}
PROPOSAL_KIND = "R03D5BActivationPublicationProposalV2"
SUCCESS_RESULT = "ProposalPublicationStructureVerifiedV2_NoExecutionAuthority"
REJECTED_RESULT = "ProposalPublicationRejectedV2_NoExecutionAuthority"
MAX_PROPOSAL_BYTES = 64 * 1024


class Rejected(ValueError):
    """The V2 publication was not established."""


def _need(condition: bool, reason: str) -> None:
    if not condition:
        raise Rejected(reason)


def _load_ap1() -> ModuleType:
    _need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
          "Run the trusted V2 publication verifier with Python -I -S -B")
    path = Path(__file__).absolute().with_name(AP1_NAME)
    try:
        _need(path.parent.resolve(strict=True) == path.parent, "Expected a canonical helper directory")
        with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as handle:
            observed = os.fstat(handle.fileno())
            _need(stat.S_ISREG(observed.st_mode) and observed.st_nlink == 1 and
                  not observed.st_mode & 0o111 and observed.st_size <= 65536,
                  "Retained AP1 reader must be a bounded single-link regular source file")
            raw = handle.read(65537)
            _need(len(raw) == observed.st_size and os.path.samestat(observed, path.lstat()),
                  "Retained AP1 reader changed during observation")
    except OSError as error:
        raise Rejected("Retained AP1 Git reader is unavailable") from error
    blob = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
    _need(len(raw) <= 65536 and blob == AP1_BLOB, "Retained AP1 Git reader identity differs")
    module = ModuleType("_s3_pinned_ap1_git_objects")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


AP1 = _load_ap1()
BRANCH = AP1.BRANCH
SOURCE_REF = AP1.SOURCE_REF
SOURCE_PINS = dict(AP1.SOURCE_PINS)
CLOSED_AUTHORITY = dict(AP1.CLOSED_AUTHORITY)
git_blob = AP1.git_blob


def proposal_envelope(source_commit: str) -> dict:
    """Describe H and the reviewed static policy before A exists."""
    _need(type(source_commit) is str and AP1.SHA1.fullmatch(source_commit) is not None,
          "Source commit must be an exact lowercase SHA-1")
    return {
        "schemaVersion": 2, "kind": PROPOSAL_KIND,
        "sourceRef": SOURCE_REF,
        "sourcePins": {"hybridclr_demo": source_commit, **SOURCE_PINS},
        "entryGitBlob": SOURCE_BLOBS[ENTRY_PATH],
        "contractBindings": dict(POLICY_BINDINGS),
        "operation": "OneUseDryAdmissionReceiptOnly",
        "scope": "NoUnityOrPlayerLaunch", "authorization": dict(CLOSED_AUTHORITY),
    }


def proposal_writer_bytes(source_writer: bytes, envelope_blob: str) -> bytes:
    """Return the hypothetical runner writer. Never write or import it."""
    _need(type(source_writer) is bytes and git_blob(source_writer) == SOURCE_BLOBS[WRITER_PATH],
          "Source writer differs from the accepted S2 correction")
    _need(type(envelope_blob) is str and AP1.SHA1.fullmatch(envelope_blob) is not None,
          "Proposal blob must be an exact lowercase SHA-1")
    anchor = AP1.CLOSED_WRITER_LINE
    _need(source_writer.count(anchor) == 1, "Expected one closed literal in the S2 writer")
    pin_line = b'APPROVED_EXECUTION_ENVELOPE_BLOB = "' + envelope_blob.encode("ascii") + b'"\n'
    return source_writer.replace(anchor, pin_line, 1)


def _exact_delta(git, source_tree: str, runner_tree: str) -> None:
    """Merkle comparison of *all* entries, including modes and empty trees.

    Both authorized leaves have the same directory. At each ancestor exactly
    its next directory component can differ. At the leaf directory exactly the
    writer and proposal can differ. Equal subtree identities cover every
    descendant, including files outside the selected artifact/helper catalogs.
    """
    before, after = source_tree, runner_tree
    for component in LOCAL.rstrip("/").split("/"):
        old, new = git.tree(before), git.tree(after)
        key = component.encode("ascii")
        changes = {k for k in old.keys() | new.keys() if old.get(k) != new.get(k)}
        _need(changes == {key}, "Unexpected runner tree delta outside the designated directory")
        _need(key in old and key in new and old[key][0] == new[key][0] == "40000",
              "Changed path ancestor must remain a directory")
        before, after = old[key][1], new[key][1]
    old, new = git.tree(before), git.tree(after)
    changes = {k for k in old.keys() | new.keys() if old.get(k) != new.get(k)}
    expected = {path.removeprefix(LOCAL).encode("ascii") for path in (WRITER_PATH, ENVELOPE_PATH)}
    _need(changes == expected, "Runner must change exactly the two designated paths")


def _closed_report(result: str) -> dict:
    return {
        **AP1._closed_report(result), "schemaVersion": 2,
        "kind": "R03D5BActivationPublicationAuditV2",
        "candidateWriterExecutedOrImported": False, "networkUsed": False,
        "configurationConsumptionObserved": False, "QVerified": False,
    }


def audit_publication(repo: Path, source_commit: str, runner_commit: str,
                      source_ref: str, runner_ref: str) -> dict:
    """Check exact objects and recheck direct local refs after observation."""
    expected_e = proposal_envelope(source_commit)
    _need(type(runner_commit) is str and AP1.SHA1.fullmatch(runner_commit) is not None and
          runner_commit != source_commit, "Distinct exact runner commit required")
    _need(source_ref == SOURCE_REF and type(runner_ref) is str and runner_ref != source_ref,
          "Expected the canonical source ref and a distinct runner branch ref")
    refs = {source_ref: source_commit, runner_ref: runner_commit}
    try:
        git = AP1._Git(repo)
        for ref, sha in refs.items():
            _need(git.ref(ref) == sha, "Local branch differs from supplied commit")
        source_tree, _ = git.commit(source_commit)
        runner_tree, parents = git.commit(runner_commit)
        _need(parents == (source_commit,), "Runner must have H as its sole parent")
        for path, blob in SOURCE_BLOBS.items():
            _need(git.entry(source_tree, path) == ("100644", blob),
                  "Reviewed H path, mode or identity differs: " + path)
            git.object(blob, "blob")
        _need(git.entry(source_tree, ENVELOPE_PATH) is None, "E must be absent from H")
        _exact_delta(git, source_tree, runner_tree)
        proposal = git.entry(runner_tree, ENVELOPE_PATH)
        writer = git.entry(runner_tree, WRITER_PATH)
        _need(proposal is not None and proposal[0] == "100644",
              "A must add a non-executable regular E file")
        _need(writer is not None and writer[0] == "100644",
              "A must preserve the regular source writer mode")
        raw_e = git.object(proposal[1], "blob")
        _need(len(raw_e) <= MAX_PROPOSAL_BYTES, "Closed E exceeds size bound")
        AP1._exact_value(AP1.strict_json_object(raw_e), expected_e, "Closed V2 proposal")
        verified_writer = proposal_writer_bytes(git.object(SOURCE_BLOBS[WRITER_PATH], "blob"),
                                                proposal[1])
        _need(git.object(writer[1], "blob") == verified_writer,
              "A writer differs from the exact E-blob substitution")
        for ref, sha in refs.items():
            _need(git.ref(ref) == sha, "Local branch changed during publication observation")
    except (AP1.Rejected, OSError, UnicodeError, RecursionError) as error:
        raise Rejected(str(error)) from error
    return {
        **_closed_report(SUCCESS_RESULT), "sourceCommit": source_commit,
        "runnerCommit": runner_commit, "sourceTree": source_tree, "runnerTree": runner_tree,
        "sourceRef": source_ref, "runnerRef": runner_ref, "observedLocalRefs": refs,
        "sourcePins": dict(expected_e["sourcePins"]), "contractBindings": dict(POLICY_BINDINGS),
        "reviewedSourceBlobs": dict(SOURCE_BLOBS),
        "sourceWriterGitBlob": SOURCE_BLOBS[WRITER_PATH], "runnerWriterGitBlob": writer[1],
        "proposalEnvelopeGitBlob": proposal[1], "proposalEnvelopePath": ENVELOPE_PATH,
        "proposalKind": PROPOSAL_KIND, "changedPaths": sorted((WRITER_PATH, ENVELOPE_PATH)),
        "allOtherTreeEntriesPreserved": True, "runnerSoleParentIsSource": True,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--source-commit", required=True)
    parser.add_argument("--runner-commit", required=True)
    parser.add_argument("--source-ref", required=True)
    parser.add_argument("--runner-ref", required=True)
    args = parser.parse_args(argv)
    try:
        result = audit_publication(args.repo, args.source_commit, args.runner_commit,
                                   args.source_ref, args.runner_ref)
        code = 0
    except Rejected as error:
        result = {**_closed_report(REJECTED_RESULT), "reason": str(error)}
        code = 2
    print(json.dumps(result, sort_keys=True, allow_nan=False), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
