import io
import os
import tarfile
import unittest
from dataclasses import replace
from unittest.mock import patch

import resource_editor_admission as a
from resource_capacity import GIB, LOGS, Snapshot
from resource_editor_admission import RAW
from resource_registry import contents


class AdmissionTests(unittest.TestCase):
    def setUp(self):
        self.rows = {str(i):1 for i in range(88)}
        self.rows['0'] += RAW-88
        self.entry = Snapshot('b'*64, 1, self.rows, RAW, 73*GIB+LOGS, 0)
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
        self.assertEqual(a.capacity(self.sample(GIB), False)['charged'], 29475672064)
        self.assertRaises(ValueError, a.capacity, self.sample(GIB+1), False)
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

    def test_outstanding(self):
        self.assertRaises(ValueError, a.capacity, self.sample(GIB+1), False, True)
        self.assertEqual(a.capacity(self.sample(a.LIMIT),False,False)['used'],a.LIMIT)
        self.assertRaises(ValueError,a.capacity,self.sample(a.LIMIT+1),False,False)
        self.assertRaises(ValueError,a.capacity,replace(self.sample(1),free=72*GIB+LOGS-2),False,False)

    def test_failed_final_measurement_preserves_first_failure(self):
        from unittest.mock import Mock
        state = a.SimpleNamespace(log=Mock(),root=True,stop=Mock(),monitor=None,
                                  problem=None,low=1,inner=1)
        with patch.object(a,'execute',side_effect=ValueError('original')), \
                patch.object(a,'detach',side_effect=RuntimeError('busy')), \
                patch.object(a,'final_image') as image, \
                patch.object(a,'sample',side_effect=ValueError('accounting')):
            self.assertRaisesRegex(ValueError,'original',a.run,state)
            image.assert_called_once()
            events = [call.args[0] for call in state.log.call_args_list]
            self.assertEqual(events,['failure','unknown','unknown','terminal'])

    def test_raw_before_limits(self):
        from unittest.mock import Mock
        state = a.SimpleNamespace(log=Mock(),binding='x',anchor=(1,2))
        with patch.object(a,'measure',return_value=self.sample(7*GIB)),patch.object(a,'authorize') as auth:
            self.assertRaises(ValueError,a.sample,state,False,False)
            self.assertEqual(state.log.call_args.args[0],'inventory')
            auth.assert_not_called()

    def test_helper_outlives_leader(self):
        state = a.SimpleNamespace(pid=101,seen={})
        with patch.object(a,'processes',return_value={102:(1,101,('a',),'helper'),103:(102,103,('b',),'child')}):
            self.assertEqual(a.census(state),{102,103})
        with patch.object(a,'processes',return_value={103:(1,103,('b',),'child')}):
            self.assertEqual(a.census(state),{103})
        with patch.object(a,'processes',side_effect=OSError):
            self.assertRaises(OSError,a.census,state)

    def test_spent(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder, patch.object(a,'LOG',a.Path(folder)), \
                patch.object(a,'authorize',return_value='assigned'),patch.object(a,'execute') as run:
            self.assertRaises(FileExistsError,a.main)
            run.assert_not_called()

    def test_package_records(self):
        import resource_editor_evidence as e
        expected = {'p':('p@1','1','/known','Packages/p')}
        row = '\n- packageId: p@1\n  source: 1\n  resolvedPath: /known\n  name: p\n  assetPath: Packages/p'
        e.check_records(row,expected)
        for bad in (row+row,row.replace('/known','/other'),row.replace('source: 1','source: 2')):
            self.assertRaises(ValueError,e.check_records,bad,expected)

    def test_output_conflicts(self):
        import resource_editor_evidence as e
        contents = '-out:"foo.dll"\n-refout:"foo.ref.dll"\n/additionalfile:"foo.UnityAdditionalFile.txt"'
        self.assertEqual(e.response('/project','foo.dll',contents,''),[])
        for item in ('-out:"else.dll"', '/out:other.dll', '@else.rsp'):
            self.assertRaises(ValueError,e.response,'/project','foo.dll',contents+'\n'+item,'')
        self.assertRaises(ValueError,e.command,{'Action':f'tool {e.DOTNET} exec {e.CSC}'},'foo.dll')

    def test_serialized_launch(self):
        from contextlib import ExitStack
        state = a.SimpleNamespace(problem=None,gate=a.threading.RLock(),device='dev',job=None)
        def latch():
            with state.gate:
                state.problem = 'identity stop'
            return {}
        def start():
            return a.spawn(state,[],None,{},None)
        with ExitStack() as stack:
            def mock(obj,key):
                return stack.enter_context(patch.object(obj,key))
            census = mock(a,'processes')
            create = mock(a.sp,'Popen')
            mock(a,'pressure')
            sample = mock(a,'sample')
            mock(a,'verify_owner')
            mock(a,'mount_device').return_value = 'dev'
            space = mock(a.shutil,'disk_usage')
            mock(a,'IMAGE').lstat.return_value.st_blocks = GIB//512
            census.side_effect = latch
            self.assertRaisesRegex(ValueError,'identity stop',start)
            census.side_effect = None
            census.return_value = {}
            self.assertRaisesRegex(ValueError,'identity stop',start)
            state.problem = None
            space.return_value.free = 5260*a.MIB-1
            self.assertRaisesRegex(ValueError,'launch budget',start)
            space.return_value.free = 72*GIB+LOGS
            sample.side_effect = ValueError('staged budget')
            self.assertRaisesRegex(ValueError,'staged budget',start)
            create.assert_not_called()
            sample.side_effect = None
            self.assertEqual(start(),create.return_value)
            create.assert_called_once()
            self.assertEqual(state.pid,create.return_value.pid)

    def test_outstanding_is_never_refilled(self):
        self.assertEqual(a.live_floor(0),72*GIB+LOGS)
        self.assertEqual(a.live_floor(a.SIZE),72*GIB+LOGS-a.SIZE)
        for n in (-1,a.SIZE+8*a.MIB+1):
            self.assertRaises(ValueError,a.live_floor,n)
        self.assertEqual(a.capacity(self.entry,True)['reserved'],33*GIB-52228096)

    def test_private_cache_census(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            base = a.Path(tmp).resolve()
            f = base/'package.tgz'
            rows = {f.name:[3,a.sha(b'abc')]}
            self.assertRaises(ValueError,a.npm_check,base,rows)
            f.write_bytes(b'abc')
            original = a.npm_check(base,rows)
            f.write_bytes(b'abd')
            self.assertRaises(ValueError,a.npm_check,base,rows)
            f.rename(base/'old')
            f.write_bytes(b'abc')
            self.assertRaises(KeyError,a.npm_check,base,rows)
            (base/'old').unlink()
            self.assertNotEqual(a.npm_check(base,rows),original)

    def test_response_payload(self):
        import resource_editor_evidence as e
        node = dict(ActionType='WriteFile',Outputs=['a.rsp'],Annotation='WriteText a.rsp',
                    PayloadOffset=1,PayloadLength=2)
        e.payload(b'XYZ',node,'a.rsp',b'YZ')
        for bad in (dict(PayloadOffset=-1),dict(PayloadLength=3),dict(ActionType='Run')):
            self.assertRaises(ValueError,e.payload,b'XYZ',dict(node,**bad),'a.rsp',b'YZ')
        self.assertRaises(ValueError,e.payload,b'XYZ',node,'a.rsp',b'YX')
