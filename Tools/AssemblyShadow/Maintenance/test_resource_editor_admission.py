import io
import os
import tarfile
import unittest
from dataclasses import replace
from unittest.mock import patch

import resource_editor_admission as a
from resource_capacity import GIB, LOGS, RAW, Snapshot
from resource_registry import contents


class AdmissionTests(unittest.TestCase):
    def setUp(self):
        self.rows = {str(i):1 for i in range(86)}
        self.rows['0'] += RAW-86
        self.entry = Snapshot('b'*64, 1, self.rows, RAW, 74*GIB+LOGS, 0)
        p = patch.object(a, 'ROSTER', a.sha(a.json.dumps(self.rows, sort_keys=True, separators=(',', ':')).encode()))
        p.start()
        self.addCleanup(p.stop)

    def sample(self, n):
        return replace(self.entry, rows={**self.rows,a.TASK:n}, whole=RAW+n)

    def test_one_use(self):
        with patch.dict(os.environ, CODEX_THREAD_ID='wrong'):
            self.assertRaises(ValueError, a.authorize)
        self.assertRaises(ValueError, a.capacity, self.sample(0), True)
        self.assertRaises(ValueError, a.capacity, self.entry, False)

    def test_limits(self):
        self.assertFalse(a.capacity(self.entry, True)['ordinary'])
        self.assertEqual(a.capacity(self.sample(2*GIB), False)['charged'], 23514484736)
        self.assertRaises(ValueError, a.capacity, self.sample(2*GIB+1), False)
        self.assertRaises(ValueError, a.capacity, replace(self.entry, free=self.entry.free-1), True)
        self.assertRaises(ValueError, a.capacity, replace(self.entry, logs=LOGS+1), True)

    def test_custody(self):
        changed = dict(self.rows)
        changed['0'] -= 1
        changed['1'] += 1
        self.assertRaises(ValueError, a.capacity, replace(self.entry, rows=changed), True)
        self.assertRaises(ValueError, a.capacity, replace(self.entry, whole=RAW+1), True)

    def test_reject_archive_paths(self):
        for bad in ('package/../x','other/name','package/double//name','package/link'):
            raw = io.BytesIO()
            with tarfile.open(fileobj=raw, mode='w') as tar:
                member = tarfile.TarInfo(bad)
                if bad.endswith('link'):
                    member.type = tarfile.SYMTYPE
                tar.addfile(member)
            raw.seek(0)
            with tarfile.open(fileobj=raw) as tar:
                self.assertRaises(ValueError, contents, tar)
