"""Independent pure-data counterexamples; never dispatch or execute launch data.

The positive declaration is derived from the reviewed DESIGN JSON and the pinned
public launch fixture, not from the submitted tests or module private constants.
"""
import ast
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
from unittest import mock

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "exact_source"
OUT = ROOT / "independent_artifacts"
identity = json.loads((ROOT / "submitted_packet/SOURCE_IDENTITY.json").read_text())
for pin in identity["files"] + identity["unchangedTestInputs"]:
    raw = (SOURCE / pin["path"]).read_bytes()
    assert len(raw) == pin["bytes"]
    assert hashlib.sha256(raw).hexdigest() == pin["sha256"]
    assert hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == pin["gitBlob"]

design_text = (SOURCE / identity["files"][2]["path"]).read_text()
declaration_template = json.loads(design_text.split("```json\n", 1)[1].split("```", 1)[0])
fixture = json.loads((SOURCE / identity["unchangedTestInputs"][0]["path"]).read_bytes())
declaration_template["launch"]["argv"][5] = fixture["argv"][5]
profile = json.loads((ROOT / "reference/QUALIFICATION_PROFILE.json").read_text())
for name in ("stdinMaximumBytes", "stdinEofRequired", "limits", "expectedNormalReaderResult"):
    assert declaration_template["callerRequirements"][name] == profile["callerMethod"][name]

module_file = SOURCE / identity["files"][0]["path"]
tree = ast.parse(module_file.read_text(), feature_version=(3, 9))
imports = [alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names]
assert imports == ["hashlib", "json"]
assert not any(isinstance(node, ast.ImportFrom) for node in ast.walk(tree))
spec = importlib.util.spec_from_file_location("reviewed_invocation_data", module_file)
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)

ABC_DIGEST = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
EMPTY_DIGEST = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"


def encode(value):
    return json.dumps(value, ensure_ascii=True, allow_nan=False, separators=(",", ":")).encode()


def declaration(stdin=b"abc"):
    value = copy.deepcopy(declaration_template)
    value["stdin"]["byteLength"] = len(stdin)
    value["stdin"]["sha256"] = hashlib.sha256(stdin).hexdigest()
    return value


def expected_envelope(reason=None, status=None):
    return {"schemaVersion": 1, "result": status or ("Refused" if reason else "ConsistentInvocationData"), "reasonCode": reason, "claim": "SuppliedDataOnly", "providerAdapter": "Unavailable", "candidateBound": False, "runtimeAdmitted": False, "callerQualified": False, "readerInvocationAuthorized": False, "production": "CLOSED_NO_LOCAL_EXECUTION", "counts": None}


rows = []
base_bytes = encode(declaration())


def check(name, expected_reason, raw=None, stdin=b"abc", digest=ABC_DIGEST):
    captured_out, captured_err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(captured_out), contextlib.redirect_stderr(captured_err):
        result = validator.validate_invocation_data(base_bytes if raw is None else raw, stdin, digest)
    expected = expected_envelope(expected_reason)
    assert type(result) is dict and set(result) == set(expected), name
    assert all(type(result[k]) is type(v) and result[k] == v for k, v in expected.items()), (name, result)
    assert captured_out.getvalue() == captured_err.getvalue() == "", name
    assert len(encode(result)) + 1 <= 2048, name
    rows.append({"id": name, "expectedReason": expected_reason, "observedReason": result["reasonCode"], "result": result["result"], "passed": True})
    return result


check("positive_design_derived_abc", None)
check("positive_empty_is_data_only", None, encode(declaration(b"")), b"", EMPTY_DIGEST)

# Isolate boolean/integer equality precisely at zero and one.
for stdin, bool_value, case_id in [(b"", False, "empty_length_false_refuses"), (b"\0", True, "one_byte_length_true_refuses")]:
    value = declaration(stdin)
    value["stdin"]["byteLength"] = bool_value
    check(case_id, "StdinBindingMismatch", encode(value), stdin, hashlib.sha256(stdin).hexdigest())

value = declaration(b"\0")
check("one_byte_nul_positive_control", None, encode(value), b"\0", hashlib.sha256(b"\0").hexdigest())
check("embedded_cannot_override_external", "StdinBindingMismatch", digest="0" * 64)
check("actual_stdin_differs_same_length", "StdinBindingMismatch", stdin=b"abd")

class HostileBytes(bytes):
    touched = False
    def trip(self, *args, **kwargs):
        type(self).touched = True
        raise AssertionError("hostile subclass method invoked")
    __len__ = __eq__ = __iter__ = decode = trip

