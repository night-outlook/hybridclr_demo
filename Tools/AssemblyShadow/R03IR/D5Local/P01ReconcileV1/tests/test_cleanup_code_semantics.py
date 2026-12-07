"""An archived interruption marker cannot be hidden by ordinary signal states."""
import unittest

from inventory_fixtures import fixture_capture
from support import load_parts


class ArchivedCleanupCodeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.subject = load_parts("inventory")

    def refusal_for_signal_label(self, code):
        capture = fixture_capture(b"complete synthetic output\n")
        capture.update({"cleanupCompleted": False, "commandSucceeded": False})
        capture["cleanup"].update({"deadlineExceeded": True, "errors": [code]})
        self.assertFalse(capture["interrupted"])
        self.assertEqual(capture["cleanup"]["processGroupSignal"], "NotRequired")
        self.assertEqual(capture["cleanup"]["leaderSignal"], "NotRequired")
        with self.assertRaises(self.subject.ReconcileError) as raised:
            self.subject.inv_capture(capture, False, (0,), 15, [])
        self.assertEqual(raised.exception.code, "InventoryArchivedCleanupInterrupted")

    def test_inv05_process_group_interruption_label_cannot_hide_behind_ordinary_signal_state(self):
        self.refusal_for_signal_label("ProcessGroupSignalInterrupted")

    def test_inv05_leader_interruption_label_cannot_hide_behind_ordinary_signal_state(self):
        self.refusal_for_signal_label("LeaderSignalInterrupted")


if __name__ == "__main__":
    unittest.main()
