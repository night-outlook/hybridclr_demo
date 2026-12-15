from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import resource_native_actions as a
import resource_off_replay as n


class ReplayTests(unittest.TestCase):
    def test_deps(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'unit.d'
            f.write_text('unit: file.c '+chr(92)+'\n a\\ b.h file.c\n')
            self.assertEqual(a.dependencies(f),['a b.h','file.c'])
            for bad in ('unit:', 'x: a', 'unit: $(x)', 'unit: a\nx: b'):
                f.write_text(bad)
                self.assertRaises(ValueError,a.dependencies,f)

    def test_inputs(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve()
            ledger=a.Inputs(root,root)
            (root/'file').write_text('before')
            ledger.bind('file')
            (root/'file').write_text('after')
            self.assertRaises(ValueError,ledger.bind,'file')
            (root/'redirect').symlink_to(Path(__file__).resolve())
            self.assertRaises(ValueError,ledger.bind,'redirect')

    def test_graph(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            f=root/'Library/Bee/Playeraa14284c.dag.json'
            f.parent.mkdir(parents=True)
            f.write_text('{}')
            self.assertRaisesRegex(ValueError,'graph pin',a.graph,root)

    def test_link(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'link.map'
            text=('# Object files:\n[ 0] linker synthesized\n[ 1] item.o\n[ 2] '+
                  str(a.ARCHIVE)+'(lib.o)\n[ 3] /sdk/libSystem.tbd\n# Sections:\n')
            f.write_bytes(text.encode()+b'\xff\x80')
            self.assertEqual(a.link_inputs(f,['item.o'])[1],['/sdk/libSystem.tbd'])
            self.assertRaises(ValueError,a.link_inputs,f,['other.o'])
            f.write_bytes(text.replace('baselib.a','libclang_rt.osx.a').encode())
            self.assertRaises(ValueError,a.link_inputs,f,['item.o'])
            f.write_bytes(text.replace('item.o',chr(128)).encode('latin1'))
            self.assertRaises(UnicodeDecodeError,a.link_inputs,f,['item.o'])
            f.write_text(text.replace('baselib.a','another.a'))
            self.assertRaises(ValueError,a.link_inputs,f,['item.o'])

    def test_budget(self):
        rows={str(i):i for i in range(100)}
        raw=sum(rows.values())
        pin=n.sha(n.json.dumps(rows,sort_keys=True,separators=(',',':')).encode())
        self.assertLessEqual(n.RAW+n.cold.HELD+n.LIMIT,36*n.GIB)
        with patch.object(n,'RAW',raw),patch.object(n,'ROSTER',pin):
            for entry,starting,floor in [(True,True,66),(False,True,65),(False,False,65)]:
                size=0 if entry else n.MIB
                s=SimpleNamespace(rows=rows if entry else {**rows,n.TASK:size},whole=raw+size,
                           free=floor*n.GIB+n.LOGS-(0 if starting else size),logs=n.LOGS)
                self.assertEqual(n.capacity(s,entry,starting)['charged'],raw+size+n.cold.HELD)
                self.assertRaises(ValueError,n.capacity,s,not entry,starting)
                s.free-=1
                self.assertRaises(ValueError,n.capacity,s,entry,starting)

    def test_observed_pressure(self):
        limit=65*n.GIB+n.LOGS-n.MIB
        for first,second in ((limit-1,limit),(limit,limit-1)):
            guard=n.Pressure()
            with patch.object(n.shutil,'disk_usage',side_effect=[SimpleNamespace(free=first),
                                                                 SimpleNamespace(free=second)]) as usage:
                if first==limit:
                    guard.sample(n.MIB,n.SIZE)
                self.assertRaisesRegex(ValueError,'pressure',guard.sample,n.MIB,n.SIZE)
                self.assertEqual(guard.low,limit-1)
                self.assertRaisesRegex(ValueError,'previous pressure',guard.sample,n.MIB,n.SIZE)
                self.assertEqual(usage.call_count,1+(first==limit))

    def test_revocation(self):
        job=SimpleNamespace(lock_sha256='x',workspace_sha256='x',operator=n.LV,task=n.TASK)
        session=dict(role=n.ROLE,status='RUNNING',sessionIdentifier=n.LV,currentTaskId=n.TASK)
        state=dict(activeTasks={n.ROLE:n.TASK})
        status=dict(status='RUNNING')
        records={n.ROLE+'.json':session,'STATE.json':state,'status.json':status}
        workers={}
        with tempfile.TemporaryDirectory() as tmp,patch.object(n,'COORD',Path(tmp)), \
             patch.object(n,'processes',return_value=workers),patch.object(n,'digest',return_value='x'), \
             patch.object(n,'parse',side_effect=lambda f:records[f.name]):
            n.active('x',job)
            for obj,key in ((session,'status'),(session,'currentTaskId'),(status,'status'),(state,'activeTasks')):
                with patch.dict(obj,{key:None}):
                    self.assertRaisesRegex(ValueError,'assignment withdrawn',n.active,'x',job)
            workers[3]=(1,2,(),'Unity')
            self.assertRaisesRegex(ValueError,'competing worker',n.active,'x',job)

    def test_application(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve()
            src=root/'base'
            src.mkdir()
            (src/'item').write_text('one')
            before=a.inventory(src)
            (src/'item').write_text('two')
            after=a.inventory(src)
            self.assertNotEqual(a.tree(before),a.tree(after))
            self.assertRaises(ValueError,a.compare,before,after,{a.NATIVE})
            a.compare(before,after,{'item'})
            (src/'extra').symlink_to('item')
            self.assertRaises(ValueError,a.inventory,src)

    def test_trace(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'trace'
            objects=[str(i)+'.o' for i in range(425)]
            rows=objects+[str(i)+'.tbd' for i in range(45)]+[
                str(a.RUNTIME)+'('+str(i)+'.o)' for i in range(288)]
            path.write_text('\n'.join(rows))
            self.assertEqual(len(a.trace(path,objects)[1]),288)
            rows[-1]=rows[-2]
            path.write_text('\n'.join(rows))
            self.assertRaises(ValueError,a.trace,path,objects)

    def test_directory(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d).resolve()
            before=a.inventory(root)
            empty=root/'empty'
            empty.mkdir()
            empty.chmod(0o755)
            after=a.inventory(root)
            self.assertEqual(a.original_tree(before),a.original_tree(after))
            self.assertNotEqual(a.tree(before),a.tree(after))
            self.assertRaises(ValueError,a.compare,before,after,set())
            empty.chmod(0o700)
            self.assertRaises(ValueError,a.compare,after,a.inventory(root),set())

    def test_runtime_swap(self):
        with patch.object(a,'members',return_value={}),patch.object(a.Inputs,'bind',
                side_effect=[a.ARCHIVE_HASH,a.RUNTIME_HASH,a.ARCHIVE_HASH,'changed']):
            self.assertRaisesRegex(ValueError,'changed archive',a.bind_members,a.Inputs(None,None),[])

    def test_setup_guard(self):
        with tempfile.TemporaryDirectory() as d,patch.object(n,'hdi') as hdi:
            from unittest.mock import Mock
            for k in range(2):
                guard=Mock(side_effect=[None]*k+[ValueError('stop')])
                with self.assertRaisesRegex(ValueError,'stop'):
                    with n.mount(n.IMAGE,Path(d).resolve()/str(k),lambda:[],n.SIZE,guard=guard):
                        self.fail('entered')
            hdi.assert_not_called()
