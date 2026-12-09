"""Pure comparison of supplied P01 invocation data; no execution authority.

The launch literal is only encoded and hashed as inert data. A consistent
declaration supplies no provider evidence, authenticates no input provenance,
and authorizes no reader invocation.
"""

import hashlib
import json


__all__ = ("validate_invocation_data", "provider_adapter_status")


_DECLARATION_BYTES_MAXIMUM = 131072
_STDIN_BYTES_MAXIMUM = 4096
_JSON_DEPTH_MAXIMUM = 8
_JSON_NODES_MAXIMUM = 1024
_JSON_STRING_BYTES_MAXIMUM = 65536
_INTEGER_TOKEN_CHARACTERS_MAXIMUM = 11

_ROOT_KEYS = frozenset(
    ("schemaVersion", "kind", "readerBinding", "launch", "stdin", "callerRequirements")
)
_LAUNCH_KEYS = frozenset(
    ("argv", "cwd", "environment", "environmentMode", "dispatch", "shell")
)
_STDIN_KEYS = frozenset(("byteLength", "sha256", "encoding", "delivery", "private"))

_READER_BINDING = {
    "sourceSha256": "921d61a49f3a9636d0d46e70760e0e130b865982a399401aa009620778f30ba8",
    "launchSha256": "fa57315150a7165b79d3773df0f16ec3c0b73d12c6887ec3b9e5a8be0a55e076",
    "literalSha256": "bc3aae9dd09389f7eb3a151a98c7903dce9d4076ffd15eb19aaed18912bf3ddc",
    "canonicalArgvSha256": "7250ef9c11a1afe36042e5f474d757fba9a14565c8e109838571ecc49e69bde2",
}

_LAUNCH_FIXED_FIELDS = {
    "cwd": "/",
    "environment": {
        "LANG": "C",
        "LC_ALL": "C",
        "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
    },
    "environmentMode": "Replace",
    "dispatch": "DirectArgv",
    "shell": False,
}
_ARGV_PREFIX = ["/usr/bin/python3", "-I", "-S", "-B", "-c"]

_CALLER_REQUIREMENTS = {
    "stdinMaximumBytes": 4096,
    "stdinEofRequired": True,
    "limits": {
        "proposedNotExistingReaderGuarantees": True,
        "totalProcessDeadlineSeconds": 300,
        "deadlineStarts": "ImmediatelyBeforeProcessCreation",
        "includes": [
            "spawn",
            "startupImports",
            "stdinAndEof",
            "archiveRead",
            "stdoutAndStderrDrain",
            "directChildTerminationAndReap",
        ],
        "cleanupAdditionalSeconds": 10,
        "termGraceSeconds": 5,
        "killReapDrainSeconds": 5,
        "kernelCallPreemptionOrDescendantExtinctionGuaranteed": False,
        "stdoutBytesMaximum": 32768,
        "stdoutOverflowProbeBytes": 1,
        "stderrPrivateBytesMaximum": 4096,
        "stderrOverflowProbeBytes": 1,
        "anyStderrRefusesProjectionAdmission": True,
        "privateCallerReceiptAsciiBytesMaximum": 8192,
        "receiptIsSeparateFromReaderStdout": True,
        "separateConcurrentRawStreamCapture": True,
        "bothEofAndReapedDirectChildRequired": True,
        "anyTimeoutOverflowInterruptionOrUncertainCleanupInvalidatesAttempt": True,
        "automaticRetry": False,
    },
    "expectedNormalReaderResult": {
        "readerResult": "VerifiedSelectedRecords",
        "result": "Partial",
        "exitCode": 2,
        "mandatoryGap": "WholeR04WrapperDigestNotRecorded",
        "completeExitZeroAccepted": False,
    },
    "supervision": {
        "attemptConsumed": "BeforeProcessCreation",
        "privateInputDelivery": "OnceThenEof",
        "privateSessionOrProcessGroupRequired": True,
        "retainedDirectChildHandleRequired": True,
        "uncertainCreationMaySearchOrInferTargets": False,
        "cleanupStarts": "FirstInvalidatingEvent",
        "cleanupMayBorrowUnusedTotalBudget": False,
        "cleanupMayRestart": False,
        "unownedSignallingAllowed": False,
        "invalidityPermanent": True,
        "actualWaitRequired": True,
        "exitAndSignalDistinct": True,
        "ownedPipeCloseRequired": True,
        "incompletePrefixMayClaimCompleteDigest": False,
        "receiptPrivate": True,
        "receiptMayIncludeRawStderrOrAnchors": False,
        "receiptMayIncludeExceptionTextOrLiteral": False,
        "receiptMayTruncate": False,
    },
}


