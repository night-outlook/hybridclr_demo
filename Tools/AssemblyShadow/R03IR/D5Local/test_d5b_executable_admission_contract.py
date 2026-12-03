"""Source-only fixtures for immutable admission records; all identities are modeled."""
import ast
import copy
import hashlib
import importlib.util
import json
import keyword
from pathlib import Path
import re
import unittest
from unittest import mock


HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location(
    "d5b_executable_admission_contract", HERE / "d5b_executable_admission_contract.py")
verifier = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(verifier)

def _fixture_object_id(kind, data):
    return hashlib.sha1(kind + b" " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def _fixture_tree_id(files):
    """Hash modeled regular files and directories using Git's tree object encoding."""
    directories = {}
    leaves = []
    for path, oid in files.items():
        first, separator, rest = path.partition("/")
        if separator:
            directories.setdefault(first, {})[rest] = oid
        else:
            leaves.append((first, b"100644", oid))
    for name, subtree in directories.items():
        leaves.append((name + "/", b"40000", _fixture_tree_id(subtree)))
    entries = [mode + b" " + name.rstrip("/").encode("ascii") + b"\0" + bytes.fromhex(oid)
               for name, mode, oid in sorted(leaves)]
    return _fixture_object_id(b"tree", b"".join(entries))


def _fixture_commit_id(tree, parent=None, *, message="Disposable fixture\n"):
    headers = ["tree " + tree]
    if parent:
        headers.append("parent " + parent)
    actor = "Fixture <fixture@example.invalid> 1 +0000"
    headers.extend(("author " + actor, "committer " + actor, "", message))
    return _fixture_object_id(b"commit", "\n".join(headers).encode("ascii"))


def make_basis(encode=None, *, edit_basis=None, extra_files=None,
               writer_literal="APPROVED_EXECUTABLE_ENVELOPE_BLOB"):
    """An independent disposable inventory. Paths, commits, principals and devices are modeled."""
    local = "Tools/AssemblyShadow/R03IR/D5Local/"
    admission = "Tools/AssemblyShadow/R03IR/D5Admission/"
    roles = ("hybridclr_demo", "hybridclr", "hybridclr_unity", "il2cpp_plus")
    sources = [
        {"role": role, "repository": "night-outlook/" + role, "ref": "refs/heads/fixture-source",
         "commit": ("%02x" % (0x11 + i)) * 20, "tree": ("%02x" % (0x21 + i)) * 20}
        for i, role in enumerate(roles)
    ]
    semantic = [
        ("compiler", local + "d5b_plan_authority_contract_v2.py",
         "8d19e67aaff8896cd98af4e5102fc2c265b83fd0",
         "1bfab8ecd01bc3daea42e23112310950dab3f0f498f0c701be1204fd66654d81"),
        ("adapter", local + "d5b_plan_authority_adapter_v2.json",
         "109b79368e6a4924e1f2c4bd70e8e35112c0b2eb",
         "5d503e64bc0cf04e67ee2bdefd18cc3ae24a66bcdcebf7114b2191ee7f456ad8"),
        ("legacyPlan", local + "d5b_local_admission_plan_v1.json",
         "5c0ab7a6d788ebd5adf57f1fddc567ba700632e9",
         "5f9b95430d5f163b24aa6bca222ac7fffe54835e110bad21bbb60f8fc48068d5"),
        ("profile", admission + "d5b_rr5_source_preflight_v1.json",
         "9956ea49656dc8337f9ab177c40faf29ea20c397",
         "cf4370bb5cbe34d345491c9e5f4e52ec5fdab9889798f6152e413e2d6d45dcd7"),
    ]
    root = "/fixtures/dry"
    history = root + "/history/b1"
    writer_path = local + "fixture_d5b_writer_v3.py"
    source_writer = (writer_literal + " = None\n").encode("ascii")
    basis = {
        "sources": sources,
        "sourceWriter": {"path": writer_path, "mode": "100644",
                         "blob": _fixture_identities(source_writer)["gitBlob"]},
        "semanticInputs": [{"role": role, "path": path, "mode": "100644", "blob": blob}
                           for role, path, blob, _ in semantic],
        "policy": {
            "normalizedPolicySha256": "333d51e4b4a964b0ec4e007df834d06141323e11664149f2996554f39b09cb6d",
            "operationSpecSha256": "af424a20a803e69eef738c74e35033cdf1251062b33af823562d461c044180be",
            "digestCanonicalization": "JSON_SortKeys_Compact_EnsureASCII_NoNewline",
            "combination": "AllRequired",
            "requirements": [
                "ReviewedSuccessorPublicationContract", "ExactFrozenFourSourceTupleAndDistinctRunner",
                "ReviewedAdapterExecutableImportConfigurationClosure", "ActualAdapterConsumerIntegrationQualified",
                "FreshPhysicalAndLiveRefQualification", "ControlledEvidenceNamespaceAndIndependentPhysicalCustody",
                "ExternallyPinnedQValidatedForExactTuple", "CommittedIndependentExecutableAdmissionReview",
                "ExplicitUserApprovalForExactTupleAndOperation", "RevocationAndDriftRecheckedAtUse",
            ],
            "requiredBindings": [
                "fourSourceCommitsAndRefs", "runnerCommitAndRef", "envelopeGitBlob", "legacyPlanGitBlob",
                "adapterGitBlob", "executableImportConfigurationClosure", "operationAndOneUseOutput",
                "userDecisionEvidence", "independentReviewEvidence", "externalQCommitAndRef",
            ],
            "nonSubstitutes": [
                "LegacyPlanValidity", "AdapterValidity", "IntentConformance", "ProposedOutcomeConformance",
                "EnvelopeBlobMatch", "ApprovalStrings", "SourceOnlyObservations", "HistoricalB1Evidence",
            ],
        },
        "operation": {"name": "OneUseDryAdmissionReceiptOnly", "limit": 1},
        "target": {
            "platform": "macOS", "architecture": "arm64", "unity": "2022.3.62f2",
            "scriptingBackend": "IL2CPP", "cppConfiguration": "Release", "featureOn": True,
            "featureOffControl": True, "diagnosticsLevel": 2, "managedStripping": "Low",
            "developerPlayerMode": True, "minFreeGiB": 20, "actualUnityVersionObserved": "NotRun",
        },
        "locations": {
            "workspace": root + "/workspace", "runnerRoot": root + "/runner",
            "historicalRoots": {
                "originalS": history + "/S", "b1EvidenceBase": history,
                "b1Oneuse12": history + "/oneuse12", "b1NativeHostRaw": history + "/native",
                "b1B2HostRaw": history + "/b2host", "b1Preflight": history + "/preflight",
            },
            "evidenceParent": root + "/evidence", "candidateBasename": "R03-B2-D5-Fixture01",
            "unityPath": root + "/tools/Unity.app/Contents/MacOS/Unity", "unitySha256": "29" * 32,
        },
        "envelopePath": local + "d5b_executable_envelope_v3.json",
        "closurePath": "fixture/publication/closure.json", "identityPath": "fixture/publication/identity.json",
    }
    runtime = [
        {"module": role, "kind": "code" if role == "compiler" else "data", "scope": "runner",
         "path": path, "mode": "100644", "blob": blob, "sha256": sha}
        for role, path, blob, sha in semantic
    ]
    runtime.append({"module": "preflight", "kind": "code", "scope": "runner",
                    "path": admission + "d5b_rr5_source_preflight.py", "mode": "100644",
                    "blob": "81e7c3a2eaccb77bff2515c91b173558e4eeba2f",
                    "sha256": "de00a8b3fbdfd772bb5d932df9c55963b0616cefd2b6cd36a2accb2e370d8797"})
    for module, scope, path in (
            ("entry", "runner", local + "fixture_entry.py"),
            ("recordVerifier", "runner", local + "fixture_contract.py"),
            ("controlClient", "runner", local + "fixture_client.py"),
            ("bootstrap", "trustedHost", root + "/authority/bootstrap.py"),
            ("controller", "trustedHost", root + "/authority/controller.py"),
            ("clockProvider", "trustedHost", root + "/authority/clock.py")):
        pin = _fixture_identities(("# fixture-only " + module + "\n").encode("ascii"))
        runtime.append({"module": module, "kind": "code", "scope": scope, "path": path, "mode": "100644",
                        "blob": pin["gitBlob"], "sha256": pin["sha256"]})

    # H precedes E. E's actual encoded bytes select the fixture-only A literal,
    # writer blob, tree and commit. Nothing is published, imported or executed.
    files = {row["path"]: row["blob"] for row in runtime if row["scope"] == "runner"}
    if extra_files:
        files.update(extra_files)
    files[writer_path] = basis["sourceWriter"]["blob"]
    sources[0]["tree"] = _fixture_tree_id(files)
    sources[0]["commit"] = _fixture_commit_id(sources[0]["tree"])
    if edit_basis is not None:
        edit_basis(basis)
    envelope = fixture_envelope(basis)
    e_raw = _fixture_canonical(envelope) + b"\n" if encode is None else encode("envelope", envelope)
    envelope_blob = _fixture_identities(e_raw)["gitBlob"]
    literal = ('"' + envelope_blob + '"').encode("ascii")
    runner_writer_pin = _fixture_identities(source_writer.replace(b" = None\n", b" = " + literal + b"\n", 1))
    files[writer_path] = runner_writer_pin["gitBlob"]
    files[basis["envelopePath"]] = envelope_blob
    tree = _fixture_tree_id(files)
    basis["runner"] = {
        "role": "runner", "repository": sources[0]["repository"], "ref": "refs/heads/fixture-runner",
        "commit": _fixture_commit_id(tree, sources[0]["commit"]), "tree": tree, "parent": sources[0]["commit"],
        "writer": {"path": writer_path, "mode": "100644", "blob": runner_writer_pin["gitBlob"]},
    }
    runtime.append({"module": "writer", "kind": "code", "scope": "runner", "path": writer_path,
                    "mode": "100644", "blob": runner_writer_pin["gitBlob"], "sha256": runner_writer_pin["sha256"]})

    def edges(pairs):
        return [{"from": left, "to": right} for left, right in sorted(pairs)]

    basis["closure"] = {
        "runtime": sorted(runtime, key=lambda row: row["module"]),
        "entry": {"module": "entry", "callable": "fixture_main"},
        "transformation": {
            "kind": "ReplaceClosedLiteralWithEnvelopeGitBlob", "writerPath": writer_path,
            "literal": writer_literal, "sourceValue": None, "replacementCount": 1,
            "envelopePath": basis["envelopePath"], "envelopeMode": "100644",
        },
        "imports": edges([("entry", "writer"), ("writer", "compiler"), ("writer", "recordVerifier"),
                          ("writer", "preflight"), ("writer", "controlClient"), ("bootstrap", "controller"),
                          ("controller", "clockProvider")]),
        "dependencies": edges([("writer", "legacyPlan"), ("writer", "adapter"), ("compiler", "legacyPlan"),
                                ("compiler", "adapter"), ("preflight", "profile"), ("controlClient", "controller")]),
        "consumers": [
            {"role": "writerReader", "module": "writer", "callable": "read_bound_plan"},
            {"role": "nestedCompiler", "module": "compiler", "callable": "compile_plan_contract"},
            {"role": "profileConsumer", "module": "preflight", "callable": "checked_profile"},
        ],
        "authorityCallables": [
            {"role": "authorityReader", "module": "writer", "callable": "read_original_records"},
            {"role": "recordParser", "module": "recordVerifier", "callable": "check_original_records"},
            {"role": "controllerClient", "module": "controlClient", "callable": "request_dispatch"},
            {"role": "trustedBootstrap", "module": "bootstrap", "callable": "qualify_session"},
        ],
        "controller": {"module": "controller", "callable": "claim_and_dispatch",
                       "endpoint": "fixture-controller-endpoint", "principal": "fixture-controller"},
    }
    basis["authorization"] = make_authorization(basis)
    return basis


def make_upstream(basis, envelope_pin, encode=None):
    """External C and I are distinct original documents, each pinned by its caller."""
    locations = basis["locations"]
    closure = {
        "kind": "R03D5BExecutableClosureV3", "schemaVersion": 3, "source": basis["sources"][0],
        "runner": basis["runner"], "sourceWriter": basis["sourceWriter"], "locations": locations,
        "semanticInputs": basis["semanticInputs"], "inventory": basis["closure"],
        "envelope": dict(envelope_pin, path=basis["envelopePath"], mode="100644"),
    }
    checkouts = []
    for row in basis["sources"]:
        checkouts.append(dict(row, root=locations["workspace"] + "/" + row["role"]))
    runner_checkout = dict(basis["runner"])
    del runner_checkout["parent"], runner_checkout["writer"]
    runner_checkout["root"] = locations["runnerRoot"]
    checkouts.append(runner_checkout)
    identity = {
        "kind": "R03D5BExecutableFiveIdentityV3", "schemaVersion": 3, "checkouts": checkouts,
        "locations": locations, "originalSCommit": "fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b",
    }
    originals = {"closure": closure, "identity": identity}
    if encode is None:
        return {name: _fixture_canonical(record) + b"\n" for name, record in originals.items()}
    return {name: encode(name, record) for name, record in originals.items()}

def make_authorization(basis):
    """Out-of-band expectations for disposable records. All principals and pins are synthetic."""
    location = basis["locations"]
    repository = basis["sources"][0]["repository"]
    validity = {"notBefore": 1000, "expiresAt": 1120}

    def evidence(role):
        data = ("Disposable " + role + " evidence.").encode("ascii")
        return {"principal": "fixture-custodian", "channel": "fixture-custody-channel",
                "recordId": "fixture-" + role, "pin": _fixture_identities(data)}

    return {
        "grantId": "fixture-grant-001",
        "validity": validity,
        "custody": {
            "namespaceId": "fixture-namespace",
            "nameComparison": "AsciiCaseInsensitive",
            "parent": location["evidenceParent"],
            "basename": location["candidateBasename"],
            "parentDevice": 24,
            "parentInode": 7234,
            "mutator": basis["closure"]["controller"]["principal"],
            "validity": {"notBefore": 900, "expiresAt": 1200},
        },
        "hostEvidence": evidence("host"),
        "namespaceEvidence": evidence("namespace"),
        "review": {
            "principal": "fixture-independent-reviewer", "channel": "fixture-review-channel",
            "recordId": "fixture-review-001", "repository": repository, "commit": "85" * 20,
            "path": "fixture/reviews/executable-review.json",
        },
        "decision": {
            "principal": "fixture-user", "channel": "fixture-user-channel",
            "recordId": "fixture-decision-001", "issuedAt": 998,
        },
        "approval": {
            "repository": repository, "ref": "refs/heads/fixture-control",
            "grantPath": "fixture/authority/grant.json", "handoffPath": "Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md",
            "publisher": "fixture-control-publisher", "channel": "fixture-publication-channel",
        },
        # These describe a hypothetical publication received out of band.
        # No record is constructed using this commit or tree.
        "externalHandoff": {
            "repository": repository, "ref": "refs/heads/fixture-control",
            "commit": "91" * 20, "tree": "92" * 20, "channel": "fixture-handoff-channel",
        },
    }


def _fixture_identities(raw):
    prefix = ("blob %d\x00" % len(raw)).encode("ascii")
    return {"gitBlob": hashlib.sha1(prefix + raw).hexdigest(),
            "sha256": hashlib.sha256(raw).hexdigest()}


def _fixture_canonical(obj):
    return json.dumps(obj, separators=(",", ":"), sort_keys=True, ensure_ascii=True).encode("ascii")


def fixture_envelope(basis):
    sources = [dict(row) for row in basis["sources"]]
    for row in sources:
        del row["tree"]
    envelope = {"schemaVersion": 3, "kind": "D5BExecutableAdmissionEnvelope", "sources": sources}
    for key in ("sourceWriter", "semanticInputs", "policy", "operation", "target", "locations"):
        envelope[key] = basis[key]
    return envelope


def make_records(basis, encode=None):
    """Write each record from predecessors, with independent encodings and optional test edits.

    encode(role, obj) returns original bytes. A test can change the bytes of a
    chosen record and every subsequent edge will bind those changed bytes.
    """
    from copy import deepcopy

    def emit(role, obj):
        if encode is not None:
            return encode(role, deepcopy(obj))
        return _fixture_canonical(obj) + b"\n"

    original = {"basis": emit("basis", basis)}
    authority = basis["authorization"]
    envelope = fixture_envelope(basis)
    original["envelope"] = emit("envelope", envelope)

    upstream_encoder = emit if encode is not None else None
    original.update(make_upstream(basis, _fixture_identities(original["envelope"]), upstream_encoder))
    pins = {key: _fixture_identities(raw) for key, raw in original.items()}
    custody = authority["custody"]
    equivalence_name = custody["basename"]
    if custody["nameComparison"] == "AsciiCaseInsensitive":
        equivalence_name = equivalence_name.lower()
    destination_key = hashlib.sha256(_fixture_canonical([
        "D5B.OneUseDestinationKey.v3", custody["namespaceId"], equivalence_name,
    ])).hexdigest()
    packet = {
        "kind": "D5BExecutableReviewPacket", "schemaVersion": 3,
        "sources": basis["sources"], "runner": basis["runner"],
        "executable": basis["closure"], "operation": basis["operation"],
        "target": basis["target"], "oneUseKey": destination_key,
        "destination": "/".join((custody["parent"], custody["basename"])),
    }
    for role in ("envelope", "closure", "identity"):
        packet[role] = dict(pins[role], path=basis[role + "Path"])
    for key in ("custody", "hostEvidence", "namespaceEvidence", "validity", "approval", "grantId"):
        packet[key] = authority[key]
    reviewer = authority["review"]
    review = {
        "schemaVersion": 3, "kind": "D5BIndependentExecutableReview",
        "recordId": reviewer["recordId"], "channel": reviewer["channel"],
        "principal": reviewer["principal"], "verdict": "PassExactExecutableAdmissionPacket",
        "reviewedPacketSha256": hashlib.sha256(_fixture_canonical(packet)).hexdigest(),
    }
    original["review"] = emit("review", review)
    published_review = dict(_fixture_identities(original["review"]), **reviewer)
    subject = {"schemaVersion": 3, "kind": "D5BExecutableAdmissionDecisionSubject",
               "packet": packet, "review": published_review}
    original["subject"] = emit("subject", subject)
    subject_pin = _fixture_identities(original["subject"])
    decision = dict(authority["decision"])
    decision.update(schemaVersion=3, kind="D5BExecutableAdmissionUserDecision", subject=subject_pin,
                    intent="ApproveExactSubject", validity=authority["validity"], operation=basis["operation"])
    original["decision"] = emit("decision", decision)
    grant = {"schemaVersion": 3, "kind": "D5BExecutableAdmissionGrant", "subject": subject_pin,
             "decision": _fixture_identities(original["decision"]), "decisionProvenance": authority["decision"],
             "review": published_review, "approval": authority["approval"], "grantId": authority["grantId"],
             "oneUseKey": destination_key}
    original["grant"] = emit("grant", grant)
    return original

# Original S4 positive-fixture proposal. The S4 rereview independently reconstructed
# H=2d3504d... and this exact blob. The archived S3 serialization ends in LF.
S4_PROPOSAL = b'''{
  "authorization": {
    "D5BLocalExecution": "NotAuthorized",
    "D5LocalValidation": "NotAuthorized",
    "H2Passed": false,
    "R03Accepted": false,
    "ReadyForHumanReviewGate": false,
    "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION",
    "allowNativeBuild": false,
    "allowPlayerLaunch": false,
    "approvedEnvelopeGitBlob": null,
    "explicitUserLocalApproval": "NotAuthorized",
    "independentlyReviewedExecutableAdmission": "Pending"
  },
  "contractBindings": {
    "adapterGitBlob": "109b79368e6a4924e1f2c4bd70e8e35112c0b2eb",
    "compilerGitBlob": "8d19e67aaff8896cd98af4e5102fc2c265b83fd0",
    "consumerSourceFileGitBlob": "443ce5c9662a478797637f0913900b565e329c1d",
    "digestCanonicalization": "JSON_SortKeys_Compact_EnsureASCII_NoNewline",
    "legacyPlanGitBlob": "5c0ab7a6d788ebd5adf57f1fddc567ba700632e9",
    "normalizedPolicySha256": "333d51e4b4a964b0ec4e007df834d06141323e11664149f2996554f39b09cb6d",
    "operationSpecSha256": "af424a20a803e69eef738c74e35033cdf1251062b33af823562d461c044180be"
  },
  "entryGitBlob": "a84d459bd183fdd3b4100ed34103c23d5628cd13",
  "kind": "R03D5BActivationPublicationProposalV2",
  "operation": "OneUseDryAdmissionReceiptOnly",
  "schemaVersion": 2,
  "scope": "NoUnityOrPlayerLaunch",
  "sourcePins": {
    "hybridclr": "c3c232023724cbad565b85e9b2c3beea8ce2789a",
    "hybridclr_demo": "2d3504d60533d17e71dcee22850db33940a15a88",
    "hybridclr_unity": "948c0e3b4f8891481301770115e8ba4945eea6de",
    "il2cpp_plus": "1268dd417ffe9090fcd9ea2d49542c97ed3cccb3"
  },
  "sourceRef": "refs/heads/codex/assembly-shadow-r01b-h1"
}
'''


def original_pin(data):
    header = b"blob %d\0" % len(data)
    return {"gitBlob": hashlib.sha1(header + data).hexdigest(),
            "sha256": hashlib.sha256(data).hexdigest()}


def input_pins(records):
    return {name: original_pin(data) for name, data in records.items()}


def fixture_json(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


class ImmutableAdmissionContractTests(unittest.TestCase):
    ROLES = ("basis", "envelope", "closure", "identity", "review", "subject", "decision", "grant")
    VALIDATED = ("envelope", "review", "subject", "decision", "grant")

    def setUp(self):
        self.basis = make_basis()
        self.raw = make_records(self.basis)
        self.pins = input_pins(self.raw)

    def reject(self, records, pins=None):
        if pins is None:
            pins = input_pins(records)
        with self.assertRaises(verifier.ContractError) as failure:
            verifier.validate_admission_records(records, pins)
        return failure.exception.progress

    def assert_stopped_before(self, progress, failed_role):
        completed = self.ROLES[:self.ROLES.index(failed_role)]
        self.assertEqual(progress["upstreamValidated"], [r for r in completed if r not in self.VALIDATED])
        self.assertEqual(progress["recordsValidated"], [r for r in completed if r in self.VALIDATED])

    def assert_basis_rejected(self, records, pattern="^independent basis:"):
        with self.assertRaisesRegex(verifier.ContractError, pattern) as error:
            verifier.validate_admission_records(records, input_pins(records))
        self.assertEqual(error.exception.progress, {
            "bytePinsChecked": list(self.ROLES), "parsed": list(self.ROLES),
            "upstreamValidated": [], "recordsValidated": [],
        })

    def altered(self, role, edit):
        value = json.loads(self.raw[role])
        edit(value)
        return {**self.raw, role: fixture_json(value)}

    def test_m01_originals_validate_with_every_authority_gate_closed(self):
        raw_before = self.raw.copy()
        pins_before = copy.deepcopy(self.pins)
        with mock.patch.object(verifier, "_parse", wraps=verifier._parse) as parser:
            report = verifier.validate_admission_records(dict(reversed(self.raw.items())), self.pins)
        self.assertEqual(parser.call_args_list, [mock.call(self.raw[role]) for role in self.ROLES])
        self.assertEqual(report["result"], "ImmutableAdmissionRecordsStructurallyVerified")
        self.assertEqual(report["progress"]["bytePinsChecked"], list(self.ROLES))
        self.assertEqual(report["progress"]["parsed"], list(self.ROLES))
        self.assertEqual(report["progress"]["upstreamValidated"], ["basis", "closure", "identity"])
        self.assertEqual(report["progress"]["recordsValidated"], list(self.VALIDATED))
        authority = report["authority"]
        self.assertEqual(report["originalPins"], self.pins)
        for name in ("QValidated", "userDecisionAuthenticated", "liveRefsChecked",
                     "physicalCustodyQualified", "trustedTimeChecked", "grantClaimed",
                     "canDispatch", "canWrite", "R03Accepted", "H2Passed", "ReadyForHumanReviewGate"):
            self.assertIs(authority[name], False, name)
        self.assertEqual(authority["WEB_TO_LOCAL"], "CLOSED_NO_LOCAL_EXECUTION")
        for name in ("D5BLocalExecution", "D5LocalValidation"):
            self.assertEqual(authority[name], "NotAuthorized")
        self.assertEqual(self.raw, raw_before)
        self.assertEqual(self.pins, pins_before)

    def test_m01_whitespace_requires_new_external_pin_and_downstream_originals(self):
        first_stale_join = {"envelope": "closure", "closure": "review", "identity": "review",
                            "review": "subject", "subject": "decision", "decision": "grant",
                            "grant": None}
        for role, failed_role in first_stale_join.items():
            with self.subTest(role=role):
                changed = {**self.raw, role: self.raw[role] + b"\n"}
                with mock.patch.object(verifier, "_parse", wraps=verifier._parse) as parser:
                    progress = self.reject(changed, self.pins)
                self.assertEqual(parser.call_count, 0)
                self.assertNotIn(role, progress["bytePinsChecked"])
                if failed_role is not None:
                    progress = self.reject(changed)
                    self.assertEqual(progress["bytePinsChecked"], list(self.ROLES))
                    self.assert_stopped_before(progress, failed_role)
                else:
                    verifier.validate_admission_records(changed, input_pins(changed))

        def alternate_encoding(role, obj):
            return fixture_json(obj) + b"\r\n"

        alternate_basis = make_basis(encode=alternate_encoding)
        alternate = make_records(alternate_basis, encode=alternate_encoding)
        for field in ("tree", "commit", "writer"):
            self.assertNotEqual(alternate_basis["runner"][field], self.basis["runner"][field], field)
        for role in self.ROLES:
            self.assertNotEqual(original_pin(alternate[role]), self.pins[role], role)
        report = verifier.validate_admission_records(alternate, input_pins(alternate))
        self.assertEqual(report["progress"]["recordsValidated"], list(self.VALIDATED))
        self.assertIs(report["authority"]["canWrite"], False)

    def test_m02_late_pin_failure_prevents_any_parser_call(self):
        broken = {**self.raw, "basis": b'{"truncated":'}
        for field in ("gitBlob", "sha256"):
            with self.subTest(field=field):
                pins = input_pins(broken)
                pins["grant"][field] = "0" * len(pins["grant"][field])
                with mock.patch.object(verifier, "_parse", wraps=verifier._parse) as parser:
                    progress = self.reject(broken, pins)
                self.assertEqual(parser.call_count, 0)
                self.assertEqual(progress["bytePinsChecked"], list(self.ROLES[:-1]))
                self.assertEqual(progress["parsed"], [])
                self.assertEqual(progress["recordsValidated"], [])

    def test_m02_role_inventory_pin_shapes_and_immutable_byte_inputs(self):
        def git_tree_in_blob_slot(raw, pins):
            data = raw["grant"]
            tree_digest = hashlib.sha1(b"tree %d\0" % len(data) + data).hexdigest()
            pins["grant"]["gitBlob"] = tree_digest

        cases = [
            ("missing bytes", lambda raw, pins: raw.pop("identity")),
            ("extra bytes", lambda raw, pins: raw.update(grantCommit=b"{}")),
            ("missing pin", lambda raw, pins: pins.pop("subject")),
            ("extra pin", lambda raw, pins: pins.update(grantCommit=original_pin(b"{}"))),
            ("mutable bytes", lambda raw, pins: raw.update(basis=bytearray(raw["basis"]))),
            ("missing SHA-256", lambda raw, pins: pins["closure"].pop("sha256")),
            ("extra pin field", lambda raw, pins: pins["grant"].update(commit=pins["grant"]["gitBlob"])),
            ("tree ID in a blob slot", git_tree_in_blob_slot),
        ]
        for name, apply_error in cases:
            with self.subTest(change=name):
                raw, pins = self.raw.copy(), copy.deepcopy(self.pins)
                apply_error(raw, pins)
                with mock.patch.object(verifier, "_parse", wraps=verifier._parse) as parser:
                    self.reject(raw, pins)
                self.assertEqual(parser.call_count, 0)

    def test_m02_utf8_json_grammar_and_complexity_fail_during_parse(self):
        depth = verifier.MAX_DEPTH + 1
        invalid = {
            "invalid UTF-8": b'{"v":"\xff"}',
            "UTF-8 BOM": b"\xef\xbb\xbf{}",
            "escaped lone surrogate": b'{"v":"\\ud800"}',
            "nonobject": b"[]",
            "second document": b"{} {}",
            "duplicate nested key": b'{"outer":{"x":1,"\\u0078":1}}',
            "nonfinite": b'{"v":NaN}',
            "positive infinity": b'{"v":Infinity}',
            "negative infinity": b'{"v":-Infinity}',
            "overflow": b'{"v":1e9999}',
            "signed integer underflow": b'{"v":-9223372036854775809}',
            "signed integer overflow": b'{"v":9223372036854775808}',
            "fraction": b'{"v":1.0}',
            "too deep": b'{"v":' + b"[" * depth + b"0" + b"]" * depth + b"}",
            "too many values": b'{"v":[' + b"0," * verifier.MAX_NODES + b"0]}",
        }
        for name, data in invalid.items():
            with self.subTest(case=name):
                raw = {**self.raw, "basis": data}
                with mock.patch.object(verifier, "_parse", wraps=verifier._parse) as parser:
                    progress = self.reject(raw)
                self.assertEqual(parser.call_count, 1)
                self.assertEqual(progress["bytePinsChecked"], list(self.ROLES))
                self.assertEqual(progress["parsed"], [])
                self.assertEqual(progress["recordsValidated"], [])

    def test_m02_byte_limit_before_decode_and_inclusive_maximum(self):
        data = self.raw["grant"]
        at_limit = data.ljust(verifier.MAX_BYTES, b" ")
        raw = {**self.raw, "grant": at_limit}
        verifier.validate_admission_records(raw, input_pins(raw))
        raw["grant"] = at_limit + b" "
        with mock.patch.object(verifier, "_parse", wraps=verifier._parse) as parser:
            progress = self.reject(raw)
        self.assertEqual(parser.call_count, 0)
        self.assertEqual(progress["parsed"], [])

    def test_m03_genuine_closed_s4_proposal_with_matching_literal(self):
        raw = make_records(self.basis, encode=lambda role, obj:
                           S4_PROPOSAL if role == "envelope" else fixture_json(obj))
        pins = input_pins(raw)
        self.assertEqual(pins["envelope"]["gitBlob"], "8435ce26dfec0e58fe28598b19c810b0dc40219c")
        progress = self.reject(raw, pins)
        self.assertEqual(progress["parsed"], list(self.ROLES))
        self.assertEqual(progress["upstreamValidated"], ["basis"])
        self.assertEqual(progress["recordsValidated"], [])

    def rebuilt(self, role, edit):
        """Change one serialized record, then let later records bind those bytes."""
        def encode(name, obj):
            if name == role:
                obj = copy.deepcopy(obj)
                edit(obj)
            return fixture_json(obj)
        return make_records(self.basis, encode=encode)

    def test_m02_exact_schemas_reject_unknown_and_missing_fields_in_every_role(self):
        for role in self.ROLES:
            for field_error in ("unknown", "missing"):
                with self.subTest(role=role, error=field_error):
                    def edit(value):
                        if field_error == "unknown":
                            value["irrelevant"] = None
                        else:
                            del value[next(iter(value))]
                    progress = self.reject(self.altered(role, edit))
                    self.assertEqual(progress["parsed"], list(self.ROLES))
                    self.assert_stopped_before(progress, role)

    def test_m02_types_and_semantic_order_still_apply_with_fresh_pins(self):
        mutations = [
            ("envelope", "bool for one", lambda v: v["operation"].update(limit=True)),
            ("envelope", "source list", lambda v: v["sources"].reverse()),
            ("envelope", "semantic input order", lambda v: v["semanticInputs"].reverse()),
            ("identity", "checkout order", lambda v: v["checkouts"].reverse()),
            ("closure", "consumer order", lambda v: v["inventory"]["consumers"].reverse()),
            ("decision", "schema version string", lambda v: v.update(schemaVersion=str(v["schemaVersion"]))),
        ]
        for role, label, edit in mutations:
            with self.subTest(role=role, case=label):
                progress = self.reject(self.rebuilt(role, edit))
                self.assertEqual(progress["parsed"], list(self.ROLES))
                self.assert_stopped_before(progress, role)

    def test_m03_future_identities_and_self_review_fields_reject(self):
        future = [
            ("envelope", "runnerCommit", self.basis["runner"]["commit"]),
            ("envelope", "QCommit", self.basis["authorization"]["externalHandoff"]["commit"]),
            ("review", "decisionSubject", self.pins["subject"]),
            ("review", "review", self.pins["review"]),
            ("subject", "decision", self.pins["decision"]),
            ("grant", "QCommit", self.basis["authorization"]["externalHandoff"]["commit"]),
        ]
        for role, key, value in future:
            with self.subTest(role=role, field=key):
                progress = self.reject(self.rebuilt(role, lambda obj: obj.update({key: value})))
                self.assertEqual(progress["parsed"], list(self.ROLES))
                self.assert_stopped_before(progress, role)

    def test_m04_four_source_identities_and_writer_are_separately_bound(self):
        source_writer = self.basis["sourceWriter"]
        runner_writer = self.basis["runner"]["writer"]
        self.assertNotEqual(source_writer["blob"], runner_writer["blob"])
        h_bytes = b"APPROVED_EXECUTABLE_ENVELOPE_BLOB = None\n"
        a_bytes = h_bytes.replace(b"None", b'"' + self.pins["envelope"]["gitBlob"].encode("ascii") + b'"')
        self.assertEqual(source_writer["blob"], original_pin(h_bytes)["gitBlob"])
        self.assertEqual(runner_writer["blob"], original_pin(a_bytes)["gitBlob"])
        for i, row in enumerate(self.basis["sources"]):
            with self.subTest(role=row["role"]):
                def replace_source(envelope):
                    envelope["sources"][i]["commit"] = self.basis["runner"]["commit"]
                progress = self.reject(self.rebuilt("envelope", replace_source))
                self.assert_stopped_before(progress, "envelope")
        for role, edit in [
            ("envelope", lambda e: e["sourceWriter"].update(blob=runner_writer["blob"])),
            ("subject", lambda s: s["packet"]["runner"]["writer"].update(blob=source_writer["blob"])),
        ]:
            with self.subTest(writer=role):
                progress = self.reject(self.rebuilt(role, edit))
                self.assert_stopped_before(progress, role)

    def test_m04_independently_repinned_closure_identity_and_subject_substitutions(self):
        def different_consumer(closure):
            closure["inventory"]["consumers"][0]["callable"] += "_other"

        def checkout_tree_as_commit(identity):
            checkout = identity["checkouts"][0]
            checkout["commit"] = checkout["tree"]

        def swap_pin(packet_role, alternate_role):
            def edit(subject):
                subject["packet"][packet_role].update(self.pins[alternate_role])
            return edit

        substitutions = [
            ("closure", "single consumer", different_consumer),
            ("identity", "checkout commit", checkout_tree_as_commit),
            ("subject", "C original", swap_pin("closure", "identity")),
            ("subject", "I original", swap_pin("identity", "closure")),
            ("subject", "review pin", lambda v: v["review"].update(self.pins["closure"])),
            ("envelope", "target name", lambda v: v["locations"].update(candidateBasename="R03-B2-D5-OtherCandidate")),
            ("envelope", "operation", lambda v: v["operation"].update(name="OtherOperation")),
        ]
        for role, name, edit in substitutions:
            with self.subTest(role=role, substitution=name):
                progress = self.reject(self.rebuilt(role, edit))
                self.assertEqual(progress["bytePinsChecked"], list(self.ROLES))
                self.assert_stopped_before(progress, role)

    def test_m05_decision_is_bound_to_original_subject_actor_channel_and_interval(self):
        edits = [
            ("subject", lambda d: d.update(subject=self.pins["review"])),
            ("principal", lambda d: d.update(principal="fixture-other-principal")),
            ("channel", lambda d: d.update(channel="fixture-unauthenticated-transcript")),
            ("recordId", lambda d: d.update(recordId="fixture-other-record")),
            ("interval start", lambda d: d["validity"].update(notBefore=d["validity"]["notBefore"] + 1)),
            ("interval end", lambda d: d["validity"].update(expiresAt=d["validity"]["expiresAt"] + 1)),
            ("issuance", lambda d: d.update(issuedAt=d["validity"]["expiresAt"])),
            ("limit", lambda d: d["operation"].update(limit=2)),
        ]
        for name, edit in edits:
            with self.subTest(field=name):
                progress = self.reject(self.rebuilt("decision", edit))
                self.assertEqual(progress["recordsValidated"], ["envelope", "review", "subject"])

    def test_m05_decision_at_start_and_exclusive_end_without_a_trusted_clock(self):
        for boundary, valid in (("notBefore", True), ("expiresAt", False)):
            with self.subTest(boundary=boundary):
                basis = copy.deepcopy(self.basis)
                authorization = basis["authorization"]
                authorization["decision"]["issuedAt"] = authorization["validity"][boundary]
                records = make_records(basis)
                if valid:
                    report = verifier.validate_admission_records(records, input_pins(records))
                    self.assertIs(report["authority"]["trustedTimeChecked"], False)
                    self.assertIs(report["authority"]["userDecisionAuthenticated"], False)
                else:
                    self.reject(records)

    def test_m15_accepted_adapter_labels_and_absent_or_false_evidence(self):
        adapter_raw = (HERE / "d5b_plan_authority_adapter_v2.json").read_bytes()
        self.assertEqual(original_pin(adapter_raw)["gitBlob"], "109b79368e6a4924e1f2c4bd70e8e35112c0b2eb")
        future = json.loads(adapter_raw)["futureAuthority"]
        report = verifier.validate_admission_records(self.raw, self.pins)
        self.assertEqual(report["futureAuthority"], future)
        self.assertEqual(future["combination"], "AllRequired")
        for key, count in (("requirements", 10), ("requiredBindings", 10), ("nonSubstitutes", 8)):
            self.assertEqual(len(set(future[key])), count)
            self.assertEqual(self.basis["policy"][key], future[key])
            for index, label in enumerate(future[key]):
                for fault in ("missing", "false"):
                    with self.subTest(group=key, label=label, fault=fault):
                        basis = copy.deepcopy(self.basis)
                        values = basis["policy"][key]
                        if fault == "missing":
                            del values[index]
                        else:
                            values[index] = False
                        self.reject(make_records(basis))

    def assert_git_facts_rejected(self, records):
        with self.assertRaisesRegex(verifier.ContractError, "^Git object consistency:") as error:
            verifier.validate_admission_records(records, input_pins(records))
        self.assertEqual(error.exception.progress, {
            "bytePinsChecked": list(self.ROLES), "parsed": list(self.ROLES),
            "upstreamValidated": ["basis", "closure", "identity"], "recordsValidated": ["envelope"],
        })

    def test_i1_r04_four_independent_q_originals(self):
        retained = original_pin((HERE / "d5b_local_admission_v2.py").read_bytes())
        manifest = original_pin((HERE.parent / "D5Probe" / "d5c10_link_source_pinset_v1.json").read_bytes())
        empty_tree = _fixture_tree_id({})
        self.assertEqual(retained, {"gitBlob": "443ce5c9662a478797637f0913900b565e329c1d",
                                    "sha256": "3f88c4ad0e2d7d1dd8bd68425f83287543d0879657634cbff556907d77128f5c"})
        self.assertEqual(manifest, {"gitBlob": "66b2e83f8cab4debb71af36d4bcd5eecd80b5629",
                                    "sha256": "2a17ef767c6567d9566c96ca29e4d5e83031f90a5b897d186e4b3f12b0c30674"})
        for field, oid, basis_blob, basis_sha256 in (
                ("commit", retained["gitBlob"], "09e3c464f8d398090a56620d3b9012b689b2fbd1",
                 "728dc7487116451a32f1fb35ee00bfe32e56e5a997f9b713e2da43a43877c0d1"),
                ("commit", manifest["gitBlob"], "fc2cdc1b9e21884af6efa5f3ba3dd69986ed2b8a",
                 "321071a91b65da18cb67de4b468e6fb2855b1dd2a7d46f5051791a8543fc85e3"),
                ("tree", manifest["gitBlob"], "0b90445883a632764ffe093b25a28ffb523666d5",
                 "fd4da8457eaf1203b5ec8144ff4bc0d5ca803ef3ccb6131b8ddabc9ab4243af1"),
                ("tree", empty_tree, "d85bfa62893e8f4c2875706a16862b7d1daeacc7",
                 "893971549b5630a5824b64dd410e9954cb96593372ed6d3cac24cbfe049b6951")):
            with self.subTest(field=field, oid=oid):
                basis = copy.deepcopy(self.basis)
                basis["authorization"]["externalHandoff"][field] = oid
                records = make_records(basis)
                self.assertEqual(original_pin(records["basis"]), {"gitBlob": basis_blob, "sha256": basis_sha256})
                for role in self.ROLES[1:]:
                    self.assertEqual(records[role], self.raw[role], role)
                if oid == empty_tree:
                    self.assert_basis_rejected(records)
                else:
                    self.assert_git_facts_rejected(records)

    def test_i1_r04_fixed_file_inventory_matches_pinned_fields_and_writer_bytes(self):
        plan = json.loads((HERE / "d5b_local_admission_plan_v1.json").read_bytes())
        admission = HERE.parent / "D5Admission"
        profile = json.loads((admission / "d5b_rr5_source_preflight_v1.json").read_bytes())
        reader = (admission / "d5b_rr5_source_preflight.py").read_bytes()
        # These three fixed inputs' own blob identities are checked by the historical
        # commit test. Extract the reader's literal table without importing its code.
        old_table = next(node.value for node in ast.parse(reader).body
                         if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
                         and node.targets[0].id == "OLD_B1")
        declared = {value for key, value in plan["sourceAuthority"].items() if key.endswith("GitBlob")}
        declared.update(value for key, value in profile["exactSourceManifests"].items() if key.endswith("GitBlob"))
        declared.update(profile["evidenceProducerSourceBlobs"].values())
        declared.update(ast.literal_eval(old_table).values())
        semantic = {row["blob"] for row in self.basis["semanticInputs"]}
        retained = [original_pin((HERE / name).read_bytes())
                    for name in ("d5b_local_admission.py", "d5b_local_admission_v2.py")]
        pins = retained + [original_pin((HERE.parent / "D5Probe" / "d5c10_link_source_pinset_v1.json").read_bytes())]
        for pin in pins:
            self.assertEqual(verifier._FROZEN_FILE_SHA256[pin["gitBlob"]], pin["sha256"])
        declared.update(pin["gitBlob"] for pin in retained)
        self.assertEqual(set(verifier._FROZEN_FILE_SHA256), declared - semantic)

        for oid in sorted(declared - semantic):
            for field in ("commit", "tree", "sha256"):
                with self.subTest(oid=oid, field=field):
                    basis = copy.deepcopy(self.basis)
                    authority = basis["authorization"]
                    if field == "sha256":
                        # Retain the evidence's different digest for this known file.
                        authority["hostEvidence"]["pin"]["gitBlob"] = oid
                    else:
                        authority["externalHandoff"][field] = oid
                    self.assert_git_facts_rejected(make_records(basis))

    def records_with_runner_writer(self, pin):
        basis = copy.deepcopy(self.basis)
        basis["runner"]["writer"]["blob"] = pin["gitBlob"]
        runtime = basis["closure"]["runtime"]
        writer = next(row for row in runtime if row["module"] == "writer")
        writer.update(blob=pin["gitBlob"], sha256=pin["sha256"])
        files = {row["path"]: row["blob"] for row in runtime if row["scope"] == "runner"}
        files[basis["envelopePath"]] = self.pins["envelope"]["gitBlob"]
        tree = _fixture_tree_id(files)
        basis["runner"].update(tree=tree, commit=_fixture_commit_id(tree, basis["sources"][0]["commit"]))
        return make_records(basis)

    def test_i1_r04_runner_cannot_publish_either_retained_closed_writer(self):
        for name in ("d5b_local_admission.py", "d5b_local_admission_v2.py"):
            with self.subTest(name=name):
                raw = (HERE / name).read_bytes()
                self.assertIn(b"APPROVED_EXECUTION_ENVELOPE_BLOB = None", raw.splitlines())
                records = self.records_with_runner_writer(original_pin(raw))
                self.assert_basis_rejected(records, "old writer cannot supply")

    def test_i1_r07_authenticated_envelope_as_writer_matches_independent_witness(self):
        records = self.records_with_runner_writer(self.pins["envelope"])
        pins = input_pins(records)
        self.assertEqual(hashlib.sha256(fixture_json(pins) + b"\n").hexdigest(),
                         "f20eef26581ac92a2ce42cb5f94a5e028b008705cbb912f4a62fae0b1a8af440")
        basis = json.loads(records["basis"])
        self.assertEqual(basis["runner"]["tree"], "a6cfeb4b19449029656bb6e350c4cc5a78132f27")
        self.assertEqual(basis["runner"]["commit"], "8d18499adf06f91f88aa6f717264c6bd5d5646dd")
        self.assertEqual([r for r in self.ROLES if records[r] == self.raw[r]], ["envelope"])
        self.assertNotIn(basis["closure"]["transformation"]["literal"].encode("ascii"), records["envelope"])
        self.assertNotIn(pins["envelope"]["gitBlob"].encode("ascii"), records["envelope"])
        self.assert_basis_rejected(records, "^independent basis: authenticated JSON record")

    def test_i1_r07_genuine_fixture_replacement_remains_valid(self):
        before = b"APPROVED_EXECUTABLE_ENVELOPE_BLOB = None\n"
        after = before.replace(b"None", b'"' + self.pins["envelope"]["gitBlob"].encode("ascii") + b'"', 1)
        self.assertEqual(original_pin(before)["gitBlob"], self.basis["sourceWriter"]["blob"])
        pin = original_pin(after)
        self.assertEqual(pin["gitBlob"], "27a93b72a9e7c85ca461dac4b6be89cea163f171")
        control = self.records_with_runner_writer(pin)
        self.assertEqual(control, self.raw)
        report = verifier.validate_admission_records(control, self.pins)
        self.assertEqual(report["progress"]["recordsValidated"], list(self.VALIDATED))
        self.assertIs(report["authority"]["canDispatch"], False)
        self.assertIs(report["authority"]["canWrite"], False)

    def test_i1_r07_json_text_cannot_supply_a_python_literal(self):
        # Even the specific name and E ID in the original JSON do not turn
        # its string value into a Python assignment. Exercise both writer slots.
        raw = fixture_json({"example": 'APPROVED_EXECUTABLE_ENVELOPE_BLOB = "' +
                            self.pins["envelope"]["gitBlob"] + '"'})
        pin = original_pin(raw)
        for slot in ("source", "runner"):
            with self.subTest(slot=slot):
                if slot == "source":
                    basis = copy.deepcopy(self.basis)
                    basis["sourceWriter"]["blob"] = pin["gitBlob"]
                    records = make_records(basis)
                else:
                    records = self.records_with_runner_writer(pin)
                for role in self.ROLES[1:]:
                    with self.subTest(role=role):
                        # The writer check must use the authenticated bytes
                        # before trusting any of these downstream schemas.
                        self.assert_basis_rejected({**records, role: raw},
                                                   "^independent basis: authenticated JSON record")

    def test_i1_r07_frozen_input_cannot_serve_as_either_versioned_writer(self):
        frozen = dict(verifier._FROZEN_FILE_SHA256)
        for row in self.basis["closure"]["runtime"]:
            if row["module"] in ("adapter", "compiler", "legacyPlan", "profile", "preflight"):
                frozen[row["blob"]] = row["sha256"]
        self.assertEqual(len(frozen), 27)
        for blob, sha in frozen.items():
            for slot in ("source", "runner"):
                with self.subTest(blob=blob, slot=slot):
                    if slot == "source":
                        basis = copy.deepcopy(self.basis)
                        basis["sourceWriter"]["blob"] = blob
                        records = make_records(basis)
                    else:
                        records = self.records_with_runner_writer({"gitBlob": blob, "sha256": sha})
                    self.assert_basis_rejected(records, "^independent basis: (frozen input|old writer)")

    def test_i1_r04_empty_objects_only_in_compatible_slots(self):
        empty_tree = _fixture_tree_id({})
        empty = original_pin(b"")
        self.assertEqual(empty_tree, "4b825dc642cb6eb9a060e54bf8d69288fbee4904")
        self.assertEqual(empty["gitBlob"], "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391")

        for source in ("demo", "runner", "Q"):
            with self.subTest(emptyPublication=source):
                basis = copy.deepcopy(self.basis)
                rows = {"demo": basis["sources"][0], "runner": basis["runner"],
                        "Q": basis["authorization"]["externalHandoff"]}
                rows[source]["tree"] = empty_tree
                self.assert_basis_rejected(make_records(basis))
        for field, oid in (("commit", empty_tree), ("commit", empty["gitBlob"]), ("tree", empty["gitBlob"])):
            with self.subTest(field=field, oid=oid):
                basis = copy.deepcopy(self.basis)
                basis["authorization"]["externalHandoff"][field] = oid
                self.assert_git_facts_rejected(make_records(basis))

        # Independent empty sibling and empty host leaf data introduce no
        # conflicting file requirement or executable role.
        def empty_sibling(basis):
            basis["sources"][1].update(tree=empty_tree, commit=_fixture_commit_id(empty_tree))

        basis = make_basis(edit_basis=empty_sibling)
        closure = basis["closure"]
        leaf = {"module": "sidecar", "scope": "trustedHost", "kind": "data", "mode": "100644",
                "path": "/fixtures/dry/authority/sidecar", "blob": empty["gitBlob"], "sha256": empty["sha256"]}
        closure["runtime"].append(leaf)
        closure["runtime"].sort(key=lambda row: row["module"])
        closure["dependencies"].append({"from": "controller", "to": "sidecar"})
        closure["dependencies"].sort(key=lambda row: (row["from"], row["to"]))
        records = make_records(basis)
        report = verifier.validate_admission_records(records, input_pins(records))
        self.assertIs(report["authority"]["QValidated"], False)
        leaf["sha256"] = self.basis["locations"]["unitySha256"]
        self.assert_git_facts_rejected(make_records(basis))

    def test_i1_r08_reserved_assignment_targets_reject_in_independent_basis(self):
        # The reviewer fingerprints each complete pin map with a final LF.
        fingerprints = {
            "None": "a648d3eddfd1d9280495351141479a7dafbb3c631e158615d3b22cc32f3c59b8",
            "if": "e7cb53cb177f7b7ac91a1dd6d89425746db3a9bc759294cf5540a675154d88a0",
            "__debug__": "b5dde4720dfd04e30adacefc9fd38cf9c03708f56d214ac501d6000333a9b9e4",
        }
        for name in [*keyword.kwlist, "__debug__"]:
            with self.subTest(name=name):
                self.basis["closure"]["transformation"]["literal"] = name
                records = make_records(self.basis)
                if name in fingerprints:
                    pins = input_pins(records)
                    self.assertEqual(hashlib.sha256(fixture_json(pins) + b"\n").hexdigest(), fingerprints[name])
                    self.assertEqual([r for r in self.ROLES if records[r] == self.raw[r]], ["envelope", "identity"])
                self.assert_basis_rejected(records, "writer literal must be an assignable Python name")

    def test_i1_r08_genuine_match_writer_control(self):
        basis = make_basis(writer_literal="match")
        records = make_records(basis)
        pins = input_pins(records)
        self.assertEqual(basis["sources"][0]["commit"], "fda9c0b026521cbdccbb6a68ba00906ac2c13211")
        self.assertEqual(basis["runner"]["commit"], "c94e50f6965d0381b3eb406bf1a990454d8a2abc")
        self.assertEqual(hashlib.sha256(fixture_json(pins) + b"\n").hexdigest(),
                         "55c509d6889a3c805e89093e28f8aee737ccfe4db969a767bb3b274a3e79a300")
        closed = b"match = None\n"
        replaced = b'match = "' + pins["envelope"]["gitBlob"].encode("ascii") + b'"\n'
        self.assertEqual(original_pin(closed)["gitBlob"], basis["sourceWriter"]["blob"])
        self.assertEqual(original_pin(replaced)["gitBlob"], basis["runner"]["writer"]["blob"])
        report = verifier.validate_admission_records(records, pins)
        self.assertEqual(report["progress"]["recordsValidated"], list(self.VALIDATED))
        self.assertIs(report["authority"]["canDispatch"], False)
        self.assertIs(report["authority"]["canWrite"], False)

    def test_i1_r08_assignment_target_spelling_and_length(self):
        for name in ("", "1bad", "two.names", "naïve", "x" * 97):
            with self.subTest(invalid=name):
                self.basis["closure"]["transformation"]["literal"] = name
                self.assert_basis_rejected(make_records(self.basis))
        for name in ("_", "case", "x" * 96):
            with self.subTest(valid=name):
                records = make_records(make_basis(writer_literal=name))
                report = verifier.validate_admission_records(records, input_pins(records))
                self.assertEqual(report["progress"]["recordsValidated"], list(self.VALIDATED))

    def test_i1_r08_regular_inventory_labels_remain_distinct_from_assignment_targets(self):
        # A trusted-host data label participates only in the inventory and dependency graph.
        closure = self.basis["closure"]
        pin = original_pin(b"fixture host data")
        closure["runtime"].append({"module": "if", "kind": "data", "scope": "trustedHost",
                                   "path": "/fixtures/dry/authority/data", "mode": "100644",
                                   "blob": pin["gitBlob"], "sha256": pin["sha256"]})
        closure["runtime"].sort(key=lambda row: row["module"])
        closure["dependencies"].append({"from": "controller", "to": "if"})
        closure["dependencies"].sort(key=lambda row: (row["from"], row["to"]))
        records = make_records(self.basis)
        report = verifier.validate_admission_records(records, input_pins(records))
        self.assertEqual(report["progress"]["recordsValidated"], list(self.VALIDATED))

    def test_i1_r04_empty_file_cannot_supply_required_content(self):
        empty = original_pin(b"")
        for role in ("hostEvidence", "namespaceEvidence"):
            with self.subTest(role=role):
                basis = copy.deepcopy(self.basis)
                basis["authorization"][role]["pin"] = empty
                self.assert_basis_rejected(make_records(basis), "qualification evidence cannot be empty")
        for role in ("sourceWriter", "runnerWriter", "controller", "unity"):
            with self.subTest(role=role):
                basis = copy.deepcopy(self.basis)
                if role == "unity":
                    basis = make_basis(edit_basis=lambda b: b["locations"].update(unitySha256=empty["sha256"]))
                elif role == "sourceWriter":
                    basis["sourceWriter"]["blob"] = empty["gitBlob"]
                else:
                    name = "writer" if role == "runnerWriter" else "controller"
                    row = next(r for r in basis["closure"]["runtime"] if r["module"] == name)
                    row.update(blob=empty["gitBlob"], sha256=empty["sha256"])
                    if role == "runnerWriter":
                        basis["runner"]["writer"]["blob"] = empty["gitBlob"]
                self.assert_basis_rejected(make_records(basis))

    def test_m03_external_q_identity_is_outside_the_grant(self):
        changed = copy.deepcopy(self.basis)
        handoff = changed["authorization"]["externalHandoff"]
        handoff.update(commit="93" * 20, tree="94" * 20)
        records = make_records(changed)
        self.assertEqual(original_pin(records["basis"])["gitBlob"],
                         "338a3087daa5d565dbc9b763b3578bb4cca5c5e2")
        for role in self.ROLES[1:]:
            self.assertEqual(records[role], self.raw[role], role)
        report = verifier.validate_admission_records(records, input_pins(records))
        self.assertIs(report["authority"]["QValidated"], False)
        self.assertIs(report["authority"]["grantClaimed"], False)

    def test_m03_independently_reconstructed_publication_conflicts(self):
        # Expected Git blob IDs from the independent return. Both hashes supplied
        # to the verifier are recomputed over each original, including its newline.
        sibling = self.basis["sources"][1]
        cases = (
            ("externalHandoff", {"tree": self.basis["runner"]["tree"]},
             {"basis": "381c518cb783242b5b3b4fd5a8743517d267d779"}),
            ("externalHandoff", {key: sibling[key] for key in ("commit", "tree")},
             {"basis": "f61f007bb5bc7c5e92b830d270eb233e642dbb25"}),
            ("review", {"commit": sibling["commit"]},
             {"basis": "bfbecae3526d8a565cc288c8ecd6fef9e6b5667b",
              "subject": "a24bb05faea20385a08f977f17fac831b7d198dc",
              "decision": "012e3f3c5f5c5638b9d5ef3de21f7e7732521c90",
              "grant": "b68c6ed9a8951f6a1696f2fe11eae3da3bd2254e"}),
        )
        for publication, edits, changed in cases:
            with self.subTest(publication=publication, edits=edits):
                basis = copy.deepcopy(self.basis)
                basis["authorization"][publication].update(edits)
                records = make_records(basis)
                for role in self.ROLES:
                    if role in changed:
                        self.assertEqual(original_pin(records[role])["gitBlob"], changed[role])
                    else:
                        self.assertEqual(records[role], self.raw[role])
                self.assert_basis_rejected(records)

    def test_m03_publications_exclude_all_declared_predecessor_objects(self):
        runner = self.basis["runner"]
        authority = self.basis["authorization"]
        original_s = json.loads(self.raw["identity"])["originalSCommit"]
        frozen = self.basis["sources"]
        checks = []
        for row in frozen:
            for key in ("commit", "tree"):
                checks.append(("runner", key, row[key]))
        for row in [*frozen, runner]:
            checks.extend((("review", "commit", row["commit"]),
                           ("externalHandoff", "commit", row["commit"]),
                           ("externalHandoff", "tree", row["tree"])))
        checks.extend((("review", "commit", original_s), ("externalHandoff", "commit", original_s),
                       ("externalHandoff", "commit", authority["review"]["commit"])))
        for publication, field, oid in checks:
            with self.subTest(publication=publication, field=field, oid=oid):
                basis = copy.deepcopy(self.basis)
                row = basis["runner"] if publication == "runner" else basis["authorization"][publication]
                row[field] = oid
                self.assert_basis_rejected(make_records(basis))

    def test_m03_historical_commit_dependencies_match_original_inputs(self):
        def pinned_bytes(path, blob):
            data = path.read_bytes()
            self.assertEqual(original_pin(data)["gitBlob"], blob)
            return data

        plan = json.loads(pinned_bytes(HERE / "d5b_local_admission_plan_v1.json",
                                       "5c0ab7a6d788ebd5adf57f1fddc567ba700632e9"))
        admission = HERE.parent / "D5Admission"
        profile = json.loads(pinned_bytes(admission / "d5b_rr5_source_preflight_v1.json",
                                          "9956ea49656dc8337f9ab177c40faf29ea20c397"))
        reader = pinned_bytes(admission / "d5b_rr5_source_preflight.py",
                              "81e7c3a2eaccb77bff2515c91b173558e4eeba2f")
        # The B1 hybridclr commit is checked in the reader and is absent from
        # the profile. Select its field comparison without executing the reader.
        b1_pins = re.findall(rb'historical_b1\.get\("hybridclrPin"\)\s*==\s*"([a-f0-9]{40})"', reader)
        self.assertEqual(len(b1_pins), 1)
        b1_hybridclr = b1_pins[0].decode("ascii")

        siblings = ("hybridclr", "hybridclr_unity", "il2cpp_plus")
        authority = plan["sourceAuthority"]
        reviewed = profile["reviewed"]
        history = profile["historicalBaseline"]
        self.assertEqual(plan["custody"]["originalSCommit"], history["originalS"])
        self.assertEqual([authority[k] for k in siblings], [reviewed[k] for k in siblings])
        expected = {history["originalS"], authority["sourcePreflightCodeCommit"],
                    reviewed["hybridclr_demo_reviewed_code"], history["b1NativePin"],
                    history["d5aNativePin"], b1_hybridclr, *(reviewed[k] for k in siblings)}
        self.assertEqual(verifier._FROZEN_INPUT_COMMITS, expected)
        for oid in sorted(expected):
            for publication in ("source", "runner", "review", "externalHandoff"):
                with self.subTest(commit=oid, publication=publication):
                    if publication == "source":
                        # Rebind the runner's sole parent, E, writer, tree and
                        # commit starting with the contradictory H identity.
                        def change_source(basis):
                            basis["sources"][0]["commit"] = oid

                        basis = make_basis(edit_basis=change_source)
                    else:
                        basis = copy.deepcopy(self.basis)
                        row = basis["runner"] if publication == "runner" else basis["authorization"][publication]
                        row["commit"] = oid
                    self.assert_basis_rejected(make_records(basis))

    def test_m03_historical_sibling_is_allowed_but_its_tree_cannot_publish_its_own_pin(self):
        # The recorded hybridclr commit and tree may be used by the independent
        # source role. Its explicitly supplied tree cannot simultaneously be H.
        def use_reviewed_sibling(basis):
            basis["sources"][1].update(commit="c3c232023724cbad565b85e9b2c3beea8ce2789a",
                                       tree="49a93f813700f18e05151f0abbdb34c071c89b08")

        basis = make_basis(edit_basis=use_reviewed_sibling)
        records = make_records(basis)
        report = verifier.validate_admission_records(records, input_pins(records))
        self.assertIs(report["authority"]["canWrite"], False)
        basis["sources"][1]["tree"] = basis["sources"][0]["tree"]
        self.assert_basis_rejected(make_records(basis))

    def test_m03_independent_frozen_siblings_can_share_a_tree(self):
        basis = copy.deepcopy(self.basis)
        left, right = basis["sources"][1:3]
        right["tree"] = left["tree"]
        self.assertNotEqual(right["commit"], left["commit"])
        records = make_records(basis)
        self.assertEqual(records["envelope"], self.raw["envelope"])
        result = verifier.validate_admission_records(records, input_pins(records))
        self.assertEqual(result["progress"]["recordsValidated"], list(self.VALIDATED))
        self.assertIs(result["authority"]["canWrite"], False)

    def test_m03_review_publication_commit_first_enters_the_subject(self):
        changed = copy.deepcopy(self.basis)
        changed["authorization"]["review"]["commit"] = "5" * 40
        records = make_records(changed)
        for role in ("envelope", "closure", "identity", "review"):
            self.assertEqual(records[role], self.raw[role], role)
        for role in ("subject", "decision", "grant"):
            self.assertNotEqual(records[role], self.raw[role], role)
        verifier.validate_admission_records(records, input_pins(records))

    def test_m04_reconstructed_source_and_approval_refs_must_be_distinct(self):
        for name, ref in (("H", self.basis["sources"][0]["ref"]), ("A", self.basis["runner"]["ref"])):
            with self.subTest(frozen_ref=name):
                basis = copy.deepcopy(self.basis)
                authority = basis["authorization"]
                authority["approval"]["ref"] = ref
                authority["externalHandoff"]["ref"] = ref
                self.reject(make_records(basis))

    def records_for_demo_refs(self, source, runner, approval):
        def edit_source(basis):
            basis["sources"][0]["ref"] = source

        # The source ref is in E. Rebuild A's writer, tree and commit from E
        # before assigning the two later refs and rebuilding all eight records.
        basis = make_basis(edit_basis=edit_source)
        basis["runner"]["ref"] = runner
        for role in ("approval", "externalHandoff"):
            basis["authorization"][role]["ref"] = approval
        return make_records(basis)

    def test_i1_r03_nested_control_ref_matches_independent_witness(self):
        source = self.basis["sources"][0]["ref"]
        records = self.records_for_demo_refs(source, self.basis["runner"]["ref"], source + "/control")
        # Independent review's rebuilt originals. E, C and I keep their golden bytes.
        changed = {
            "basis": ("08a844e8ebc8467dcc2f6f00671313ed753a4027",
                      "320cb30ebe13bc3ec46899000e24f25f0606f6aa97df766392c76b3960ac1f87"),
            "review": ("c9fcc0dafded9212e20ee024a32a46f5509c95ea",
                       "540a747cd3d0811a7b39a0b4acc9a634d7299fae3750b1b138582b32a6370bde"),
            "subject": ("cff01d44557f9dead9bd77a3f3e1bb48c8916959",
                        "0cda2e3c6cd5d6dd952a921eca1a0e9e943a41182cc3b701fcb35ee887424cd1"),
            "decision": ("d036fa4c4fe922a88132985a88287fca5798f668",
                         "6728f939f3665ba763415cb448f791fdb49a4294d6374e168820c1e260acef8b"),
            "grant": ("e3c3f2c851e587be2a7be3158049bbec1b982ab3",
                      "8e450092dcb890ecb4e929facbd6997232a3122782b0aaf89d01cf216b27a22e"),
        }
        for role, (blob, digest) in changed.items():
            self.assertEqual(original_pin(records[role]), {"gitBlob": blob, "sha256": digest}, role)
        for role in ("envelope", "closure", "identity"):
            self.assertEqual(records[role], self.raw[role], role)
        self.assertEqual(json.loads(records["review"])["reviewedPacketSha256"],
                         "9e2e6026abbf3db93a6eb203b900cdf16a6e548a0615d6a1241c566dae44fd4a")
        self.assert_basis_rejected(records, "conflicting demo branch refs$")

    def test_i1_r03_each_demo_ref_pair_rejects_equality_and_ancestry(self):
        parent = "refs/heads/topic/feature"
        child = parent + "/control/review"
        for first, second in (("source", "runner"), ("source", "approval"), ("runner", "approval")):
            for left, right in ((parent, parent), (parent, child), (child, parent)):
                with self.subTest(first=first, second=second, left=left, right=right):
                    refs = {role: "refs/heads/" + role for role in ("source", "runner", "approval")}
                    refs[first], refs[second] = left, right
                    records = self.records_for_demo_refs(**refs)
                    self.assert_basis_rejected(records, "conflicting demo branch refs$")

    def test_i1_r03_sibling_refs_text_prefix_and_cross_repository_reuse(self):
        source = self.basis["sources"][0]["ref"]
        for names in ((source, source + "2", source + "-approval"),
                      ("refs/heads/team/main", "refs/heads/team/run", "refs/heads/team/review/control")):
            with self.subTest(names=names):
                records = self.records_for_demo_refs(*names)
                sources = json.loads(records["basis"])["sources"]
                self.assertEqual([row["ref"] for row in sources[1:]], [source] * 3)
                result = verifier.validate_admission_records(records, input_pins(records))
                self.assertEqual(result["progress"]["recordsValidated"], list(self.VALIDATED))
                self.assertIs(result["authority"]["liveRefsChecked"], False)

    def test_m15_self_asserted_substitutes_cannot_satisfy_a_missing_review(self):
        for substitute in self.basis["policy"]["nonSubstitutes"]:
            with self.subTest(substitute=substitute):
                def claim_substitute(grant):
                    del grant["review"]
                    grant[substitute] = True
                progress = self.reject(self.rebuilt("grant", claim_substitute))
                self.assertEqual(progress["recordsValidated"], list(self.VALIDATED[:-1]))

    def test_m01_public_api_has_no_observed_filesystem_transport_or_time_calls(self):
        from contextlib import ExitStack

        # Resolve modules before the guards so Python's own lazy imports are
        # outside the interval under test.
        import os
        import socket
        import subprocess
        import time

        bad = self.raw.copy()
        bad["decision"] = b"{}"
        bad_pins = input_pins(bad)
        operations = [(os, "open"), (os, "stat"), (os, "mkdir"), (os, "rename"),
                      (os, "unlink"), (socket, "socket"), (subprocess, "Popen"),
                      (time, "time"), (time, "time_ns")]
        with ExitStack() as stack:
            guards = [stack.enter_context(mock.patch("builtins.open", side_effect=AssertionError("file open")))]
            for module, name in operations:
                guards.append(stack.enter_context(mock.patch.object(module, name, side_effect=AssertionError(name))))
            verifier.validate_admission_records(self.raw, self.pins)
            self.reject(bad, bad_pins)
        for guard in guards:
            guard.assert_not_called()

    def test_m05_positive_decision_from_a_different_reviewed_subject_rejects(self):
        other = copy.deepcopy(self.basis)
        other["authorization"]["review"]["commit"] = "c" * 40
        other_records = make_records(other)
        verifier.validate_admission_records(other_records, input_pins(other_records))
        other_decision = json.loads(other_records["decision"])
        self.assertEqual(other_decision["principal"], self.basis["authorization"]["decision"]["principal"])
        self.assertEqual(other_decision["intent"], "ApproveExactSubject")
        self.assertNotEqual(other_decision["subject"], self.pins["subject"])

        # Rebind the receiving Q to the actual transplanted decision bytes.
        def transplant(role, obj):
            if role == "decision":
                return other_records[role]
            if role == "grant":
                return fixture_json(obj)
            return self.raw[role]
        raw = make_records(self.basis, encode=transplant)
        self.assertEqual(raw["subject"], self.raw["subject"])
        self.assertEqual(json.loads(raw["grant"])["decision"], original_pin(raw["decision"]))
        self.assertEqual(self.reject(raw)["recordsValidated"], ["envelope", "review", "subject"])

    def test_m04_named_history_layout_allows_original_s_below_b1_base(self):
        def move_original(basis):
            roots = basis["locations"]["historicalRoots"]
            roots["originalS"] = roots["b1EvidenceBase"] + "/freshly-modeled-original-S"

        records = make_records(make_basis(edit_basis=move_original))
        report = verifier.validate_admission_records(records, input_pins(records))
        self.assertEqual(report["progress"]["recordsValidated"], list(self.VALIDATED))
        self.assertIs(report["authority"]["physicalCustodyQualified"], False)

    def test_i1_r02_controller_and_runner_entry_at_one_absolute_path(self):
        basis = self.basis
        rows = {row["module"]: row for row in basis["closure"]["runtime"]}
        controller, entry = rows["controller"], rows["entry"]
        controller["path"] = basis["locations"]["runnerRoot"] + "/" + entry["path"]
        self.assertNotEqual(controller["blob"], entry["blob"])
        records = make_records(basis)
        pins = input_pins(records)
        # Fingerprint the full eight-role pin map reconstructed in the independent return.
        self.assertEqual(hashlib.sha256(fixture_json(pins)).hexdigest(),
                         "2a305b3a63639ea99b9e6e785e3a76c5adb95c4f5c859ccc5bdee714c92793ad")
        self.assertEqual({r for r in records if records[r] == self.raw[r]}, {"envelope", "identity"})
        self.assert_basis_rejected(records)

    def test_i1_r02_unity_at_absent_destination_with_regenerated_runner(self):
        def place_unity(basis):
            locations = basis["locations"]
            locations["unityPath"] = locations["evidenceParent"] + "/" + locations["candidateBasename"]

        basis = make_basis(edit_basis=place_unity)
        self.assertEqual(basis["sources"], self.basis["sources"])
        runner = basis["runner"]
        self.assertEqual(runner["writer"]["blob"], "22f2043b87d557d286c9911b1b9a43f2e4e343f1")
        self.assertEqual(runner["tree"], "9625c14e593516c4924c237348c24b7138f6d243")
        self.assertEqual(runner["commit"], "6e285dc3db2510c2fd2019449f173929c60a182c")
        records = make_records(basis)
        pins = input_pins(records)
        self.assertEqual(hashlib.sha256(fixture_json(pins)).hexdigest(),
                         "b0150d13da7eb30993599d81aead340f0cc3b1a60a6f34f040ab2d968ab08fe9")
        self.assertTrue(all(records[r] != self.raw[r] for r in records))
        self.assert_basis_rejected(records)

    def test_i1_r02_regular_files_directories_and_absence_across_roles(self):
        loc = self.basis["locations"]
        rows = {row["module"]: row for row in self.basis["closure"]["runtime"]}
        runner = loc["runnerRoot"]
        demo = loc["workspace"] + "/hybridclr_demo"
        candidate = loc["evidenceParent"] + "/" + loc["candidateBasename"]
        cases = {
            "host-as-runner-dir": runner + "/Tools",
            "host-under-runner-file": runner + "/" + rows["compiler"]["path"] + "/nested",
            "host-at-runner-envelope": runner + "/" + self.basis["envelopePath"],
            "host-at-source-writer": demo + "/" + self.basis["sourceWriter"]["path"],
            "host-at-source-input": demo + "/" + rows["profile"]["path"],
            "host-at-source-envelope": demo + "/" + self.basis["envelopePath"],
            "host-at-workspace": loc["workspace"],
            "host-at-source-checkout": loc["workspace"] + "/il2cpp_plus",
            "host-at-runner": runner,
            "host-at-historical-dir": loc["historicalRoots"]["originalS"],
            "host-above-historical-dir": loc["historicalRoots"]["b1EvidenceBase"].rsplit("/", 1)[0],
            "host-at-evidence-parent": loc["evidenceParent"],
            "host-at-candidate": candidate,
            "host-beneath-candidate": candidate + "/nested",
            "host-beneath-folded-candidate": loc["evidenceParent"] + "/" + loc["candidateBasename"].swapcase() + "/nested",
            "host-at-unity": loc["unityPath"],
            "host-below-unity": loc["unityPath"] + "/nested",
            "host-above-unity": loc["unityPath"].rsplit("/", 1)[0],
        }
        for name, path in cases.items():
            with self.subTest(name=name):
                basis = copy.deepcopy(self.basis)
                controller = next(row for row in basis["closure"]["runtime"] if row["module"] == "controller")
                controller["path"] = path
                self.assert_basis_rejected(make_records(basis))

    def test_i1_r02_compatible_file_facts_component_boundaries_and_case_policy(self):
        bootstrap_bytes = b"# fixture-only bootstrap\n"

        def set_unity_digest(basis):
            basis["locations"]["unitySha256"] = original_pin(bootstrap_bytes)["sha256"]

        basis = make_basis(edit_basis=set_unity_digest)
        loc = basis["locations"]
        prefix = loc["evidenceParent"] + "/"
        candidate = loc["candidateBasename"]
        rows = {row["module"]: row for row in basis["closure"]["runtime"]}
        controller, bootstrap = rows["controller"], rows["bootstrap"]
        # The modeled Unity binary and a host dependency agree on content and executability.
        self.assertEqual(bootstrap["sha256"], loc["unitySha256"])
        bootstrap.update(path=loc["unityPath"], mode="100755")
        for path, comparison in ((prefix + candidate + "-tools/controller", "AsciiCaseInsensitive"),
                                 (prefix + candidate.swapcase() + "/controller", "AsciiCaseSensitive"),
                                 (loc["runnerRoot"] + "-host/controller", "AsciiCaseInsensitive")):
            with self.subTest(path=path, comparison=comparison):
                controller["path"] = path
                basis["authorization"]["custody"]["nameComparison"] = comparison
                records = make_records(basis)
                report = verifier.validate_admission_records(records, input_pins(records))
                self.assertEqual(report["progress"]["recordsValidated"], list(self.VALIDATED))
                self.assertIs(report["authority"]["physicalCustodyQualified"], False)
        bootstrap["mode"] = "100644"
        self.assert_basis_rejected(make_records(basis))

    def test_i1_r02_comparison_policy_applies_to_each_name_in_the_evidence_parent(self):
        def locate_unity(basis):
            loc = basis["locations"]
            loc["unityPath"] = loc["evidenceParent"] + "/Tool"
            loc["unitySha256"] = original_pin(b"# fixture-only bootstrap\n")["sha256"]

        basis = make_basis(edit_basis=locate_unity)
        prefix = basis["locations"]["evidenceParent"] + "/"
        rows = {row["module"]: row for row in basis["closure"]["runtime"]}
        bootstrap, controller = rows["bootstrap"], rows["controller"]
        bootstrap.update(path=prefix + "tOOL", mode="100755")
        for mode, host_path, accepts in (
                ("AsciiCaseInsensitive", prefix + "tool", False),
                ("AsciiCaseInsensitive", prefix + "tool/helper", False),
                ("AsciiCaseSensitive", prefix + "tool", True),
                ("AsciiCaseSensitive", prefix + "tool/helper", True),
                ("AsciiCaseInsensitive", prefix + "toolchain/helper", True)):
            with self.subTest(mode=mode, path=host_path):
                controller["path"] = host_path
                basis["authorization"]["custody"]["nameComparison"] = mode
                records = make_records(basis)
                if accepts:
                    verifier.validate_admission_records(records, input_pins(records))
                else:
                    self.assert_basis_rejected(records)

        basis["authorization"]["custody"]["nameComparison"] = "AsciiCaseInsensitive"
        for first, second in (("Modules/Tool", "modules/tool/helper"),
                              ("ÄTool", "ätool"), ("Mixed/FILE", "mixed/file")):
            with self.subTest(first=first, second=second):
                bootstrap["path"] = prefix + first
                controller["path"] = prefix + second
                records = make_records(basis)
                verifier.validate_admission_records(records, input_pins(records))

    def test_i1_r05_independent_shared_tree_control_and_conflicting_file(self):
        def share_h_tree(basis):
            tree = basis["sources"][0]["tree"]
            commit = _fixture_commit_id(tree, message="Independent frozen sibling\n")
            basis["sources"][1].update(tree=tree, commit=commit)

        basis = make_basis(edit_basis=share_h_tree)
        self.assertEqual(basis["sources"][1]["commit"], "f39136636e3aaf7c1dad9b5225e729701a9b3d18")
        self.assertEqual(basis["runner"]["commit"], "c460edec8ff74791634f47b7042abcdb4414460b")
        control = make_records(basis)
        # Fingerprints of the independent return's eight original Git blob/SHA-256 pairs.
        self.assertEqual(hashlib.sha256(fixture_json(input_pins(control))).hexdigest(),
                         "df95a62cf332b313f6f9473844eac8093dbe6ea739030234490994b5edbd4b6a")
        report = verifier.validate_admission_records(control, input_pins(control))
        self.assertEqual(report["progress"]["recordsValidated"], list(self.VALIDATED))
        self.assertIs(report["authority"]["physicalCustodyQualified"], False)

        rows = {row["module"]: row for row in basis["closure"]["runtime"]}
        rows["controller"]["path"] = (basis["locations"]["workspace"] + "/hybridclr/"
                                      + rows["entry"]["path"])
        records = make_records(basis)
        self.assertEqual(hashlib.sha256(fixture_json(input_pins(records))).hexdigest(),
                         "30010cec0eac19c029ef0238cc6524b80c051df16b719489d6f9c514c343e6ba")
        self.assertEqual([name for name in self.ROLES if records[name] == control[name]],
                         ["envelope", "identity"])
        self.assert_basis_rejected(records, "^independent basis: incompatible file at ")

    def test_i1_r05_each_shared_checkout_projects_file_ancestry_and_absence(self):
        def share_h_with_all_siblings(basis):
            tree = basis["sources"][0]["tree"]
            for row in basis["sources"][1:]:
                row.update(tree=tree, commit=_fixture_commit_id(tree, message=row["role"] + "\n"))

        basis = make_basis(edit_basis=share_h_with_all_siblings)
        rows = {row["module"]: row for row in basis["closure"]["runtime"]}
        entry_path = rows["entry"]["path"]
        source_writer = basis["sourceWriter"]
        original = original_pin(b"APPROVED_EXECUTABLE_ENVELOPE_BLOB = None\n")
        self.assertEqual(original["gitBlob"], source_writer["blob"])
        for source in basis["sources"][1:]:
            root = basis["locations"]["workspace"] + "/" + source["role"] + "/"
            for relative in (entry_path, entry_path + "/child", entry_path.rsplit("/", 1)[0],
                             basis["envelopePath"], basis["envelopePath"] + "/child"):
                with self.subTest(source=source["role"], relative=relative):
                    rows["controller"]["path"] = root + relative
                    self.assert_basis_rejected(make_records(basis))
            # H's writer is the closed original at all H checkouts. Replacing
            # it with the transformed A writer at one such path contradicts H.
            with self.subTest(source=source["role"], file="source writer"):
                rows["controller"].update(path=root + source_writer["path"], mode=source_writer["mode"],
                                          blob=original["gitBlob"], sha256=original["sha256"])
                records = make_records(basis)
                verifier.validate_admission_records(records, input_pins(records))
                rows["controller"].update(blob=rows["writer"]["blob"], sha256=rows["writer"]["sha256"])
                self.assert_basis_rejected(make_records(basis), "^independent basis: incompatible file at ")

    def test_i1_r05_distinct_sibling_tree_can_bind_different_content_at_same_relative_path(self):
        rows = {row["module"]: row for row in self.basis["closure"]["runtime"]}
        relative = rows["entry"]["path"]
        controller_blob = rows["controller"]["blob"]

        def give_sibling_its_own_file(basis):
            tree = _fixture_tree_id({relative: controller_blob})
            basis["sources"][1].update(tree=tree, commit=_fixture_commit_id(tree))

        basis = make_basis(edit_basis=give_sibling_its_own_file)
        controller = next(row for row in basis["closure"]["runtime"] if row["module"] == "controller")
        controller["path"] = basis["locations"]["workspace"] + "/hybridclr/" + relative
        records = make_records(basis)
        verifier.validate_admission_records(records, input_pins(records))

    def test_i1_r05_two_clean_siblings_with_an_unrelated_shared_tree(self):
        relative = "Control/tool.py"
        tool = original_pin(b"# fixture-only controller\n")

        def share_tree(basis):
            tree = _fixture_tree_id({relative: tool["gitBlob"]})
            for row in basis["sources"][1:3]:
                row.update(tree=tree, commit=_fixture_commit_id(tree, message=row["role"] + "\n"))

        basis = make_basis(edit_basis=share_tree)
        workspace = basis["locations"]["workspace"]
        rows = {row["module"]: row for row in basis["closure"]["runtime"]}
        rows["controller"]["path"] = workspace + "/hybridclr/" + relative
        bootstrap = rows["bootstrap"]
        second = workspace + "/hybridclr_unity/" + relative
        for path in (second, second + "/child", second.rsplit("/", 1)[0]):
            with self.subTest(path=path):
                bootstrap["path"] = path
                self.assert_basis_rejected(make_records(basis))
        bootstrap.update(path=second, blob=tool["gitBlob"], sha256=tool["sha256"])
        records = make_records(basis)
        verifier.validate_admission_records(records, input_pins(records))

    def test_i1_r05_unlisted_regular_file_has_same_identity_across_h_and_a(self):
        tool = original_pin(b"# fixture-only bootstrap\n")
        relative = "Extra/tool.py"
        basis = make_basis(extra_files={relative: tool["gitBlob"]})
        rows = {row["module"]: row for row in basis["closure"]["runtime"]}
        source = basis["locations"]["workspace"] + "/hybridclr_demo/" + relative
        runner = basis["locations"]["runnerRoot"] + "/" + relative
        rows["bootstrap"]["path"] = source
        controller = rows["controller"]
        controller["path"] = runner
        self.assert_basis_rejected(make_records(basis))
        controller.update(blob=tool["gitBlob"], sha256=tool["sha256"])
        records = make_records(basis)
        verifier.validate_admission_records(records, input_pins(records))
        for path in (runner + "/child", runner.rsplit("/", 1)[0]):
            with self.subTest(path=path):
                controller["path"] = path
                self.assert_basis_rejected(make_records(basis))

    def test_i1_r05_unity_digest_and_executable_mode_propagate_to_peer_checkout(self):
        tool = original_pin(b"#!/bin/sh\nexit 0\n")
        tree = _fixture_object_id(b"tree", b"100755 Tool\0" + bytes.fromhex(tool["gitBlob"]))

        def place_unity(basis):
            loc = basis["locations"]
            loc.update(unityPath=loc["workspace"] + "/hybridclr/Tool", unitySha256=tool["sha256"])
            for row in basis["sources"][1:3]:
                row.update(tree=tree, commit=_fixture_commit_id(tree, message=row["role"] + "\n"))

        basis = make_basis(edit_basis=place_unity)
        controller = next(row for row in basis["closure"]["runtime"] if row["module"] == "controller")
        controller.update(path=basis["locations"]["workspace"] + "/hybridclr_unity/Tool", mode="100755")
        # One remote role supplies mode and digest only. It still rules out
        # another digest, or a non-executable mode with matching content.
        self.assert_basis_rejected(make_records(basis))
        controller.update(blob=tool["gitBlob"], sha256=tool["sha256"], mode="100644")
        self.assert_basis_rejected(make_records(basis))
        controller["mode"] = "100755"
        records = make_records(basis)
        verifier.validate_admission_records(records, input_pins(records))

    def test_i1_r05_empty_checkout_allows_distinct_admin_files_but_no_worktree_files(self):
        def empty_trees(basis):
            tree = _fixture_tree_id({})
            for row in basis["sources"][1:3]:
                row.update(tree=tree, commit=_fixture_commit_id(tree, message=row["role"] + "\n"))

        basis = make_basis(edit_basis=empty_trees)
        rows = {row["module"]: row for row in basis["closure"]["runtime"]}
        first = basis["locations"]["workspace"] + "/hybridclr/"
        second = basis["locations"]["workspace"] + "/hybridclr_unity/"
        rows["bootstrap"]["path"] = first + ".git/private/tool"
        rows["controller"]["path"] = second + ".git/private/tool"
        records = make_records(basis)
        verifier.validate_admission_records(records, input_pins(records))
        for relative in ("tool", ".git", ".git-config", "folder/tool", "folder/.git/admin"):
            with self.subTest(relative=relative):
                rows["controller"]["path"] = second + relative
                self.assert_basis_rejected(make_records(basis))

    def test_i1_r05_original_s_receives_known_tracked_facts_from_its_declared_tree(self):
        original_s = json.loads(self.raw["identity"])["originalSCommit"]
        # Genuine original-S commit, tree and tracked Python source.
        tree = "e695e15c59a914af0d90ad13d32da4394a11a41f"
        relative = "Tools/AssemblyShadow/R02/authority.py"
        blob = "91363a32d54c1a645f8bc8515b8a6bad56973124"
        digest = "0b04a5771f6165e6bc2de9fd3b395555cb91861a7242f004ccfa6901653c81cb"

        def match_original_s(basis):
            basis["sources"][1].update(tree=tree, commit=original_s)

        basis = make_basis(edit_basis=match_original_s)
        rows = {row["module"]: row for row in basis["closure"]["runtime"]}
        loc = basis["locations"]
        rows["controller"].update(path=loc["workspace"] + "/hybridclr/" + relative,
                                  blob=blob, sha256=digest)
        rows["bootstrap"]["path"] = loc["historicalRoots"]["originalS"] + "/" + relative
        self.assert_basis_rejected(make_records(basis))
        rows["bootstrap"].update(blob=blob, sha256=digest)
        records = make_records(basis)
        verifier.validate_admission_records(records, input_pins(records))

    def test_i1_r06_required_admin_paths_at_all_five_checkouts(self):
        loc = self.basis["locations"]
        controller = next(row for row in self.basis["closure"]["runtime"] if row["module"] == "controller")
        roots = [loc["workspace"] + "/" + row["role"] for row in self.basis["sources"]]
        roots.append(loc["runnerRoot"])
        # The independent return fingerprints the canonical eight-role pin map with a final LF.
        fingerprints = {
            ".git/objects": "7c2bd4d4f6fd6bae9fcea54bf8fc154bcb62502d25ef4f42d6e14a46ccdf471a",
            ".git/refs": "9333a58a3cf694d7dca587a9055dac294a4629084a6c56cdb2cf81782394f468",
            ".git/shallow": "dd986f33fb6dda63b290dfbeda36e37d7ef718f5ca86e5c8385c57b47574ad62",
            ".git/info/grafts": "45a7dc3cd1c80cdd575be2552d9cf1ae0d6f024d759310e14c9a7b281011383b",
            ".git/objects/info/alternates": "64cbb61c404fd11ce13a8e95596bcbf309ed36d872bc72aee6e573a9ab264073",
        }
        for root in roots:
            for relative, fingerprint in fingerprints.items():
                with self.subTest(root=root, relative=relative):
                    controller["path"] = root + "/" + relative
                    records = make_records(self.basis)
                    if root == loc["runnerRoot"]:
                        self.assertEqual(hashlib.sha256(fixture_json(input_pins(records)) + b"\n").hexdigest(),
                                         fingerprint)
                    self.assert_basis_rejected(records)
                    if relative not in (".git/objects", ".git/refs"):
                        controller["path"] += "/child"
                        self.assert_basis_rejected(make_records(self.basis))

    def test_i1_r06_private_admin_files_and_absence_component_boundaries(self):
        controller = next(row for row in self.basis["closure"]["runtime"] if row["module"] == "controller")
        git_dir = self.basis["locations"]["runnerRoot"] + "/.git/"
        for relative in ("private/tool", "objects/tool", "refs/tool", "shallow-backup",
                         "info/grafts-old/tool", "objects/info/alternates-copy"):
            with self.subTest(relative=relative):
                controller["path"] = git_dir + relative
                records = make_records(self.basis)
                pins = input_pins(records)
                if relative == "private/tool":
                    self.assertEqual(hashlib.sha256(fixture_json(pins) + b"\n").hexdigest(),
                                     "a92716cd292e8729457164932f22c33acdc1102c7e7314393af74d6f45ee3b77")
                report = verifier.validate_admission_records(records, pins)
                self.assertEqual(report["progress"]["recordsValidated"], list(self.VALIDATED))
                self.assertIs(report["authority"]["canDispatch"], False)

    def test_i1_r06_projected_worktree_names_follow_runner_path_grammar(self):
        runner = self.basis["locations"]["runnerRoot"]
        controller = next(row for row in self.basis["closure"]["runtime"] if row["module"] == "controller")
        for relative in ("nested/.GiT/entry", ".GIT/entry", "tree/.git", ".Git"):
            with self.subTest(relative=relative):
                with self.assertRaises(verifier.ContractError):
                    verifier.repo_path(relative)
                controller["path"] = runner + "/" + relative
                records = make_records(self.basis)
                if relative == "nested/.GiT/entry":
                    self.assertEqual(hashlib.sha256(fixture_json(input_pins(records)) + b"\n").hexdigest(),
                                     "75fb2092c11918b72e8a7b6a37041f66b1479ae116c0c2a40b6ed76c86d49ae0")
                self.assert_basis_rejected(records, "^independent basis: Expected a normalized repository")

        relative = "nested/.GiT-tools/entry"
        basis = make_basis(extra_files={relative: controller["blob"]})
        controller = next(row for row in basis["closure"]["runtime"] if row["module"] == "controller")
        controller["path"] = runner + "/" + relative
        records = make_records(basis)
        report = verifier.validate_admission_records(records, input_pins(records))
        self.assertEqual(report["progress"]["recordsValidated"], list(self.VALIDATED))
        self.assertIs(report["authority"]["canDispatch"], False)

    def test_m04_data_rows_cannot_own_executable_callables(self):
        for data_module in ("adapter", "legacyPlan", "profile"):
            with self.subTest(module=data_module):
                basis = copy.deepcopy(self.basis)
                # Keep the original entry and graph so every runtime row remains reachable.
                reader = next(r for r in basis["closure"]["authorityCallables"]
                              if r["role"] == "authorityReader")
                reader["module"] = data_module
                progress = self.reject(make_records(basis))
                self.assertEqual(progress["upstreamValidated"], [])

    def test_m03_publication_identity_and_handoff_paths_are_separate(self):
        authority = self.basis["authorization"]
        failures = [
            ("Q equal to H", "externalHandoff", "commit", self.basis["sources"][0]["commit"]),
            ("Q equal to A", "externalHandoff", "commit", self.basis["runner"]["commit"]),
            ("Q equal to review", "externalHandoff", "commit", authority["review"]["commit"]),
            ("review equal to A", "review", "commit", self.basis["runner"]["commit"]),
            ("wrong handoff", "approval", "handoffPath", "fixture/noncanonical-handoff.md"),
            ("grant below handoff", "approval", "grantPath", authority["approval"]["handoffPath"] + "/grant"),
        ]
        for label, role, field, replacement in failures:
            with self.subTest(case=label):
                basis = copy.deepcopy(self.basis)
                basis["authorization"][role][field] = replacement
                self.reject(make_records(basis))

    def test_m05_custody_covers_interval_and_has_separate_provenance(self):
        validity = self.basis["authorization"]["validity"]
        controller = self.basis["closure"]["controller"]["principal"]
        for field, replacement in (("notBefore", validity["notBefore"] + 1),
                                   ("expiresAt", validity["expiresAt"] - 1)):
            with self.subTest(field=field):
                basis = copy.deepcopy(self.basis)
                basis["authorization"]["custody"]["validity"][field] = replacement
                self.reject(make_records(basis))
        for role in ("hostEvidence", "namespaceEvidence"):
            with self.subTest(role=role):
                basis = copy.deepcopy(self.basis)
                basis["authorization"][role]["principal"] = controller
                self.reject(make_records(basis))

class GoldenAdmissionFixture(unittest.TestCase):
    def test_m04_contradictory_git_object_types_trees_and_digest_pairs(self):
        for mutation in ("commitAsTree", "sameCommitDifferentTree", "sameBlobDifferentSHA256",
                         "sameSHA256DifferentBlob", "originalRecordAsCommit"):
            with self.subTest(mutation=mutation):
                basis = make_basis()
                sources = basis["sources"]
                auth = basis["authorization"]
                if mutation == "commitAsTree":
                    sources[1]["tree"] = sources[1]["commit"]
                elif mutation == "sameCommitDifferentTree":
                    sources[2]["commit"] = sources[1]["commit"]
                elif mutation == "sameBlobDifferentSHA256":
                    auth["hostEvidence"]["pin"]["gitBlob"] = auth["namespaceEvidence"]["pin"]["gitBlob"]
                elif mutation == "sameSHA256DifferentBlob":
                    auth["hostEvidence"]["pin"]["sha256"] = auth["namespaceEvidence"]["pin"]["sha256"]
                else:
                    original_grant = make_records(basis)["grant"]
                    auth["externalHandoff"]["commit"] = original_pin(original_grant)["gitBlob"]
                raw = make_records(basis)
                with self.assertRaises(verifier.ContractError) as exc:
                    verifier.validate_admission_records(raw, input_pins(raw))
                self.assertIn("Git object consistency", str(exc.exception))
                self.assertEqual(exc.exception.progress["recordsValidated"], ["envelope"])

    def test_m02_null_substitution_at_each_nonnull_golden_field(self):
        def nonnull_paths(value, path=()):
            if value is not None:
                yield path
            if type(value) is dict:
                for key, child in value.items():
                    yield from nonnull_paths(child, path + (key,))
            elif type(value) is list:
                for index, child in enumerate(value):
                    yield from nonnull_paths(child, path + (index,))

        raw = make_records(make_basis())
        originals = input_pins(raw)
        counts = {}
        for role, content in raw.items():
            value = json.loads(content)
            counts[role] = 0
            for path in nonnull_paths(value):
                with self.subTest(role=role, path=path):
                    changed = None
                    if path:
                        changed = copy.deepcopy(value)
                        parent = changed
                        for key in path[:-1]:
                            parent = parent[key]
                        parent[path[-1]] = None
                    data = fixture_json(changed)
                    with self.assertRaises(verifier.ContractError):
                        verifier.validate_admission_records(
                            {**raw, role: data}, {**originals, role: original_pin(data)})
                    counts[role] += 1
        print("I1NullSubstitutions " + json.dumps(counts, sort_keys=True))

    def test_archived_originals_pins_and_builder_match(self):
        path = HERE / "Fixtures" / "d5b_executable_admission_i1_golden.json"
        fixture = json.loads(path.read_bytes())
        self.assertEqual(fixture["scope"], "SyntheticSourceOnly")
        roles = fixture["roles"]
        originals = {r: row["utf8"].encode("utf-8") for r, row in roles.items()}
        pins = {r: {"gitBlob": row["gitBlob"], "sha256": row["sha256"]}
                for r, row in roles.items()}
        self.assertEqual(originals, make_records(make_basis()))
        result = verifier.validate_admission_records(originals, pins)
        self.assertEqual(result["originalPins"], pins)
        self.assertFalse(result["authority"]["QValidated"])
        self.assertFalse(result["authority"]["canDispatch"])
        self.assertFalse(result["authority"]["canWrite"])


if __name__ == "__main__":
    unittest.main()
