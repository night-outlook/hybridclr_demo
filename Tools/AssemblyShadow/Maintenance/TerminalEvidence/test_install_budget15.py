import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from . import install_budget15 as budget


class InstallInputs(unittest.TestCase):
    def test_same_size_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root/'empty').mkdir()
            p = root/'data'
            p.write_bytes(b'a')
            original = budget.bill(root)
            self.assertEqual(original['directories'], ['.', 'empty'])
            self.assertEqual(original['rounded4K'], 4096)
            p.write_bytes(b'b')
            self.assertNotEqual(original, budget.bill(root))

    def test_link_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root/'loop').symlink_to(root)
            with self.assertRaisesRegex(ValueError, 'copy link'):
                budget.bill(root)

    def test_no_seed_on_receipt_change(self):
        with patch.object(budget, 'read', return_value=b'{}'):
            with self.assertRaisesRegex(ValueError, 'npm receipt'):
                budget.seed()

    def test_changed_reference(self):
        with patch.object(budget, 'preflight', return_value={}):
            with self.assertRaisesRegex(ValueError, 'package reference drift'):
                budget.worksheet(b'{}')