class _ParsingRefusal(Exception):
    """Carry only a fixed parser refusal code within the comparison."""

    def __init__(self, reason_code):
        super().__init__(reason_code)
        self.reason_code = reason_code


def _envelope(result, reason_code):
    # A fresh envelope keeps all authority flags independent of returned objects.
    return {
        "schemaVersion": 1,
        "result": result,
        "reasonCode": reason_code,
        "claim": "SuppliedDataOnly",
        "providerAdapter": "Unavailable",
        "candidateBound": False,
        "runtimeAdmitted": False,
        "callerQualified": False,
        "readerInvocationAuthorized": False,
        "production": "CLOSED_NO_LOCAL_EXECUTION",
        "counts": None,
    }


def provider_adapter_status():
    """Return the fixed unavailable status without binding any provider."""
    return _envelope("Unavailable", None)


def _check_container_depth(text):
    """Bound container nesting before JSON decoding, ignoring string content."""
    openings = []
    in_string = False
    escaped = False
    for character in text:
        if in_string:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                in_string = False
        elif character == '"':
            in_string = True
        elif character == "{" or character == "[":
            openings.append(character)
            if len(openings) > _JSON_DEPTH_MAXIMUM:
                raise _ParsingRefusal("JsonDepthExceeded")
        elif character == "}" or character == "]":
            expected_opening = "{" if character == "}" else "["
            if not openings or openings.pop() != expected_opening:
                raise _ParsingRefusal("JsonInvalid")
    # JSON decoding checks string syntax, separators, and all remaining grammar.
    if in_string or openings:
        raise _ParsingRefusal("JsonInvalid")


def _parse_integer(token):
    if len(token) > _INTEGER_TOKEN_CHARACTERS_MAXIMUM:
        raise _ParsingRefusal("JsonInvalid")
    return int(token)


def _reject_number(token):
    # Both floating-point tokens and JSON's nonstandard constants refuse.
    raise _ParsingRefusal("JsonInvalid")


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise _ParsingRefusal("JsonDuplicateKey")
        result[key] = value
    return result


def _check_decoded_structure(value):
    # Keys are pushed separately so each key and each value/container is a node.
    pending = [value]
    node_count = 0
    while pending:
        current = pending.pop()
        node_count += 1
        if node_count > _JSON_NODES_MAXIMUM:
            raise _ParsingRefusal("JsonStructureExceeded")
        current_type = type(current)
        if current_type is str:
            try:
                encoded = current.encode("utf-8", "strict")
            except UnicodeEncodeError:
                raise _ParsingRefusal("JsonInvalid") from None
            if len(encoded) > _JSON_STRING_BYTES_MAXIMUM:
                raise _ParsingRefusal("JsonStructureExceeded")
        elif current_type is dict:
            for key, child in current.items():
                pending.append(key)
                pending.append(child)
        elif current_type is list:
            pending.extend(current)


def _parse_declaration(declaration_bytes):
    try:
        text = declaration_bytes.decode("utf-8", "strict")
    except UnicodeDecodeError:
        raise _ParsingRefusal("JsonInvalid") from None
    if text.startswith("\ufeff"):
        raise _ParsingRefusal("JsonInvalid")
    _check_container_depth(text)
    try:
        declaration = json.loads(
            text,
            object_pairs_hook=_unique_object,
            parse_int=_parse_integer,
            parse_float=_reject_number,
            parse_constant=_reject_number,
            strict=True,
        )
    except json.JSONDecodeError:
        raise _ParsingRefusal("JsonInvalid") from None
    _check_decoded_structure(declaration)
    return declaration


def _has_exact_keys(value, expected_keys):
    return type(value) is dict and value.keys() == expected_keys


def _matches_exact(actual, expected):
    """Compare JSON data with exact scalar types and ordered array contents."""
    pending = [(actual, expected)]
    while pending:
        supplied, required = pending.pop()
        required_type = type(required)
        if type(supplied) is not required_type:
            return False
        if required_type is dict:
            if supplied.keys() != required.keys():
                return False
            for key, required_child in required.items():
                pending.append((supplied[key], required_child))
        elif required_type is list:
            if len(supplied) != len(required):
                return False
            pending.extend(zip(supplied, required))
        elif supplied != required:
            return False
    return True


