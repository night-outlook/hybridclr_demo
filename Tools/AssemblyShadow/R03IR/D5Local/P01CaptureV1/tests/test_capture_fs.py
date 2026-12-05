"""Focused POSIX filesystem tests; no subprocesses, network, Git, or macOS host writes."""

from contextlib import contextmanager
import errno
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
from types import SimpleNamespace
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

    @contextmanager
    def system_entrypoints(self, contents=b"temporary system-entrypoint fixture"):
        """Substitute a temporary root only in these tests, with real hardlinks.

        Both logical /usr/bin paths still traverse real descriptors and named
        entries with no-follow checks. Root ownership is modeled in stat views
        so the suite also runs unprivileged; no installed tool is opened or
        changed, and production has no path-map or ownership override.
        """
        root = Path(tempfile.mkdtemp(prefix="entrypoints-", dir=self.base))
        binary_dir = root / "usr" / "bin"
        binary_dir.mkdir(parents=True)
        python = binary_dir / "python3"
        git = binary_dir / "git"
        python.write_bytes(contents)
        python.chmod(0o755)
        os.link(python, git)
        original = python.stat()
        fixture = SimpleNamespace(
            root=root, binary_dir=binary_dir, python=python, git=git,
            original=original, metadata={}, named_metadata={}, descriptor_metadata={},
        )
        real_open, real_stat, real_fstat = os.open, os.stat, os.fstat

        def stat_view(value, extra):
            if (value.st_dev, value.st_ino) != (original.st_dev, original.st_ino):
                return value
            fields = {name: getattr(value, name) for name in dir(value) if name.startswith("st_")}
            fields.update(st_uid=0)
            fields.update(fixture.metadata)
            fields.update(extra)
            return SimpleNamespace(**fields)

        def mapped_open(path, flags, mode=0o777, *, dir_fd=None):
            return real_open(root if path == "/" else path, flags, mode, dir_fd=dir_fd)

        def mapped_stat(path, *, dir_fd=None, follow_symlinks=True):
            value = real_stat(root if path == "/" else path,
                              dir_fd=dir_fd, follow_symlinks=follow_symlinks)
            return stat_view(value, fixture.named_metadata)

        def mapped_fstat(fd):
            return stat_view(real_fstat(fd), fixture.descriptor_metadata)

        with mock.patch.object(fs.os, "open", side_effect=mapped_open), \
                mock.patch.object(fs.os, "stat", side_effect=mapped_stat), \
                mock.patch.object(fs.os, "fstat", side_effect=mapped_fstat):
            yield fixture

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
        self.assertEqual(result["linkPolicy"], "single_link")
        self.assertEqual(result["identity"]["uid"], path.stat().st_uid)
        self.assertEqual(result["identity"]["gid"], path.stat().st_gid)
        json.dumps(result)

    def test_system_entrypoints_accept_shared_inode_and_keep_distinct_roles_and_paths(self):
        contents = b"a" * (fs.READ_CHUNK_BYTES * 2 + 7)
        real_read = os.read
        requested = []

        def recording_read(fd, size):
            requested.append(size)
            return real_read(fd, size)

        with self.system_entrypoints(contents) as fixture:
            self.assertGreater(fixture.original.st_nlink, 1)
            reports = []
            for role, path in (("python_launcher", "/usr/bin/python3"), ("system_git", "/usr/bin/git")):
                with self.subTest(role=role):
                    self.assertCode("unsafe_read_target", fs.read_file, path, len(contents))
                    self.assertCode("unsafe_read_target", fs.hash_executable, path)
                    with mock.patch.object(fs.os, "read", side_effect=recording_read):
                        report = fs.hash_system_entrypoint(path, role)
                    self.assertEqual(report["role"], role)
                    self.assertEqual(report["path"], path)
                    self.assertEqual(report["linkPolicy"], "stable_positive_system_entrypoint")
                    self.assertEqual(report["identity"]["links"], fixture.original.st_nlink)
                    self.assertEqual(report["identity"]["uid"], 0)
                    self.assertEqual(report["identity"]["gid"], fixture.original.st_gid)
                    self.assertEqual(report["identity"]["mode"], 0o755)
                    self.assertEqual(report["sha256"], hashlib.sha256(contents).hexdigest())
                    self.assertEqual(report["sizeBytes"], len(contents))
                    self.assertTrue(report["beforeAfterChecksPassed"])
                    json.dumps(report)
                    reports.append(report)
            self.assertEqual(reports[0]["identity"], reports[1]["identity"])
        self.assertEqual(requested, [fs.READ_CHUNK_BYTES, fs.READ_CHUNK_BYTES, 7] * 2)

    def test_system_entrypoint_role_and_exact_canonical_path_are_required_before_observation(self):
        cases = (
            ("/usr/bin/python3", "system_git"), ("/usr/bin/git", "python_launcher"),
            ("/usr/bin/python3", "other"), ("/usr/bin/git", "git"),
            ("/usr/bin/python", "python_launcher"), ("/usr/local/bin/git", "system_git"),
            (str(self.protected / "python3"), "python_launcher"),
            ("/usr/bin/python3", None), ("/usr/bin/git", []),
        )
        with mock.patch.object(fs, "observe_paths") as observe:
            for path, role in cases:
                with self.subTest(path=path, role=role):
                    self.assertCode("invalid_system_entrypoint", fs.hash_system_entrypoint, path, role)
            for path in ("usr/bin/python3", "/usr/bin/./python3", "/usr/bin/python3/", "//usr/bin/git"):
                self.assertCode("noncanonical_path", fs.hash_system_entrypoint, path, "python_launcher")
            observe.assert_not_called()

    def test_system_entrypoint_rejects_endpoint_and_ancestor_symlinks(self):
        for position in ("endpoint", "ancestor"):
            with self.subTest(position=position), self.system_entrypoints() as fixture:
                if position == "endpoint":
                    fixture.python.unlink()
                    fixture.python.symlink_to(fixture.git)
                else:
                    moved = fixture.binary_dir.with_name("old-bin")
                    fixture.binary_dir.rename(moved)
                    fixture.binary_dir.symlink_to(moved, target_is_directory=True)
                self.assertCode("symlink_component", fs.hash_system_entrypoint,
                                "/usr/bin/python3", "python_launcher")

    def test_system_entrypoint_rejects_nonroot_writable_and_nonpositive_links(self):
        cases = (
            {"st_uid": 1}, {"st_mode": stat.S_IFREG | 0o775},
            {"st_mode": stat.S_IFREG | 0o757}, {"st_nlink": 0}, {"st_nlink": -1},
        )
        with self.system_entrypoints() as fixture:
            for metadata in cases:
                with self.subTest(metadata=metadata):
                    fixture.metadata.clear()
                    fixture.metadata.update(metadata)
                    with mock.patch.object(fs.os, "read") as read:
                        self.assertCode("unsafe_system_entrypoint", fs.hash_system_entrypoint,
                                        "/usr/bin/python3", "python_launcher")
                        read.assert_not_called()

    def test_system_entrypoint_requires_regular_nonempty_executable(self):
        with self.system_entrypoints() as fixture:
            fixture.python.write_bytes(b"")
            self.assertCode("empty_executable", fs.hash_system_entrypoint,
                            "/usr/bin/python3", "python_launcher")
            fixture.python.write_bytes(b"fixture")
            fixture.python.chmod(0o644)
            self.assertCode("not_executable", fs.hash_system_entrypoint,
                            "/usr/bin/python3", "python_launcher")
            fixture.python.unlink()
            fixture.python.mkdir()
            self.assertCode("unsafe_system_entrypoint", fs.hash_system_entrypoint,
                            "/usr/bin/python3", "python_launcher")

    def test_system_entrypoint_rejects_real_link_count_drift_during_read(self):
        real_read = os.read
        for operation in ("add", "remove"):
            with self.subTest(operation=operation), self.system_entrypoints() as fixture:
                def changing_read(fd, size):
                    block = real_read(fd, size)
                    if operation == "add":
                        os.link(fixture.python, fixture.binary_dir / "extra-hardlink")
                    else:
                        fixture.git.unlink()
                    return block

                with mock.patch.object(fs.os, "read", side_effect=changing_read):
                    self.assertCode("file_drift", fs.hash_system_entrypoint,
                                    "/usr/bin/python3", "python_launcher")

    def test_system_entrypoint_rejects_link_drift_after_open_before_read(self):
        with self.system_entrypoints() as fixture:
            real_observe = fs.observe_paths

            def changing_observe(*args, **kwargs):
                observations = real_observe(*args, **kwargs)
                os.link(fixture.python, fixture.binary_dir / "extra-hardlink")
                return observations

            with mock.patch.object(fs, "observe_paths", side_effect=changing_observe), \
                    mock.patch.object(fs.os, "read") as read:
                self.assertCode("file_drift", fs.hash_system_entrypoint,
                                "/usr/bin/python3", "python_launcher")
                read.assert_not_called()

    def test_system_entrypoint_rejects_descriptor_and_named_metadata_drift(self):
        real_read = os.read
        for view in ("descriptor_metadata", "named_metadata"):
            for field in ("st_uid", "st_gid", "st_nlink", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns"):
                with self.subTest(view=view, field=field), self.system_entrypoints() as fixture:
                    baseline = fixture.python.stat()

                    def changing_read(fd, size):
                        block = real_read(fd, size)
                        getattr(fixture, view)[field] = getattr(baseline, field) + 1
                        return block

                    with mock.patch.object(fs.os, "read", side_effect=changing_read):
                        self.assertCode("file_drift", fs.hash_system_entrypoint,
                                        "/usr/bin/python3", "python_launcher")

    def test_system_entrypoint_rejects_named_and_ancestor_rebinding(self):
        real_read = os.read
        for position in ("endpoint", "ancestor"):
            with self.subTest(position=position), self.system_entrypoints() as fixture:
                def replacing_read(fd, size):
                    block = real_read(fd, size)
                    if position == "endpoint":
                        fixture.python.rename(fixture.binary_dir / "old-python3")
                        fixture.python.write_bytes(b"replacement")
                    else:
                        fixture.binary_dir.rename(fixture.binary_dir.with_name("old-bin"))
                        fixture.binary_dir.mkdir()
                    return block

                with mock.patch.object(fs.os, "read", side_effect=replacing_read):
                    self.assertCode("path_drift", fs.hash_system_entrypoint,
                                    "/usr/bin/python3", "python_launcher")

    def test_system_entrypoint_retains_digest_cap_and_between_read_deadline(self):
        with self.system_entrypoints(b"abc") as fixture:
            with mock.patch.object(fs.os, "read") as read:
                self.assertCode("read_limit", fs.hash_system_entrypoint,
                                "/usr/bin/python3", "python_launcher", maximum_bytes=2)
                self.assertCode("invalid_read_limit", fs.hash_system_entrypoint,
                                "/usr/bin/python3", "python_launcher",
                                maximum_bytes=fs.MAX_EXECUTABLE_BYTES + 1)
                with fixture.python.open("wb") as handle:
                    handle.truncate(fs.MAX_EXECUTABLE_BYTES + 1)
                self.assertCode("read_limit", fs.hash_system_entrypoint,
                                "/usr/bin/python3", "python_launcher")
                read.assert_not_called()
            fixture.python.write_bytes(b"abc")
            for timeout in (0, -1, 121, float("inf"), float("nan")):
                self.assertCode("invalid_deadline", fs.hash_system_entrypoint,
                                "/usr/bin/python3", "python_launcher", timeout_seconds=timeout)
            with mock.patch.object(fs.time, "monotonic", side_effect=[0, 0, 0, 121]):
                self.assertCode("read_timeout", fs.hash_system_entrypoint,
                                "/usr/bin/python3", "python_launcher")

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
