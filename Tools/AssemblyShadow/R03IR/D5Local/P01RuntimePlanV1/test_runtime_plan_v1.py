"""Independent, source-host-only regressions for the pure P01 declaration validator.

All byte inputs are fabricated inline.  No test executes a reader, observes a
provider, opens a declared locator, or claims that a supplied pin is authentic.
The principal fixture's expected operation sequence and budgets are literals;
neither fixture construction nor expected counts use implementation helpers.
"""

import copy
import hashlib
import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

import runtime_plan_v1 as subject


READER_BINDING = {
    "sourceSha256": "921d61a49f3a9636d0d46e70760e0e130b865982a399401aa009620778f30ba8",
    "launchSha256": "fa57315150a7165b79d3773df0f16ec3c0b73d12c6887ec3b9e5a8be0a55e076",
    "literalSha256": "bc3aae9dd09389f7eb3a151a98c7903dce9d4076ffd15eb19aaed18912bf3ddc",
    "canonicalArgvSha256": "7250ef9c11a1afe36042e5f474d757fba9a14565c8e109838571ecc49e69bde2",
}
PROVIDER = {
    "identity": "FabricatedProvider",
    "build": "SyntheticBuild.1",
    "api": "SyntheticApi:1",
    "contractSha256": "1" * 64,
    "independentReviewSha256": "2" * 64,
    "evaluatorClosureSha256": "3" * 64,
}
INSTALLATION = {
    "identity": "FabricatedInstallation",
    "build": "SyntheticInstall.1",
    "architecture": "SyntheticArchitecture",
    "osBuild": "SyntheticOS.1",
    "selectionSha256": "4" * 64,
    "inventorySha256": "5" * 64,
}
REFUSAL_REASONS = {
    "InputTypeInvalid", "InputTooLarge", "InvalidUtf8", "JsonDepthExceeded",
    "JsonDuplicateKey", "JsonInvalid", "StructureLimitExceeded", "SchemaInvalid",
    "ExpectedProfilePinInvalid", "ProfilePinMismatch", "ReaderBindingMismatch",
    "ProviderBindingMismatch", "InstallationBindingMismatch", "ReferenceInvalid",
    "RepresentationInvalid", "DeclaredCoverageInvalid", "PathDeclarationInvalid",
    "PlanOperationMismatch", "BudgetInvalid", "BudgetInsufficient",
}
RESULT_KEYS = {
    "schemaVersion", "result", "reasonCode", "claim", "providerAdapter",
    "candidateBound", "runtimeAdmitted", "callerQualified",
    "readerInvocationAuthorized", "production", "counts",
}
BASE_COUNTS = {
    "objects": 6,
    "components": 16,
    "operations": 14,
    "acquisitionBytes": 72,
    "metadataOperations": 65,
}


def encode(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":")).encode("utf-8")


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def component(identifier, role, name, form, object_id, container=None, member=None,
              dependencies=None):
    return {
        "id": identifier, "role": role, "name": name, "form": form,
        "objectId": object_id, "containerId": container, "member": member,
        "dependencies": [] if dependencies is None else list(dependencies),
    }


def synthetic_profile():
    return {
        "schemaVersion": 1,
        "kind": "P01RuntimeProfileV1",
        "readerBinding": copy.deepcopy(READER_BINDING),
        "provider": copy.deepcopy(PROVIDER),
        "installation": copy.deepcopy(INSTALLATION),
        "roots": ["launcher"],
        "coveragePaths": ["startup", "transport", "normal", "fallback", "refusal", "finalization"],
        "components": [
            component("launcher", "Launcher", "synthetic_launcher", "NativeImage", "zLauncher",
                      dependencies=["interp"]),
            component("interp", "Interpreter", "synthetic_interpreter", "NativeImage", "zLauncher",
                      dependencies=["startup", "native"]),
            component("startup", "Startup", "synthetic_startup", "Source", "aSource",
                      dependencies=["m_base64", "m_errno", "m_hashlib", "m_json", "m_math", "m_os",
                                    "m_re", "m_select", "m_stat", "m_sys", "m_time", "m_zlib"]),
            component("native", "Native", "synthetic_native", "NativeImage", "eNative"),
            component("m_base64", "PythonModule", "base64", "Source", "aSource"),
            component("m_errno", "PythonModule", "errno", "BuiltIn", "dImage", "dImage", "errno"),
            component("m_hashlib", "PythonModule", "hashlib", "NativeImage", "dImage", "dImage", "_hashlib"),
            component("m_json", "PythonModule", "json", "ArchiveMember", "cArchive", "cArchive", "json/__init__.py"),
            component("m_math", "PythonModule", "math", "NativeImage", "eNative"),
            component("m_os", "PythonModule", "os", "Frozen", "dImage", "dImage", "os"),
            component("m_re", "PythonModule", "re", "Bytecode", "bBytecode"),
            component("m_select", "PythonModule", "select", "NativeImage", "dImage", "dImage", "_select"),
            component("m_stat", "PythonModule", "stat", "Frozen", "dImage", "dImage", "stat"),
            component("m_sys", "PythonModule", "sys", "BuiltIn", "dImage", "dImage", "sys"),
            component("m_time", "PythonModule", "time", "BuiltIn", "dImage", "dImage", "time"),
            component("m_zlib", "PythonModule", "zlib", "NativeImage", "eNative"),
        ],
        # Intentionally not in operation order.  aSource and bBytecode have the
        # same digest, but each is a separately counted acquisition.
        "objects": [
            {"id": "zLauncher", "kind": "File", "locator": "/usr/bin/python3", "expectedBytes": 31,
             "sha256": "a" * 64, "metadataOperations": 2},
            {"id": "dImage", "kind": "Container", "locator": "Synthetic.Image:1", "containerType": "Image",
             "sealSha256": "d" * 64, "metadataOperations": 6},
            {"id": "aSource", "kind": "File", "locator": "/demo/modules/base.py", "expectedBytes": 15,
             "sha256": "b" * 64, "metadataOperations": 3},
            {"id": "eNative", "kind": "File", "locator": "/demo/lib/native.bin", "expectedBytes": 7,
             "sha256": "e" * 64, "metadataOperations": 7},
            {"id": "cArchive", "kind": "Container", "locator": "Synthetic.Archive:1", "containerType": "Archive",
             "sealSha256": "c" * 64, "metadataOperations": 5},
            {"id": "bBytecode", "kind": "File", "locator": "/demo/modules/cache.pyc", "expectedBytes": 15,
             "sha256": "b" * 64, "metadataOperations": 4},
        ],
        "ancestors": [
            {"id": "ancUsrBin", "path": "/usr/bin", "metadataOperations": 3},
            {"id": "ancModules", "path": "/demo/modules", "metadataOperations": 5},
            {"id": "ancRoot", "path": "/", "metadataOperations": 1},
            {"id": "ancLib", "path": "/demo/lib", "metadataOperations": 6},
            {"id": "ancUsr", "path": "/usr", "metadataOperations": 2},
            {"id": "ancDemo", "path": "/demo", "metadataOperations": 4},
        ],
        "absences": [
            {"id": "absOptional", "path": "/demo/modules/optional.py", "metadataOperations": 8},
            {"id": "absMissing", "path": "/demo/missing.py", "metadataOperations": 9},
        ],
    }


