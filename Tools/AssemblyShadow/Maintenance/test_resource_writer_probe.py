import errno
from pathlib import Path
import sys
import tempfile
import unittest

import resource_writer_probe as writer


class WriterTests(unittest.TestCase):
    @unittest.skipUnless(sys.platform == 'darwin', 'macOS compiler fixture')
    def test_host(self):
        report = writer.probe()
        self.assertFalse(report['executionAuthorized'])
        self.assertFalse(report['runtimeAcceptance'])
        self.assertEqual(report['logicalLimit'], 131072)
        for name in writer.OUTPUTS:
            self.assertEqual(report['checks']['rejected'][name], errno.EFBIG)
            self.assertEqual(report['full'][name]['length'], 65536)
            self.assertGreater(report['final'][name]['length'], 0)
        self.assertEqual(report['compiler']['exit'], 0)

    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        for name, data in writer.INPUTS.items():
            (self.root/name).write_bytes(data)
        for name in writer.OUTPUTS:
            (self.root/name).touch()

    def test_unexpected_output(self):
        (self.root/'extra').touch()
        with self.assertRaisesRegex(ValueError, 'roster'):
            writer.snapshot(self.root)

    def test_changed_header(self):
        (self.root/'value.h').write_bytes(b'')
        with self.assertRaisesRegex(ValueError, 'source'):
            writer.snapshot(self.root)

    def test_oversize(self):
        (self.root/'fixture.d').write_bytes(b'x'*65537)
        with self.assertRaisesRegex(ValueError, 'invalid'):
            writer.snapshot(self.root)

    def test_link(self):
        p = self.root/'fixture.o'
        p.unlink()
        p.symlink_to('fixture.d')
        with self.assertRaisesRegex(ValueError, 'invalid'):
            writer.snapshot(self.root)
