import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from uuid import UUID, uuid4

import resource_supervisor as sup
from resource_supervisor import rc


def sha(data):
    return hashlib.sha256(data).hexdigest()


class SupervisorTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.pool = self.base/'pool'
        self.pool.mkdir()
        self.coord = self.base/'coord'
        (self.coord/'LOCKS/workspace').mkdir(parents=True)
        (self.coord/'SESSION').mkdir()
        self.task, self.operator = str(uuid4()), str(uuid4())
        self.root = self.pool/self.task
        self.logs = self.coord/('resource-capture-' + self.task)
        self.lock = self.coord/'LOCKS/workspace/owner.json'
        role = 'LOCAL_VALIDATION'
        self.lock.write_text(json.dumps(dict(task=self.task, role=role, pid=os.getpid(),
                                             sessionIdentifier=self.operator)))
        (self.coord/'SESSION'/f'{role}.json').write_text(json.dumps(dict(
            role=role, status='RUNNING', currentTaskId=self.task, sessionIdentifier=self.operator)))
        (self.coord/'STATE.json').write_text(json.dumps(dict(activeTasks={role: self.task})))
        self.workspace = self.coord/'WORKSPACE.json'
        repos = {}
        for key in sorted(sup.REPOS):
            repo = self.base/key
            subprocess.run(['git', 'init', '-q', '-b', 'test', str(repo)], check=True)
            subprocess.run(['git', '-C', str(repo), '-c', 'user.name=Test', '-c',
                            'user.email=test@example.invalid', '-c', 'commit.gpgSign=false',
                            '-c', 'core.hooksPath=/dev/null', 'commit', '--allow-empty',
                            '-qm', 'test'], check=True)
            head = subprocess.check_output(['git', '-C', str(repo), 'rev-parse', 'HEAD'],
                                           text=True).strip()
            repos[key] = dict(path=str(repo), sha=head, branch='test')
        self.workspace.write_text(json.dumps(dict(workspaceRoot=str(self.base), repositories=repos)))
        rows = {}
        for n in range(1, 87):
            child = self.pool/str(UUID(int=n))
            child.mkdir()
            rows[child.name] = sup.allocation(child)
        self.patch(rc, 'VARIANT_POOL', self.pool)
        self.patch(sup, 'COORD', self.coord)
        self.patch(rc, 'ROSTER', sha(json.dumps(rows, sort_keys=True, separators=(',', ':')).encode()))
        self.patch(rc, 'RAW', sum(rows.values()))
        # Only the test's free-space input is synthetic. Allocation uses real du.
        self.patch(sup.shutil, 'disk_usage', lambda p: type('Space', (), {'free': 80*rc.GIB}))
        self.streams = {phase: [phase.encode(), b'x'*8192] for phase in rc.PHASES}
        payloads = [b''.join(v) for v in self.streams.values()]
        self.job = sup.Assignment(self.task, self.operator, sha(self.workspace.read_bytes()),
                                  sha(self.lock.read_bytes()), self.pool.stat().st_dev,
                                  tuple((len(b), sha(b)) for b in payloads))
        self.patch(sup, 'RELEASE_SHA256', self.job.binding())

    def patch(self, obj, name, value):
        ctx = patch.object(obj, name, value)
        ctx.start()
        self.addCleanup(ctx.stop)

    def receipt(self, slot=1):
        data = (self.logs/'receipt').read_bytes()
        self.assertEqual(len(data), 2*sup.SLOT)
        return json.loads(data[slot*sup.SLOT:(slot+1)*sup.SLOT])

    def run_capture(self):
        return sup.supervise(self.job, self.streams)

    def test_live_copy_and_replay(self):
        result = self.run_capture()
        self.assertEqual(result, self.receipt())
        self.assertEqual(result['status'], 'captured')
        self.assertFalse(result['executionAuthorized'])
        for name, parts in self.streams.items():
            self.assertEqual((self.root/name).read_bytes(), b''.join(parts))
        self.assertRaises(ValueError, self.run_capture)
        self.assertEqual(self.receipt(), result)

    def test_no_release_and_binding_drift(self):
        with patch.object(sup, 'RELEASE_SHA256', None):
            self.assertRaisesRegex(ValueError, 'no matching release', self.run_capture)
        self.workspace.write_bytes(b'{}')
        self.assertRaisesRegex(ValueError, 'changed workspace', self.run_capture)
        self.assertFalse(self.logs.exists())
        self.assertFalse(self.root.exists())

    def test_limit_before_write(self):
        self.streams['provision'] = [b'first', b'x'*8199]
        self.assertRaisesRegex(ValueError, 'capture limit', self.run_capture)
        self.assertEqual((self.root/'provision').read_bytes(), b'first')
        self.assertEqual(self.receipt()['status'], 'failed')
        self.assertFalse((self.root/'install').exists())

    def test_hash_mismatch_and_partial_preserved(self):
        self.streams['install'] = [b'changed', b'y'*8192]
        self.assertRaisesRegex(ValueError, 'changed capture', self.run_capture)
        self.assertEqual(self.receipt()['completed'], ['provision'])
        self.assertEqual(self.receipt()['phase'], 'install')
        self.assertEqual((self.root/'install').stat().st_size, 8199)

    def test_interruption_and_one_use(self):
        def interrupted():
            yield b'start'
            raise KeyboardInterrupt
        self.streams['provision'] = interrupted()
        self.assertRaises(KeyboardInterrupt, self.run_capture)
        self.assertEqual(self.receipt()['failure'], 'KeyboardInterrupt')
        self.assertEqual((self.root/'provision').read_bytes(), b'start')
        (self.root/'provision').unlink()
        self.root.rmdir()
        self.assertRaises(FileExistsError, self.run_capture)
        self.assertEqual(self.receipt()['status'], 'failed')

    def test_lock_changed_mid_write(self):
        def changed():
            yield b'before'
            self.lock.write_text('{}')
            yield b'after'
        self.streams['provision'] = changed()
        self.assertRaisesRegex(ValueError, 'changed lock', self.run_capture)
        self.assertEqual((self.root/'provision').read_bytes(), b'before')
        self.assertEqual(self.receipt()['status'], 'failed')

    def test_redirected_output(self):
        self.root.symlink_to(self.base)
        self.assertRaises(ValueError, self.run_capture)
        self.assertFalse(self.logs.exists())

    def test_spent_before_any_payload(self):
        with patch.object(sup, 'capture', side_effect=OSError('capture unavailable')):
            self.assertRaises(OSError, self.run_capture)
        self.assertEqual(self.receipt(0)['status'], 'incomplete')
        self.assertEqual(self.receipt()['status'], 'failed')
        self.assertEqual(list(self.root.iterdir()), [])

    def test_same_size_tamper_before_finish(self):
        original = self.streams['install']

        def altered():
            (self.root/'provision').write_bytes(b'z'*len(b''.join(self.streams['provision'])))
            yield from original

        self.streams['install'] = altered()
        self.assertRaises(ValueError, self.run_capture)
        self.assertEqual(self.receipt()['status'], 'failed')
        self.assertIn('retained', self.receipt()['settlement'])

    def test_new_unexpected_file(self):
        def altered():
            (self.root/'extra').touch()
            yield b'provision'
            yield b'x'*8192
        self.streams['provision'] = altered()
        self.assertRaises(ValueError, self.run_capture)
        self.assertEqual(self.receipt()['status'], 'failed')

    def test_reject_insufficient_phase_budget_before_claim(self):
        from dataclasses import replace
        job = replace(self.job, streams=((3*rc.GIB, 'a'*64),) + self.job.streams[1:])
        with patch.object(sup, 'RELEASE_SHA256', job.binding()):
            self.assertRaisesRegex(ValueError, 'phase budget', sup.supervise, job, self.streams)
        self.assertFalse(self.logs.exists())
        self.assertFalse(self.root.exists())
