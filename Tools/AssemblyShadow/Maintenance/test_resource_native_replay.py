from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import resource_native_actions as a
import resource_native_replay as n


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
            f.write_text(text)
            self.assertEqual(a.link_inputs(f,['item.o'])[1],['/sdk/libSystem.tbd'])
            self.assertRaises(ValueError,a.link_inputs,f,['other.o'])
            f.write_text(text.replace('baselib.a','another.a'))
            self.assertRaises(ValueError,a.link_inputs,f,['item.o'])

    def test_budget(self):
        rows={str(i):i for i in range(96)}
        raw=sum(rows.values())
        pin=n.sha(n.json.dumps(rows,sort_keys=True,separators=(',',':')).encode())
        self.assertLessEqual(n.RAW+n.cold.HELD+n.LIMIT,33*n.GIB)
        with patch.object(n,'RAW',raw),patch.object(n,'ROSTER',pin):
            for entry,starting,floor in [(True,True,66),(False,True,65),(False,False,65)]:
                size=0 if entry else n.MIB
                s=SimpleNamespace(rows=rows if entry else {**rows,n.TASK:size},whole=raw+size,
                           free=floor*n.GIB+n.LOGS-(0 if starting else size),logs=n.LOGS)
                self.assertEqual(n.capacity(s,entry,starting)['charged'],raw+size+n.cold.HELD)
                self.assertRaises(ValueError,n.capacity,s,not entry,starting)
                s.free-=1
                self.assertRaises(ValueError,n.capacity,s,entry,starting)