def literal_plan(profile, payload=None):
    """Explicit independently authored expected sequence; no validator helpers."""
    if payload is None:
        payload = encode(profile)
    return {
        "schemaVersion": 1,
        "kind": "P01RuntimeReadPlanV1",
        "profileSha256": digest(payload),
        "readerBinding": copy.deepcopy(READER_BINDING),
        "providerBinding": copy.deepcopy(profile.get("provider", PROVIDER)),
        "installationBinding": copy.deepcopy(profile.get("installation", INSTALLATION)),
        "operations": [
            {"kind": "InspectAncestor", "target": "ancRoot", "byteLimit": 0, "metadataLimit": 1},
            {"kind": "InspectAncestor", "target": "ancDemo", "byteLimit": 0, "metadataLimit": 4},
            {"kind": "InspectAncestor", "target": "ancUsr", "byteLimit": 0, "metadataLimit": 2},
            {"kind": "InspectAncestor", "target": "ancLib", "byteLimit": 0, "metadataLimit": 6},
            {"kind": "InspectAncestor", "target": "ancModules", "byteLimit": 0, "metadataLimit": 5},
            {"kind": "InspectAncestor", "target": "ancUsrBin", "byteLimit": 0, "metadataLimit": 3},
            {"kind": "ReadFile", "target": "aSource", "byteLimit": 16, "metadataLimit": 3},
            {"kind": "ReadFile", "target": "bBytecode", "byteLimit": 16, "metadataLimit": 4},
            {"kind": "VerifyContainer", "target": "cArchive", "byteLimit": 0, "metadataLimit": 5},
            {"kind": "VerifyContainer", "target": "dImage", "byteLimit": 0, "metadataLimit": 6},
            {"kind": "ReadFile", "target": "eNative", "byteLimit": 8, "metadataLimit": 7},
            {"kind": "ReadFile", "target": "zLauncher", "byteLimit": 32, "metadataLimit": 2},
            {"kind": "VerifyAbsent", "target": "absMissing", "byteLimit": 0, "metadataLimit": 9},
            {"kind": "VerifyAbsent", "target": "absOptional", "byteLimit": 0, "metadataLimit": 8},
        ],
        # Independent arithmetic: 16 + 16 + 8 + 32 = 72 explicit bytes;
        # ancestors 21 + objects 27 + absences 17 = 65 metadata operations.
        "budgets": {
            "objectCountMaximum": 6,
            "operationCountMaximum": 14,
            "metadataOperationsMaximum": 65,
            "perObjectReadBytesMaximum": 32,
            "aggregateReadBytesMaximum": 72,
            "chunkBytesMaximum": 16,
            "totalSeconds": 9,
            "cleanupSeconds": 2,
            "privateResultBytes": 2048,
        },
    }


def by_id(records, identifier):
    return next(record for record in records if record["id"] == identifier)


