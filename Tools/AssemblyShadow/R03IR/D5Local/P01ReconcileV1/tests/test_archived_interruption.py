"""Standalone composition checks for the archived interruption boundary."""
import unittest

import test_entry as entry_tests
from inventory_fixtures import fixture_command, make_inventory_streams


class ArchivedInterruptionCompositionTests(unittest.TestCase):
    # Reuse the synthetic archive builder without inheriting its test methods.
    setUp = entry_tests.CompositionTests.setUp
    align_git_runtime = entry_tests.CompositionTests.align_git_runtime
    seal = entry_tests.CompositionTests.seal
    read = entry_tests.CompositionTests.read
    refusal = entry_tests.CompositionTests.refusal

    def interrupted_archive(self, *, complete):
        attempted = fixture_command("host", "xcodeVersion", 3, b"synthetic interrupted output")
        attempted["executableAfter"] = None
        attempted["capture"].update({"interrupted": True, "commandSucceeded": False})
        attempted["capture"]["stdout"].update({
            "complete": complete,
            "digestScope": "CompleteCapturedStream" if complete else "CapturedPrefix",
        })
        attempted["capture"]["cleanup"].update({"required": True, "processGroupSignal": "Sent"})
        attempted["originals"] = {}
        attempted["originalRetention"] = "OmittedAfterInterruption"
        self.records["READ_OUTCOMES.json"]["commands"][-1] = attempted
        self.records["HOST_METADATA.json"]["failureCode"] = "MetadataCommandFailed"
        self.records["READ_OUTCOMES.json"]["findings"][-1]["code"] = "MetadataCommandFailed"
        self.streams = make_inventory_streams(self.records)
        self.seal()

    def test_inv05_archived_interrupted_prefix_rejected_by_standalone(self):
        self.interrupted_archive(complete=False)
        self.refusal("InventoryArchivedCaptureInterrupted")

    def test_inv05_archived_interrupted_complete_streams_rejected_by_standalone(self):
        self.interrupted_archive(complete=True)
        self.refusal("InventoryArchivedCaptureInterrupted")


if __name__ == "__main__":
    unittest.main()