check("subclass_refuses_before_methods", "InputTypeInvalid", raw=HostileBytes(base_bytes))
assert HostileBytes.touched is False
check("declaration_over_limit", "InputTooLarge", raw=b" " * 131073)
check("stdin_over_limit", "StdinTooLarge", stdin=b"a" * 4097)
check("uppercase_expected_digest", "ExpectedStdinDigestInvalid", digest=ABC_DIGEST.upper())
check("stdin_invalid_utf8", "StdinUtf8Invalid", stdin=b"\xff")
check("decoded_duplicate_keys", "JsonDuplicateKey", raw=b'{"a":0,"\\u0061":1}')
check("exponent_even_when_integral", "JsonInvalid", raw=b"1e0")
check("bom_after_whitespace", "JsonInvalid", raw=b" \xef\xbb\xbf{}")
check("nine_containers", "JsonDepthExceeded", raw=b"[" * 9 + b"0" + b"]" * 9)
check("eight_containers_schema_reached", "SchemaInvalid", raw=b"[" * 8 + b"0" + b"]" * 8)
check("1024_nodes_schema_reached", "SchemaInvalid", raw=b"[" + b",".join([b"0"] * 1023) + b"]")
check("1025_nodes_refuses", "JsonStructureExceeded", raw=b"[" + b",".join([b"0"] * 1024) + b"]")
check("multibyte_string_at_65536", "SchemaInvalid", raw=('"' + "\u00e9" * 32768 + '"').encode())
check("multibyte_string_over_65536", "JsonStructureExceeded", raw=('"' + "\u00e9" * 32769 + '"').encode())
check("valid_surrogate_pair_schema_reached", "SchemaInvalid", raw=b'"\\ud83d\\ude00"')
check("lone_surrogate_refuses", "JsonInvalid", raw=b'"\\ud800"')

value = declaration()
value["readerBinding"]["sourceSha256"] = "0" * 64
check("reader_binding_changed", "ReaderBindingMismatch", encode(value))
value = declaration()
literal = value["launch"]["argv"][5]
value["launch"]["argv"][5] = ("x" if literal[0] != "x" else "y") + literal[1:]
check("literal_same_length_mutation", "LaunchMismatch", encode(value))
value = declaration()
value["launch"]["cwd"] = "/./"
check("cwd_not_normalized", "LaunchMismatch", encode(value))
value = declaration()
value["launch"]["environment"]["__CF_USER_TEXT_ENCODING"] = "synthetic"
check("extra_environment_refuses", "LaunchMismatch", encode(value))

for field, replacement, case_id in [
    ("cleanupStarts", "TotalDeadline", "cleanup_start_changed"),
    ("cleanupMayBorrowUnusedTotalBudget", True, "cleanup_borrow_refuses"),
    ("cleanupMayRestart", True, "cleanup_restart_refuses"),
    ("invalidityPermanent", False, "invalidity_clear_refuses"),
    ("exitAndSignalDistinct", False, "exit_signal_conflation_refuses"),
]:
    value = declaration()
    value["callerRequirements"]["supervision"][field] = replacement
    check(case_id, "CallerRequirementsMismatch", encode(value))
value = declaration()
value["callerRequirements"]["limits"]["totalProcessDeadlineSeconds"] = 299
check("tighter_budget_not_implicitly_accepted", "CallerRequirementsMismatch", encode(value))
value = declaration()
value["callerRequirements"]["expectedNormalReaderResult"]["exitCode"] = 0
check("complete_exit_zero_not_accepted", "CallerRequirementsMismatch", encode(value))

with mock.patch.object(json, "loads", side_effect=RuntimeError("PRIVATE_SENTINEL_MUST_NOT_ECHO")):
    check("exception_fixed_failure", "ComparisonFailure")
with mock.patch.object(json, "loads", side_effect=KeyboardInterrupt("PRIVATE_SENTINEL_MUST_NOT_ECHO")):
    check("interrupt_fixed_refusal", "ComparisonInterrupted")
first = check("initial_envelope_for_mutation", None)
first["readerInvocationAuthorized"] = True
first["providerAdapter"] = "Available"
check("returned_envelope_cannot_change_later_flags", None)
assert validator.provider_adapter_status() == expected_envelope(status="Unavailable")

after = []
for pin in identity["files"] + identity["unchangedTestInputs"]:
    raw = (SOURCE / pin["path"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == pin["sha256"]
    after.append({"path": pin["path"], "sha256": hashlib.sha256(raw).hexdigest()})
result = {"schemaVersion": 1, "kind": "IndependentPureDataCounterexamples", "sourceCommit": identity["sourceCommit"], "oracle": "ReviewedDesignJsonPlusPinnedPublicLaunchFixture_NoSubmittedTestHelpersOrPrivateImplementationConstants", "acceptedProfilePolicyCrosscheck": True, "cases": rows, "totalCases": len(rows), "passedCases": len(rows), "failedCases": 0, "allAuthorityFlagsFalse": True, "allOutputsFixedNonEchoingAndBounded": True, "sourceUnchanged": True, "sourceAfter": after, "readerExecuted": False, "actualCallerQualificationEvidence": False, "actualQualificationRowsClosed": 0, "production": "CLOSED_NO_LOCAL_EXECUTION"}
(OUT / "PROBE_RESULT.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({"totalCases": len(rows), "passedCases": len(rows), "sourceUnchanged": True}))
