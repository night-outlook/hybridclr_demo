"""Synthetic sealed archives for cleanup interruption and ordinary-failure pairs."""
import unittest

import test_entry
from inventory_fixtures import fixture_command


class ArchivedCleanupInterruptionTests(unittest.TestCase):
    # Reuse only the archive helpers, without inheriting CompositionTests' tests.
    # setUp loads the generated standalone and prepares all selected records.
    setUp = test_entry.CompositionTests.setUp
    align_git_runtime = test_entry.CompositionTests.align_git_runtime
    seal = test_entry.CompositionTests.seal
    read = test_entry.CompositionTests.read
    refusal = test_entry.CompositionTests.refusal

    def seal_cleanup_failure(self, code):
        stdout = b"Xcode 16.0\nBuild version 16A1\n"
        command = fixture_command("host", "xcodeVersion", 3, stdout)
        capture = command["capture"]
        capture.update({"cleanupCompleted": False, "commandSucceeded": False,
                        "elapsedMonotonicNs": 6000000000})
        failed_field = {"PipeCloseInterrupted": "pipesClosed", "PipeCloseFailed": "pipesClosed",
                        "LeaderWaitInterrupted": "leaderReaped", "LeaderWaitFailed": "leaderReaped"}[code]
        # _cleanup retains either *Interrupted error only after its five-second
        # deadline, with the affected completion field false. Collection has
        # already observed both EOFs and exit zero, so required remains false.
        # The negative cases conceal only the interruption flag; the ordinary
        # failure controls keep the corresponding non-interruption facts.
        capture["cleanup"].update({failed_field: False, "errors": [code],
                                   "deadlineExceeded": code.endswith("Interrupted")})
        self.assertFalse(capture["interrupted"])
        self.assertTrue(capture["stdout"]["complete"])
        self.assertTrue(capture["stderr"]["complete"])
        self.assertNotIn("originalRetention", command)

        outcomes = self.records["READ_OUTCOMES.json"]
        outcomes["commands"][-1] = command
        host = self.records["HOST_METADATA.json"]
        host["failureCode"] = "MetadataCommandFailed"
        for finding in outcomes["findings"]:
            if finding["stage"] == "xcodeVersion":
                finding["code"] = "MetadataCommandFailed"
        # query() fails before collect_host appends its successful command copy
        # or assigns an observation. Keep both absent for this attempted row.
        self.assertNotIn("xcodeVersion", host["observations"])
        self.assertNotIn("xcodeVersion", [row["stage"] for row in host["commands"]])

        # setUp already constructed the earlier streams. The failed command's
        # raw originals must be added explicitly: make_inventory_streams reads
        # successful host observations, and no Xcode observation was assigned.
        for stream, raw in (("stdout", stdout), ("stderr", b"")):
            self.streams[command["originals"][stream]["path"]] = raw
        self.seal()

    def assert_ordinary_cleanup_failure(self, code):
        self.seal_cleanup_failure(code)
        result = self.read()
        self.assertEqual("VerifiedSelectedRecords", result["readerResult"])
        self.assertEqual("Partial", result["result"])
        self.assertTrue(result["integrity"]["indexedSelectedLengthsSha256AndGitBlobsMatch"])
        self.assertTrue(result["integrity"]["streamReferencesMatchIndex"])
        self.assertEqual({"stage": "xcodeVersion", "code": "MetadataCommandFailed"},
                         result["host"]["failure"])
        self.assertFalse(result["host"]["observationPresence"]["xcodeVersion"])

        table = result["inventory"]["commands"]
        rows = []
        for packed in table["rows"]:
            present = int(packed["present"], 16)
            paths = [tuple(path) for index, path in enumerate(table["columns"])
                     if present & (1 << index)]
            rows.append(dict(zip(paths, packed["values"])))
        projected = next(row for row in rows if row[("stage",)] == "xcodeVersion")
        self.assertEqual([code], projected[("capture", "cleanup", "errors")])
        for field in ("interrupted", "cleanupCompleted", "commandSucceeded", "captureComplete"):
            self.assertFalse(projected[("capture", field)])

    def test_sealed_pipe_close_interrupted_with_false_flag_is_rejected(self):
        self.seal_cleanup_failure("PipeCloseInterrupted")
        self.refusal("InventoryArchivedCleanupInterrupted")

    def test_sealed_leader_wait_interrupted_with_false_flag_is_rejected(self):
        self.seal_cleanup_failure("LeaderWaitInterrupted")
        self.refusal("InventoryArchivedCleanupInterrupted")

    def test_sealed_pipe_close_failed_remains_verified_partial(self):
        self.assert_ordinary_cleanup_failure("PipeCloseFailed")

    def test_sealed_leader_wait_failed_remains_verified_partial(self):
        self.assert_ordinary_cleanup_failure("LeaderWaitFailed")


if __name__ == "__main__":
    unittest.main()
