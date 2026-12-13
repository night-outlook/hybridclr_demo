"""Portable LV04 tests. S metadata and LV03 reports are real, launches are simulated."""
from contextlib import ExitStack, nullcontext
from pathlib import Path
from struct import unpack_from
from types import SimpleNamespace
import unittest
from unittest.mock import patch, Mock

import admission_inventory as archive
from batch_contract import ContractError
import caller_validation as cv
from test_caller_player import plans


class ValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rel = 'Contents/Resources/Data/il2cpp_data/Metadata/global-metadata.dat'
        cls.raw = archive.git(archive.DEMO, 'cat-file', 'blob',
                              archive.TREE+':batch/builds/candidate-release/R03Isolated.app/'+cls.rel)

    def test_physical(self):
        self.assertEqual(cv.physical(self.raw), dict(metadataVersion=31, referenceIndex=1,
                         references={'A':['mscorlib','B'], 'B':['mscorlib']}))
        raw = bytearray(self.raw)
        meta = cv.read_native_metadata_bytes(raw)
        a, = [r['assemblyIndex'] for r in meta['nativeAssemblyIdentities'] if r['name'] == 'A']
        start, = unpack_from('<i', raw, 176)
        ref, = unpack_from('<i', raw, 192)
        offset = ref+4*unpack_from('<i', raw, start+64*a+8)[0]
        raw[offset:offset+8] = raw[offset+4:offset+8] + raw[offset:offset+4]
        with self.assertRaises(ContractError):
            cv.physical(bytes(raw))

    def test_inspection_separates_package_and_runner(self):
        result, old, data = cv.previous.read_archive()
        generation = SimpleNamespace(binding=cv.lv.GenericBinding(**data['inspect']['evidence']['binding']))
        args = SimpleNamespace(demo='a'*40, workspace=Path('workspace'))
        with ExitStack() as stack:
            def mock(module, attr, **kwargs):
                return stack.enter_context(patch.object(module, attr, **kwargs))
            mock(cv, 'workspace', return_value=cv.lv.pins(args.demo))
            mock(cv.lv.build, 'POOL', new=Path(result['control']).parent)
            mock(cv.lv.mb, 'task')
            mock(cv.lv, 'reconstruct', return_value=generation)
            audit = mock(cv.lv.campaign, 'audit', return_value=data['verified'])
            mock(cv, 'read', return_value=dict(files={self.rel:cv.lv.methods.sha_bytes(self.raw)}))
            mock(cv, 'file', return_value=Mock(read_bytes=lambda: self.raw))
            mock(cv, 'sha', return_value=cv.PACKAGE)
            report, package = cv.inspect(args)
            self.assertEqual(report['buildCandidate'], cv.lv.pins(cv.previous.HANDOFF))
            self.assertEqual(report['runner']['hybridclr_demo'], args.demo)
            self.assertEqual(report['installed']['referenceIndex'], 1)
            self.assertEqual(package.binding.fingerprint(), cv.BINDING)
            self.assertIs(package.binding.caller, True)
            audit.return_value = dict(data['verified'], index='1'*64)
            with self.assertRaises(ContractError):
                cv.inspect(args)

    def simulate(self, phase):
        summary = dict(control='/control', runner='candidate')
        generation = SimpleNamespace(binding=SimpleNamespace(trial='/trial'))
        argv = [phase, '--demo', 'd'*40, '--workspace','/workspace','--inspection',
                cv.lv.build.fingerprint(summary),'--graph','/graph','--graph-sha','a'*64,'--run','/run']
        if phase == 'replay':
            argv.extend(['--matrix', 'b'*64])
        stack = ExitStack()
        self.addCleanup(stack.close)
        def mock(module, attr, **kwargs):
            return stack.enter_context(patch.object(module, attr, **kwargs))
        mock(cv.sys, 'platform', new='darwin')
        self.inspect = mock(cv, 'inspect', return_value=(summary, generation))
        mock(cv.lv.mb, 'task')
        self.verify = mock(cv.graph, 'verify', return_value=plans())
        mock(cv.lv.space, 'monitor', return_value=nullcontext(Mock(report=lambda: {})))
        self.launch = mock(cv.lv.campaign.player, 'run')
        mock(cv, 'sha', return_value='b'*64)
        mock(cv, 'file')
        return cv.parse(argv)

    def test_no_launch_after_drift(self):
        args = self.simulate('play')
        pin = args.inspection
        args.inspection = '0'*64
        with self.assertRaises(ContractError):
            cv.execute(args)
        self.verify.assert_not_called()
        args.inspection = pin
        self.verify.return_value['versions']['instance']['order'].reverse()
        with self.assertRaises(ContractError):
            cv.execute(args)
        self.launch.assert_not_called()

    def test_launch_and_post_check(self):
        args = self.simulate('play')
        self.assertEqual(cv.execute(args)['matrix'], 'b'*64)
        self.assertEqual(self.launch.call_args.kwargs['graph'], plans())
        self.assertEqual(self.verify.call_count, 2)
        self.assertEqual(self.inspect.call_count, 2)
        initial = self.inspect.return_value
        self.inspect.side_effect = [initial, (dict(initial[0],runner='changed'), initial[1])]
        with self.assertRaises(ContractError):
            cv.execute(args)

    def test_replay_requires_join(self):
        args = self.simulate('replay')
        record = dict(result='Reconciled', profile=dict(observations=[]))
        with patch.object(cv.lv.campaign, 'reconcile', return_value=record), self.assertRaises(ContractError):
            cv.execute(args)
        self.launch.assert_not_called()

    def test_mac_only(self):
        args = self.simulate('play')
        with patch.object(cv.sys,'platform','linux'), self.assertRaises(ContractError):
            cv.execute(args)
        self.launch.assert_not_called()
        self.inspect.assert_not_called()
