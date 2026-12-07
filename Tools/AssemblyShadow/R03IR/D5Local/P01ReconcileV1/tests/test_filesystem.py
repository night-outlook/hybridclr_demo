"""Regression checks for bounded archive reads; fixtures live only in temp roots."""
import errno
import json
import os
import stat
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

from support import load_parts


SUBJECT = load_parts("filesystem")
REAL_OPEN = os.open
REAL_READ = os.read
REAL_STAT = os.stat
REAL_FSTAT = os.fstat
REAL_CLOSE = os.close


class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def changed_stat(value, **changes):
    fields = {
        name: getattr(value, name)
        for name in (
            "st_dev", "st_ino", "st_mode", "st_uid", "st_gid", "st_nlink",
            "st_size", "st_mtime_ns", "st_ctime_ns",
        )
    }
    fields.update(changes)
    return types.SimpleNamespace(**fields)


@unittest.skipUnless(SUBJECT.fs_CAPABLE, "requires POSIX no-follow and dir_fd APIs")
class FileSetReaderTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="p01-reconcile-fs-")
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(os.path.realpath(self.temporary.name))
        self.parent = self.base / "ordinary-parent"
        self.parent.mkdir(mode=0o755)
        self.parent.chmod(0o755)
        self.root = self.parent / "archive"
        self.root.mkdir(mode=0o700)
        self.root.chmod(0o700)
        self.data = {}
        for name in SUBJECT.fs_NAMES:
            self.write(name, json.dumps({"record": name}).encode("ascii") + b"\n")

    def write(self, name, raw):
        path = self.root / name
        path.write_bytes(raw)
        path.chmod(0o600)
        self.data[name] = raw

    def reader(self, total_limit=1048576, clock=None):
        kwargs = {} if clock is None else {"clock": clock}
        result = SUBJECT.FileSetReader(str(self.root), os.getuid(), total_limit, **kwargs)
        self.addCleanup(result.close)
        return result

    def assert_error(self, code, operation):
        with self.assertRaises(SUBJECT.ReconcileError) as caught:
            operation()
        self.assertEqual(caught.exception.code, code)
        self.assertEqual(str(caught.exception), code)
        return caught.exception

    def assert_closed(self, descriptors):
        for fd in descriptors:
            with self.subTest(fd=fd):
                with self.assertRaises(OSError):
                    REAL_FSTAT(fd)

    def track_open(self, descriptors):
        def observed(*args, **kwargs):
            fd = REAL_OPEN(*args, **kwargs)
            descriptors.append(fd)
            return fd
        return observed

    def test_all_six_records_are_exact_and_held_until_context_exit(self):
        descriptors = []
        with mock.patch.object(SUBJECT.os, "open", side_effect=self.track_open(descriptors)):
            with self.reader() as reader:
                for name in sorted(SUBJECT.fs_NAMES):
                    self.assertEqual(reader.read(name, len(self.data[name])), self.data[name])
                self.assertEqual(reader._acquired_bytes, sum(map(len, self.data.values())))
                self.assertEqual(len(reader._files), 6)
                self.assertGreater(len(descriptors), 6)
                for fd in descriptors:
                    REAL_FSTAT(fd)
                reader.validate()
        self.assert_closed(descriptors)

    def test_ordinary_ancestor_modes_are_allowed(self):
        self.parent.chmod(0o1777)
        with self.reader() as reader:
            self.assertEqual(reader.read("READ_OUTCOMES.json", 1024), self.data["READ_OUTCOMES.json"])

    def test_fixed_allowlist_rejects_every_dynamic_spelling(self):
        invalid = (
            "SUMMARY.md", "streams/stdout.bin", "../READ_OUTCOMES.json", ".", "",
            str(self.root / "READ_OUTCOMES.json"), "READ_OUTCOMES.json/", "HOST_METADATA.json\0",
            b"READ_OUTCOMES.json", None,
        )
        for name in invalid:
            with self.subTest(name=name):
                reader = self.reader()
                descriptors = list(reader._fds)
                with mock.patch.object(SUBJECT.os, "read") as read, mock.patch.object(SUBJECT.os, "open") as opened:
                    self.assert_error("ReaderInvalidName", lambda: reader.read(name, 1024))
                    read.assert_not_called()
                    opened.assert_not_called()
                self.assert_closed(descriptors)

    def test_no_directory_listing_writes_or_record_supplied_path_opens(self):
        self.write("ORIGINALS_INDEX.json", b'{"path":"/untrusted/secret/input"}')
        forbidden = ("listdir", "scandir", "walk", "write", "chmod", "mkdir", "unlink", "rename", "replace")
        with mock.patch.multiple(SUBJECT.os, **{name: mock.DEFAULT for name in forbidden}) as mocks:
            with self.reader() as reader:
                value = SUBJECT.strict_json(reader.read("ORIGINALS_INDEX.json", 65536))
                self.assertEqual(value, {"path": "/untrusted/secret/input"})
            for method in mocks.values():
                method.assert_not_called()

    def test_invalid_roots_fail_without_opening(self):
        invalid = (
            "relative/archive", str(self.root) + "/", str(self.root) + "/.",
            str(self.root) + "/../archive", "/" + str(self.root), str(self.root) + "\0",
            str(self.root).encode("utf-8"),
        )
        for root in invalid:
            with self.subTest(root=root), mock.patch.object(SUBJECT.os, "open") as opened:
                self.assert_error("ReaderInvalidRoot", lambda: SUBJECT.FileSetReader(root, os.getuid(), 1024))
                opened.assert_not_called()

    def test_required_capabilities_have_no_fallback(self):
        with mock.patch.object(SUBJECT, "fs_CAPABLE", False), mock.patch.object(SUBJECT.os, "open") as opened:
            self.assert_error("ReaderUnsupportedFilesystem", lambda: self.reader())
            opened.assert_not_called()

    def test_private_root_requires_exact_mode_and_expected_owner(self):
        for mode in (0o755, 0o701, 0o1700):
            with self.subTest(mode=mode):
                self.root.chmod(mode)
                self.assert_error("ReaderUnsafeDirectory", lambda: self.reader())
        self.root.chmod(0o700)
        self.assert_error(
            "ReaderUnsafeDirectory",
            lambda: SUBJECT.FileSetReader(str(self.root), os.getuid() + 1, 1024),
        )

    def test_non_directory_and_symlink_ancestors_are_refused(self):
        alias = self.base / "alias"
        alias.symlink_to(self.parent, target_is_directory=True)
        ordinary_file = self.base / "ordinary-file"
        ordinary_file.write_bytes(b"x")
        for root in (alias / "archive", ordinary_file / "archive"):
            with self.subTest(root=root):
                self.assert_error(
                    "ReaderUnsafeDirectory",
                    lambda: SUBJECT.FileSetReader(str(root), os.getuid(), 1024),
                )

    def test_symlink_endpoint_and_directory_endpoint_are_refused_without_reading(self):
        path = self.root / "READ_OUTCOMES.json"
        path.unlink()
        path.symlink_to(self.root / "HOST_METADATA.json")
        with mock.patch.object(SUBJECT.os, "read") as read:
            self.assert_error("ReaderUnsafeFile", lambda: self.reader().read(path.name, 1024))
            read.assert_not_called()
        path.unlink()
        path.mkdir(mode=0o700)
        with mock.patch.object(SUBJECT.os, "read") as read:
            self.assert_error("ReaderUnsafeFile", lambda: self.reader().read(path.name, 1024))
            read.assert_not_called()

    def test_fifo_endpoint_is_refused_before_open_or_read(self):
        path = self.root / "READ_OUTCOMES.json"
        path.unlink()
        os.mkfifo(path, 0o600)
        reader = self.reader()
        with mock.patch.object(SUBJECT.os, "read") as read, mock.patch.object(SUBJECT.os, "open") as opened:
            self.assert_error("ReaderUnsafeFile", lambda: reader.read(path.name, 1024))
            read.assert_not_called()
            opened.assert_not_called()

    def test_fifo_swap_at_open_uses_nonblocking_nofollow_and_never_reads(self):
        path = self.root / "READ_OUTCOMES.json"
        reader = self.reader()
        descriptors = list(reader._fds)

        def swapped(name, flags, **kwargs):
            self.assertEqual(name, path.name)
            self.assertTrue(flags & os.O_NONBLOCK)
            self.assertTrue(flags & os.O_NOFOLLOW)
            path.unlink()
            os.mkfifo(path, 0o600)
            fd = REAL_OPEN(name, flags, **kwargs)
            descriptors.append(fd)
            return fd

        with mock.patch.object(SUBJECT.os, "open", side_effect=swapped), mock.patch.object(SUBJECT.os, "read") as read:
            self.assert_error("ReaderUnsafeFile", lambda: reader.read(path.name, 1024))
            read.assert_not_called()
        self.assert_closed(descriptors)

    def test_file_permissions_and_single_link_policy_are_exact(self):
        path = self.root / "READ_OUTCOMES.json"
        for mode in (0o640, 0o400, 0o1600, 0o660):
            with self.subTest(mode=mode):
                path.chmod(mode)
                with mock.patch.object(SUBJECT.os, "read") as read:
                    self.assert_error("ReaderUnsafeFile", lambda: self.reader().read(path.name, 1024))
                    read.assert_not_called()
        path.chmod(0o600)
        os.link(path, self.base / "second-name")
        with mock.patch.object(SUBJECT.os, "read") as read:
            self.assert_error("ReaderUnsafeFile", lambda: self.reader().read(path.name, 1024))
            read.assert_not_called()

    def test_file_owner_is_checked_independently_of_root_owner(self):
        def wrong_owner(name, *args, **kwargs):
            observed = REAL_STAT(name, *args, **kwargs)
            if name == "READ_OUTCOMES.json":
                return changed_stat(observed, st_uid=os.getuid() + 1)
            return observed

        reader = self.reader()
        with mock.patch.object(SUBJECT.os, "stat", side_effect=wrong_owner), mock.patch.object(SUBJECT.os, "read") as read:
            self.assert_error("ReaderUnsafeFile", lambda: reader.read("READ_OUTCOMES.json", 1024))
            read.assert_not_called()

    def test_aliases_are_detected_even_when_single_link_metadata_is_reported(self):
        # Model bind-mount-like aliases independently of the nlink admission rule.
        alias = self.root / "HOST_METADATA.json"
        alias.unlink()
        os.link(self.root / "READ_OUTCOMES.json", alias)

        def stat_one_link(*args, **kwargs):
            value = REAL_STAT(*args, **kwargs)
            return changed_stat(value, st_nlink=1) if stat.S_ISREG(value.st_mode) else value

        def fstat_one_link(fd):
            value = REAL_FSTAT(fd)
            return changed_stat(value, st_nlink=1) if stat.S_ISREG(value.st_mode) else value

        with mock.patch.object(SUBJECT.os, "stat", side_effect=stat_one_link), mock.patch.object(SUBJECT.os, "fstat", side_effect=fstat_one_link):
            reader = self.reader()
            reader.read("READ_OUTCOMES.json", 1024)
            self.assert_error("ReaderAliasedObject", lambda: reader.read("HOST_METADATA.json", 1024))

    def test_invalid_configuration_limits_are_refused(self):
        for limit in (-1, True, 1.0, 1048577):
            with self.subTest(total_limit=limit):
                self.assert_error("ReaderInvalidTotalLimit", lambda: self.reader(total_limit=limit))
        for uid in (-1, True, "0"):
            with self.subTest(uid=uid):
                self.assert_error("ReaderInvalidOwner", lambda: SUBJECT.FileSetReader(str(self.root), uid, 1024))
        for name, limit in (
            ("READ_OUTCOMES.json", -1), ("READ_OUTCOMES.json", True),
            ("READ_OUTCOMES.json", 1.0), ("READ_OUTCOMES.json", 524289),
            ("ORIGINALS_INDEX.json", 65537),
        ):
            with self.subTest(name=name, limit=limit):
                self.assert_error("ReaderInvalidReadLimit", lambda: self.reader().read(name, limit))

    def test_observed_file_length_must_fit_before_any_read(self):
        for name, length, maximum in (
            ("ORIGINALS_INDEX.json", 65537, 65536),
            ("READ_OUTCOMES.json", 524289, 524288),
            ("HOST_METADATA.json", 12, 11),
        ):
            with self.subTest(name=name):
                self.write(name, b"x" * length)
                with mock.patch.object(SUBJECT.os, "read") as read:
                    self.assert_error("ReaderFileLimitExceeded", lambda: self.reader().read(name, maximum))
                    read.assert_not_called()

    def test_aggregate_budget_includes_index_and_refuses_before_next_read(self):
        index_size = len(self.data["ORIGINALS_INDEX.json"])
        record_size = len(self.data["READ_OUTCOMES.json"])
        reader = self.reader(total_limit=index_size + record_size - 1)
        reader.read("ORIGINALS_INDEX.json", 65536)
        self.assertEqual(reader._acquired_bytes, index_size)
        with mock.patch.object(SUBJECT.os, "read") as read, mock.patch.object(SUBJECT.os, "open") as opened:
            self.assert_error("ReaderTotalLimitExceeded", lambda: reader.read("READ_OUTCOMES.json", record_size))
            read.assert_not_called()
            opened.assert_not_called()

    def test_exact_budget_and_empty_file_never_probe_beyond_budget(self):
        self.write("HOST_METADATA.json", b"")
        total = len(self.data["ORIGINALS_INDEX.json"]) + len(self.data["READ_OUTCOMES.json"])
        calls = []

        def observed(fd, count):
            calls.append(count)
            return REAL_READ(fd, count)

        with mock.patch.object(SUBJECT.os, "read", side_effect=observed):
            with self.reader(total_limit=total) as reader:
                reader.read("ORIGINALS_INDEX.json", len(self.data["ORIGINALS_INDEX.json"]))
                reader.read("READ_OUTCOMES.json", len(self.data["READ_OUTCOMES.json"]))
                self.assertEqual(reader.read("HOST_METADATA.json", 0), b"")
                self.assertEqual(reader._acquired_bytes, total)
        self.assertEqual(calls, [len(self.data["ORIGINALS_INDEX.json"]), len(self.data["READ_OUTCOMES.json"])])

    def test_zero_total_budget_permits_only_zero_acquired_bytes(self):
        self.write("ORIGINALS_INDEX.json", b"")
        reader = self.reader(total_limit=0)
        with mock.patch.object(SUBJECT.os, "read") as read:
            self.assertEqual(reader.read("ORIGINALS_INDEX.json", 0), b"")
            self.assert_error("ReaderTotalLimitExceeded", lambda: reader.read("READ_OUTCOMES.json", 1024))
            read.assert_not_called()

    def test_chunks_never_exceed_64_kib_or_probe_eof(self):
        raw = b"x" * (65536 * 2 + 17)
        self.write("READ_OUTCOMES.json", raw)
        requests = []

        def observed(fd, count):
            requests.append(count)
            return REAL_READ(fd, count)

        with mock.patch.object(SUBJECT.os, "read", side_effect=observed):
            with self.reader(total_limit=len(raw)) as reader:
                self.assertEqual(reader.read("READ_OUTCOMES.json", len(raw)), raw)
                self.assertEqual(reader._acquired_bytes, len(raw))
        self.assertEqual(requests, [65536, 65536, 17])

    def test_short_reads_are_accumulated_by_actual_acquired_bytes(self):
        raw = self.data["READ_OUTCOMES.json"]
        with mock.patch.object(SUBJECT.os, "read", side_effect=lambda fd, count: REAL_READ(fd, min(count, 7))):
            with self.reader(total_limit=len(raw)) as reader:
                self.assertEqual(reader.read("READ_OUTCOMES.json", len(raw)), raw)
                self.assertEqual(reader._acquired_bytes, len(raw))

    def test_premature_eof_refuses_and_closes_every_descriptor(self):
        reader = self.reader()
        descriptors = list(reader._fds)
        count = 0

        def short_then_empty(fd, requested):
            nonlocal count
            count += 1
            return REAL_READ(fd, min(requested, 4)) if count == 1 else b""

        with mock.patch.object(SUBJECT.os, "open", side_effect=self.track_open(descriptors)), mock.patch.object(SUBJECT.os, "read", side_effect=short_then_empty):
            self.assert_error("ReaderPrematureEOF", lambda: reader.read("READ_OUTCOMES.json", 1024))
        self.assertEqual(reader._acquired_bytes, 4)
        self.assert_closed(descriptors)

    def test_growth_during_read_is_refused_without_extra_probe(self):
        path = self.root / "READ_OUTCOMES.json"
        calls = []

        def grow(fd, count):
            block = REAL_READ(fd, count)
            calls.append(count)
            with path.open("ab") as output:
                output.write(b"x")
            return block

        with mock.patch.object(SUBJECT.os, "read", side_effect=grow):
            reader = self.reader()
            self.assert_error("ReaderObservationChanged", lambda: reader.read(path.name, len(self.data[path.name])))
        self.assertEqual(calls, [len(self.data[path.name])])

    def test_same_size_mutation_during_read_is_refused(self):
        path = self.root / "READ_OUTCOMES.json"
        old = REAL_STAT(path)

        def mutate(fd, count):
            block = REAL_READ(fd, count)
            path.write_bytes(b"x" * len(self.data[path.name]))
            os.utime(path, ns=(old.st_atime_ns, old.st_mtime_ns + 1000000000))
            return block

        with mock.patch.object(SUBJECT.os, "read", side_effect=mutate):
            self.assert_error("ReaderObservationChanged", lambda: self.reader().read(path.name, 1024))

    def test_named_replacement_between_stat_and_open_is_refused(self):
        replacement = self.base / "replacement"
        replacement.write_bytes(self.data["READ_OUTCOMES.json"])
        replacement.chmod(0o600)
        reader = self.reader()
        descriptors = list(reader._fds)

        def replace_then_open(name, flags, **kwargs):
            os.replace(replacement, self.root / name)
            fd = REAL_OPEN(name, flags, **kwargs)
            descriptors.append(fd)
            return fd

        with mock.patch.object(SUBJECT.os, "open", side_effect=replace_then_open), mock.patch.object(SUBJECT.os, "read") as read:
            self.assert_error("ReaderObservationChanged", lambda: reader.read("READ_OUTCOMES.json", 1024))
            read.assert_not_called()
        self.assert_closed(descriptors)

    def test_named_replacement_after_read_is_refused_at_final_validation(self):
        replacement = self.base / "replacement"
        replacement.write_bytes(self.data["READ_OUTCOMES.json"])
        replacement.chmod(0o600)
        reader = self.reader()
        reader.read("READ_OUTCOMES.json", 1024)
        descriptors = list(reader._fds)
        os.replace(replacement, self.root / "READ_OUTCOMES.json")
        self.assert_error("ReaderObservationChanged", reader.validate)
        self.assert_closed(descriptors)

    def test_held_file_change_after_read_is_refused_at_context_exit(self):
        path = self.root / "READ_OUTCOMES.json"
        descriptors = []
        with self.assertRaises(SUBJECT.ReconcileError) as caught:
            with self.reader() as reader:
                reader.read(path.name, 1024)
                descriptors = list(reader._fds)
                old = REAL_STAT(path)
                path.write_bytes(b"x" * len(self.data[path.name]))
                os.utime(path, ns=(old.st_atime_ns, old.st_mtime_ns + 1000000000))
        self.assertEqual(caught.exception.code, "ReaderObservationChanged")
        self.assert_closed(descriptors)

    def test_ancestor_replacement_is_refused_even_when_held_files_remain(self):
        reader = self.reader()
        reader.read("READ_OUTCOMES.json", 1024)
        descriptors = list(reader._fds)
        moved = self.parent / "moved-archive"
        self.root.rename(moved)
        self.root.mkdir(mode=0o700)
        self.assert_error("ReaderObservationChanged", reader.validate)
        self.assert_closed(descriptors)

    def test_repeated_reads_and_use_after_close_are_refused(self):
        reader = self.reader()
        reader.read("ORIGINALS_INDEX.json", 65536)
        self.assert_error("ReaderRepeatedFile", lambda: reader.read("ORIGINALS_INDEX.json", 65536))
        self.assert_error("ReaderClosed", reader.validate)
        self.assert_error("ReaderClosed", lambda: reader.read("HOST_METADATA.json", 1024))
        reader.close()

    def test_deadline_is_shared_across_files_and_final_validation(self):
        clock = Clock()
        reader = self.reader(clock=clock)
        clock.now = 70
        reader.read("ORIGINALS_INDEX.json", 65536)
        clock.now = 119
        reader.read("READ_OUTCOMES.json", 1024)
        descriptors = list(reader._fds)
        clock.now = 120
        with mock.patch.object(SUBJECT.os, "read") as read:
            self.assert_error("ReaderDeadlineExceeded", reader.validate)
            read.assert_not_called()
        self.assert_closed(descriptors)

    def test_context_exit_deadline_includes_descriptor_closure(self):
        for elapsed in (120, 121):
            with self.subTest(elapsed=elapsed):
                clock = Clock()
                clock.now = 40
                reader = self.reader(clock=clock)
                reader.read("ORIGINALS_INDEX.json", 65536)
                reader.read("READ_OUTCOMES.json", 1024)
                descriptors = list(reader._fds)
                clock.now = 159
                attempted = []

                def late_close(fd):
                    if not attempted:
                        self.assertEqual(clock.now, 159)  # Final validation was timely.
                    attempted.append(fd)
                    REAL_CLOSE(fd)
                    clock.now = 40 + elapsed

                def release_result():
                    with reader:
                        return "result must remain withheld"

                with mock.patch.object(SUBJECT.os, "close", side_effect=late_close):
                    self.assert_error("ReaderDeadlineExceeded", release_result)
                self.assertEqual(attempted, list(reversed(descriptors)))
                self.assert_closed(descriptors)

    def test_context_exit_before_deadline_releases_result_after_all_closes(self):
        for elapsed in (0, 119.999):
            with self.subTest(elapsed=elapsed):
                clock = Clock()
                clock.now = 40
                reader = self.reader(clock=clock)
                reader.read("ORIGINALS_INDEX.json", 65536)
                reader.read("READ_OUTCOMES.json", 1024)
                descriptors = list(reader._fds)
                clock.now = 40 + min(elapsed, 119)
                attempted = []

                def timely_close(fd):
                    attempted.append(fd)
                    REAL_CLOSE(fd)
                    clock.now = 40 + elapsed

                def release_result():
                    with reader:
                        return "verified result"

                with mock.patch.object(SUBJECT.os, "close", side_effect=timely_close):
                    self.assertEqual(release_result(), "verified result")
                self.assertEqual(attempted, list(reversed(descriptors)))
                self.assert_closed(descriptors)

    def test_context_exit_rejects_invalid_clock_after_closure(self):
        for value in (float("nan"), float("inf"), True, "clock", -1):
            with self.subTest(value=value):
                clock = Clock()
                reader = self.reader(clock=clock)
                descriptors = list(reader._fds)

                def invalid_after_close(fd):
                    REAL_CLOSE(fd)
                    clock.now = value

                with mock.patch.object(SUBJECT.os, "close", side_effect=invalid_after_close):
                    self.assert_error("ReaderClockInvalid", lambda: reader.__exit__(None, None, None))
                self.assert_closed(descriptors)

    def test_body_failure_is_preserved_when_cleanup_exceeds_deadline(self):
        clock = Clock()
        reader = self.reader(clock=clock)
        descriptors = list(reader._fds)
        original = RuntimeError("test body")

        def late_close(fd):
            REAL_CLOSE(fd)
            clock.now = 121

        with mock.patch.object(SUBJECT.os, "close", side_effect=late_close):
            with self.assertRaises(RuntimeError) as caught:
                with reader:
                    raise original
        self.assertIs(caught.exception, original)
        self.assert_closed(descriptors)

    def test_deadline_checked_after_syscall_accounts_returned_bytes_and_closes(self):
        self.write("READ_OUTCOMES.json", b"x" * (65536 + 1))
        clock = Clock()
        reader = self.reader(clock=clock)

        def slow_read(fd, count):
            result = REAL_READ(fd, count)
            clock.now = 121
            return result

        with mock.patch.object(SUBJECT.os, "read", side_effect=slow_read) as read:
            self.assert_error("ReaderDeadlineExceeded", lambda: reader.read("READ_OUTCOMES.json", 65537))
            self.assertEqual(read.call_count, 1)
        self.assertEqual(reader._acquired_bytes, 65536)
        self.assertEqual(reader._fds, [])

    def test_post_open_deadline_failure_closes_the_just_opened_descriptor(self):
        clock = Clock()
        descriptors = []

        def slow_open(*args, **kwargs):
            fd = REAL_OPEN(*args, **kwargs)
            descriptors.append(fd)
            clock.now = 120
            return fd

        with mock.patch.object(SUBJECT.os, "open", side_effect=slow_open):
            self.assert_error("ReaderDeadlineExceeded", lambda: self.reader(clock=clock))
        self.assertTrue(descriptors)
        self.assert_closed(descriptors)

    def test_invalid_and_backward_clock_values_are_refused(self):
        for value in (float("nan"), float("inf"), True, "clock"):
            with self.subTest(value=value):
                self.assert_error("ReaderClockInvalid", lambda: self.reader(clock=lambda: value))
        clock = Clock()
        reader = self.reader(clock=clock)
        clock.now = -1
        self.assert_error("ReaderClockInvalid", reader.validate)

    def test_constructor_os_failure_closes_previously_opened_ancestors(self):
        descriptors = []

        def fail_third(*args, **kwargs):
            if len(descriptors) == 2:
                raise OSError(13, "private pathname must never escape", "/secret/input")
            return self.track_open(descriptors)(*args, **kwargs)

        with mock.patch.object(SUBJECT.os, "open", side_effect=fail_third):
            self.assert_error("ReaderAccessDenied", lambda: self.reader())
        self.assertEqual(len(descriptors), 2)
        self.assert_closed(descriptors)

    def test_missing_selected_record_has_fixed_cause_and_closes_held_descriptors(self):
        (self.root / "HOST_METADATA.json").unlink()
        reader = self.reader()
        reader.read("ORIGINALS_INDEX.json", 65536)
        descriptors = list(reader._fds)
        with mock.patch.object(SUBJECT.os, "read") as read:
            error = self.assert_error("ReaderInputMissing", lambda: reader.read("HOST_METADATA.json", 1024))
            read.assert_not_called()
        self.assertNotIn("filename", vars(error))
        self.assertNotIn("errno", vars(error))
        self.assert_closed(descriptors)

    def test_access_denied_read_preserves_only_fixed_cause_and_closes_all_descriptors(self):
        for number in (errno.EACCES, errno.EPERM):
            with self.subTest(number=number):
                reader = self.reader()
                reader.read("ORIGINALS_INDEX.json", 65536)
                descriptors = list(reader._fds)
                with mock.patch.object(SUBJECT.os, "open", side_effect=self.track_open(descriptors)), mock.patch.object(
                    SUBJECT.os, "read", side_effect=OSError(number, "PRIVATE OS MESSAGE", "/secret/path"),
                ):
                    error = self.assert_error("ReaderAccessDenied", lambda: reader.read("READ_OUTCOMES.json", 1024))
                self.assertNotIn("filename", vars(error))
                self.assertNotIn("errno", vars(error))
                self.assert_closed(descriptors)

    def test_endpoint_open_race_errors_have_fixed_cause_and_close_ancestry(self):
        for number, code in (
            (errno.ELOOP, "ReaderSymlinkRefused"),
            (errno.ENOTDIR, "ReaderPathComponentNotDirectory"),
            (errno.EIO, "ReaderOperationFailed"),
        ):
            with self.subTest(number=number):
                reader = self.reader()
                descriptors = list(reader._fds)
                with mock.patch.object(SUBJECT.os, "open", side_effect=OSError(number, "PRIVATE OS MESSAGE", "/secret/path")):
                    self.assert_error(code, lambda: reader.read("READ_OUTCOMES.json", 1024))
                self.assert_closed(descriptors)

    def test_final_validation_missing_input_preserves_fixed_cause_and_closes(self):
        reader = self.reader()
        reader.read("ORIGINALS_INDEX.json", 65536)
        descriptors = list(reader._fds)
        with mock.patch.object(SUBJECT.os, "stat", side_effect=OSError(errno.ENOENT, "PRIVATE OS MESSAGE", "/secret/path")):
            self.assert_error("ReaderInputMissing", reader.validate)
        self.assert_closed(descriptors)

    def test_read_os_failure_is_sanitized_and_closes_all_files_and_ancestors(self):
        reader = self.reader()
        reader.read("ORIGINALS_INDEX.json", 65536)
        descriptors = list(reader._fds)
        with mock.patch.object(SUBJECT.os, "open", side_effect=self.track_open(descriptors)), mock.patch.object(
            SUBJECT.os, "read", side_effect=OSError(5, "SECRET RAW ERROR", "/secret/path"),
        ):
            self.assert_error("ReaderOperationFailed", lambda: reader.read("READ_OUTCOMES.json", 1024))
        self.assert_closed(descriptors)

    def test_final_stat_os_failure_is_sanitized_and_closes_every_descriptor(self):
        reader = self.reader()
        reader.read("ORIGINALS_INDEX.json", 65536)
        descriptors = list(reader._fds)
        with mock.patch.object(SUBJECT.os, "fstat", side_effect=OSError("PRIVATE DETAILS")):
            self.assert_error("ReaderOperationFailed", reader.validate)
        self.assert_closed(descriptors)

    def test_interrupt_and_body_failure_still_close_descriptors(self):
        reader = self.reader()
        descriptors = list(reader._fds)
        with mock.patch.object(SUBJECT.os, "open", side_effect=self.track_open(descriptors)), mock.patch.object(SUBJECT.os, "read", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                reader.read("READ_OUTCOMES.json", 1024)
        self.assert_closed(descriptors)
        descriptors = []
        with self.assertRaises(RuntimeError):
            with self.reader() as reader:
                reader.read("READ_OUTCOMES.json", 1024)
                descriptors = list(reader._fds)
                raise RuntimeError("test body")
        self.assert_closed(descriptors)

    def test_close_attempts_every_descriptor_even_if_one_close_reports_failure(self):
        reader = self.reader()
        reader.read("READ_OUTCOMES.json", 1024)
        descriptors = list(reader._fds)
        closed = []

        def close_report_failure(fd):
            REAL_CLOSE(fd)
            closed.append(fd)
            if len(closed) == 1:
                raise OSError("simulated close report")

        with mock.patch.object(SUBJECT.os, "close", side_effect=close_report_failure):
            self.assert_error("ReaderCloseFailed", reader.close)
        self.assertEqual(closed, list(reversed(descriptors)))
        self.assert_closed(descriptors)
        reader.close()

    def test_close_interrupt_after_release_attempts_all_before_reraising(self):
        reader = self.reader()
        reader.read("ORIGINALS_INDEX.json", 65536)
        reader.read("READ_OUTCOMES.json", 1024)
        descriptors = list(reader._fds)
        attempted = []
        original = KeyboardInterrupt("test close interruption")

        def interrupted_close(fd):
            attempted.append(fd)
            REAL_CLOSE(fd)
            if len(attempted) == 1:
                raise original

        try:
            with mock.patch.object(SUBJECT.os, "close", side_effect=interrupted_close):
                with self.assertRaises(KeyboardInterrupt) as caught:
                    reader.close()
            self.assertIs(caught.exception, original)
            self.assertEqual(attempted, list(reversed(descriptors)))
            self.assert_closed(descriptors)
            self.assertEqual(reader._fds, [])
            self.assertEqual(reader._close_uncertain, [descriptors[-1]])
            with mock.patch.object(SUBJECT.os, "close") as close:
                reader.close()
                self.assert_error("ReaderClosed", reader.validate)
                close.assert_not_called()
        finally:
            # The immutable baseline abandons the remaining descriptors here.
            for fd in descriptors:
                try:
                    REAL_CLOSE(fd)
                except OSError:
                    pass

    def test_close_interrupt_before_release_records_uncertainty_and_attempts_rest(self):
        reader = self.reader()
        reader.read("ORIGINALS_INDEX.json", 65536)
        reader.read("READ_OUTCOMES.json", 1024)
        descriptors = list(reader._fds)
        attempted = []
        original = KeyboardInterrupt("test interruption before close")

        def interrupted_close(fd):
            attempted.append(fd)
            if len(attempted) == 1:
                raise original
            REAL_CLOSE(fd)

        try:
            with mock.patch.object(SUBJECT.os, "close", side_effect=interrupted_close):
                with self.assertRaises(KeyboardInterrupt) as caught:
                    reader.close()
            self.assertIs(caught.exception, original)
            self.assertEqual(attempted, list(reversed(descriptors)))
            self.assert_closed(descriptors[:-1])
            REAL_FSTAT(descriptors[-1])  # Unknown to the reader, still open in this fixture.
            self.assertEqual(reader._fds, [])
            self.assertEqual(reader._close_uncertain, [descriptors[-1]])
            with mock.patch.object(SUBJECT.os, "close") as close:
                reader.close()
                close.assert_not_called()
        finally:
            for fd in descriptors:
                try:
                    REAL_CLOSE(fd)
                except OSError:
                    pass

    def test_close_interruption_never_retries_a_reused_descriptor_number(self):
        reader = self.reader()
        reader.read("ORIGINALS_INDEX.json", 65536)
        reader.read("READ_OUTCOMES.json", 1024)
        descriptors = list(reader._fds)
        attempted = []
        replacement = None

        def interrupted_close(fd):
            nonlocal replacement
            attempted.append(fd)
            REAL_CLOSE(fd)
            if len(attempted) == 1:
                opened = REAL_OPEN(os.devnull, os.O_RDONLY)
                if opened != fd:
                    os.dup2(opened, fd)
                    REAL_CLOSE(opened)
                replacement = fd
                raise KeyboardInterrupt

        try:
            with mock.patch.object(SUBJECT.os, "close", side_effect=interrupted_close):
                with self.assertRaises(KeyboardInterrupt):
                    reader.close()
            self.assertEqual(attempted, list(reversed(descriptors)))
            self.assert_closed(descriptors[:-1])
            self.assertEqual(reader._close_uncertain, [replacement])
            with mock.patch.object(SUBJECT.os, "close") as close:
                reader.close()
                close.assert_not_called()
            REAL_FSTAT(replacement)
        finally:
            for fd in descriptors:
                try:
                    REAL_CLOSE(fd)
                except OSError:
                    pass

    def test_close_errors_before_release_are_reported_without_unsafe_retries(self):
        errors = (OSError(errno.EINTR, "test EINTR"), OSError(errno.EIO, "test EIO"), ValueError("test close error"))
        for error in errors:
            with self.subTest(error=type(error).__name__, errno=getattr(error, "errno", None)):
                reader = self.reader()
                descriptors = list(reader._fds)
                attempted = []

                def failing_close(fd):
                    attempted.append(fd)
                    if len(attempted) == 1:
                        raise error
                    REAL_CLOSE(fd)

                try:
                    with mock.patch.object(SUBJECT.os, "close", side_effect=failing_close):
                        self.assert_error("ReaderCloseFailed", reader.close)
                    self.assertEqual(attempted, list(reversed(descriptors)))
                    self.assert_closed(descriptors[:-1])
                    REAL_FSTAT(descriptors[-1])
                    self.assertEqual(reader._fds, [])
                    self.assertEqual(reader._close_uncertain, [descriptors[-1]])
                    with mock.patch.object(SUBJECT.os, "close") as close:
                        reader.close()
                        close.assert_not_called()
                finally:
                    for fd in descriptors:
                        try:
                            REAL_CLOSE(fd)
                        except OSError:
                            pass

    def test_close_defers_first_interrupt_until_after_later_close_errors(self):
        reader = self.reader()
        reader.read("ORIGINALS_INDEX.json", 65536)
        reader.read("READ_OUTCOMES.json", 1024)
        descriptors = list(reader._fds)
        attempted = []
        first_interrupt = KeyboardInterrupt("first interruption")
        errors = (OSError(errno.EIO, "test close error"), first_interrupt, SystemExit(7))

        def failing_close(fd):
            attempted.append(fd)
            REAL_CLOSE(fd)
            if len(attempted) <= len(errors):
                raise errors[len(attempted) - 1]

        try:
            with mock.patch.object(SUBJECT.os, "close", side_effect=failing_close):
                with self.assertRaises(KeyboardInterrupt) as caught:
                    reader.close()
            self.assertIs(caught.exception, first_interrupt)
            self.assertEqual(attempted, list(reversed(descriptors)))
            self.assert_closed(descriptors)
            self.assertEqual(reader._close_uncertain, list(reversed(descriptors))[:3])
        finally:
            for fd in descriptors:
                try:
                    REAL_CLOSE(fd)
                except OSError:
                    pass

    def test_abort_cleanup_interrupt_still_attempts_every_descriptor(self):
        reader = self.reader()
        reader.read("ORIGINALS_INDEX.json", 65536)
        reader.read("READ_OUTCOMES.json", 1024)
        descriptors = list(reader._fds)
        attempted = []

        def interrupted_close(fd):
            attempted.append(fd)
            REAL_CLOSE(fd)
            if len(attempted) == 1:
                raise KeyboardInterrupt

        try:
            with mock.patch.object(SUBJECT.os, "close", side_effect=interrupted_close):
                with self.assertRaises(KeyboardInterrupt):
                    reader.read("invalid name", 1024)
            self.assertEqual(attempted, list(reversed(descriptors)))
            self.assert_closed(descriptors)
        finally:
            for fd in descriptors:
                try:
                    REAL_CLOSE(fd)
                except OSError:
                    pass

    def test_context_exit_interrupt_attempts_all_before_result_release(self):
        reader = self.reader()
        reader.read("ORIGINALS_INDEX.json", 65536)
        reader.read("READ_OUTCOMES.json", 1024)
        descriptors = list(reader._fds)
        attempted = []

        def interrupted_close(fd):
            attempted.append(fd)
            REAL_CLOSE(fd)
            if len(attempted) == 1:
                raise KeyboardInterrupt

        def release_result():
            with reader:
                return "result must remain withheld"

        try:
            with mock.patch.object(SUBJECT.os, "close", side_effect=interrupted_close):
                with self.assertRaises(KeyboardInterrupt):
                    release_result()
            self.assertEqual(attempted, list(reversed(descriptors)))
            self.assert_closed(descriptors)
        finally:
            for fd in descriptors:
                try:
                    REAL_CLOSE(fd)
                except OSError:
                    pass


class StrictJsonTests(unittest.TestCase):
    def parse(self, value):
        return SUBJECT.strict_json(json.dumps(value, ensure_ascii=True, separators=(",", ":")).encode("ascii"))

    def assert_error(self, code, raw):
        with self.assertRaises(SUBJECT.ReconcileError) as caught:
            SUBJECT.strict_json(raw)
        self.assertEqual(caught.exception.code, code)
        self.assertEqual(str(caught.exception), code)

    def test_valid_json_values_unicode_and_finite_numbers(self):
        values = (
            None, True, False, 0, -1, 99999999999999999999, -99999999999999999999,
            1.25, 1e308, "NaN", "snowman \u2603", [1, None, "x"], {"nested": {"ok": True}},
        )
        for value in values:
            with self.subTest(value=value):
                self.assertEqual(self.parse(value), value)
        self.assertEqual(SUBJECT.strict_json(b'"\xe2\x98\x83"'), "\u2603")
        self.assertEqual(SUBJECT.strict_json(b"1e-99999"), 0.0)

    def test_only_utf8_bytes_are_accepted(self):
        for value in ("{}", bytearray(b"{}"), None, 1):
            with self.subTest(value=value):
                self.assert_error("JsonInvalidBytes", value)
        for raw in (b'"\xff"', b'"\xed\xa0\x80"', "{}".encode("utf-16")):
            with self.subTest(raw=raw):
                self.assert_error("JsonInvalidUtf8", raw)
        self.assert_error("JsonParseFailed", b"\xef\xbb\xbf{}")

    def test_duplicate_keys_including_escaped_equivalents_are_refused(self):
        for raw in (b'{"x":1,"x":2}', b'{"nested":{"a":1,"\\u0061":2}}'):
            with self.subTest(raw=raw):
                self.assert_error("JsonDuplicateKey", raw)

    def test_nonfinite_literals_and_overflowing_exponents_are_refused(self):
        for raw in (b"NaN", b"Infinity", b"-Infinity", b"1e309", b"-1e99999", b'{"x":[1e9999999999999999999999999999]}'):
            with self.subTest(raw=raw):
                self.assert_error("JsonNonFiniteNumber", raw)

    def test_integer_digit_limit_is_applied_before_conversion(self):
        for raw in (b"1" * 21, b"-" + b"9" * 21, b"9" * 5000):
            with self.subTest(length=len(raw)):
                self.assert_error("JsonIntegerLimitExceeded", raw)

    def test_invalid_grammar_is_sanitized(self):
        for raw in (
            b"", b" ", b"{PRIVATE", b"{'x':1}", b"[1,]", b"/*comment*/{}", b"01",
            b"{}{}", b'"raw\nnewline"', b'"unterminated', b'"bad\\q"', b"[}", b"]", b"[",
        ):
            with self.subTest(raw=raw):
                self.assert_error("JsonParseFailed", raw)

    def test_depth_limit_is_enforced_before_decoder_recursion(self):
        self.assertIsNotNone(SUBJECT.strict_json(b"[" * 32 + b"0" + b"]" * 32))
        self.assertIsNotNone(SUBJECT.strict_json(b'{"x":' * 32 + b"0" + b"}" * 32))
        for depth in (33, 5000):
            with self.subTest(depth=depth), mock.patch.object(SUBJECT.json, "loads") as loads:
                self.assert_error("JsonDepthLimitExceeded", b"[" * depth + b"0" + b"]" * depth)
                loads.assert_not_called()

    def test_string_brackets_and_escaped_quotes_are_not_nesting(self):
        value = {"message": '[{\\"' * 100 + "}]" * 100}
        self.assertEqual(self.parse(value), value)

    def test_node_limit_counts_containers_values_and_object_keys(self):
        exact = [[0] * size for size in (3999, 3999, 3999, 3999, 3998)]
        self.assertEqual(self.parse(exact), exact)  # 1 root + 5 arrays + 19,994 values.
        exact[-1].append(0)
        raw = json.dumps(exact, separators=(",", ":")).encode("ascii")
        with mock.patch.object(SUBJECT.json, "loads") as loads:
            self.assert_error("JsonNodeLimitExceeded", raw)
            loads.assert_not_called()
        many_keys = [{str(i): 0 for i in range(2500)} for unused in range(4)]
        self.assert_error("JsonNodeLimitExceeded", json.dumps(many_keys).encode("ascii"))

    def test_decoded_string_and_key_lengths_are_bounded(self):
        self.assertEqual(self.parse("x" * 262144), "x" * 262144)
        self.assert_error("JsonStringLimitExceeded", b'"' + b"x" * 262145 + b'"')
        self.assert_error("JsonStringLimitExceeded", b'{"' + b"x" * 262145 + b'":0}')
        self.assertEqual(SUBJECT.strict_json(b'"' + b"\\u0061" * 262144 + b'"'), "a" * 262144)

    def test_array_and_object_collection_limits(self):
        self.assertEqual(len(self.parse([0] * 4096)), 4096)
        self.assert_error("JsonArrayLimitExceeded", json.dumps([0] * 4097).encode("ascii"))
        self.assertEqual(len(self.parse({str(i): 0 for i in range(4096)})), 4096)
        self.assert_error("JsonObjectLimitExceeded", json.dumps({str(i): 0 for i in range(4097)}).encode("ascii"))

    def test_unexpected_decoder_error_never_exposes_parser_text(self):
        with mock.patch.object(SUBJECT.json, "loads", side_effect=ValueError("SECRET STORED CONTENT")):
            self.assert_error("JsonParseFailed", b"{}")


if __name__ == "__main__":
    unittest.main()
