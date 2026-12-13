"""Synthetic ordinary-control observations and temporary copies of the S inputs."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import modifier_ordinary as ordinary
from admission_inventory import fixture
from audit_s_graph import BASE, read as archived
from batch_contract import ContractError, loads, sha
from build_capture import read
from focused_player import cases
from focused_tail import instrument_tail
from m04_metadata import read_identity


class OrdinaryTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.folder = self.root/'inputs'
        self.targets = [ordinary.target(self.folder, label, create=True) for label in ordinary.CASES]

    def test_rename_only(self):
        expected = ('924c11b47f9f8449b60e62e56121f3b93147b4b8b111293cfc25fab4f20b6a84',
                    'dfd6790ff4f2895938de1fa920ee0a94ab7c648c8de7d9e030db977440a8723e')
        self.assertEqual(len({r['name'] for r in self.targets}), 2)
        for index, row in enumerate(self.targets):
            source = fixture('M07', ('baseline', 'target')[index])
            path = Path(row['path'])
            image = read_identity(path)
            self.assertEqual(image['name'], row['name'])
            self.assertEqual(image['mvid'], source['mvid'])
            self.assertEqual(path.read_bytes().replace(row['name'].encode(), b'R03Contract'), source['data'])
            self.assertEqual(row['sha256'], expected[index])
            self.assertEqual(sha(path), expected[index])
            with self.assertRaises(FileExistsError):
                ordinary.target(self.folder, ordinary.CASES[index], create=True)
        with self.assertRaises(ContractError):
            ordinary.target(self.folder, '../outside', create=True)
        path.chmod(0o600)
        path.write_bytes(source['data'])
        with self.assertRaises(ContractError):
            ordinary.target(self.folder, ordinary.CASES[1])

    def project(self, enabled):
        role = 'candidate-release' if enabled else 'candidate-off'
        project = self.root/'projects'/role
        (project/'Assets').mkdir(parents=True)
        (project/'.r03-isolated-project').touch()
        player = project/ordinary.RELATIVE
        player.write_bytes(ordinary.PLAYER.read_bytes())
        manifest = project/'source-inputs.json'
        row = dict(path=ordinary.RELATIVE, origin='Primary source', sha256=sha(player))
        manifest.write_text(json.dumps(dict(files=[row])))
        config = self.root/'builds'/role/'config.json'
        config.parent.mkdir(parents=True)
        overlay = self.root/(role+'.cpp')
        overlay.write_text('// original\n')
        config.write_text(json.dumps(dict(overlayPath=str(overlay), overlaySha256=sha(overlay),
                          projectPath=str(project), featureEnabled=enabled, cppConfiguration='Release',
                          diagnosticsLevel=2 if enabled else 0, sourceManifestSha256=sha(manifest))))
        if enabled:
            instrument_tail(project, config, self.root)
        return project, player, manifest, config

    def test_instrument_both_preserving_tail_and_reject_rehashed_edit(self):
        for enabled in (True, False):
            project, player, manifest, config = self.project(enabled)
            previous = player.read_text()
            ordinary.instrument(project, config)
            ordinary.check(project, read(config), enabled)
            text = player.read_text()
            self.assertEqual(text.replace(ordinary.CLASS, '').replace(ordinary.BRANCH, ''), previous)
            self.assertLess(text.index('Assembly.Load('), text.index('if (request.noPatch)'))
            self.assertLess(text.index('Input DLL hash mismatch'), text.index('Assembly.Load('))
            self.assertNotIn('.Invoke(', ordinary.BRANCH)
            self.assertNotIn('AssemblyShadowRuntime', ordinary.BRANCH)
            self.assertEqual('R03_TailOpen' in text, enabled)
            with self.assertRaises(ContractError):
                ordinary.check(project, config, not enabled)
            with self.assertRaises(ContractError):
                ordinary.instrument(project, config)
            player.write_text(text.replace('keep.MetadataToken', '0'))
            data = read(manifest)
            data['files'][0]['sha256'] = sha(player)
            manifest.write_text(json.dumps(data))
            config.write_text(json.dumps(dict(read(config), sourceManifestSha256=sha(manifest))))
            with self.assertRaises(ContractError):
                ordinary.check(project, config, enabled)

    def test_unexpected_source_not_overwritten(self):
        project, player, manifest, config = self.project(False)
        player.write_text('unexpected')
        before = [sha(p) for p in (player, manifest, config)]
        with self.assertRaises(ContractError):
            ordinary.instrument(project, config)
        self.assertEqual([sha(p) for p in (player, manifest, config)], before)

    def sample(self, index=0, enabled=True):
        role = 'candidate-release' if enabled else 'candidate-off'
        template, = [c for c in cases(role) if c['outcome'] == 'baseline']
        folder = BASE/'players'/template['id']
        case = dict(template, id=ordinary.CASES[index], ordinary=True)
        dll = self.targets[index]
        identity = read_identity(Path(dll['path']))
        req = dict(archived(folder/'request.json'), caseId=case['id'], roots=[dll['name']], dlls=[dll])
        obs = dict(kind='M07OrdinaryLoad', inputMvid=identity['mvid'], inputSha256=dll['sha256'],
                   assembly=identity['name'], owner='R03.Node', method='Keep', token=0x06000002,
                   parameter='System.Int32', returnType='System.Int32')
        raw = dict(archived(folder/'raw.json'), caseId=case['id'], requestSha256='synthetic',
                   nativeMethod=json.dumps(obs))
        if enabled:
            diag = loads(raw['diagnostics'])
            diag['ordinaryAssemblies'].append(dict(name=dll['name'], isInterpreter=True))
            raw['diagnostics'] = json.dumps(diag)
        return req, raw, case, 'synthetic', raw['pid']

    def test_both_sides_and_features(self):
        for enabled in (True, False):
            for index in (0, 1):
                result = ordinary.verify(*self.sample(index, enabled))
                self.assertEqual(result['scope'], 'OrdinaryMetadataOnly')
                self.assertEqual(result['nativeCalls'], 0)
                self.assertFalse(result['modifierCountObserved'])
                self.assertFalse(result['runtimeAcceptance'])

    def test_identity_and_shadow_drift(self):
        args = self.sample()
        for index, delta in ((0, dict(noPatch=False)), (0, dict(dlls=[self.targets[1]])),
                             (0, dict(invokeAssembly=self.targets[0]['name'])), (0, dict(observeMethod=True)),
                             (1, dict(nativeMethod='')), (1, dict(requestSha256='changed')), (1, dict(pid=2)),
                             (1, dict(published=True)), (1, dict(finalState=6)), (1, dict(delegateResult=42)),
                             (1, dict(steps=[dict(phase='Begin', code=0, state=2)])),
                             (2, dict(role='candidate-off')), (2, dict(ordinary=False))):
            changed = deepcopy(args)
            changed[index].update(delta)
            with self.subTest(delta=delta), self.assertRaises(ContractError):
                ordinary.verify(*changed)
        obs = loads(args[1]['nativeMethod'])
        for delta in (dict(parameter='System.Int64'), dict(inputMvid=''), dict(inputSha256=''),
                      dict(assembly='R03Contract'), dict(owner='R03.Other'), dict(method='Other'),
                      dict(token=0x06000003), dict(invoked=True), dict(mapped=True)):
            args[1]['nativeMethod'] = json.dumps(dict(obs, **delta))
            with self.subTest(delta=delta), self.assertRaises(ContractError):
                ordinary.verify(*args)

    def test_diagnostics_match_feature(self):
        for enabled in (False, True):
            args = self.sample(1, enabled)
            raw = args[1]
            diag = loads(raw['diagnostics'])
            for delta in (dict(enabled=not enabled), dict(generation=1), dict(staged=1),
                          dict(ordinaryAssemblies=[] if enabled else [dict(name='Other')])):
                raw['diagnostics'] = json.dumps(dict(diag, **delta))
                with self.subTest(delta=delta), self.assertRaises(ContractError):
                    ordinary.verify(*args)


if __name__ == '__main__':
    unittest.main()
