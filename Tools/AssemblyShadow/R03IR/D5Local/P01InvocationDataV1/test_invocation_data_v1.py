"""Pure source-host regressions for the proposed invocation-data comparator.

The expected values in this file are written from DESIGN.md. No implementation
constant or private helper is an oracle. The unchanged public launch fixture is
pinned as bytes before its argv is read as inert test data. Its literal is never
decoded, decompressed, compiled, executed, or converted into a shell command.
Every separate stdin value is synthetic. A passing test is neither an R05
invocation nor caller/provider integration evidence or authority.
"""

import contextlib
import copy
import hashlib
import inspect
import io
import json
from pathlib import Path
import unittest
from unittest import mock

import invocation_data_v1 as validator


SYNTHETIC_STDIN = b"abc"
SYNTHETIC_SHA256 = (
    "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
)
EMPTY_SHA256 = (
    "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
)


class _HostileBytes(bytes):
    touched = []

    def _trip(self, *args, **kwargs):
        type(self).touched.append("method invoked")
        raise AssertionError("an input subclass method must not be invoked")

    __len__ = _trip
    __eq__ = _trip
    __ne__ = _trip
    __getitem__ = _trip
    __iter__ = _trip
    __bytes__ = _trip
    __str__ = _trip
    __repr__ = _trip
    decode = _trip


class _HostileStr(str):
    touched = []

    def _trip(self, *args, **kwargs):
        type(self).touched.append("method invoked")
        raise AssertionError("an input subclass method must not be invoked")

    __len__ = _trip
    __eq__ = _trip
    __ne__ = _trip
    __getitem__ = _trip
    __iter__ = _trip
    __str__ = _trip
    __repr__ = _trip
    encode = _trip
    lower = _trip
    strip = _trip


