"""Disposable POSIX tests for fixed synthetic self-checks; no Mac inventory."""

import errno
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
import p01_capture_process as process
import p01_capture_selfcheck as selfcheck


@unittest.skipUnless(fs._CAPABLE, "Required no-follow POSIX APIs are unavailable")
class CaptureSelfcheckTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.parent = Path(self.temporary.name).resolve()
        self.root = self.parent / "verification"

    def tearDown(self):
        self.temporary.cleanup()

    def call(self, capture_process=process, root=None):
        return selfcheck.run_selfcheck(fs, capture_process, str(root or self.root))

    def process_wrapper(self, function):
        return SimpleNamespace(run_command=function, CaptureInterrupted=process.CaptureInterrupted,
                               CLEANUP_TIMEOUT_SECONDS=process.CLEANUP_TIMEOUT_SECONDS)

    def test_real_checks_pass_with_exact_roster_and_bounded_retention(self):
        report = self.call()
        self.assertEqual(report["result"], "Passed", report)
        self.assertEqual(report["failureCode"], None)
        self.assertEqual([item["name"] for item in report["filesystemChecks"]],
                         ["exclusive_collision", "nofollow", "budget_preflight"])
        self.assertEqual(len(report["processChecks"]), 8)
        self.assertTrue(all(item["result"] == "Passed" for item in report["filesystemChecks"] + report["processChecks"]))
        self.assertEqual(report["rootArchive"]["status"], "complete")
        self.assertEqual(report["reportArchive"]["status"], "complete")
        self.assertFalse(report["rawChildStreamFilesRetained"])
        self.assertEqual(set(self.parent.iterdir()), {self.root})
        roster = selfcheck.fixture_roster()
        expected_regular = {entry["path"] for entry in roster["regularFiles"]}
        expected_regular.add(roster["report"]["path"])
        actual_regular = set()
        actual_directories = {"."}
        actual_symlinks = set()
        total_bytes = 0
        for path in self.root.rglob("*"):
            relative = path.relative_to(self.root).as_posix()
            if path.is_symlink():
                actual_symlinks.add(relative)
                total_bytes += len(os.readlink(path).encode("ascii"))
            elif path.is_dir():
                actual_directories.add(relative)
                self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o700)
            else:
                actual_regular.add(relative)
                total_bytes += path.stat().st_size
                self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
                self.assertEqual(path.stat().st_nlink, 1)
        self.assertEqual(actual_regular, expected_regular)
        self.assertEqual(actual_directories, set(roster["directories"]))
        self.assertEqual(actual_symlinks, {selfcheck.SYMLINK_NAME})
        self.assertEqual(os.readlink(self.root / selfcheck.SYMLINK_NAME), selfcheck.SYMLINK_TARGET)
        self.assertLessEqual(total_bytes, selfcheck.MAX_SELFCHECK_FILE_BYTES)
        self.assertEqual(total_bytes, report["totalSuppliedFileAndSymlinkBytes"])
        self.assertFalse((self.root / "budget-refusal").exists())
        on_disk = json.loads((self.root / "results" / "selfcheck_report.json").read_bytes())
        self.assertEqual(on_disk["result"], "Passed")
        self.assertEqual(on_disk["processChecks"], report["processChecks"])
        self.assertIsNone(on_disk["reportArchive"])
        json.dumps(report)

    def test_fixed_process_requests_and_private_metadata(self):
        report = self.call()
        self.assertEqual(report["result"], "Passed", report)
        by_name = {item["name"]: item for item in report["processChecks"]}
        for name, item in by_name.items():
            self.assertEqual(item["argv"][:5], [sys.executable, "-I", "-S", "-B", "-c"])
            self.assertEqual(item["argv"][5], (self.root / item["fixtureFile"]).read_text())
            self.assertEqual(item["environment"], selfcheck.FIXTURE_ENVIRONMENT)
            self.assertEqual(item["cwd"], "/")
            self.assertEqual(item["stdin"], "DEVNULL (EOF)")
            self.assertEqual(item["maxStreamBytes"], 256)
            self.assertEqual(item["timeoutSeconds"], 0.25 if name == "timeout" else 5.0)
            self.assertEqual(item["cleanupDeadlineSeconds"], 5.0)
            self.assertNotIn("originals", item)
        environment = by_name["environment"]
        self.assertTrue(environment["checks"]["stdoutOriginalMatches"])
        self.assertTrue(by_name["nonzero"]["checks"]["commandSuccessMatches"])
        for name in ("stdout_limit", "stderr_limit"):
            self.assertTrue(by_name[name]["checks"]["capPlusOneObserved"])
        self.assertTrue(by_name["timeout"]["checks"]["timeoutDetected"])
        for name in ("uuid_unique", "uuid_duplicate"):
            encoded = json.dumps(by_name[name]["metadata"])
            self.assertNotIn(selfcheck.PRIVATE_SENTINEL, encoded)
            self.assertNotIn("IOPlatformUUID", encoded)
            self.assertTrue(by_name[name]["checks"]["privateSentinelAbsentFromMetadata"])
            self.assertTrue(by_name[name]["checks"]["stdoutOriginalMatches"])
            self.assertTrue(by_name[name]["checks"]["stderrOriginalMatches"])
        self.assertEqual(by_name["uuid_unique"]["metadata"]["selectedUUID"], selfcheck.SYNTHETIC_UUID)
        self.assertNotIn("selectedUUID", by_name["uuid_duplicate"]["metadata"])

    def test_existing_root_is_not_adopted_overwritten_or_retried(self):
        self.root.mkdir()
        marker = self.root / "existing-marker"
        marker.write_bytes(b"preserve")
        with mock.patch.object(process, "run_command") as command:
            report = self.call()
        command.assert_not_called()
        self.assertEqual(report["result"], "Failed")
        self.assertEqual(report["error"]["code"], "sink_exists")
        self.assertEqual(marker.read_bytes(), b"preserve")
        self.assertEqual(list(self.root.iterdir()), [marker])

    def test_missing_parent_and_symlink_ancestor_refuse_without_writes(self):
        missing = self.parent / "missing-parent" / "verification"
        with mock.patch.object(process, "run_command") as command:
            report = self.call(root=missing)
        command.assert_not_called()
        self.assertEqual(report["error"]["code"], "sink_parent_missing")
        self.assertFalse(missing.parent.exists())
        target = self.parent / "actual-parent"
        target.mkdir()
        link = self.parent / "linked-parent"
        link.symlink_to(target, target_is_directory=True)
        with mock.patch.object(process, "run_command") as command:
            report = self.call(root=link / "verification")
        command.assert_not_called()
        self.assertEqual(report["error"]["code"], "symlink_component")
        self.assertEqual(list(target.iterdir()), [])

    def test_global_reservation_limit_refuses_before_any_creation(self):
        with mock.patch.object(selfcheck, "MAX_SELFCHECK_FILE_BYTES", 100):
            with mock.patch.object(process, "run_command") as command:
                report = self.call()
        command.assert_not_called()
        self.assertEqual(report["result"], "Failed")
        self.assertEqual(report["error"]["code"], "selfcheck_budget")
        self.assertEqual(list(self.parent.iterdir()), [])

    def test_bad_actual_check_is_failed_and_report_is_preserved(self):
        real_command = process.run_command

        def failing_normal(argv, environment, timeout, **kwargs):
            captured = real_command(argv, environment, timeout, **kwargs)
            if "normal-out" in argv[-1] and "nonzero-out" not in argv[-1]:
                captured["metadata"]["commandSucceeded"] = False
            return captured

        report = self.call(self.process_wrapper(failing_normal))
        self.assertEqual(report["result"], "Failed")
        self.assertEqual(report["failureCode"], "FixtureCheckFailed")
        self.assertEqual(report["reportArchive"]["status"], "complete")
        normal = next(item for item in report["processChecks"] if item["name"] == "normal")
        self.assertEqual(normal["result"], "Failed")
        stored = json.loads((self.root / "results" / "selfcheck_report.json").read_bytes())
        self.assertEqual(stored["result"], "Failed")

    def test_private_metadata_leak_is_detected_and_not_copied(self):
        real_command = process.run_command

        def leaking_command(argv, environment, timeout, **kwargs):
            captured = real_command(argv, environment, timeout, **kwargs)
            if kwargs.get("private_uuid"):
                captured["metadata"]["unreviewed_field"] = selfcheck.PRIVATE_SENTINEL
            return captured

        report = self.call(self.process_wrapper(leaking_command))
        self.assertEqual(report["result"], "Failed")
        private = [item for item in report["processChecks"] if item["privateUUID"]]
        self.assertEqual(len(private), 2)
        for item in private:
            self.assertEqual(item["result"], "Failed")
            self.assertFalse(item["checks"]["metadataShape"])
            self.assertFalse(item["checks"]["privateSentinelAbsentFromMetadata"])
            self.assertNotIn("unreviewed_field", item["metadata"])
            self.assertNotIn(selfcheck.PRIVATE_SENTINEL, json.dumps(item["metadata"]))

    def test_partial_initial_archive_is_preserved_and_processes_do_not_run(self):
        real_write = os.write
        calls = []

        def limited_write(fd, data):
            calls.append(len(data))
            if len(calls) == 1:
                return real_write(fd, data[:7])
            raise OSError(errno.ENOSPC, "private error text")

        with mock.patch.object(fs.os, "write", side_effect=limited_write):
            with mock.patch.object(process, "run_command") as command:
                report = self.call()
        command.assert_not_called()
        self.assertEqual(report["result"], "Failed")
        self.assertEqual(report["failureCode"], "FixtureArchiveIncomplete")
        self.assertEqual(report["rootArchive"]["reportedWrittenBytes"], 7)
        self.assertEqual((self.root / "fixture_environment.py").stat().st_size, 7)
        self.assertEqual(len(list(self.root.iterdir())), 1)
        self.assertFalse((self.root / "results").exists())
        self.assertNotIn("private error text", json.dumps(report))

    def test_partial_report_archive_downgrades_result_and_preserves_files(self):
        real_archive = fs.write_archive

        def failing_report(sink, files, observations, **kwargs):
            if str(sink).endswith("/results"):
                with mock.patch.object(fs.os, "write", side_effect=OSError(errno.ENOSPC, "private text")):
                    return real_archive(sink, files, observations, **kwargs)
            return real_archive(sink, files, observations, **kwargs)

        with mock.patch.object(fs, "write_archive", side_effect=failing_report):
            report = self.call()
        self.assertEqual(report["result"], "Failed")
        self.assertEqual(report["failureCode"], "ReportArchiveIncomplete")
        self.assertEqual(report["reportArchive"]["status"], "partial")
        self.assertEqual((self.root / "results" / "selfcheck_report.json").stat().st_size, 0)
        self.assertEqual((self.root / "exclusive_fixture.bin").read_bytes(), selfcheck.EXCLUSIVE_FIXTURE)
        self.assertTrue((self.root / "nofollow-link").is_symlink())

    def test_root_rebinding_after_fixture_archive_stops_checks(self):
        real_archive = fs.write_archive
        old_root = self.parent / "moved-verification"

        def moving_archive(sink, files, observations, **kwargs):
            result = real_archive(sink, files, observations, **kwargs)
            if str(sink) == str(self.root) and result["status"] == "complete":
                self.root.rename(old_root)
                self.root.mkdir()
            return result

        with mock.patch.object(fs, "write_archive", side_effect=moving_archive):
            with mock.patch.object(process, "run_command") as command:
                report = self.call()
        command.assert_not_called()
        self.assertEqual(report["result"], "Failed")
        self.assertEqual(report["error"]["code"], "selfcheck_root_drift")
        self.assertEqual(list(self.root.iterdir()), [])
        self.assertEqual((old_root / "read_fixture.bin").read_bytes(), selfcheck.READ_FIXTURE)

    def test_launch_interruption_preserves_unknown_cleanup_and_writes_no_report(self):
        with mock.patch.object(process.subprocess, "Popen", side_effect=KeyboardInterrupt("private interruption text")) as launch:
            report = self.call()
        self.assertEqual(launch.call_count, 1)
        self.assertEqual(report["result"], "Failed")
        self.assertEqual(report["failureCode"], "FixtureInterrupted")
        self.assertEqual(len(report["processChecks"]), 1)
        outcome = report["processChecks"][0]
        self.assertEqual(outcome["result"], "Failed")
        self.assertTrue(outcome["checks"]["metadataShape"])
        self.assertFalse(outcome["checks"]["notInterrupted"])
        cleanup = outcome["metadata"]["cleanup"]
        self.assertEqual(cleanup["processGroupSignal"], "OwnershipUnavailable")
        self.assertEqual(cleanup["leaderSignal"], "OwnershipUnavailable")
        self.assertEqual(cleanup["errors"], ["LaunchOwnershipUnavailable"])
        self.assertIsNone(cleanup["leaderReaped"])
        self.assertIsNone(cleanup["pipesClosed"])
        self.assertFalse(outcome["metadata"]["cleanupCompleted"])
        self.assertIsNone(report["reportArchive"])
        self.assertFalse((self.root / "results").exists())
        self.assertEqual((self.root / "read_fixture.bin").read_bytes(), selfcheck.READ_FIXTURE)
        self.assertNotIn("private interruption text", json.dumps(report))

    def test_archive_interruption_attaches_stage_and_unknown_effects_without_retry(self):
        with mock.patch.object(fs, "write_archive", wraps=fs.write_archive) as archive:
            with mock.patch.object(fs.os, "write", side_effect=KeyboardInterrupt("private archive interruption")):
                with mock.patch.object(process, "run_command") as command:
                    with self.assertRaises(KeyboardInterrupt) as caught:
                        self.call()
        command.assert_not_called()
        self.assertEqual(archive.call_count, 1)
        report = caught.exception.selfcheck_report
        self.assertEqual(report["result"], "Failed")
        self.assertEqual(report["failureCode"], "SelfcheckInterrupted")
        self.assertEqual(report["failureStage"], "create_fixture_archive")
        self.assertTrue(report["effectsRequireReadOnlyReconciliation"])
        self.assertIsNone(report["rootArchive"])
        self.assertIsNone(report["reportArchive"])
        self.assertTrue((self.root / "fixture_environment.py").is_file())
        self.assertEqual((self.root / "fixture_environment.py").stat().st_size, 0)
        self.assertFalse((self.root / "results").exists())
        self.assertNotIn("private archive interruption", json.dumps(report))


if __name__ == "__main__":
    unittest.main()
