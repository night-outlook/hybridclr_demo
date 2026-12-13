"""Portable LV05 driver tests using committed LV03 and LV04 evidence."""
from contextlib import nullcontext
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch, Mock

import terminal_validation as v
from batch_contract import ContractError


class DriverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.archive = v.prior.read_archive()
        result, prior, data = cls.archive
        cls.package = data['inspect']['inspection']
        cls.binding = v.cv.CallerBinding(**prior['inspect']['evidence']['binding'])
        cls.signed = v.lv.build.fingerprint(prior['verified']['package']['signedImages'])

    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.workspace = self.root/'WORKSPACE.json'
        self.workspace.write_bytes(b'{}')
        self.project = self.root/'projects/candidate-release'
        (self.project/'Assets').mkdir(parents=True)
        self.runner = v.lv.pins('d'*40)
        generation = v.lv.src.GENERATION
        rows = []
        for name in ('R03TerminalPlayer.cs','R03EngineFrameDispatcher.cs'):
            path = self.project/'Assets'/name
            path.write_bytes((v.lv.build.HERE/'PlayerProject'/name).read_bytes())
            rows.append(dict(path='Assets/'+name,sha256=v.sha(path),
                             origin=dict(kind='R03IRPrimarySupplement', demoCommit=generation['hybridclr_demo'])))
        (self.project/'source-inputs.json').write_text(json.dumps(dict(repositories=generation,
            files=rows,demoCommit=generation['hybridclr_demo'])))
        (self.root/'prepared.json').write_text(json.dumps(dict(focused=True,variants=False,
            repositories=generation, projectFiles={r['path']:r['sha256'] for r in rows})))
        self.run = self.root/'run'
        package = dict(self.package,runner=self.runner,workspaceSha256=v.sha(self.workspace))
        self.mock(v.prior,'read_archive',return_value=self.archive)
        self.mock(v.lv.mb,'task')
        self.work = self.mock(v.lv.mb,'check_inputs',return_value=self.runner)
        self.audit = self.mock(v.cv,'inspect_package',return_value=(package,
            SimpleNamespace(binding=self.binding,project=self.project)))
        self.launch = self.mock(v.replay,'capture')
        self.replay = self.mock(v.replay,'replay',return_value=dict(observations=[
            dict(semantic=dict(firstFailure=c),imagesSha256=self.signed) for c in (21,13,13)]))

    def mock(self, module, key, **kw):
        p = patch.object(module,key,**kw)
        self.addCleanup(p.stop)
        return p.start()

    def args(self, phase):
        argv = [phase,'--workspace',str(self.workspace),'--demo',self.runner['hybridclr_demo']]
        if phase != 'inspect':
            pin = v.execute(self.args('inspect'))['inspectionSha256']
            argv.extend(['--inspection',pin,'--run',str(self.run)])
        if phase == 'replay':
            argv.extend(['--matrix','c'*64])
        return v.parse(argv)

    def test_checked_chains(self):
        current = v.execute(self.args('inspect'))['inspection']
        self.assertEqual(self.work.call_args.args[-1],v.prior.RETURN)
        self.assertEqual(current['package']['buildCandidate'],v.lv.pins(v.cv.previous.HANDOFF))
        self.assertEqual(len(current['managed']),2)
        self.assertEqual(current['signedImagesSha256'],self.signed)
        self.assertEqual(current['previousReturn'],v.prior.RETURN)
        self.assertFalse(current['runtimeAcceptance'])
        self.audit.return_value[0]['binding'] = 'f'*64
        with self.assertRaises(ContractError):
            v.execute(self.args('inspect'))

    def test_changed_managed_entry(self):
        (self.project/'Assets/R03EngineFrameDispatcher.cs').write_bytes(b'substituted')
        with self.assertRaises(ContractError):
            v.execute(self.args('inspect'))

    def test_fresh_launch_and_storage(self):
        args = self.args('play')
        self.mock(v.sys,'platform',new='darwin')
        self.run.mkdir()
        (self.run/'matrix.json').write_bytes(b'{}')
        self.mock(v.lv.space,'monitor',return_value=nullcontext(Mock(report=lambda: dict(samples=4))))
        result = v.execute(args)
        self.assertEqual(result['matrix'], v.sha(self.run/'matrix.json'))
        self.assertEqual(result['storage']['samples'],4)
        binding = self.launch.call_args.args[-1]
        self.assertIs(type(binding), v.lv.GenericBinding)
        self.assertEqual(binding.fingerprint(),v.cv.BINDING)
        self.assertEqual(self.audit.call_count,3)
        self.replay.assert_not_called()

    def test_no_launch_on_changed_inspection(self):
        args = self.args('play')
        self.mock(v.sys,'platform',new='darwin')
        args.inspection = '0'*64
        with self.assertRaises(ContractError):
            v.execute(args)
        self.launch.assert_not_called()

    def test_independent_replays(self):
        args = self.args('replay')
        self.assertEqual(v.execute(args), v.execute(args))
        self.assertEqual(self.replay.call_count,2)
        first = self.replay.return_value['observations'][0]
        first['semantic']['firstFailure'] = 15
        with self.assertRaises(ContractError):
            v.execute(args)
        first['semantic']['firstFailure'] = 21
        first['imagesSha256'] = '3'*64
        with self.assertRaises(ContractError):
            v.execute(args)
        self.launch.assert_not_called()
