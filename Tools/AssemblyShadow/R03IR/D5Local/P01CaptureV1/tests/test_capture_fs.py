"""Focused POSIX filesystem tests; no subprocesses, network, Git, or macOS host writes."""

import errno
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest
from unittest import mock


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "source"))
import p01_capture_fs as fs


@unittest.skipUnless(fs._CAPABLE, "Required no-follow POSIX APIs are unavailable")
class CaptureFilesystemTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.base = Path(self.temporary.name).resolve()
        self.protected = self.base / "protected"
        self.output = self.base / "output"
        self.protected.mkdir()
        self.output.mkdir()
        self.sink = self.output / "evidence"

    def tearDown(self):
        self.temporary.cleanup()

    def observations(self, extra=None):
        paths = {"protected": str(self.protected), "evidenceSink": str(self.sink)}
        paths.update(extra or {})
        return fs.observe_paths(paths)

    def assertCode(self, code, function, *args, **kwargs):
        with self.assertRaises(fs.CaptureError) as caught:
            function(*args, **kwargs)
        self.assertEqual(caught.exception.code, code)
        json.dumps(caught.exception.as_dict())

    def test_canonical_spelling_is_accepted_without_resolution(self):
        self.assertEqual(fs.canonical_path(self.base), str(self.base))
        self.assertEqual(fs.canonical_path("/"), "/")
        for value in ("relative", str(self.base) + "/", str(self.base) + "/../x",
                      str(self.base) + "/./x", "//tmp/x", "/tmp//x", b"/tmp/x"):
            self.assertCode("noncanonical_path", fs.canonical_path, value)

    def test_symlink_ancestor_and_dangling_component_are_rejected(self):
        linked = self.base / "linked"
        linked.symlink_to(self.protected, target_is_directory=True)
        self.assertCode("symlink_component", fs.observe_paths, {"input": str(linked / "missing")})
        dangling = self.base / "dangling"
        dangling.symlink_to(self.base / "does-not-exist")
        self.assertCode("symlink_component", fs.observe_paths, {"input": str(dangling)})

    def test_missing_suffix_has_no_invented_endpoint_identity(self):
        future = self.base / "future" / "child" / "leaf"
        with fs.observe_paths({"future": str(future), "protected": str(self.protected)}) as observed:
            report = observed.describe("future")
            self.assertEqual(report["state"], "absent")
            self.assertIsNone(report["endpointIdentity"])
            self.assertEqual(report["existingPrefix"], str(self.base))
            self.assertEqual(report["missingSuffix"], ["future", "child", "leaf"])
            self.assertTrue(observed.require_separate("future", "protected")["separateAtObservation"])
            json.dumps(observed.report())
            (self.base / "future").mkdir()
            self.assertCode("absence_drift", observed.validate)

    def test_existing_required_and_closed_observations_refuse(self):
        self.assertCode("missing_path", fs.observe_paths, {"missing": str(self.sink)}, allow_missing=False)
        observed = self.observations()
        observed.close()
        observed.close()
        self.assertCode("closed_observation", observed.validate)

    def test_descriptor_space_and_child_lookup_absence_and_symlink(self):
        (self.output / "dangling").symlink_to("missing-target")
        with fs.observe_paths({"parent": str(self.output), "future": str(self.sink)}) as observed:
            space = observed.available_space("parent")
            self.assertGreaterEqual(space["availableBytes"], 0)
            self.assertEqual(space["availableBytes"], space["availableBlocks"] * space["blockBytes"])
            absent = observed.lookup_child("parent", "absent")
            self.assertEqual(absent["state"], "absent")
            self.assertIsNone(absent["endpointIdentity"])
            collision = observed.lookup_child("parent", "dangling")
            self.assertEqual(collision["state"], "collision")
            self.assertEqual(collision["endpointIdentity"]["kind"], "symlink")
            self.assertCode("directory_required", observed.available_space, "future")
            self.assertCode("directory_required", observed.lookup_child, "future", "child")
            self.output.rename(self.base / "old-output")
            self.output.mkdir()
            self.assertCode("path_drift", observed.available_space, "parent")
            self.assertCode("path_drift", observed.lookup_child, "parent", "absent")

    def test_hardlinked_endpoint_alias_and_ancestry_are_rejected(self):
        first = self.protected / "first"
        alias = self.output / "alias"
        first.write_bytes(b"data")
        os.link(first, alias)
        with fs.observe_paths({"first": str(first), "alias": str(alias)}) as observed:
            self.assertCode("paths_not_separate", observed.require_separate, "first", "alias")
        with fs.observe_paths({"parent": str(self.protected), "child": str(self.protected / "future")}) as observed:
            self.assertCode("paths_not_separate", observed.require_separate, "parent", "child")
            self.assertCode("paths_not_separate", observed.require_separate, "child", "parent")

    def test_physical_endpoint_to_opposite_ancestor_is_bidirectional(self):
        # No privileged bind mounts are needed: real descriptor identities are
        # used, while the proposed spellings are made non-overlapping solely to
        # exercise the physical check independently from the lexical check.
        nested = self.protected / "nested"
        nested.mkdir()
        with fs.observe_paths({"root": str(self.protected), "nested": str(nested)}) as observed:
            observed._get("root").path = str(self.base / "distinct-spelling")
            for left, right in (("root", "nested"), ("nested", "root")):
                with self.assertRaises(fs.CaptureError) as caught:
                    fs._separation(observed._get(left), observed._get(right))
                self.assertEqual(caught.exception.details["check"], "endpoint_against_opposite_ancestors")

    def test_missing_aliases_are_compared_relative_to_existing_ancestors(self):
        left = self.protected / "future"
        with fs.observe_paths({"left": str(left), "right": str(left)}) as observed:
            # Model two canonical proposed spellings that share the same held
            # physical parent. The endpoint itself still has no fake identity.
            observed._get("right").path = str(self.output / "future")
            with self.assertRaises(fs.CaptureError) as caught:
                fs._separation(observed._get("left"), observed._get("right"))
            self.assertEqual(caught.exception.details["check"], "matching_ancestor_relative_suffixes")

    def test_moved_and_rebound_parent_invalidates_held_observation(self):
        with self.observations() as observed:
            self.output.rename(self.base / "old-output")
            self.output.mkdir()
            self.assertCode("path_drift", observed.validate)
            self.assertCode(
                "path_drift", fs.write_archive, self.sink, {"index.json": b"{}"}, observed,
                protected_roles=["protected"],
            )
            self.assertFalse(self.sink.exists())
            self.assertFalse((self.base / "old-output" / "evidence").exists())

    def test_archive_success_preserves_original_absent_protected_anchors(self):
        future = self.base / "future-project" / "root"
        with self.observations({"futureRoot": str(future)}) as observed:
            result = fs.write_archive(
                self.sink, {"index.json": b"{}\n", "capture.bin": b"test"}, observed,
                protected_roles=["protected", "futureRoot"],
            )
            self.assertEqual(result["status"], "complete", result)
            self.assertEqual(result["reportedWrittenBytes"], 7)
            self.assertEqual(result["suppliedBytes"], 7)
            self.assertEqual(stat.S_IMODE(self.sink.stat().st_mode), 0o700)
            self.assertEqual((self.sink / "capture.bin").read_bytes(), b"test")
            self.assertEqual(stat.S_IMODE((self.sink / "capture.bin").stat().st_mode), 0o600)
            self.assertEqual((self.sink / "capture.bin").stat().st_nlink, 1)
            self.assertEqual(observed.describe("futureRoot")["state"], "absent")
            # Public observations retain their historical absence; only the
            # writer's exact expected-created sink receives an internal exception.
            self.assertCode("absence_drift", observed.validate)
            json.dumps(result)

    def test_dangling_sink_collision_refuses_before_mkdir(self):
        with self.observations() as observed:
            self.sink.symlink_to(self.output / "missing-target")
            with mock.patch.object(fs.os, "mkdir") as mkdir:
                self.assertCode(
                    "absence_drift", fs.write_archive, self.sink, {"index.json": b"{}"}, observed,
                    protected_roles=["protected"],
                )
                mkdir.assert_not_called()
            self.assertTrue(self.sink.is_symlink())

    def test_preflight_refusals_have_no_effects(self):
        with self.observations() as observed:
            cases = [
                ("invalid_archive_name", {"../escape": b"x"}, {}),
                ("invalid_archive_payload", {"index.json": bytearray(b"x")}, {}),
                ("archive_budget", {"index.json": b"1234"}, {"max_total_bytes": 3}),
            ]
            for code, payloads, options in cases:
                with mock.patch.object(fs.os, "mkdir") as mkdir:
                    self.assertCode(code, fs.write_archive, self.sink, payloads, observed,
                                    protected_roles=["protected"], **options)
                    mkdir.assert_not_called()
                self.assertFalse(self.sink.exists())
            too_large = b"x" * (fs.MAX_ARCHIVE_BYTES + 1)
            self.assertCode("archive_budget", fs.write_archive, self.sink,
                            {"index.json": too_large}, observed, protected_roles=["protected"],
                            max_total_bytes=fs.MAX_ARCHIVE_BYTES * 2)
            self.assertFalse(self.sink.exists())

    def test_parent_is_never_created_and_protected_ancestry_refuses(self):
        with fs.observe_paths({"protected": str(self.protected)}) as observed:
            missing_parent_sink = self.base / "new-parent" / "evidence"
            self.assertCode("sink_parent_missing", fs.write_archive, missing_parent_sink,
                            {"index.json": b"{}"}, observed, protected_roles=["protected"])
            self.assertFalse(missing_parent_sink.parent.exists())
            self.assertCode("paths_not_separate", fs.write_archive, self.protected / "evidence",
                            {"index.json": b"{}"}, observed, protected_roles=["protected"])
            self.assertFalse((self.protected / "evidence").exists())

    def test_protected_root_rebinding_after_mkdir_preserves_empty_sink(self):
        real_mkdir = os.mkdir

        def moving_mkdir(path, mode=0o777, *, dir_fd=None):
            result = real_mkdir(path, mode=mode, dir_fd=dir_fd)
            if path == "evidence":
                self.protected.rename(self.base / "old-protected")
                real_mkdir(self.protected)
            return result

        with self.observations() as observed, mock.patch.object(fs.os, "mkdir", side_effect=moving_mkdir):
            result = fs.write_archive(self.sink, {"index.json": b"{}"}, observed, protected_roles=["protected"])
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["error"]["code"], "path_drift")
        self.assertTrue(result["mkdirSucceeded"])
        self.assertEqual(list(self.sink.iterdir()), [])

    def test_parent_rebinding_after_mkdir_is_detected_without_cleanup(self):
        real_mkdir = os.mkdir

        def moving_mkdir(path, mode=0o777, *, dir_fd=None):
            result = real_mkdir(path, mode=mode, dir_fd=dir_fd)
            if path == "evidence":
                self.output.rename(self.base / "old-output")
                real_mkdir(self.output)
            return result

        with self.observations() as observed, mock.patch.object(fs.os, "mkdir", side_effect=moving_mkdir):
            result = fs.write_archive(self.sink, {"index.json": b"{}"}, observed, protected_roles=["protected"])
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["error"]["code"], "path_drift")
        self.assertFalse(self.sink.exists())
        old_sink = self.base / "old-output" / "evidence"
        self.assertTrue(old_sink.is_dir())
        self.assertEqual(list(old_sink.iterdir()), [])

    def test_missing_protected_leaf_appearance_after_mkdir_refuses(self):
        future = self.base / "future-protected"
        real_mkdir = os.mkdir

        def changing_mkdir(path, mode=0o777, *, dir_fd=None):
            result = real_mkdir(path, mode=mode, dir_fd=dir_fd)
            if path == "evidence":
                real_mkdir(future)
            return result

        with self.observations({"future": str(future)}) as observed:
            with mock.patch.object(fs.os, "mkdir", side_effect=changing_mkdir):
                result = fs.write_archive(self.sink, {"index.json": b"{}"}, observed,
                                          protected_roles=["protected", "future"])
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["error"]["code"], "absence_drift")
        self.assertEqual(list(self.sink.iterdir()), [])

    def test_exclusive_file_collision_is_preserved_and_not_retried(self):
        real_open = os.open
        injected = []

        def colliding_open(path, flags, mode=0o777, *, dir_fd=None):
            if path == "second.bin" and flags & os.O_CREAT:
                injected.append(path)
                descriptor = real_open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=dir_fd)
                os.write(descriptor, b"existing-collision")
                os.close(descriptor)
            return real_open(path, flags, mode, dir_fd=dir_fd)

        with self.observations() as observed, mock.patch.object(fs.os, "open", side_effect=colliding_open):
            result = fs.write_archive(self.sink, {"first.bin": b"first", "second.bin": b"second"},
                                      observed, protected_roles=["protected"])
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["error"]["stage"], "open_file")
        self.assertEqual(result["error"]["details"]["errno"], errno.EEXIST)
        self.assertEqual(injected, ["second.bin"])
        self.assertEqual((self.sink / "first.bin").read_bytes(), b"first")
        self.assertEqual((self.sink / "second.bin").read_bytes(), b"existing-collision")
        self.assertFalse(result["files"][1]["openSucceeded"])
        self.assertTrue(result["files"][1]["namedEntryAtReturn"]["exists"])

    def test_partial_write_failure_preserves_exact_observed_bytes(self):
        real_write = os.write
        writes = []

        def failing_write(fd, block):
            writes.append(len(block))
            if len(writes) == 1:
                return real_write(fd, block[:3])
            raise OSError(errno.ENOSPC, "private exception text must not leak")

        with self.observations() as observed:
            with mock.patch.object(fs.os, "write", side_effect=failing_write):
                result = fs.write_archive(self.sink, {"capture.bin": b"abcdefgh"}, observed,
                                          protected_roles=["protected"])
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["reportedWrittenBytes"], 3)
        self.assertEqual(result["files"][0]["lastObservedFile"]["sizeBytes"], 3)
        self.assertEqual((self.sink / "capture.bin").read_bytes(), b"abc")
        self.assertEqual(len(writes), 2)
        self.assertNotIn("private exception text", json.dumps(result))
        self.assertTrue(result["objectsPreserved"])

    def test_replacement_of_completed_file_stops_later_writes(self):
        real_open = os.open

        def replacing_open(path, flags, mode=0o777, *, dir_fd=None):
            fd = real_open(path, flags, mode, dir_fd=dir_fd)
            if path == "second.bin" and flags & os.O_CREAT:
                (self.sink / "first.bin").rename(self.base / "moved-first.bin")
                (self.sink / "first.bin").write_bytes(b"rogue")
                (self.sink / "first.bin").chmod(0o600)
            return fd

        with self.observations() as observed, mock.patch.object(fs.os, "open", side_effect=replacing_open):
            result = fs.write_archive(self.sink, {"first.bin": b"first", "second.bin": b"second"},
                                      observed, protected_roles=["protected"])
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["error"]["code"], "archive_file_drift")
        self.assertEqual((self.sink / "second.bin").read_bytes(), b"")
        self.assertEqual((self.base / "moved-first.bin").read_bytes(), b"first")
        self.assertEqual((self.sink / "first.bin").read_bytes(), b"rogue")

    def test_unexpected_sink_entry_is_preserved_and_refused(self):
        real_mkdir = os.mkdir

        def contaminating_mkdir(path, mode=0o777, *, dir_fd=None):
            result = real_mkdir(path, mode=mode, dir_fd=dir_fd)
            if path == "evidence":
                (self.sink / "unexpected").write_bytes(b"preserve")
            return result

        with self.observations() as observed, mock.patch.object(fs.os, "mkdir", side_effect=contaminating_mkdir):
            result = fs.write_archive(self.sink, {"index.json": b"{}"}, observed, protected_roles=["protected"])
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["error"]["code"], "archive_entries_drift")
        self.assertEqual((self.sink / "unexpected").read_bytes(), b"preserve")
        self.assertFalse((self.sink / "index.json").exists())

    def test_mkdir_error_reports_attempt_and_possible_effects(self):
        real_mkdir = os.mkdir

        def create_then_raise(path, mode=0o777, *, dir_fd=None):
            real_mkdir(path, mode=mode, dir_fd=dir_fd)
            raise OSError(errno.EIO, "simulated ambiguous failure")

        with self.observations() as observed, mock.patch.object(fs.os, "mkdir", side_effect=create_then_raise):
            result = fs.write_archive(self.sink, {"index.json": b"{}"}, observed, protected_roles=["protected"])
        self.assertEqual(result["status"], "partial")
        self.assertTrue(result["mkdirAttempted"])
        self.assertFalse(result["mkdirSucceeded"])
        self.assertTrue(result["effectsMayHaveOccurred"])
        self.assertTrue(result["heldParentSinkEntryAtReturn"]["exists"])
        self.assertTrue(self.sink.exists())

    def test_rebinding_between_write_chunks_stops_further_writes(self):
        real_write = os.write
        calls = []

        def moving_write(fd, block):
            count = real_write(fd, block)
            calls.append(count)
            self.protected.rename(self.base / "old-protected")
            self.protected.mkdir()
            return count

        with self.observations() as observed, mock.patch.object(fs.os, "write", side_effect=moving_write):
            result = fs.write_archive(self.sink, {"large.bin": b"x" * (fs.READ_CHUNK_BYTES + 1)},
                                      observed, protected_roles=["protected"])
        self.assertEqual(result["status"], "partial")
        self.assertEqual(calls, [fs.READ_CHUNK_BYTES])
        self.assertEqual((self.sink / "large.bin").stat().st_size, fs.READ_CHUNK_BYTES)
        self.assertEqual(result["error"]["code"], "path_drift")

    def test_read_is_bounded_regular_single_link_and_no_follow(self):
        path = self.protected / "input.bin"
        path.write_bytes(b"abc")
        self.assertEqual(fs.read_file(path, 3), b"abc")
        self.assertCode("read_limit", fs.read_file, path, 2)
        self.assertCode("unsafe_read_target", fs.read_file, self.protected, 100)
        linked = self.output / "hardlink"
        os.link(path, linked)
        self.assertCode("unsafe_read_target", fs.read_file, path, 3)
        symlink = self.output / "symlink"
        symlink.symlink_to(path)
        self.assertCode("symlink_component", fs.read_file, symlink, 3)

    def test_read_detects_mutation_and_named_replacement(self):
        path = self.protected / "input.bin"
        path.write_bytes(b"abcdef")
        real_read = os.read

        def mutating_read(fd, size):
            value = real_read(fd, size)
            path.write_bytes(b"changed-length")
            return value

        with mock.patch.object(fs.os, "read", side_effect=mutating_read):
            self.assertCode("file_drift", fs.read_file, path, 100)

        def replacing_read(fd, size):
            value = real_read(fd, size)
            path.rename(self.protected / "old-input.bin")
            path.write_bytes(b"replacement")
            return value

        with mock.patch.object(fs.os, "read", side_effect=replacing_read):
            self.assertCode("path_drift", fs.read_file, path, 100)

    def test_hash_streams_in_64k_chunks_and_requires_executable_mode(self):
        path = self.protected / "program"
        path.write_bytes(b"")
        path.chmod(0o700)
        self.assertCode("empty_executable", fs.hash_executable, path)
        contents = b"a" * (fs.READ_CHUNK_BYTES * 2 + 7)
        path.write_bytes(contents)
        path.chmod(0o600)
        self.assertCode("not_executable", fs.hash_executable, path)
        path.chmod(0o700)
        real_read = os.read
        requested = []

        def recording_read(fd, size):
            requested.append(size)
            return real_read(fd, size)

        with mock.patch.object(fs.os, "read", side_effect=recording_read):
            result = fs.hash_executable(path)
        self.assertEqual(requested, [fs.READ_CHUNK_BYTES, fs.READ_CHUNK_BYTES, 7])
        self.assertEqual(result["sha256"], hashlib.sha256(contents).hexdigest())
        self.assertEqual(result["sizeBytes"], len(contents))
        json.dumps(result)

    def test_hash_hard_cap_is_checked_before_reading_sparse_file(self):
        path = self.protected / "huge-program"
        with path.open("wb") as handle:
            handle.truncate(fs.MAX_EXECUTABLE_BYTES + 1)
        path.chmod(0o700)
        with mock.patch.object(fs.os, "read") as read:
            self.assertCode("read_limit", fs.hash_executable, path)
            read.assert_not_called()
        self.assertCode("invalid_read_limit", fs.hash_executable, path,
                        maximum_bytes=fs.MAX_EXECUTABLE_BYTES + 1)

    def test_between_read_deadline_and_invalid_timeouts(self):
        path = self.protected / "program"
        path.write_bytes(b"abc")
        path.chmod(0o700)
        for timeout in (0, -1, 121, float("inf"), float("nan")):
            self.assertCode("invalid_deadline", fs.hash_executable, path, timeout_seconds=timeout)
        with mock.patch.object(fs.time, "monotonic", side_effect=[0, 0, 0, 121]):
            self.assertCode("read_timeout", fs.hash_executable, path)


if __name__ == "__main__":
    unittest.main()
