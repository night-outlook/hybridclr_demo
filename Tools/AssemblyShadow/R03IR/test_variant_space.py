"""Synthetic supervised records. No host pool or build tools required."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import variant_space as check


class HistoricalSpace(unittest.TestCase):
    def test_published_roster_and_capacity(self):
        sample, pins = check.roster()
        self.assertEqual(len(pins), 8)
        self.assertFalse({'775fdf14', '7c4a1829', '36f5761d'} & {k[:8] for k in pins})
        self.assertEqual(sum(p['libraryBytes'] for p in pins.values()), 1643016192)
        self.assertEqual(len({sha for pin in pins.values() for sha in pin['pins']}), 8)
        result = check.capacity(sample)
        self.assertEqual(result['poolHeadroomBytes'], 565686272)
        self.assertEqual(result['plans']['build']['poolShortfallBytes'], 105402368)
        self.assertFalse(result['plans']['build']['fits'])
        self.assertTrue(result['plans']['player']['fits'])

    def test_missing_or_changed_archive(self):
        with patch.object(check, 'git', return_value=b'{}'), self.assertRaises(RuntimeError):
            check.roster()

    def test_paths(self):
        for rel in ('Library/Other/test.o', 'Library/Bee/../name.o', '/Library/Bee/a.o', 'Library/Bee//a.o'):
            with self.subTest(rel=rel), self.assertRaises(RuntimeError):
                check.output(Path('/task'), rel)

    def test_only_distinct_private_path_mode_hash_matches(self):
        item = dict(sha256='a', device=3, inode=4, mode=420, links=1, bytes=48, allocatedBytes=4096)
        second = dict(item, inode=5)
        def count(other, name='a.o'):
            result = check.duplicates({'first':{'a.o':item}, 'second':{name:other}})
            return result['first']['count']
        self.assertEqual(count(second), 1)
        self.assertEqual(count(second, 'b.o'), 0)
        for change in [dict(sha256='b'), dict(mode=493), dict(inode=4), dict(links=2)]:
            self.assertEqual(count(dict(second, **change)), 0)

    def test_three_matches_count_as_one_group(self):
        groups = []
        row = dict(sha256='a', device=3, mode=420, links=1, bytes=48, allocatedBytes=4096)
        data = {str(i):{'a.o':dict(row,inode=i)} for i in range(1,4)}
        data['4'] = {'a.o':dict(row,inode=4,bytes=50)}
        matches = check.duplicates(data,groups)
        self.assertEqual(groups,[dict(path='a.o',mode=420,sha256='a',bytes=48,
                                      allocations={'1':4096,'2':4096,'3':4096})])
        self.assertEqual(matches['1']['peers'],{'2':1,'3':1})
        self.assertEqual(matches['4']['count'],0)

    def test_cli_no_credit(self):
        for result, code in [('Inventoried', 0), ('Incomplete', 2)]:
            out = StringIO()
            with patch.object(check, 'inspect', return_value=dict(result=result)), redirect_stdout(out):
                self.assertEqual(check.main(), code)
            report = json.loads(out.getvalue())
            self.assertFalse(report['retirementAuthorized'] or report['executionAuthorized'])
            self.assertEqual(report['cleanupCreditBytes'], 0)


class LegacyActions(unittest.TestCase):
    def setUp(self):
        self.root = root = Path('/task')
        self.obj, self.pch, self.img = obj, pch, img = tuple(
            'Library/Bee/'+s for s in ('file.o','prefix.pch','GameAssembly.dylib'))
        path = str(root/img)
        identity = dict(resolved=path, sha256='image', device=1, inode=42)
        self.data = data = {
            'link-inputs.json':dict(artifacts={obj:'object', pch:'header'}),
            'selection.json':dict(trace='trace', linkMap='map', linked='image'),
            'link.map':'map', 'copy-inputs.json':dict(inputs={path:identity}),
            '1.inputs.json':dict(paths=['source'],pch={}),
            '2.inputs.json':dict(paths=['source'],pch={pch:'header'}),
        }
        def command(name, args):
            data[name+'.command.json'] = dict(argv=args,start=1,cwd=str(root))
            data[name+'.exit.json'] = dict(exit=0,end=2)
            data[name+'.log'] = 'trace'
        clang = check.build.CLANG
        command('1', [clang,'-c','-MD','-o',str(root/pch)])
        command('2', [clang,'-c','-MD','-include-pch',str(root/pch),'-o',str(root/obj)])
        command('link', [clang,obj,'-o',img])
        self.files = {}
        for name, rel in zip(('3','4','5'), (check.GAME,'Contents/Frameworks/UnityPlayer.dylib',
                                             'Contents/MacOS/R03Isolated')):
            command(name, ['tool','invoke_static_method',str(root/(name+'.info'))])
            out = str(root/'R03Isolated.app'/rel)
            data[name+'.inputs.json'] = {path:identity.copy()} if name == '3' else {}
            data[name+'.outputs.json'] = {out:dict(sha256=name)}
            data[name+'.info'] = {check.build.INFO:dict(targets=[out],inputs=[path])}
            self.files[rel] = name

    def run_checks(self):
        with patch.dict(check.COUNTS, compile=1, pch=1), patch.object(
                check, 'observe', return_value=dict(bytes=1, allocatedBytes=4096, device=1, inode=42)):
            return check.actions(self.root, self.data, self.data.__getitem__, {}, self.files)

    def test_excludes_dependencies(self):
        outputs, deps = self.run_checks()
        self.assertEqual(set(outputs), {self.obj,self.pch,self.img})
        self.assertEqual(deps['count'], 2)

    def test_wrong_pch(self):
        self.data['2.inputs.json']['pch'][self.pch] = 'different'
        with self.assertRaises(RuntimeError):
            self.run_checks()

    def test_unsigned_drift(self):
        self.data['3.inputs.json'][str(self.root/self.img)]['sha256'] = 'different'
        with self.assertRaises(RuntimeError):
            self.run_checks()

    def test_wrong_link(self):
        self.data['link.command.json']['argv'].append(self.obj)
        with self.assertRaises(RuntimeError):
            self.run_checks()

    def test_failed_action(self):
        self.data['2.exit.json']['exit'] = 1
        with self.assertRaises(RuntimeError):
            self.run_checks()


if __name__ == '__main__':
    unittest.main()