def _caller_contract():
    """Independent transcription of the complete fixed caller declaration."""
    return {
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


def _leaf_paths(value, path=()):
    if type(value) is dict:
        for key, child in value.items():
            yield from _leaf_paths(child, path + (key,))
    elif type(value) is list:
        for index, child in enumerate(value):
            yield from _leaf_paths(child, path + (index,))
    else:
        yield path, value


def _object_paths(value, path=()):
    if type(value) is dict:
        yield path, value
        for key, child in value.items():
            yield from _object_paths(child, path + (key,))
    elif type(value) is list:
        for index, child in enumerate(value):
            yield from _object_paths(child, path + (index,))


def _at_path(value, path):
    for step in path:
        value = value[step]
    return value


def _replace_at_path(value, path, replacement):
    _at_path(value, path[:-1])[path[-1]] = replacement


class InvocationDataContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture_path = (
            Path(__file__).resolve().parent.parent
            / "P01ReconcileV1"
            / "LAUNCH_SPEC.json"
        )
        raw = fixture_path.read_bytes()
        # These checks precede JSON loading and access to the public argv.
        if len(raw) != 54191:
            raise AssertionError("unchanged public fixture byte count differs")
        if hashlib.sha256(raw).hexdigest() != (
            "fa57315150a7165b79d3773df0f16ec3c0b73d12c6887ec3b9e5a8be0a55e076"
        ):
            raise AssertionError("unchanged public fixture SHA-256 differs")
        blob = b"blob 54191\0" + raw
        if hashlib.sha1(blob).hexdigest() != (
            "c7b576d78162ac99b6f5e8d4da4fbe5984afca68"
        ):
            raise AssertionError("unchanged public fixture Git blob differs")
        fixture = json.loads(raw)
        cls.fixture_argv = fixture["argv"]

    def _declaration(self, stdin=SYNTHETIC_STDIN, digest=SYNTHETIC_SHA256):
        return {
            "schemaVersion": 1,
            "kind": "P01InvocationDataV1",
            "readerBinding": {
                "sourceSha256": (
                    "921d61a49f3a9636d0d46e70760e0e130b865982a399401aa009620778f30ba8"
                ),
                "launchSha256": (
                    "fa57315150a7165b79d3773df0f16ec3c0b73d12c6887ec3b9e5a8be0a55e076"
                ),
                "literalSha256": (
                    "bc3aae9dd09389f7eb3a151a98c7903dce9d4076ffd15eb19aaed18912bf3ddc"
                ),
                "canonicalArgvSha256": (
                    "7250ef9c11a1afe36042e5f474d757fba9a14565c8e109838571ecc49e69bde2"
                ),
            },
            "launch": {
                "argv": list(self.fixture_argv),
                "cwd": "/",
                "environment": {
                    "LANG": "C",
                    "LC_ALL": "C",
                    "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
                },
                "environmentMode": "Replace",
                "dispatch": "DirectArgv",
                "shell": False,
            },
            "stdin": {
                "byteLength": len(stdin),
                "sha256": digest,
                "encoding": "UTF-8",
                "delivery": "OnceThenEof",
                "private": True,
            },
            "callerRequirements": _caller_contract(),
        }

    def _encode(self, declaration, **options):
        settings = {
            "ensure_ascii": True,
            "allow_nan": False,
            "separators": (",", ":"),
        }
        settings.update(options)
        return json.dumps(declaration, **settings).encode("utf-8")

    def _assert_envelope(self, actual, result, reason=None):
        expected = {
            "schemaVersion": 1,
            "result": result,
            "reasonCode": reason,
            "claim": "SuppliedDataOnly",
            "providerAdapter": "Unavailable",
            "candidateBound": False,
            "runtimeAdmitted": False,
            "callerQualified": False,
            "readerInvocationAuthorized": False,
            "production": "CLOSED_NO_LOCAL_EXECUTION",
            "counts": None,
        }
        self.assertIs(type(actual), dict)
        self.assertEqual(set(actual), set(expected))
        for key, value in expected.items():
            self.assertIs(type(actual[key]), type(value), key)
            self.assertEqual(actual[key], value, key)
        canonical = (
            json.dumps(
                actual,
                ensure_ascii=True,
                allow_nan=False,
                sort_keys=True,
                separators=(",", ":"),
            )
            + "\n"
        ).encode("ascii")
        self.assertLessEqual(len(canonical), 2048)
        return canonical

    def _validate(
        self,
        declaration_bytes,
        stdin=SYNTHETIC_STDIN,
        digest=SYNTHETIC_SHA256,
        reason=None,
    ):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            actual = validator.validate_invocation_data(
                declaration_bytes, stdin, digest
            )
        self.assertEqual(stdout.getvalue(), "")
        self.assertEqual(stderr.getvalue(), "")
        disposition = "ConsistentInvocationData" if reason is None else "Refused"
        self._assert_envelope(actual, disposition, reason)
        return actual

    def _check_declaration(
        self,
        declaration,
        reason=None,
        stdin=SYNTHETIC_STDIN,
        digest=SYNTHETIC_SHA256,
    ):
        return self._validate(self._encode(declaration), stdin, digest, reason)

    def _status(self):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            actual = validator.provider_adapter_status()
        self.assertEqual(stdout.getvalue(), "")
        self.assertEqual(stderr.getvalue(), "")
        self._assert_envelope(actual, "Unavailable")
        return actual

    def test_public_api_and_required_argument_kinds(self):
        exports = getattr(validator, "__all__", None)
        if exports is None:
            exports = [name for name in vars(validator) if not name.startswith("_")]
        self.assertEqual(
            set(exports), {"validate_invocation_data", "provider_adapter_status"}
        )
        self.assertEqual(len(exports), 2)
        parameters = list(
            inspect.signature(validator.validate_invocation_data).parameters.values()
        )
        self.assertEqual(
            [parameter.name for parameter in parameters],
            ["declaration_bytes", "stdin_bytes", "expected_stdin_sha256"],
        )
        for parameter in parameters:
            self.assertIs(parameter.kind, inspect.Parameter.POSITIONAL_OR_KEYWORD)
            self.assertIs(parameter.default, inspect.Parameter.empty)
        self.assertEqual(
            len(inspect.signature(validator.provider_adapter_status).parameters), 0
        )

    def test_fixture_literal_and_canonical_argv_pins(self):
        argv = self.fixture_argv
        self.assertIs(type(argv), list)
        self.assertEqual(len(argv), 7)
        self.assertTrue(all(type(argument) is str for argument in argv))
        self.assertEqual(argv[:5], ["/usr/bin/python3", "-I", "-S", "-B", "-c"])
        self.assertEqual(argv[6], "--anchors-stdin")
        literal_bytes = argv[5].encode("utf-8")
        self.assertEqual(len(literal_bytes), 51953)
        self.assertEqual(
            hashlib.sha256(literal_bytes).hexdigest(),
            "bc3aae9dd09389f7eb3a151a98c7903dce9d4076ffd15eb19aaed18912bf3ddc",
        )
        canonical = (
            json.dumps(
                argv,
                ensure_ascii=True,
                allow_nan=False,
                sort_keys=True,
                separators=(",", ":"),
            )
            + "\n"
        ).encode("ascii")
        self.assertEqual(len(canonical), 52168)
        self.assertEqual(
            hashlib.sha256(canonical).hexdigest(),
            "7250ef9c11a1afe36042e5f474d757fba9a14565c8e109838571ecc49e69bde2",
        )

    def test_exact_synthetic_data_is_consistent(self):
        self._check_declaration(self._declaration())

    def test_keyword_arguments_are_supported(self):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            result = validator.validate_invocation_data(
                declaration_bytes=self._encode(self._declaration()),
                stdin_bytes=SYNTHETIC_STDIN,
                expected_stdin_sha256=SYNTHETIC_SHA256,
            )
        self.assertEqual(stdout.getvalue(), "")
        self.assertEqual(stderr.getvalue(), "")
        self._assert_envelope(result, "ConsistentInvocationData")

    def test_empty_stdin_is_consistent_without_anchor_admission(self):
        self._check_declaration(
            self._declaration(b"", EMPTY_SHA256), stdin=b"", digest=EMPTY_SHA256
        )

    def test_arbitrary_utf8_stdin_does_not_require_anchor_semantics(self):
        cases = (
            (
                "arbitrary text",
                b"not-anchor-data\n",
                "6416c8ce42932d8cdb2809825880d1b230e822b090661a8746d1585ec09eab15",
            ),
            (
                "NUL is valid UTF-8",
                b"\0",
                "6e340b9cffb37a989ca544e6bb780a2c78901d3fb33738768511a30617afa01d",
            ),
            (
                "multibyte text",
                "Synthetic \u2603 \U0001f600\n".encode("utf-8"),
                "aec814033b2644c59fca098861ad954a36fa12511f9b96bb392b6767fd630cd3",
            ),
            (
                "CRLF is kept exactly",
                b"abc\r\n",
                "552bab6864c7a7b69a502ed1854b9245c0e1a30f008aaa0b281da62585fdb025",
            ),
        )
        for label, stdin, digest in cases:
            with self.subTest(case=label):
                self._check_declaration(
                    self._declaration(stdin, digest), stdin=stdin, digest=digest
                )

    def test_allowed_json_spelling_variations_preserve_decoded_values(self):
        declaration = self._declaration()
        compact = self._encode(declaration)
        variants = (
            b" \t\r\n" + compact + b"\r\n \t",
            self._encode(declaration, indent=2, sort_keys=True),
            self._encode(declaration, ensure_ascii=False, sort_keys=True),
            compact.replace(b'"schemaVersion"', b'"schemaVersio\\u006e"', 1),
            compact.replace(b'"cwd":"/"', b'"cwd":"\\/"', 1),
        )
        for index, declaration_bytes in enumerate(variants):
            with self.subTest(variant=index):
                self._validate(declaration_bytes)

    def test_declaration_byte_ceiling_is_inclusive(self):
        declaration_bytes = self._encode(self._declaration())
        self.assertLess(len(declaration_bytes), 131072)
        boundary = declaration_bytes + b" " * (131072 - len(declaration_bytes))
        self.assertEqual(len(boundary), 131072)
        self._validate(boundary)
        self._validate(boundary + b" ", reason="InputTooLarge")

    def test_stdin_byte_ceiling_is_inclusive_for_ascii_and_multibyte(self):
        cases = (
            (
                "ASCII",
                b"x" * 4096,
                "a2e659dacb4691e887ac0139f8893d04764ee197d70fb73d3190d56113d18e3e",
            ),
            (
                "multibyte",
                ("\u00e9" * 2048).encode("utf-8"),
                "acd529f4c4a07a050b052f0f4a5ffb626d61852cca37d68efc46a8fee780b766",
            ),
        )
        for label, stdin, digest in cases:
            with self.subTest(encoding=label):
                self.assertEqual(len(stdin), 4096)
                declaration = self._declaration(stdin, digest)
                self._check_declaration(declaration, stdin=stdin, digest=digest)
                self._check_declaration(
                    declaration,
                    "StdinTooLarge",
                    stdin=stdin + b"x",
                    digest=digest,
                )

    def test_nonexact_argument_types_refuse(self):
        valid = self._encode(self._declaration())
        bad_bytes = (None, "abc", bytearray(b"abc"), memoryview(b"abc"), 3, True, [], {})
        bad_strings = (None, b"a" * 64, bytearray(b"a" * 64), 64, True, 1.0, [], {})
        for position, candidates in ((0, bad_bytes), (1, bad_bytes), (2, bad_strings)):
            for candidate in candidates:
                with self.subTest(position=position, candidate_type=type(candidate).__name__):
                    arguments = [valid, SYNTHETIC_STDIN, SYNTHETIC_SHA256]
                    arguments[position] = candidate
                    self._validate(*arguments, reason="InputTypeInvalid")

    def test_subclasses_refuse_before_any_subclass_method_is_invoked(self):
        valid = self._encode(self._declaration())
        candidates = (
            (0, _HostileBytes(valid)),
            (1, _HostileBytes(SYNTHETIC_STDIN)),
            (2, _HostileStr(SYNTHETIC_SHA256)),
        )
        for position, candidate in candidates:
            with self.subTest(position=position):
                _HostileBytes.touched.clear()
                _HostileStr.touched.clear()
                arguments = [valid, SYNTHETIC_STDIN, SYNTHETIC_SHA256]
                arguments[position] = candidate
                self._validate(*arguments, reason="InputTypeInvalid")
                self.assertEqual(_HostileBytes.touched, [])
                self.assertEqual(_HostileStr.touched, [])

    def test_input_check_precedence(self):
        cases = (
            (b"x" * 131073, bytearray(), "bad", "InputTypeInvalid"),
            (b"x" * 131073, b"x" * 4097, b"bad", "InputTypeInvalid"),
            (b"x" * 131073, b"\xff" * 4097, "bad", "InputTooLarge"),
            (b"invalid JSON", b"\xff" * 4097, "bad", "StdinTooLarge"),
            (b"invalid JSON", b"\xff", "bad", "ExpectedStdinDigestInvalid"),
            (b"invalid JSON", b"\xff", SYNTHETIC_SHA256, "StdinUtf8Invalid"),
            (b'{"schemaVersion":2,', b"abc", SYNTHETIC_SHA256, "JsonInvalid"),
        )
        for index, (declaration, stdin, digest, reason) in enumerate(cases):
            with self.subTest(case=index):
                self._validate(declaration, stdin, digest, reason)

    def test_expected_digest_requires_exact_lowercase_ascii_hex_syntax(self):
        invalid = (
            "",
            "a" * 63,
            "a" * 65,
            "A" * 64,
            SYNTHETIC_SHA256.upper(),
            "g" * 64,
            "\u00e9" * 64,
            "\uff10" * 64,
            " " + SYNTHETIC_SHA256,
            SYNTHETIC_SHA256 + "\n",
            "0" * 63 + "\0",
        )
        declaration = self._encode(self._declaration())
        for index, digest in enumerate(invalid):
            with self.subTest(case=index):
                self._validate(
                    declaration, digest=digest, reason="ExpectedStdinDigestInvalid"
                )

    def test_stdin_requires_strict_utf8(self):
        invalid = (
            b"\xff",
            b"\xc0\x80",
            b"\xe2\x82",
            b"\xed\xa0\x80",
            b"\xf4\x90\x80\x80",
        )
        declaration = self._encode(self._declaration())
        for index, stdin in enumerate(invalid):
            with self.subTest(case=index):
                self._validate(declaration, stdin=stdin, reason="StdinUtf8Invalid")

    def test_json_rejects_invalid_utf8_and_bom(self):
        valid = self._encode(self._declaration())
        for declaration in (
            b"\xff",
            b"\xef\xbb\xbf" + valid,
            b"\xff\xfe{\x00}\x00",
            b"\x00\x00\xfe\xff\x00\x00\x00{\x00\x00\x00}",
        ):
            with self.subTest(prefix=declaration[:4].hex()):
                self._validate(declaration, reason="JsonInvalid")

    def test_json_rejects_malformed_documents_and_trailing_material(self):
        invalid = (
            b"",
            b" \t\r\n",
            b"{",
            b'{"x":}',
            b'{"x":1,}',
            b"[1,]",
            b"{} {}",
            b"null\n[]",
            b"[] trailing",
            b'{"x":"unterminated}',
            b'"\\x41"',
            b'"\x00"',
            b"/* comment */ {}",
            b"01",
        )
        for index, declaration in enumerate(invalid):
            with self.subTest(case=index):
                self._validate(declaration, reason="JsonInvalid")

    def test_json_rejects_duplicate_decoded_keys_at_any_object_level(self):
        cases = (
            b'{"x":1,"x":2}',
            b'{"x":1,"\\u0078":2}',
            b'{"outer":{"x":1,"\\u0078":2}}',
            b'[{"x":1,"x":1}]',
        )
        for index, declaration in enumerate(cases):
            with self.subTest(case=index):
                self._validate(declaration, reason="JsonDuplicateKey")

    def test_json_rejects_nonfinite_and_all_floating_point_tokens(self):
        tokens = (b"NaN", b"Infinity", b"-Infinity", b"1.0", b"-0.0", b"1e0", b"1E2")
        for token in tokens:
            for nested in (False, True):
                with self.subTest(token=token, nested=nested):
                    declaration = b'{"x":' + token + b"}" if nested else token
                    self._validate(declaration, reason="JsonInvalid")

    def test_json_integer_token_limit_counts_the_minus_sign(self):
        for token in (b"12345678901", b"-1234567890", b"0", b"-0"):
            with self.subTest(token=token):
                self._validate(token, reason="SchemaInvalid")
        for token in (b"123456789012", b"-12345678901", b"9" * 10000):
            with self.subTest(token_length=len(token)):
                self._validate(token, reason="JsonInvalid")

    def test_json_rejects_lone_surrogates_in_values_and_keys(self):
        cases = (
            b'"\\ud800"',
            b'"\\udfff"',
            b'{"\\ud800":null}',
            b'{"x":"\\ud800"}',
            b'["\\ud800"]',
        )
        for index, declaration in enumerate(cases):
            with self.subTest(case=index):
                self._validate(declaration, reason="JsonInvalid")
        self._validate(b'"\\ud83d\\ude00"', reason="SchemaInvalid")

    def test_json_container_depth_is_bounded_before_schema(self):
        self._validate(b"[" * 8 + b"null" + b"]" * 8, reason="SchemaInvalid")
        self._validate(b"[" * 9 + b"null" + b"]" * 9, reason="JsonDepthExceeded")
        self._validate(
            b'{"x":' * 8 + b"null" + b"}" * 8, reason="SchemaInvalid"
        )
        self._validate(
            b'{"x":' * 9 + b"null" + b"}" * 9, reason="JsonDepthExceeded"
        )

    def test_depth_scanner_ignores_quoted_and_escaped_delimiters(self):
        strings = (
            "[" * 20 + "}" * 20,
            '\\"[[[[[[[[[[[[{{{{{{{{{{{{',
            "\\\\" + "[" * 20 + '"' + "]" * 20,
        )
        for index, string in enumerate(strings):
            with self.subTest(case=index):
                self._validate(self._encode({"x": string}), reason="SchemaInvalid")

    def test_json_node_ceiling_counts_array_containers_and_values(self):
        self._validate(self._encode([None] * 1023), reason="SchemaInvalid")
        self._validate(self._encode([None] * 1024), reason="JsonStructureExceeded")

    def test_json_node_ceiling_counts_every_object_key(self):
        boundary = {"k" + str(index): None for index in range(510)}
        boundary["tail"] = [None]
        # 1 root + 1020 key/value nodes + 1 key + 1 array + 1 value.
        self._validate(self._encode(boundary), reason="SchemaInvalid")
        boundary["tail"].append(None)
        self._validate(self._encode(boundary), reason="JsonStructureExceeded")

    def test_json_decoded_string_and_key_byte_ceiling_is_inclusive(self):
        for as_key in (False, True):
            for byte_length, reason in (
                (65536, "SchemaInvalid"),
                (65537, "JsonStructureExceeded"),
            ):
                with self.subTest(as_key=as_key, byte_length=byte_length):
                    string = "x" * byte_length
                    document = {string: None} if as_key else string
                    self._validate(self._encode(document), reason=reason)

    def test_json_decoded_string_ceiling_uses_utf8_bytes_not_characters(self):
        for character_count, reason in (
            (32768, "SchemaInvalid"),
            (32769, "JsonStructureExceeded"),
        ):
            with self.subTest(character_count=character_count):
                declaration = self._encode("\u00e9" * character_count, ensure_ascii=False)
                self._validate(declaration, reason=reason)

    def test_top_level_requires_exact_object_and_keys(self):
        for value in (None, True, False, 1, "P01InvocationDataV1", [], {}):
            with self.subTest(root_type=type(value).__name__):
                self._check_declaration(value, "SchemaInvalid")
        for key in self._declaration():
            with self.subTest(missing=key):
                declaration = self._declaration()
                del declaration[key]
                self._check_declaration(declaration, "SchemaInvalid")
        declaration = self._declaration()
        declaration["extension"] = None
        self._check_declaration(declaration, "SchemaInvalid")

    def test_schema_version_and_kind_require_exact_types_and_values(self):
        for version in (True, False, "1", 0, 2, None, [], {}):
            with self.subTest(version_type=type(version).__name__, version=version):
                declaration = self._declaration()
                declaration["schemaVersion"] = version
                self._check_declaration(declaration, "SchemaInvalid")
        declaration = self._declaration()
        declaration["schemaVersion"] = 1.0
        self._check_declaration(declaration, "JsonInvalid")
        for kind in ("p01InvocationDataV1", "P01InvocationDataV2", "", True, None, []):
            with self.subTest(kind=kind):
                declaration = self._declaration()
                declaration["kind"] = kind
                self._check_declaration(declaration, "SchemaInvalid")

    def test_reader_binding_requires_exact_object_and_keys(self):
        for value in (None, [], "binding", True, 1):
            with self.subTest(value_type=type(value).__name__):
                declaration = self._declaration()
                declaration["readerBinding"] = value
                self._check_declaration(declaration, "ReaderBindingMismatch")
        for key in self._declaration()["readerBinding"]:
            with self.subTest(missing=key):
                declaration = self._declaration()
                del declaration["readerBinding"][key]
                self._check_declaration(declaration, "ReaderBindingMismatch")
        declaration = self._declaration()
        declaration["readerBinding"]["extension"] = None
        self._check_declaration(declaration, "ReaderBindingMismatch")

    def test_every_reader_digest_must_match_the_independent_fixed_binding(self):
        for key in self._declaration()["readerBinding"]:
            for value in ("0" * 64, "A" * 64, True, None, 1, []):
                with self.subTest(key=key, value_type=type(value).__name__):
                    declaration = self._declaration()
                    declaration["readerBinding"][key] = value
                    self._check_declaration(declaration, "ReaderBindingMismatch")

    def test_launch_requires_exact_object_and_keys(self):
        for value in (None, [], "launch", False, 1):
            with self.subTest(value_type=type(value).__name__):
                declaration = self._declaration()
                declaration["launch"] = value
                self._check_declaration(declaration, "LaunchMismatch")
        for key in self._declaration()["launch"]:
            with self.subTest(missing=key):
                declaration = self._declaration()
                del declaration["launch"][key]
                self._check_declaration(declaration, "LaunchMismatch")
        declaration = self._declaration()
        declaration["launch"]["extension"] = None
        self._check_declaration(declaration, "LaunchMismatch")

    def test_every_nonliteral_argv_position_is_exact(self):
        for index in (0, 1, 2, 3, 4, 6):
            with self.subTest(index=index):
                declaration = self._declaration()
                declaration["launch"]["argv"][index] += "-changed"
                self._check_declaration(declaration, "LaunchMismatch")

    def test_argv_container_length_types_and_order_are_exact(self):
        variants = [None, {}, "synthetic argv", [], self.fixture_argv[:-1]]
        variants.append(list(self.fixture_argv) + ["--extra"])
        swapped = list(self.fixture_argv)
        swapped[1], swapped[2] = swapped[2], swapped[1]
        variants.append(swapped)
        for index, argv in enumerate(variants):
            with self.subTest(case=index):
                declaration = self._declaration()
                declaration["launch"]["argv"] = argv
                self._check_declaration(declaration, "LaunchMismatch")
        for index in range(7):
            for value in (None, 0, False, [], {}):
                with self.subTest(index=index, value_type=type(value).__name__):
                    declaration = self._declaration()
                    declaration["launch"]["argv"][index] = value
                    self._check_declaration(declaration, "LaunchMismatch")

    def test_literal_newline_and_same_length_mutations_refuse(self):
        literal = self.fixture_argv[5]
        changed_first_character = ("X" if literal[0] != "X" else "Y") + literal[1:]
        variants = (literal + "\n", " " + literal, changed_first_character)
        self.assertEqual(
            len(changed_first_character.encode("utf-8")), len(literal.encode("utf-8"))
        )
        for index, value in enumerate(variants):
            with self.subTest(mutation=index):
                declaration = self._declaration()
                declaration["launch"]["argv"][5] = value
                self._check_declaration(declaration, "LaunchMismatch")

    def test_cwd_is_exact_without_normalization(self):
        for value in ("", ".", "//", "/tmp", "/./", None, False, 0, []):
            with self.subTest(value=value):
                declaration = self._declaration()
                declaration["launch"]["cwd"] = value
                self._check_declaration(declaration, "LaunchMismatch")

    def test_environment_requires_exact_replacement_map_keys(self):
        for value in (None, [], "LANG=C", False, {}):
            with self.subTest(value_type=type(value).__name__):
                declaration = self._declaration()
                declaration["launch"]["environment"] = value
                self._check_declaration(declaration, "LaunchMismatch")
        for key in ("LANG", "LC_ALL", "PATH"):
            with self.subTest(missing=key):
                declaration = self._declaration()
                del declaration["launch"]["environment"][key]
                self._check_declaration(declaration, "LaunchMismatch")
        declaration = self._declaration()
        declaration["launch"]["environment"]["HOME"] = "/synthetic"
        self._check_declaration(declaration, "LaunchMismatch")

    def test_every_environment_value_is_exact(self):
        for key in ("LANG", "LC_ALL", "PATH"):
            for value in ("", "C.UTF-8", None, True, 1, []):
                with self.subTest(key=key, value_type=type(value).__name__):
                    declaration = self._declaration()
                    declaration["launch"]["environment"][key] = value
                    self._check_declaration(declaration, "LaunchMismatch")

    def test_launch_mode_dispatch_and_shell_are_exact(self):
        variants = {
            "environmentMode": ("Merge", "replace", "", None, False),
            "dispatch": ("Shell", "directargv", "", None, False),
            "shell": (True, 0, 1, "false", None),
        }
        for key, values in variants.items():
            for value in values:
                with self.subTest(key=key, value=value):
                    declaration = self._declaration()
                    declaration["launch"][key] = value
                    self._check_declaration(declaration, "LaunchMismatch")

    def test_stdin_declaration_requires_exact_object_and_keys(self):
        for value in (None, [], "stdin", False, 1):
            with self.subTest(value_type=type(value).__name__):
                declaration = self._declaration()
                declaration["stdin"] = value
                self._check_declaration(declaration, "StdinBindingMismatch")
        for key in self._declaration()["stdin"]:
            with self.subTest(missing=key):
                declaration = self._declaration()
                del declaration["stdin"][key]
                self._check_declaration(declaration, "StdinBindingMismatch")
        declaration = self._declaration()
        declaration["stdin"]["extension"] = None
        self._check_declaration(declaration, "StdinBindingMismatch")

    def test_stdin_length_is_an_exact_integer_equal_to_supplied_byte_length(self):
        for value in (True, False, "3", 0, 2, 4, -1, None, [], {}):
            with self.subTest(value=value):
                declaration = self._declaration()
                declaration["stdin"]["byteLength"] = value
                self._check_declaration(declaration, "StdinBindingMismatch")
        declaration = self._declaration()
        declaration["stdin"]["byteLength"] = 3.0
        self._check_declaration(declaration, "JsonInvalid")

    def test_stdin_metadata_requires_exact_types_and_values(self):
        variants = {
            "sha256": ("", "0" * 64, SYNTHETIC_SHA256.upper(), None, True, 1, []),
            "encoding": ("utf-8", "UTF8", "", None, True),
            "delivery": ("Once", "OnceThenEOF", "", None, True),
            "private": (False, 1, 0, "true", None),
        }
        for key, values in variants.items():
            for value in values:
                with self.subTest(key=key, value_type=type(value).__name__):
                    declaration = self._declaration()
                    declaration["stdin"][key] = value
                    self._check_declaration(declaration, "StdinBindingMismatch")

    def test_external_expected_digest_cannot_be_overridden_by_embedded_pair(self):
        declaration = self._declaration()
        self._check_declaration(declaration, "StdinBindingMismatch", digest="0" * 64)
        declaration["stdin"]["sha256"] = "0" * 64
        self._check_declaration(declaration, "StdinBindingMismatch", digest="0" * 64)
        self._check_declaration(declaration, "StdinBindingMismatch")

    def test_digest_is_computed_from_actual_unmodified_separate_bytes(self):
        declaration = self._declaration()
        self._check_declaration(declaration, "StdinBindingMismatch", stdin=b"abd")
        declaration["stdin"]["byteLength"] = 4
        self._check_declaration(declaration, "StdinBindingMismatch", stdin=b"abc\n")
        declaration["stdin"]["byteLength"] = 5
        self._check_declaration(declaration, "StdinBindingMismatch", stdin=b"abc\r\n")

    def test_component_refusal_precedence(self):
        declaration = self._declaration()
        declaration["schemaVersion"] = 2
        declaration["readerBinding"]["sourceSha256"] = "0" * 64
        declaration["launch"]["cwd"] = "/synthetic"
        declaration["stdin"]["byteLength"] = 4
        declaration["callerRequirements"]["stdinEofRequired"] = False
        self._check_declaration(declaration, "SchemaInvalid")
        declaration["schemaVersion"] = 1
        self._check_declaration(declaration, "ReaderBindingMismatch")
        declaration["readerBinding"] = self._declaration()["readerBinding"]
        self._check_declaration(declaration, "LaunchMismatch")
        declaration["launch"] = self._declaration()["launch"]
        self._check_declaration(declaration, "StdinBindingMismatch")
        declaration["stdin"] = self._declaration()["stdin"]
        self._check_declaration(declaration, "CallerRequirementsMismatch")

    def test_caller_requirements_and_nested_objects_have_exact_types(self):
        for path, unused in _object_paths(_caller_contract()):
            for value in (None, [], "policy", True, 1):
                with self.subTest(path=path, value_type=type(value).__name__):
                    declaration = self._declaration()
                    _replace_at_path(
                        declaration, ("callerRequirements",) + path, value
                    )
                    self._check_declaration(declaration, "CallerRequirementsMismatch")

    def test_every_fixed_caller_policy_leaf_is_required_unchanged(self):
        for path, original in _leaf_paths(_caller_contract()):
            with self.subTest(path=path):
                if type(original) is bool:
                    changed = not original
                elif type(original) is int:
                    changed = original + 1
                else:
                    self.assertIs(type(original), str)
                    changed = original + "Changed"
                declaration = self._declaration()
                _replace_at_path(
                    declaration, ("callerRequirements",) + path, changed
                )
                self._check_declaration(declaration, "CallerRequirementsMismatch")

    def test_every_caller_boolean_rejects_integer_equivalents(self):
        for path, original in _leaf_paths(_caller_contract()):
            if type(original) is bool:
                with self.subTest(path=path):
                    declaration = self._declaration()
                    _replace_at_path(
                        declaration, ("callerRequirements",) + path, int(original)
                    )
                    self._check_declaration(declaration, "CallerRequirementsMismatch")

    def test_every_caller_integer_rejects_boolean_string_null_and_float(self):
        for path, original in _leaf_paths(_caller_contract()):
            if type(original) is int:
                for value, reason in (
                    (True, "CallerRequirementsMismatch"),
                    (str(original), "CallerRequirementsMismatch"),
                    (None, "CallerRequirementsMismatch"),
                    (float(original), "JsonInvalid"),
                ):
                    with self.subTest(path=path, value_type=type(value).__name__):
                        declaration = self._declaration()
                        _replace_at_path(
                            declaration, ("callerRequirements",) + path, value
                        )
                        self._check_declaration(declaration, reason)

    def test_every_caller_object_rejects_each_missing_key(self):
        for path, original in _object_paths(_caller_contract()):
            for key in original:
                with self.subTest(path=path, missing=key):
                    declaration = self._declaration()
                    target = _at_path(declaration["callerRequirements"], path)
                    del target[key]
                    self._check_declaration(declaration, "CallerRequirementsMismatch")

    def test_every_caller_object_rejects_unknown_keys(self):
        for path, unused in _object_paths(_caller_contract()):
            with self.subTest(path=path):
                declaration = self._declaration()
                target = _at_path(declaration["callerRequirements"], path)
                target["extension"] = None
                self._check_declaration(declaration, "CallerRequirementsMismatch")

    def test_caller_includes_array_is_order_sensitive_and_has_exact_members(self):
        original = _caller_contract()["limits"]["includes"]
        variants = (
            list(reversed(original)),
            original[:-1],
            original + ["extra"],
            original[:-1] + [original[0]],
            None,
            {},
            "spawn",
        )
        for index, value in enumerate(variants):
            with self.subTest(case=index):
                declaration = self._declaration()
                declaration["callerRequirements"]["limits"]["includes"] = value
                self._check_declaration(declaration, "CallerRequirementsMismatch")

    def test_tighter_declared_budgets_are_not_silently_accepted(self):
        paths = (
            ("stdinMaximumBytes",),
            ("limits", "totalProcessDeadlineSeconds"),
            ("limits", "cleanupAdditionalSeconds"),
            ("limits", "termGraceSeconds"),
            ("limits", "killReapDrainSeconds"),
            ("limits", "stdoutBytesMaximum"),
            ("limits", "stdoutOverflowProbeBytes"),
            ("limits", "stderrPrivateBytesMaximum"),
            ("limits", "stderrOverflowProbeBytes"),
            ("limits", "privateCallerReceiptAsciiBytesMaximum"),
        )
        for path in paths:
            with self.subTest(path=path):
                declaration = self._declaration()
                policy = declaration["callerRequirements"]
                original = _at_path(policy, path)
                _replace_at_path(policy, path, original - 1)
                self._check_declaration(declaration, "CallerRequirementsMismatch")

    def test_provider_adapter_status_is_permanently_unavailable(self):
        self._status()
        self._check_declaration(self._declaration())
        self._status()
        self._validate(b"{}", reason="SchemaInvalid")
        self._status()

    def test_status_does_not_depend_on_json_parsing_or_hashing(self):
        with mock.patch.object(json, "loads", side_effect=RuntimeError("synthetic")):
            with mock.patch.object(hashlib, "sha256", side_effect=RuntimeError("synthetic")):
                self._status()

    def test_success_and_refusal_envelopes_never_echo_input_or_digest(self):
        stdin = b"PRIVATE-SYNTHETIC-INPUT-SENTINEL\n"
        digest = "ab9e7a4fb5a5994863ea0dd6d65d233e1c8e130d6e5890e191a5e24d54dd8691"
        declaration = self._declaration(stdin, digest)
        success = self._check_declaration(declaration, stdin=stdin, digest=digest)
        declaration["stdin"]["sha256"] = "0" * 64
        refusal = self._check_declaration(
            declaration, "StdinBindingMismatch", stdin=stdin, digest=digest
        )
        for result in (success, refusal, self._status()):
            output = json.dumps(result, sort_keys=True)
            self.assertNotIn("PRIVATE-SYNTHETIC-INPUT-SENTINEL", output)
            self.assertNotIn(digest, output)
            self.assertNotIn("byteLength", output)
            self.assertNotIn("argv", output)
            self.assertIsNone(result["counts"])

    def test_unexpected_json_failure_returns_fixed_non_echoing_refusal(self):
        declaration = self._encode(self._declaration())
        failure = RuntimeError("SYNTHETIC-EXCEPTION-DETAIL-MUST-NOT-ECHO")
        failure.__cause__ = ValueError("SYNTHETIC-CAUSE-MUST-NOT-ECHO")
        with mock.patch.object(json, "loads", side_effect=failure):
            self._validate(declaration, reason="ComparisonFailure")

    def test_unexpected_hash_failure_returns_fixed_non_echoing_refusal(self):
        declaration = self._encode(self._declaration())
        with mock.patch.object(
            hashlib,
            "sha256",
            side_effect=RuntimeError("SYNTHETIC-HASH-DETAIL-MUST-NOT-ECHO"),
        ):
            self._validate(declaration, reason="ComparisonFailure")

    def test_other_base_exceptions_return_fixed_non_echoing_failure(self):
        declaration = self._encode(self._declaration())
        for exception_type in (GeneratorExit, BaseException):
            with self.subTest(exception_type=exception_type.__name__):
                with mock.patch.object(
                    json,
                    "loads",
                    side_effect=exception_type("SYNTHETIC-BASE-ERROR-MUST-NOT-ECHO"),
                ):
                    self._validate(declaration, reason="ComparisonFailure")

    def test_json_interrupts_return_fixed_non_echoing_refusal(self):
        declaration = self._encode(self._declaration())
        for exception_type in (KeyboardInterrupt, SystemExit):
            with self.subTest(exception_type=exception_type.__name__):
                with mock.patch.object(
                    json,
                    "loads",
                    side_effect=exception_type("SYNTHETIC-INTERRUPT-MUST-NOT-ECHO"),
                ):
                    self._validate(declaration, reason="ComparisonInterrupted")

    def test_hash_interrupts_return_fixed_non_echoing_refusal(self):
        declaration = self._encode(self._declaration())
        for exception_type in (KeyboardInterrupt, SystemExit):
            with self.subTest(exception_type=exception_type.__name__):
                with mock.patch.object(
                    hashlib,
                    "sha256",
                    side_effect=exception_type("SYNTHETIC-INTERRUPT-MUST-NOT-ECHO"),
                ):
                    self._validate(declaration, reason="ComparisonInterrupted")

    def test_mutating_a_returned_envelope_cannot_change_later_gate_results(self):
        declaration = self._encode(self._declaration())
        returned = (
            self._validate(declaration),
            self._validate(b"{}", reason="SchemaInvalid"),
            self._status(),
        )
        for result in returned:
            result["candidateBound"] = True
            result["runtimeAdmitted"] = True
            result["callerQualified"] = True
            result["readerInvocationAuthorized"] = True
            result["production"] = "SYNTHETIC-MUTATION"
            result["counts"] = {"synthetic": 1}
        self._validate(declaration)
        self._validate(b"{}", reason="SchemaInvalid")
        self._status()

    def test_supplied_arguments_are_not_mutated(self):
        declaration = self._declaration()
        original = copy.deepcopy(declaration)
        serialized = self._encode(declaration)
        saved_bytes = bytes(serialized)
        self._validate(serialized)
        self.assertEqual(serialized, saved_bytes)
        self.assertEqual(declaration, original)


if __name__ == "__main__":
    unittest.main()