class ContractCase(unittest.TestCase):
    def submit(self, profile=None, plan=None):
        if profile is None:
            profile = synthetic_profile()
        payload = encode(profile)
        if plan is None:
            plan = literal_plan(profile, payload)
        return subject.validate_candidate_plan(payload, encode(plan), digest(payload))

    def raw(self, payload, side):
        profile = synthetic_profile()
        profile_payload = encode(profile)
        if side == "profile":
            profile_payload = payload
        plan = literal_plan(profile, profile_payload)
        plan_payload = payload if side == "plan" else encode(plan)
        return subject.validate_candidate_plan(profile_payload, plan_payload, digest(profile_payload))

    def assert_envelope(self, result):
        self.assertIs(type(result), dict)
        self.assertEqual(set(result), RESULT_KEYS)
        self.assertIs(type(result["schemaVersion"]), int)
        self.assertEqual(result["schemaVersion"], 1)
        self.assertEqual(result["claim"], "SuppliedDeclarationsOnly")
        self.assertEqual(result["providerAdapter"], "Unavailable")
        self.assertEqual(result["production"], "CLOSED_NO_LOCAL_EXECUTION")
        for gate in ("candidateBound", "runtimeAdmitted", "callerQualified", "readerInvocationAuthorized"):
            self.assertIs(result[gate], False)
        canonical = json.dumps(result, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("ascii")
        self.assertLessEqual(len(canonical), 2048)
        self.assertEqual(json.loads(canonical), result)

    def assert_refused(self, result, reason=None):
        self.assert_envelope(result)
        self.assertEqual(result["result"], "Refused")
        self.assertIn(result["reasonCode"], REFUSAL_REASONS)
        self.assertIs(result["counts"], None)
        if reason is not None:
            self.assertEqual(result["reasonCode"], reason)

    def assert_success(self, result, counts=None):
        self.assert_envelope(result)
        self.assertEqual(result["result"], "StructurallyConsistentPlan")
        self.assertIs(result["reasonCode"], None)
        self.assertIs(type(result["counts"]), dict)
        self.assertEqual(result["counts"], BASE_COUNTS if counts is None else counts)
        for value in result["counts"].values():
            self.assertIs(type(value), int)
            self.assertGreaterEqual(value, 0)


class PublicContractTests(ContractCase):
    def test_literal_mixed_representation_plan_has_independent_exact_counts(self):
        self.assert_success(self.submit())

    def test_provider_adapter_is_always_unavailable_with_exact_fixed_envelope(self):
        expected = {
            "schemaVersion": 1, "result": "Unavailable", "reasonCode": None,
            "claim": "SuppliedDeclarationsOnly", "providerAdapter": "Unavailable",
            "candidateBound": False, "runtimeAdmitted": False, "callerQualified": False,
            "readerInvocationAuthorized": False, "production": "CLOSED_NO_LOCAL_EXECUTION", "counts": None,
        }
        for unused in range(3):
            result = subject.provider_adapter_status()
            self.assert_envelope(result)
            self.assertEqual(result, expected)

    def test_adapter_accepts_no_provider_or_mock_parameters(self):
        with self.assertRaises(TypeError):
            subject.provider_adapter_status(object())
        for name in ("provider", "mock", "authenticated", "admitted"):
            with self.subTest(name=name), self.assertRaises(TypeError):
                subject.provider_adapter_status(**{name: True})

    def test_returned_results_do_not_share_mutable_state(self):
        first = subject.provider_adapter_status()
        first["runtimeAdmitted"] = True
        first["counts"] = {"objects": 999}
        self.assert_envelope(subject.provider_adapter_status())
        success = self.submit()
        success["counts"]["objects"] = 999
        self.assert_success(self.submit())

    def test_success_does_not_authenticate_fabricated_declarations(self):
        profile = synthetic_profile()
        profile["provider"]["identity"] = "CompletelyFabricatedProvider"
        profile["installation"]["identity"] = "CompletelyFabricatedInstallation"
        # A hypothetical actual provider might need an undeclared module.  Pure
        # structural validation has no observation that could discover it.
        self.assertNotIn("hypothetical_undeclared_dependency", [c["name"] for c in profile["components"]])
        self.assert_success(self.submit(profile))
        self.assertEqual(subject.provider_adapter_status()["result"], "Unavailable")

    def test_library_calls_write_no_stdout_or_stderr(self):
        output, errors = io.StringIO(), io.StringIO()
        with redirect_stdout(output), redirect_stderr(errors):
            success = self.submit()
            failure = self.raw(b'{"secret": SYNTHETIC_PRIVATE_MARKER}', "profile")
            unavailable = subject.provider_adapter_status()
        self.assert_success(success)
        self.assert_refused(failure)
        self.assert_envelope(unavailable)
        self.assertEqual(output.getvalue(), "")
        self.assertEqual(errors.getvalue(), "")

    def test_refusals_never_echo_input_paths_or_exception_text(self):
        secrets = ["SYNTHETIC_PRIVATE_MARKER", "/private/synthetic-secret.py", "ParserExceptionSecret"]
        cases = [
            self.raw(b'{"secret": SYNTHETIC_PRIVATE_MARKER}', "profile"),
            self.raw(encode({"secret": "/private/synthetic-secret.py"}), "plan"),
            self.raw(b'"ParserExceptionSecret\\q"', "profile"),
        ]
        for result in cases:
            self.assert_refused(result)
            serialized = json.dumps(result)
            for secret in secrets:
                self.assertNotIn(secret, serialized)

    def test_payload_types_must_be_exact_bytes(self):
        profile = synthetic_profile()
        profile_payload = encode(profile)
        plan_payload = encode(literal_plan(profile))
        invalid_values = [None, "{}", bytearray(b"{}"), memoryview(b"{}"), {}, [], 1, True]
        class BytesSubclass(bytes):
            def decode(self, *args, **kwargs):
                raise AssertionError("MUST_NOT_CALL_SUBCLASS_METHOD")
        invalid_values.append(BytesSubclass(profile_payload))
        for side in ("profile", "plan"):
            for value in invalid_values:
                with self.subTest(side=side, value_type=type(value).__name__):
                    result = subject.validate_candidate_plan(
                        value if side == "profile" else profile_payload,
                        value if side == "plan" else plan_payload,
                        digest(profile_payload),
                    )
                    self.assert_refused(result, "InputTypeInvalid")

    def test_expected_pin_requires_exact_str_and_lowercase_hex(self):
        profile = synthetic_profile()
        payload = encode(profile)
        plan_payload = encode(literal_plan(profile))
        class HostileString(str):
            def __eq__(self, other):
                raise AssertionError("MUST_NOT_COMPARE_SUBCLASS")
            def __len__(self):
                raise AssertionError("MUST_NOT_MEASURE_SUBCLASS")
            def encode(self, *args, **kwargs):
                raise AssertionError("MUST_NOT_ENCODE_SUBCLASS")
        values = [None, digest(payload).encode("ascii"), 1, True, [], {}, "", "a" * 63,
                  "a" * 65, "A" * 64, "g" * 64, "a" * 63 + "\n", "é" * 64,
                  HostileString(digest(payload))]
        for value in values:
            with self.subTest(value_type=type(value).__name__):
                self.assert_refused(subject.validate_candidate_plan(payload, plan_payload, value),
                                    "ExpectedProfilePinInvalid")


class ParsingTests(ContractCase):
    def test_each_payload_accepts_exact_131072_byte_boundary(self):
        profile = synthetic_profile()
        for side, payload in (("profile", encode(profile)), ("plan", encode(literal_plan(profile)))):
            with self.subTest(side=side):
                padded = payload + b" " * (131072 - len(payload))
                self.assertEqual(len(padded), 131072)
                self.assert_success(self.raw(padded, side))

    def test_each_payload_rejects_131073_bytes(self):
        for side in ("profile", "plan"):
            with self.subTest(side=side):
                self.assert_refused(self.raw(b" " * 131073, side), "InputTooLarge")

    def test_profile_size_and_depth_are_bounded_before_json_loads(self):
        profile = synthetic_profile()
        for payload, reason in ((b" " * 131073, "InputTooLarge"),
                                (b"[" * 25 + b"0" + b"]" * 25, "JsonDepthExceeded")):
            plan_payload = encode(literal_plan(profile, payload))
            with self.subTest(reason=reason):
                with mock.patch.object(subject.json, "loads", side_effect=AssertionError("PARSER_MUST_NOT_RUN")) as loads:
                    result = subject.validate_candidate_plan(payload, plan_payload, digest(payload))
                    loads.assert_not_called()
                self.assert_refused(result, reason)

    def test_invalid_utf8_bom_and_lone_surrogates_are_refused(self):
        payloads = [b"\xff", b'"\xc0\xaf"', b'"\xed\xa0\x80"', b"\xef\xbb\xbf{}",
                    b'"\\ud800"', b'"\\udfff"', b'{"\\ud800":0}']
        for side in ("profile", "plan"):
            for payload in payloads:
                with self.subTest(side=side, payload=repr(payload)):
                    self.assert_refused(self.raw(payload, side), "InvalidUtf8")

    def test_valid_surrogate_pair_is_a_string_then_schema_refusal(self):
        for side in ("profile", "plan"):
            with self.subTest(side=side):
                self.assert_refused(self.raw(b'"\\ud83d\\ude00"', side), "SchemaInvalid")

    def test_decoded_duplicate_keys_are_refused_at_every_depth(self):
        payloads = [b'{"a":0,"a":1}', b'{"a":0,"\\u0061":1}',
                    b'{"outer":{"a":0,"\\u0061":1}}',
                    b'{"schemaVersion":1,"\\u0073chemaVersion":1}']
        for side in ("profile", "plan"):
            for payload in payloads:
                with self.subTest(side=side, payload=repr(payload)):
                    self.assert_refused(self.raw(payload, side), "JsonDuplicateKey")

    def test_nonfinite_numbers_are_not_json(self):
        for side in ("profile", "plan"):
            for payload in (b"NaN", b"Infinity", b"-Infinity", b'{"value":NaN}'):
                with self.subTest(side=side, payload=repr(payload)):
                    self.assert_refused(self.raw(payload, side), "JsonInvalid")

    def test_malformed_json_is_redacted(self):
        for side in ("profile", "plan"):
            for payload in (b"", b" ", b"{", b"[1,]", b"{} trailing", b"/*secret*/{}",
                            b'"\\q"', b'{"secret":"unterminated}', b"01"):
                with self.subTest(side=side, payload=repr(payload)):
                    self.assert_refused(self.raw(payload, side), "JsonInvalid")

    def test_root_containers_have_depth_one_and_boundary_is_24(self):
        for side in ("profile", "plan"):
            with self.subTest(side=side, depth=24):
                self.assert_refused(self.raw(b"[" * 24 + b"0" + b"]" * 24, side), "SchemaInvalid")
            with self.subTest(side=side, depth=25):
                self.assert_refused(self.raw(b"[" * 25 + b"0" + b"]" * 25, side), "JsonDepthExceeded")

    def test_quoted_brackets_and_escaped_quotes_do_not_count_as_nesting(self):
        for side in ("profile", "plan"):
            payload = encode("[" * 40 + '\\"' + "}" * 40)
            with self.subTest(side=side):
                self.assert_refused(self.raw(payload, side), "SchemaInvalid")

    def test_node_boundary_counts_containers_and_scalars(self):
        for side in ("profile", "plan"):
            with self.subTest(side=side, nodes=16384):
                self.assert_refused(self.raw(encode([0] * 16383), side), "SchemaInvalid")
            with self.subTest(side=side, nodes=16385):
                self.assert_refused(self.raw(encode([0] * 16384), side), "StructureLimitExceeded")

    def test_node_boundary_also_counts_decoded_object_keys(self):
        for side in ("profile", "plan"):
            # root object + key + array + 16,381 scalar values = 16,384.
            with self.subTest(side=side, nodes=16384):
                self.assert_refused(self.raw(encode({"a": [0] * 16381}), side), "SchemaInvalid")
            with self.subTest(side=side, nodes=16385):
                self.assert_refused(self.raw(encode({"a": [0] * 16382}), side), "StructureLimitExceeded")

    def test_string_limit_uses_decoded_utf8_bytes_for_keys_and_values(self):
        cases = [("a" * 2048, "SchemaInvalid"), ("a" * 2049, "StructureLimitExceeded"),
                 ("é" * 1024, "SchemaInvalid"), ("é" * 1025, "StructureLimitExceeded")]
        for side in ("profile", "plan"):
            for value, reason in cases:
                for as_key in (False, True):
                    with self.subTest(side=side, size=len(value), as_key=as_key):
                        self.assert_refused(self.raw(encode({value: 0} if as_key else value), side), reason)

    def test_scalar_or_array_roots_are_schema_invalid(self):
        for side in ("profile", "plan"):
            for value in (None, True, False, 1, 1.0, "text", []):
                with self.subTest(side=side, value=value):
                    self.assert_refused(self.raw(encode(value), side), "SchemaInvalid")

    def test_huge_numeric_token_fails_without_exception_echo(self):
        for side in ("profile", "plan"):
            with self.subTest(side=side):
                result = self.raw(b"9" * 10000, side)
                self.assert_refused(result)
                self.assertNotIn("99999999", json.dumps(result))


class BindingAndSchemaTests(ContractCase):
    def test_profile_pin_hashes_exact_input_bytes(self):
        profile = synthetic_profile()
        original = encode(profile)
        spaced = b" \n" + original + b"\n "
        self.assertNotEqual(digest(original), digest(spaced))
        self.assert_success(self.raw(spaced, "profile"))
        old_plan = encode(literal_plan(profile, original))
        self.assert_refused(subject.validate_candidate_plan(spaced, old_plan, digest(original)), "ProfilePinMismatch")

    def test_plan_embedded_pin_cannot_override_separate_expected_pin(self):
        profile = synthetic_profile()
        original = encode(profile)
        profile["provider"]["build"] = "SyntheticBuild.2"
        changed = encode(profile)
        changed_plan = encode(literal_plan(profile, changed))
        self.assert_refused(subject.validate_candidate_plan(changed, changed_plan, digest(original)), "ProfilePinMismatch")

    def test_stale_or_malformed_plan_profile_pin_is_refused(self):
        profile = synthetic_profile()
        for value in ("0" * 64, "F" * 64, "f" * 63, None, True):
            plan = literal_plan(profile)
            plan["profileSha256"] = value
            with self.subTest(value=value):
                self.assert_refused(self.submit(profile, plan))

    def test_reader_binding_is_fixed_in_profile_and_plan(self):
        for side in ("profile", "plan"):
            for key in READER_BINDING:
                profile = synthetic_profile()
                plan = literal_plan(profile)
                if side == "profile":
                    profile["readerBinding"][key] = "0" * 64
                    plan = literal_plan(profile)
                else:
                    plan["readerBinding"][key] = "0" * 64
                with self.subTest(side=side, key=key):
                    self.assert_refused(self.submit(profile, plan), "ReaderBindingMismatch")

    def test_provider_binding_must_match_each_supplied_field(self):
        for key in PROVIDER:
            profile = synthetic_profile()
            plan = literal_plan(profile)
            plan["providerBinding"][key] = "f" * 64 if key.endswith("Sha256") else "DifferentSyntheticDeclaration"
            with self.subTest(key=key):
                self.assert_refused(self.submit(profile, plan), "ProviderBindingMismatch")

    def test_installation_binding_must_match_each_supplied_field(self):
        for key in INSTALLATION:
            profile = synthetic_profile()
            plan = literal_plan(profile)
            plan["installationBinding"][key] = "f" * 64 if key.endswith("Sha256") else "DifferentSyntheticDeclaration"
            with self.subTest(key=key):
                self.assert_refused(self.submit(profile, plan), "InstallationBindingMismatch")

    def test_profile_exact_keys_at_every_mapping_level(self):
        selectors = {
            "root": lambda p: p, "reader": lambda p: p["readerBinding"],
            "provider": lambda p: p["provider"], "installation": lambda p: p["installation"],
            "component": lambda p: p["components"][0], "file": lambda p: p["objects"][0],
            "container": lambda p: p["objects"][1], "ancestor": lambda p: p["ancestors"][0],
            "absence": lambda p: p["absences"][0],
        }
        for label, select in selectors.items():
            keys = list(select(synthetic_profile()))
            for missing in keys + [None]:
                profile = synthetic_profile()
                selected = select(profile)
                if missing is None:
                    selected["unexpectedSyntheticKey"] = True
                else:
                    del selected[missing]
                with self.subTest(level=label, missing=missing):
                    self.assert_refused(self.submit(profile))

    def test_plan_exact_keys_at_every_mapping_level(self):
        selectors = {
            "root": lambda p: p, "reader": lambda p: p["readerBinding"],
            "provider": lambda p: p["providerBinding"], "installation": lambda p: p["installationBinding"],
            "operation": lambda p: p["operations"][0], "budget": lambda p: p["budgets"],
        }
        profile = synthetic_profile()
        for label, select in selectors.items():
            keys = list(select(literal_plan(profile)))
            for missing in keys + [None]:
                plan = literal_plan(profile)
                if missing is None:
                    select(plan)["unexpectedSyntheticKey"] = True
                else:
                    del select(plan)[missing]
                with self.subTest(level=label, missing=missing):
                    self.assert_refused(self.submit(profile, plan))

    def test_version_kind_and_structural_types_are_exact(self):
        for side in ("profile", "plan"):
            for key, values in (("schemaVersion", (True, 1.0, "1", 0, 2)),
                                ("kind", (None, True, "UnknownKind", "P01RuntimeProfileV1 " if side == "profile" else "P01RuntimeReadPlanV1 "))):
                for value in values:
                    profile = synthetic_profile()
                    plan = literal_plan(profile)
                    if side == "profile":
                        profile[key] = value
                        plan = literal_plan(profile)
                    else:
                        plan[key] = value
                    with self.subTest(side=side, key=key, value=value):
                        self.assert_refused(self.submit(profile, plan))
        for key in ("readerBinding", "provider", "installation", "roots", "coveragePaths", "components", "objects", "ancestors", "absences"):
            for value in (None, True, "synthetic", 1):
                profile = synthetic_profile()
                profile[key] = value
                with self.subTest(key=key, value=value):
                    self.assert_refused(self.submit(profile))

    def test_identifier_grammar_and_64_character_limit(self):
        for value in ("", "9start", "with space", "with/slash", "with\\slash", "é", "a\n", "a" * 65, True, 1):
            for field in ("identity", "build", "api"):
                profile = synthetic_profile()
                profile["provider"][field] = value
                with self.subTest(field=field, value=value):
                    self.assert_refused(self.submit(profile))
        profile = synthetic_profile()
        profile["provider"]["identity"] = "A" + "a_.:-09" * 9
        self.assertEqual(len(profile["provider"]["identity"]), 64)
        self.assert_success(self.submit(profile))

    def test_declaration_digest_grammar_and_no_authentication_fields(self):
        fields = [("provider", "contractSha256"), ("provider", "independentReviewSha256"),
                  ("provider", "evaluatorClosureSha256"), ("installation", "selectionSha256"),
                  ("installation", "inventorySha256")]
        for section, field in fields:
            for value in ("A" * 64, "a" * 63, "g" * 64, None, True):
                profile = synthetic_profile()
                profile[section][field] = value
                with self.subTest(section=section, field=field, value=value):
                    self.assert_refused(self.submit(profile))
        for section in ("provider", "installation"):
            for extra in ("authenticated", "complete", "fresh", "runtimeAdmitted"):
                profile = synthetic_profile()
                profile[section][extra] = True
                with self.subTest(section=section, extra=extra):
                    self.assert_refused(self.submit(profile))

    def test_identifier_grammar_applies_to_installation_components_and_record_ids(self):
        selectors = [
            ("installation." + key, lambda p, key=key: (p["installation"], key))
            for key in ("identity", "build", "architecture", "osBuild")
        ] + [
            ("component." + key, lambda p, key=key: (by_id(p["components"], "startup"), key))
            for key in ("id", "name", "objectId")
        ] + [
            (section + ".id", lambda p, section=section: (p[section][0], "id"))
            for section in ("objects", "ancestors", "absences")
        ]
        for label, select in selectors:
            for value in ("", "9start", "_leading", "with/slash", "é", "a" * 65, True, 1):
                profile = synthetic_profile()
                target, key = select(profile)
                target[key] = value
                with self.subTest(field=label, value=value):
                    self.assert_refused(self.submit(profile))


class GraphAndRepresentationTests(ContractCase):
    def test_input_record_order_does_not_replace_canonical_operation_order(self):
        profile = synthetic_profile()
        for key in ("components", "objects", "ancestors", "absences", "coveragePaths"):
            profile[key].reverse()
        self.assert_success(self.submit(profile))

    def test_declared_dependency_cycles_terminate_and_are_accepted(self):
        profile = synthetic_profile()
        by_id(profile["components"], "m_base64")["dependencies"] = ["m_json"]
        by_id(profile["components"], "m_json")["dependencies"] = ["m_base64", "m_json", "launcher"]
        self.assert_success(self.submit(profile))

    def test_multiple_independent_closure_roots_are_allowed(self):
        profile = synthetic_profile()
        profile["components"].append(component("independent", "PythonModule", "synthetic_extra", "Source", "aSource"))
        profile["roots"] = ["independent", "launcher"]
        counts = dict(BASE_COUNTS, components=17)
        self.assert_success(self.submit(profile), counts)

    def test_component_and_record_identifiers_are_separate_namespaces(self):
        profile = synthetic_profile()
        by_id(profile["ancestors"], "ancRoot")["id"] = "launcher"
        plan = literal_plan(profile)
        plan["operations"][0]["target"] = "launcher"
        self.assert_success(self.submit(profile, plan))

    def test_roots_must_be_nonempty_unique_existing_identifiers(self):
        for roots in ([], ["launcher", "launcher"], ["missing"], [True], "launcher", ["not a valid id"]):
            profile = synthetic_profile()
            profile["roots"] = roots
            with self.subTest(roots=roots):
                self.assert_refused(self.submit(profile))

    def test_each_component_must_be_reachable(self):
        profile = synthetic_profile()
        profile["components"].append(component("unreachable", "PythonModule", "synthetic_extra", "Source", "aSource"))
        self.assert_refused(self.submit(profile), "DeclaredCoverageInvalid")

    def test_dependency_targets_exist_and_edges_are_unique_ids(self):
        for edges in (["missing"], ["m_json", "m_json"], [True], ["not an id"], "m_json", None):
            profile = synthetic_profile()
            by_id(profile["components"], "m_base64")["dependencies"] = edges
            with self.subTest(edges=edges):
                self.assert_refused(self.submit(profile))

    def test_all_twelve_import_seed_names_are_required(self):
        for seed in ("base64", "errno", "hashlib", "json", "math", "os", "re", "select", "stat", "sys", "time", "zlib"):
            profile = synthetic_profile()
            by_id(profile["components"], "m_" + seed)["name"] = "synthetic_" + seed
            with self.subTest(seed=seed):
                self.assert_refused(self.submit(profile), "DeclaredCoverageInvalid")

    def test_seed_name_on_non_module_role_does_not_cover_seed(self):
        profile = synthetic_profile()
        by_id(profile["components"], "m_base64")["role"] = "Startup"
        self.assert_refused(self.submit(profile), "DeclaredCoverageInvalid")

    def test_coverage_tags_are_exact_unique_and_complete(self):
        for tags in ([], ["startup"], ["startup", "transport", "normal", "fallback", "refusal", "refusal"],
                     ["startup", "transport", "normal", "fallback", "refusal", "finalization", "discovery"],
                     ["startup", "transport", "normal", "fallback", "refusal", True], "startup"):
            profile = synthetic_profile()
            profile["coveragePaths"] = tags
            with self.subTest(tags=tags):
                self.assert_refused(self.submit(profile))

    def test_component_ids_and_python_module_names_are_unique(self):
        for duplicate_kind in ("component_id", "module_name"):
            profile = synthetic_profile()
            if duplicate_kind == "component_id":
                profile["components"].append(copy.deepcopy(by_id(profile["components"], "startup")))
            else:
                by_id(profile["components"], "m_base64")["name"] = "errno"
            with self.subTest(duplicate_kind=duplicate_kind):
                self.assert_refused(self.submit(profile))

    def test_python_module_names_accept_leading_underscores_and_dotted_segments(self):
        for name in ("_io", "_frozen_importlib", "package._child", "_package._child2",
                     "_" + "a" * 63, "package._" + "a" * 55):
            profile = synthetic_profile()
            profile["components"].append(component("extraModule", "PythonModule", name, "Source", "aSource"))
            by_id(profile["components"], "startup")["dependencies"].append("extraModule")
            with self.subTest(name=name):
                self.assert_success(self.submit(profile), dict(BASE_COUNTS, components=17))

    def test_python_module_names_refuse_malformed_or_overlength_import_segments(self):
        invalid_names = ("", ".", "..", ".package", "package.", "package..child",
                         "9module", "package.9child", "module-name", "package.child-name",
                         "module:name", "package.child:name", "módulo", "package.é",
                         "module/name", "module name", "a" * 65, "package." + "a" * 57,
                         "package._" + "a" * 56, None, True)
        for name in invalid_names:
            profile = synthetic_profile()
            profile["components"].append(component("extraModule", "PythonModule", name, "Source", "aSource"))
            by_id(profile["components"], "startup")["dependencies"].append("extraModule")
            with self.subTest(name=name):
                self.assert_refused(self.submit(profile))

    def test_roles_require_exactly_one_launcher_and_interpreter_and_a_startup(self):
        for identifier, role in (("launcher", "Native"), ("interp", "Native"), ("startup", "PythonModule"),
                                 ("native", "Launcher"), ("native", "Interpreter")):
            profile = synthetic_profile()
            by_id(profile["components"], identifier)["role"] = role
            if identifier == "native" and role == "Launcher":
                by_id(profile["components"], identifier)["objectId"] = "zLauncher"
            with self.subTest(identifier=identifier, role=role):
                self.assert_refused(self.submit(profile))

    def test_launcher_interpreter_and_native_roles_require_native_image(self):
        for identifier in ("launcher", "interp", "native"):
            profile = synthetic_profile()
            by_id(profile["components"], identifier)["form"] = "Source"
            with self.subTest(identifier=identifier):
                self.assert_refused(self.submit(profile), "RepresentationInvalid")

    def test_launcher_locator_is_exact_and_requires_file(self):
        profile = synthetic_profile()
        by_id(profile["objects"], "zLauncher")["locator"] = "/usr/bin/python3.other"
        self.assert_refused(self.submit(profile))
        profile = synthetic_profile()
        launcher = by_id(profile["components"], "launcher")
        launcher.update(objectId="dImage", containerId="dImage", member="python3")
        self.assert_refused(self.submit(profile), "RepresentationInvalid")

    def test_interpreter_and_native_roles_can_share_declared_image_container(self):
        profile = synthetic_profile()
        by_id(profile["components"], "interp").update(objectId="dImage", containerId="dImage", member="bin/interpreter")
        by_id(profile["components"], "native").update(objectId="dImage", containerId="dImage", member="native/helper")
        self.assert_success(self.submit(profile))

    def test_every_object_reference_exists_and_every_object_is_referenced(self):
        profile = synthetic_profile()
        by_id(profile["components"], "m_base64")["objectId"] = "missing"
        self.assert_refused(self.submit(profile), "ReferenceInvalid")
        profile = synthetic_profile()
        profile["objects"].append({"id": "unused", "kind": "Container", "locator": "Synthetic.Unused",
                                   "containerType": "Image", "sealSha256": "f" * 64, "metadataOperations": 1})
        self.assert_refused(self.submit(profile), "ReferenceInvalid")

    def test_object_ids_are_unique(self):
        profile = synthetic_profile()
        profile["objects"].append(copy.deepcopy(profile["objects"][0]))
        self.assert_refused(self.submit(profile))

    def test_source_and_bytecode_require_file_with_null_container_fields(self):
        for identifier in ("m_base64", "m_re"):
            for changes in ({"objectId": "dImage"}, {"containerId": "aSource"}, {"member": "member.py"}):
                profile = synthetic_profile()
                by_id(profile["components"], identifier).update(changes)
                with self.subTest(identifier=identifier, changes=changes):
                    self.assert_refused(self.submit(profile), "RepresentationInvalid")

    def test_archive_builtin_frozen_and_native_image_container_relationships(self):
        cases = [
            ("m_json", {"objectId": "dImage", "containerId": "dImage"}),
            ("m_errno", {"objectId": "cArchive", "containerId": "cArchive"}),
            ("m_os", {"objectId": "cArchive", "containerId": "cArchive"}),
            ("m_hashlib", {"objectId": "cArchive", "containerId": "cArchive"}),
            ("m_json", {"objectId": "aSource", "containerId": "aSource"}),
            ("m_errno", {"objectId": "aSource", "containerId": "aSource"}),
            ("m_json", {"containerId": "dImage"}),
            ("m_errno", {"containerId": None}),
            ("native", {"containerId": "eNative"}),
            ("native", {"member": "native"}),
        ]
        for identifier, changes in cases:
            profile = synthetic_profile()
            by_id(profile["components"], identifier).update(changes)
            with self.subTest(identifier=identifier, changes=changes):
                self.assert_refused(self.submit(profile))

    def test_members_are_canonical_relative_names_with_all_control_ranges_rejected(self):
        values = [None, "", "/member", "member/", "a//b", ".", "..", "a/./b", "a/../b",
                  "a\\b", "a\x00b", "a\x1fb", "a\x7fb", "a\x80b", "a\x9fb", "a" * 513, "é" * 257, True]
        for value in values:
            profile = synthetic_profile()
            by_id(profile["components"], "m_json")["member"] = value
            with self.subTest(member=repr(value)):
                self.assert_refused(self.submit(profile), "RepresentationInvalid")
        for value in ("a" * 512, "é" * 256, "a/b", "module\u00a0name", "name:part"):
            profile = synthetic_profile()
            by_id(profile["components"], "m_json")["member"] = value
            with self.subTest(valid_member=repr(value)):
                self.assert_success(self.submit(profile))

    def test_container_locators_are_opaque_ascii_identifiers(self):
        for value in ("", "/synthetic/archive", "https://synthetic.invalid/archive", "1start", "a/b", "a b",
                      "a\\b", "é", "a\n", "a" * 257, None, True):
            profile = synthetic_profile()
            by_id(profile["objects"], "cArchive")["locator"] = value
            with self.subTest(locator=repr(value)):
                self.assert_refused(self.submit(profile))
        profile = synthetic_profile()
        by_id(profile["objects"], "cArchive")["locator"] = "A" + "a" * 255
        self.assert_success(self.submit(profile))

    def test_duplicate_container_locators_refused_for_conflicting_or_equal_seals(self):
        for duplicate_case in ("different_seals", "equal_seals", "equal_seals_and_types"):
            profile = synthetic_profile()
            archive = by_id(profile["objects"], "cArchive")
            image = by_id(profile["objects"], "dImage")
            archive["locator"] = image["locator"]
            if duplicate_case != "different_seals":
                archive["sealSha256"] = image["sealSha256"]
            if duplicate_case == "equal_seals_and_types":
                archive["containerType"] = "Image"
                by_id(profile["components"], "m_json")["form"] = "Frozen"
            with self.subTest(duplicate_case=duplicate_case):
                self.assert_refused(self.submit(profile))

    def test_file_and_container_digest_fields_require_lowercase_sha256(self):
        for identifier, field in (("aSource", "sha256"), ("cArchive", "sealSha256")):
            for value in ("", "a" * 63, "a" * 65, "A" * 64, "g" * 64, "a" * 63 + "\n", None, True):
                profile = synthetic_profile()
                by_id(profile["objects"], identifier)[field] = value
                with self.subTest(identifier=identifier, value=value):
                    self.assert_refused(self.submit(profile))

    def test_container_seals_do_not_accept_invented_file_fields(self):
        for field, value in (("expectedBytes", 0), ("sha256", "a" * 64)):
            profile = synthetic_profile()
            by_id(profile["objects"], "dImage")[field] = value
            with self.subTest(field=field):
                self.assert_refused(self.submit(profile))

    def test_unknown_roles_forms_object_kinds_and_container_types_are_refused(self):
        for kind in ("role", "form", "kind", "containerType"):
            profile = synthetic_profile()
            target = by_id(profile["components"], "m_base64") if kind in ("role", "form") else by_id(profile["objects"], "cArchive")
            target[kind] = "SyntheticUnknown"
            with self.subTest(kind=kind):
                self.assert_refused(self.submit(profile))


class PathDeclarationTests(ContractCase):
    def test_all_file_and_absence_parent_prefixes_are_required(self):
        for identifier in ("ancRoot", "ancDemo", "ancModules", "ancLib", "ancUsr", "ancUsrBin"):
            profile = synthetic_profile()
            profile["ancestors"] = [record for record in profile["ancestors"] if record["id"] != identifier]
            with self.subTest(identifier=identifier):
                self.assert_refused(self.submit(profile), "PathDeclarationInvalid")

    def test_extra_ancestors_are_refused(self):
        profile = synthetic_profile()
        profile["ancestors"].append({"id": "extra", "path": "/unneeded", "metadataOperations": 1})
        self.assert_refused(self.submit(profile), "PathDeclarationInvalid")

    def test_canonical_absolute_paths_reject_relative_dot_empty_and_control_components(self):
        values = ["", "relative", "//double", "/trailing/", "/a//b", "/a/./b", "/a/../b", "/a\\b",
                  "/a\x00b", "/a\x1fb", "/a\x7fb", "/a\x80b", "/a\x9fb", True, None]
        for section, field, identifier in (("objects", "locator", "aSource"),
                                            ("ancestors", "path", "ancDemo"),
                                            ("absences", "path", "absMissing")):
            for value in values:
                profile = synthetic_profile()
                by_id(profile[section], identifier)[field] = value
                with self.subTest(section=section, value=repr(value)):
                    self.assert_refused(self.submit(profile), "PathDeclarationInvalid")

    def test_root_is_allowed_only_as_ancestor(self):
        for section, field, identifier in (("objects", "locator", "aSource"), ("absences", "path", "absMissing")):
            profile = synthetic_profile()
            by_id(profile[section], identifier)[field] = "/"
            with self.subTest(section=section):
                self.assert_refused(self.submit(profile), "PathDeclarationInvalid")

    def test_path_utf8_byte_boundary_1024(self):
        for suffix in ("a" * 1018, "é" * 509):
            profile = synthetic_profile()
            by_id(profile["absences"], "absMissing")["path"] = "/demo/" + suffix
            plan = literal_plan(profile)
            # Both boundary names sort before /demo/modules/optional.py.
            self.assertEqual(len(("/demo/" + suffix).encode("utf-8")), 1024)
            if suffix.startswith("é"):
                plan["operations"][12], plan["operations"][13] = plan["operations"][13], plan["operations"][12]
            with self.subTest(suffix_type=suffix[0]):
                self.assert_success(self.submit(profile, plan))
        profile = synthetic_profile()
        by_id(profile["absences"], "absMissing")["path"] = "/demo/" + "a" * 1019
        self.assert_refused(self.submit(profile), "PathDeclarationInvalid")

    def test_absence_present_object_and_required_ancestor_conflicts(self):
        for path in ("/usr/bin/python3", "/demo/modules/base.py", "/demo", "/usr/bin", "/demo/modules"):
            profile = synthetic_profile()
            by_id(profile["absences"], "absMissing")["path"] = path
            with self.subTest(path=path):
                self.assert_refused(self.submit(profile), "PathDeclarationInvalid")

    def test_file_cannot_be_another_file_or_absence_required_parent(self):
        for path in ("/demo/modules", "/demo/missing.py/child"):
            profile = synthetic_profile()
            by_id(profile["objects"], "aSource")["locator"] = path
            with self.subTest(path=path):
                self.assert_refused(self.submit(profile), "PathDeclarationInvalid")

    def test_paths_are_unique_within_and_across_record_categories(self):
        cases = [("objects", "aSource", "locator", "/usr/bin/python3"),
                 ("ancestors", "ancDemo", "path", "/usr"),
                 ("ancestors", "ancDemo", "path", "/demo/missing.py"),
                 ("absences", "absMissing", "path", "/demo/modules/optional.py")]
        for section, identifier, field, path in cases:
            profile = synthetic_profile()
            by_id(profile[section], identifier)[field] = path
            with self.subTest(section=section, path=path):
                self.assert_refused(self.submit(profile), "PathDeclarationInvalid")

    def test_record_ids_are_globally_unique_across_objects_ancestors_and_absences(self):
        for section, identifier, replacement in (("ancestors", "ancDemo", "zLauncher"),
                                                  ("absences", "absMissing", "ancRoot"),
                                                  ("absences", "absMissing", "aSource"),
                                                  ("ancestors", "ancDemo", "ancUsr"),
                                                  ("absences", "absMissing", "absOptional")):
            profile = synthetic_profile()
            by_id(profile[section], identifier)["id"] = replacement
            with self.subTest(section=section, replacement=replacement):
                self.assert_refused(self.submit(profile))

    def test_lexical_checks_do_not_normalize_case_or_unicode(self):
        profile = synthetic_profile()
        by_id(profile["absences"], "absMissing")["path"] = "/demo/MODULES"
        self.assert_success(self.submit(profile))
        profile = synthetic_profile()
        by_id(profile["absences"], "absMissing")["path"] = "/demo/é"
        by_id(profile["absences"], "absOptional")["path"] = "/demo/e\u0301"
        plan = literal_plan(profile)
        plan["operations"][12], plan["operations"][13] = plan["operations"][13], plan["operations"][12]
        self.assert_success(self.submit(profile, plan))


class OperationTests(ContractCase):
    def test_missing_extra_repeated_and_reordered_operations_are_refused(self):
        for mutation in ("missing", "extra", "duplicate", "reorder", "phase_order"):
            profile = synthetic_profile()
            plan = literal_plan(profile)
            operations = plan["operations"]
            if mutation == "missing":
                operations.pop(8)
            elif mutation == "extra":
                operations.append({"kind": "VerifyAbsent", "target": "undeclared", "byteLimit": 0, "metadataLimit": 1})
            elif mutation == "duplicate":
                operations[7] = copy.deepcopy(operations[6])
            elif mutation == "reorder":
                operations[6], operations[7] = operations[7], operations[6]
            else:
                operations[0], operations[6] = operations[6], operations[0]
            with self.subTest(mutation=mutation):
                self.assert_refused(self.submit(profile, plan), "PlanOperationMismatch")

    def test_ancestor_sort_is_depth_then_path_and_absence_sort_is_path(self):
        for left, right in ((1, 2), (3, 4), (2, 3), (12, 13)):
            profile = synthetic_profile()
            plan = literal_plan(profile)
            plan["operations"][left], plan["operations"][right] = plan["operations"][right], plan["operations"][left]
            with self.subTest(left=left, right=right):
                self.assert_refused(self.submit(profile, plan), "PlanOperationMismatch")

    def test_discovery_recursion_retry_fallback_and_unknown_intents_are_refused(self):
        for kind in ("Discover", "DiscoverDependencies", "RecursiveRead", "Recurse", "Retry", "Fallback", "Unknown", "readfile"):
            profile = synthetic_profile()
            plan = literal_plan(profile)
            plan["operations"][6]["kind"] = kind
            with self.subTest(kind=kind):
                self.assert_refused(self.submit(profile, plan), "PlanOperationMismatch")

    def test_every_operation_target_and_limit_is_exact(self):
        for index in range(14):
            for field in ("target", "byteLimit", "metadataLimit"):
                profile = synthetic_profile()
                plan = literal_plan(profile)
                operation = plan["operations"][index]
                operation[field] = "different" if field == "target" else operation[field] + 1
                with self.subTest(index=index, field=field):
                    self.assert_refused(self.submit(profile, plan), "PlanOperationMismatch")

    def test_operation_counts_reject_bool_float_negative_and_non_numbers(self):
        cases = [(0, "byteLimit", False), (0, "byteLimit", 0.0), (0, "metadataLimit", True),
                 (0, "metadataLimit", 1.0), (11, "byteLimit", 32.0), (0, "byteLimit", -1),
                 (0, "metadataLimit", 0), (0, "metadataLimit", "1"), (0, "byteLimit", None)]
        for index, field, value in cases:
            profile = synthetic_profile()
            plan = literal_plan(profile)
            plan["operations"][index][field] = value
            with self.subTest(index=index, field=field, value=value):
                self.assert_refused(self.submit(profile, plan))

    def test_each_file_operation_includes_exactly_one_overflow_probe(self):
        for index, unprobed in ((6, 15), (7, 15), (10, 7), (11, 31)):
            for wrong_limit in (unprobed, unprobed + 2):
                profile = synthetic_profile()
                plan = literal_plan(profile)
                plan["operations"][index]["byteLimit"] = wrong_limit
                with self.subTest(index=index, wrong_limit=wrong_limit):
                    self.assert_refused(self.submit(profile, plan), "PlanOperationMismatch")

    def test_container_operations_have_zero_explicit_file_bytes(self):
        self.assert_success(self.submit())
        for index in (8, 9):
            profile = synthetic_profile()
            plan = literal_plan(profile)
            plan["operations"][index]["byteLimit"] = 1
            with self.subTest(index=index):
                self.assert_refused(self.submit(profile, plan), "PlanOperationMismatch")


class BudgetAndNumericTests(ContractCase):
    def test_exact_required_budget_values_are_accepted(self):
        self.assert_success(self.submit())

    def test_each_resource_budget_one_below_required_is_insufficient(self):
        for key, value in (("objectCountMaximum", 5), ("operationCountMaximum", 13),
                           ("metadataOperationsMaximum", 64), ("perObjectReadBytesMaximum", 31),
                           ("aggregateReadBytesMaximum", 71)):
            profile = synthetic_profile()
            plan = literal_plan(profile)
            plan["budgets"][key] = value
            with self.subTest(key=key):
                self.assert_refused(self.submit(profile, plan), "BudgetInsufficient")

    def test_each_budget_accepts_its_implementation_upper_boundary(self):
        maxima = {"objectCountMaximum": 256, "operationCountMaximum": 2048, "metadataOperationsMaximum": 65536,
                  "perObjectReadBytesMaximum": 1073741824, "aggregateReadBytesMaximum": 4294967296,
                  "chunkBytesMaximum": 1048576, "totalSeconds": 600, "cleanupSeconds": 30,
                  "privateResultBytes": 65536}
        for key, value in maxima.items():
            profile = synthetic_profile()
            plan = literal_plan(profile)
            plan["budgets"][key] = value
            if key == "chunkBytesMaximum":
                plan["budgets"]["perObjectReadBytesMaximum"] = 1048576
            if key == "cleanupSeconds":
                plan["budgets"]["totalSeconds"] = 30
            with self.subTest(key=key):
                self.assert_success(self.submit(profile, plan))

    def test_each_budget_one_above_implementation_maximum_is_invalid(self):
        maxima = {"objectCountMaximum": 256, "operationCountMaximum": 2048, "metadataOperationsMaximum": 65536,
                  "perObjectReadBytesMaximum": 1073741824, "aggregateReadBytesMaximum": 4294967296,
                  "chunkBytesMaximum": 1048576, "totalSeconds": 600, "cleanupSeconds": 30,
                  "privateResultBytes": 65536}
        for key, value in maxima.items():
            profile = synthetic_profile()
            plan = literal_plan(profile)
            plan["budgets"][key] = value + 1
            if key == "chunkBytesMaximum":
                plan["budgets"]["perObjectReadBytesMaximum"] = 1073741824
            if key == "cleanupSeconds":
                plan["budgets"]["totalSeconds"] = 600
            with self.subTest(key=key):
                self.assert_refused(self.submit(profile, plan), "BudgetInvalid")

    def test_positive_and_private_result_budget_lower_boundaries(self):
        for key, minimum in (("chunkBytesMaximum", 1), ("totalSeconds", 1), ("cleanupSeconds", 1), ("privateResultBytes", 2048)):
            for value, valid in ((minimum, True), (minimum - 1, False)):
                profile = synthetic_profile()
                plan = literal_plan(profile)
                plan["budgets"][key] = value
                if key == "totalSeconds":
                    plan["budgets"]["cleanupSeconds"] = 1
                with self.subTest(key=key, value=value):
                    result = self.submit(profile, plan)
                    if valid:
                        self.assert_success(result)
                    else:
                        self.assert_refused(result, "BudgetInvalid")

    def test_all_budget_fields_reject_bool_float_string_null_and_negative(self):
        profile = synthetic_profile()
        original = literal_plan(profile)
        for key in original["budgets"]:
            for value in (True, False, float(original["budgets"][key]), str(original["budgets"][key]), None, -1):
                plan = literal_plan(profile)
                plan["budgets"][key] = value
                with self.subTest(key=key, value=value):
                    self.assert_refused(self.submit(profile, plan), "BudgetInvalid")

    def test_chunk_cannot_exceed_per_object_limit(self):
        profile = synthetic_profile()
        plan = literal_plan(profile)
        plan["budgets"]["chunkBytesMaximum"] = 32
        self.assert_success(self.submit(profile, plan))
        plan["budgets"]["chunkBytesMaximum"] = 33
        self.assert_refused(self.submit(profile, plan), "BudgetInvalid")

    def test_cleanup_allowance_cannot_exceed_total_seconds(self):
        profile = synthetic_profile()
        plan = literal_plan(profile)
        plan["budgets"]["cleanupSeconds"] = 9
        self.assert_success(self.submit(profile, plan))
        plan["budgets"]["cleanupSeconds"] = 10
        self.assert_refused(self.submit(profile, plan), "BudgetInvalid")

    def test_aggregate_includes_probes_and_equal_digest_distinct_objects(self):
        profile = synthetic_profile()
        self.assertEqual(by_id(profile["objects"], "aSource")["sha256"], by_id(profile["objects"], "bBytecode")["sha256"])
        for incorrectly_short_budget in (68, 56, 71):
            plan = literal_plan(profile)
            plan["budgets"]["aggregateReadBytesMaximum"] = incorrectly_short_budget
            with self.subTest(budget=incorrectly_short_budget):
                self.assert_refused(self.submit(profile, plan), "BudgetInsufficient")
        self.assert_success(self.submit(profile))

    def test_empty_source_and_bytecode_each_still_acquire_one_probe(self):
        profile = synthetic_profile()
        by_id(profile["objects"], "aSource")["expectedBytes"] = 0
        by_id(profile["objects"], "bBytecode")["expectedBytes"] = 0
        plan = literal_plan(profile)
        plan["operations"][6]["byteLimit"] = 1
        plan["operations"][7]["byteLimit"] = 1
        plan["budgets"]["aggregateReadBytesMaximum"] = 42
        self.assert_success(self.submit(profile, plan), dict(BASE_COUNTS, acquisitionBytes=42))
        plan["budgets"]["aggregateReadBytesMaximum"] = 41
        self.assert_refused(self.submit(profile, plan), "BudgetInsufficient")

    def test_empty_native_image_file_is_refused_even_with_consistent_plan(self):
        for identifier, index, total in (("eNative", 10, 65), ("zLauncher", 11, 41)):
            profile = synthetic_profile()
            by_id(profile["objects"], identifier)["expectedBytes"] = 0
            plan = literal_plan(profile)
            plan["operations"][index]["byteLimit"] = 1
            plan["budgets"]["aggregateReadBytesMaximum"] = total
            with self.subTest(identifier=identifier):
                self.assert_refused(self.submit(profile, plan), "RepresentationInvalid")

    def test_file_size_and_acquisition_maximum_including_probe(self):
        profile = synthetic_profile()
        by_id(profile["objects"], "eNative")["expectedBytes"] = 1073741823
        plan = literal_plan(profile)
        plan["operations"][10]["byteLimit"] = 1073741824
        plan["budgets"]["perObjectReadBytesMaximum"] = 1073741824
        plan["budgets"]["aggregateReadBytesMaximum"] = 1073741888
        self.assert_success(self.submit(profile, plan), dict(BASE_COUNTS, acquisitionBytes=1073741888))
        profile = synthetic_profile()
        by_id(profile["objects"], "eNative")["expectedBytes"] = 1073741824
        self.assert_refused(self.submit(profile))

    def test_aggregate_acquisition_exact_four_gibibyte_boundary(self):
        profile = synthetic_profile()
        for identifier in ("aSource", "bBytecode", "eNative", "zLauncher"):
            by_id(profile["objects"], identifier)["expectedBytes"] = 1073741823
        plan = literal_plan(profile)
        for index in (6, 7, 10, 11):
            plan["operations"][index]["byteLimit"] = 1073741824
        plan["budgets"]["perObjectReadBytesMaximum"] = 1073741824
        plan["budgets"]["aggregateReadBytesMaximum"] = 4294967296
        self.assert_success(self.submit(profile, plan), dict(BASE_COUNTS, acquisitionBytes=4294967296))
        plan["budgets"]["aggregateReadBytesMaximum"] = 4294967295
        self.assert_refused(self.submit(profile, plan), "BudgetInsufficient")

    def test_file_expected_bytes_rejects_bool_float_negative_and_non_integer(self):
        for value in (True, False, 1.0, -1, "1", None):
            profile = synthetic_profile()
            by_id(profile["objects"], "aSource")["expectedBytes"] = value
            plan = literal_plan(profile)
            if value is True or value == 1.0:
                plan["operations"][6]["byteLimit"] = 2
                plan["budgets"]["aggregateReadBytesMaximum"] = 58
            if value is False:
                plan["operations"][6]["byteLimit"] = 1
                plan["budgets"]["aggregateReadBytesMaximum"] = 57
            with self.subTest(value=value):
                self.assert_refused(self.submit(profile, plan))

    def test_metadata_field_positive_integer_ceiling_and_exact_types(self):
        for section, identifier, index, original in (("ancestors", "ancRoot", 0, 1),
                                                    ("objects", "aSource", 6, 3),
                                                    ("absences", "absMissing", 12, 9)):
            for value in (0, -1, 1025, True, 1.0, "1", None):
                profile = synthetic_profile()
                by_id(profile[section], identifier)["metadataOperations"] = value
                plan = literal_plan(profile)
                if value is True or value == 1.0:
                    plan["operations"][index]["metadataLimit"] = 1
                    plan["budgets"]["metadataOperationsMaximum"] = 66 - original
                with self.subTest(section=section, value=value):
                    self.assert_refused(self.submit(profile, plan))
            profile = synthetic_profile()
            by_id(profile[section], identifier)["metadataOperations"] = 1024
            plan = literal_plan(profile)
            plan["operations"][index]["metadataLimit"] = 1024
            plan["budgets"]["metadataOperationsMaximum"] = 1089 - original
            self.assert_success(self.submit(profile, plan), dict(BASE_COUNTS, metadataOperations=1089 - original))


class SchemaCeilingTests(ContractCase):
    def test_component_count_accepts_256_and_refuses_257(self):
        for count, valid in ((256, True), (257, False)):
            profile = synthetic_profile()
            identifiers = ["extra%03d" % index for index in range(count - 16)]
            for identifier in identifiers:
                profile["components"].append(component(identifier, "PythonModule", identifier, "Source", "aSource"))
            by_id(profile["components"], "startup")["dependencies"].extend(identifiers)
            with self.subTest(count=count):
                result = self.submit(profile)
                if valid:
                    self.assert_success(result, dict(BASE_COUNTS, components=256))
                else:
                    self.assert_refused(result)

    def test_object_count_accepts_256_with_independent_expected_sequence(self):
        profile = synthetic_profile()
        for index, item in enumerate(profile["components"]):
            item.update(form="NativeImage", objectId="file%03d" % index, containerId=None, member=None)
        for index in range(16, 256):
            profile["components"].append(component("extra%03d" % index, "PythonModule", "extra%03d" % index,
                                                   "NativeImage", "file%03d" % index))
        by_id(profile["components"], "startup")["dependencies"].extend("extra%03d" % index for index in range(16, 256))
        profile["objects"] = [
            {"id": "file%03d" % index, "kind": "File",
             "locator": "/usr/bin/python3" if index == 0 else "/synthetic/f%03d" % index,
             "expectedBytes": 1, "sha256": "a" * 64, "metadataOperations": 1}
            for index in range(256)
        ]
        profile["ancestors"] = [
            {"id": "root", "path": "/", "metadataOperations": 1},
            {"id": "synthetic", "path": "/synthetic", "metadataOperations": 1},
            {"id": "usr", "path": "/usr", "metadataOperations": 1},
            {"id": "usrbin", "path": "/usr/bin", "metadataOperations": 1},
        ]
        profile["absences"] = []
        plan = literal_plan(profile)
        plan["operations"] = [
            {"kind": "InspectAncestor", "target": "root", "byteLimit": 0, "metadataLimit": 1},
            {"kind": "InspectAncestor", "target": "synthetic", "byteLimit": 0, "metadataLimit": 1},
            {"kind": "InspectAncestor", "target": "usr", "byteLimit": 0, "metadataLimit": 1},
            {"kind": "InspectAncestor", "target": "usrbin", "byteLimit": 0, "metadataLimit": 1},
        ] + [{"kind": "ReadFile", "target": "file%03d" % index, "byteLimit": 2, "metadataLimit": 1}
             for index in range(256)]
        plan["budgets"].update(objectCountMaximum=256, operationCountMaximum=260, metadataOperationsMaximum=260,
                               perObjectReadBytesMaximum=2, aggregateReadBytesMaximum=512, chunkBytesMaximum=2)
        self.assert_success(self.submit(profile, plan), {"objects": 256, "components": 256, "operations": 260,
                                                        "acquisitionBytes": 512, "metadataOperations": 260})
        profile["objects"].append({"id": "file256", "kind": "File", "locator": "/synthetic/f256",
                                   "expectedBytes": 1, "sha256": "a" * 64, "metadataOperations": 1})
        self.assert_refused(self.submit(profile))

    def test_ancestor_and_absence_combined_count_boundary(self):
        profile = synthetic_profile()
        profile["absences"].extend({"id": "extra%04d" % index, "path": "/demo/abs%04d" % index,
                                     "metadataOperations": 1} for index in range(1016))
        plan = literal_plan(profile)
        extra_operations = [{"kind": "VerifyAbsent", "target": "extra%04d" % index,
                             "byteLimit": 0, "metadataLimit": 1} for index in range(1016)]
        plan["operations"][12:12] = extra_operations
        plan["budgets"].update(operationCountMaximum=1030, metadataOperationsMaximum=1081)
        self.assert_success(self.submit(profile, plan), dict(BASE_COUNTS, operations=1030, metadataOperations=1081))
        profile["absences"].append({"id": "tooMany", "path": "/demo/tooMany", "metadataOperations": 1})
        plan["operations"].append({"kind": "VerifyAbsent", "target": "tooMany",
                                   "byteLimit": 0, "metadataLimit": 1})
        plan["profileSha256"] = digest(encode(profile))
        plan["budgets"].update(operationCountMaximum=1031, metadataOperationsMaximum=1082)
        self.assert_refused(self.submit(profile, plan), "StructureLimitExceeded")

    def test_dependency_edge_count_accepts_4096_and_refuses_4097(self):
        profile = synthetic_profile()
        for index in range(48):
            profile["components"].append(component("extra%02d" % index, "PythonModule", "extra%02d" % index,
                                                   "Source", "aSource"))
        all_ids = [item["id"] for item in profile["components"]]
        self.assertEqual(len(all_ids), 64)
        for item in profile["components"]:
            item["dependencies"] = list(all_ids)
        self.assert_success(self.submit(profile), dict(BASE_COUNTS, components=64))
        profile["components"].append(component("oneMore", "PythonModule", "oneMore", "Source", "aSource"))
        by_id(profile["components"], "launcher")["dependencies"].append("oneMore")
        self.assert_refused(self.submit(profile))

    def test_total_metadata_exact_65536_and_above(self):
        profile = synthetic_profile()
        profile["absences"].extend({"id": "extra%02d" % index, "path": "/demo/abs%02d" % index,
                                     "metadataOperations": 1024} for index in range(50))
        for section in ("ancestors", "objects", "absences"):
            for record in profile[section]:
                record["metadataOperations"] = 1024
        plan = literal_plan(profile)
        for operation in plan["operations"]:
            operation["metadataLimit"] = 1024
        plan["operations"][12:12] = [{"kind": "VerifyAbsent", "target": "extra%02d" % index,
                                       "byteLimit": 0, "metadataLimit": 1024} for index in range(50)]
        plan["budgets"].update(operationCountMaximum=64, metadataOperationsMaximum=65536)
        self.assert_success(self.submit(profile, plan), dict(BASE_COUNTS, operations=64, metadataOperations=65536))
        profile["absences"].append({"id": "oneMore", "path": "/demo/zMore", "metadataOperations": 1})
        plan["operations"].append({"kind": "VerifyAbsent", "target": "oneMore",
                                   "byteLimit": 0, "metadataLimit": 1})
        plan["profileSha256"] = digest(encode(profile))
        plan["budgets"]["operationCountMaximum"] = 65
        self.assert_refused(self.submit(profile, plan), "BudgetInsufficient")

    def test_operation_schema_ceiling_is_refused_without_unbounded_output(self):
        profile = synthetic_profile()
        plan = literal_plan(profile)
        plan["operations"] = [copy.deepcopy(plan["operations"][0]) for unused in range(2049)]
        # Several ceilings can apply to this deliberately invalid declaration;
        # the contract promises a fixed refusal, not multi-fault precedence.
        self.assert_refused(self.submit(profile, plan))


if __name__ == "__main__":
    unittest.main()
