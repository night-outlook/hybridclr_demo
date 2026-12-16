from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

from . import install_live15 as live


class Handoff(TestCase):
    def test_barrier(self):
        with TemporaryDirectory() as tmp, patch.object(live, 'capacity'):
            job = Path(tmp).resolve()
            for k in ['owner','proof','inputs.json']:
                (job/k).write_bytes(b'a')
            p = Mock()
            p.poll.return_value = None
            args = (job, p, b'a', b'a', live.digest(b'a'))
            with patch.object(live, 'LOCK', job/'owner'):
                with self.assertRaises(ValueError):
                    live.grant(*args, 0)
                (job/'stop').touch()
                with self.assertRaises(ValueError):
                    live.grant(*args, float('inf'))
                self.assertFalse((job/'continue').exists())
                (job/'stop').unlink()
                live.grant(*args, float('inf'))
                self.assertEqual((job/'continue').read_bytes(), b'a')

    def test_group_and_handles(self):
        proc = Mock(pid=234)
        proc.poll.return_value = 0
        with patch.object(live.os, 'killpg') as group, patch.object(live.sp, 'run') as handles:
            self.assertFalse(live.settled(None, proc))
            group.side_effect = ProcessLookupError
            handles.return_value = Mock(returncode=1, stdout=b'open', stderr=b'')
            self.assertFalse(live.settled(None, proc))
            handles.return_value.stdout = b''
            self.assertTrue(live.settled(None, proc))
