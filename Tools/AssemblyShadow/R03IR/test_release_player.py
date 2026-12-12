from pathlib import Path
import os
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch, Mock

import release_player as rp
from batch_contract import ContractError


class ObserverTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.images = {'/app/game file': dict(device=15, inode=77)}
        self.rows = 'p32\nftxt\nD0xf\ni77\nn/app/game file\n'

    def test_matching_text(self):
        self.assertEqual(set(rp.mapped(self.rows, 32, self.images)), set(self.images))

    def test_open_file_is_not_mapping(self):
        self.assertFalse(rp.mapped(self.rows.replace('ftxt', 'f8'), 32, self.images))

    def test_wrong_inode(self):
        with self.assertRaises(ContractError):
            rp.mapped(self.rows.replace('i77', 'i76'), 32, self.images)

    def test_replaced_request(self):
        path = self.root / 'request'
        path.write_bytes(b'abc')
        with path.open('rb') as stream:
            rp.binding(stream)
            path.rename(self.root / 'original')
            path.write_bytes(b'abc')
            with self.assertRaises(ContractError):
                rp.binding(stream)

    def test_same_inode_changed_bytes(self):
        path = self.root / 'image'
        path.write_bytes(b'abc')
        with path.open('rb') as stream:
            original = rp.binding(stream)
            path.write_bytes(b'xyz')
            self.assertNotEqual(original, rp.binding(stream))

    def test_expired_survivor_and_missed_image(self):
        for args in [(0,True,False,True), (0,False,True,True), (0,False,False,False), (1,False,False,True)]:
            with self.assertRaises(ContractError):
                rp.check_exit(*args)

    def test_reused_pid(self):
        birth = dict(source='DarwinProcBsdInfo', birth=[1, 2], pid=32, parent=os.getpid(), uid=os.getuid(),
                     group=32, zombie=False, exiting=False)
        with patch.object(rp, 'kernel_identity', side_effect=[birth,birth,dict(birth, birth=[1,3])]), \
             patch.object(rp.subprocess, 'run', return_value=Mock(stdout=self.rows,returncode=0)):
            with self.assertRaises(ContractError):
                rp.witness(Mock(pid=32), self.images, rp.time.monotonic()+2)

    def test_stale_task(self):
        with self.assertRaises(ContractError):
            rp.run(self.root, ['baseline-owner'])

    def test_open_handle_blocks_settlement(self):
        with (self.root/'writer').open('wb') as writer:
            writer.write(b'abc')
            with self.assertRaises(ContractError):
                rp.closed_outputs(self.root)

    def test_fixture(self):
        path = rp.fixture(self.root)
        self.assertEqual(rp.sha(path), rp.IR_TARGET_SHA256)
        self.assertEqual(len(rp.closed_outputs(self.root)), 2)

    def test_no_later_case_after_failure(self):
        with patch.object(rp, 'POOL', self.root), patch.object(rp.sys,'platform','darwin'), \
             patch.object(rp.subprocess, 'run'), patch.object(rp, 'run_case', side_effect=ValueError) as case:
            with self.assertRaises(ValueError):
                rp.run(self.root/'attempt', list(rp.CASES))
            case.assert_called_once()

    def test_expired_during_launch_sync(self):
        with patch.object(rp.time, 'monotonic_ns', return_value=0), patch.object(rp.time, 'monotonic', return_value=180), patch.object(rp.subprocess, 'Popen') as start:
            with self.assertRaisesRegex(ContractError, 'Launch expired'):
                rp.launch(self.root, ['unused'], self.images)
            start.assert_not_called()

    def test_late_observation(self):
        birth = dict(source='DarwinProcBsdInfo', birth=[1, 2], pid=32, parent=os.getpid(), uid=os.getuid(),
                     group=32, zombie=False, exiting=False)
        with patch.object(rp, 'kernel_identity', return_value=birth), \
             patch.object(rp.time, 'monotonic', side_effect=[9, 9.5, 10]), \
             patch.object(rp.subprocess, 'run', return_value=Mock(stdout=self.rows, returncode=0)) as sample:
            with self.assertRaisesRegex(ContractError, 'Late mapping sample'):
                rp.witness(Mock(pid=32), self.images, 10)
            self.assertEqual(sample.call_args.kwargs['timeout'], .5)

    def test_failed_directory_sync_stops_sequence(self):
        with patch.object(rp, 'POOL', self.root), patch.object(rp.sys, 'platform', 'darwin'), \
             patch.object(rp.subprocess, 'run'), patch.object(rp, 'run_case') as case, \
             patch.object(rp, 'sync', side_effect=[None, OSError]):
            with self.assertRaises(OSError):
                rp.run(self.root/'attempt', list(rp.CASES))
            case.assert_called_once()