def _launch_matches(launch):
    if not _has_exact_keys(launch, _LAUNCH_KEYS):
        return False
    for key, expected in _LAUNCH_FIXED_FIELDS.items():
        if not _matches_exact(launch[key], expected):
            return False
    argv = launch["argv"]
    if type(argv) is not list or len(argv) != 7:
        return False
    if any(type(argument) is not str for argument in argv):
        return False
    if argv[:5] != _ARGV_PREFIX or argv[6] != "--anchors-stdin":
        return False

    literal_bytes = argv[5].encode("utf-8", "strict")
    if len(literal_bytes) != 51953:
        return False
    if hashlib.sha256(literal_bytes).hexdigest() != _READER_BINDING["literalSha256"]:
        return False
    canonical_argv = (
        json.dumps(
            argv,
            ensure_ascii=True,
            allow_nan=False,
            sort_keys=True,
            separators=(",", ":"),
        )
        + "\n"
    ).encode("ascii", "strict")
    if len(canonical_argv) != 52168:
        return False
    return (
        hashlib.sha256(canonical_argv).hexdigest()
        == _READER_BINDING["canonicalArgvSha256"]
    )


def _stdin_matches(stdin_declaration, stdin_bytes, expected_stdin_sha256):
    if not _has_exact_keys(stdin_declaration, _STDIN_KEYS):
        return False
    expected_declaration = {
        "byteLength": len(stdin_bytes),
        "sha256": expected_stdin_sha256,
        "encoding": "UTF-8",
        "delivery": "OnceThenEof",
        "private": True,
    }
    if not _matches_exact(stdin_declaration, expected_declaration):
        return False
    return hashlib.sha256(stdin_bytes).hexdigest() == expected_stdin_sha256


def _comparison_reason(declaration_bytes, stdin_bytes, expected_stdin_sha256):
    # Type checks precede every operation that could invoke an input's methods.
    if (
        type(declaration_bytes) is not bytes
        or type(stdin_bytes) is not bytes
        or type(expected_stdin_sha256) is not str
    ):
        return "InputTypeInvalid"
    if len(declaration_bytes) > _DECLARATION_BYTES_MAXIMUM:
        return "InputTooLarge"
    if len(stdin_bytes) > _STDIN_BYTES_MAXIMUM:
        return "StdinTooLarge"
    if len(expected_stdin_sha256) != 64 or any(
        character not in "0123456789abcdef" for character in expected_stdin_sha256
    ):
        return "ExpectedStdinDigestInvalid"
    try:
        stdin_bytes.decode("utf-8", "strict")
    except UnicodeDecodeError:
        return "StdinUtf8Invalid"
    try:
        declaration = _parse_declaration(declaration_bytes)
    except _ParsingRefusal as refusal:
        return refusal.reason_code

    if (
        not _has_exact_keys(declaration, _ROOT_KEYS)
        or not _matches_exact(declaration["schemaVersion"], 1)
        or not _matches_exact(declaration["kind"], "P01InvocationDataV1")
    ):
        return "SchemaInvalid"
    if not _matches_exact(declaration["readerBinding"], _READER_BINDING):
        return "ReaderBindingMismatch"
    if not _launch_matches(declaration["launch"]):
        return "LaunchMismatch"
    if not _stdin_matches(declaration["stdin"], stdin_bytes, expected_stdin_sha256):
        return "StdinBindingMismatch"
    if not _matches_exact(declaration["callerRequirements"], _CALLER_REQUIREMENTS):
        return "CallerRequirementsMismatch"
    return None


def validate_invocation_data(declaration_bytes, stdin_bytes, expected_stdin_sha256):
    """Compare supplied bytes and declarations and return a fixed disposition.

    The separate expected stdin digest is an input assumption. Empty or arbitrary
    synthetic UTF-8 input may be consistent; anchor semantics are never parsed.
    Every result leaves provider, candidate, runtime, caller, and invocation
    authority unavailable or false, with production closed to local execution.
    """
    try:
        reason_code = _comparison_reason(
            declaration_bytes, stdin_bytes, expected_stdin_sha256
        )
    except (KeyboardInterrupt, SystemExit):
        reason_code = "ComparisonInterrupted"
    except BaseException:
        reason_code = "ComparisonFailure"
    if reason_code is None:
        return _envelope("ConsistentInvocationData", None)
    return _envelope("Refused", reason_code)
