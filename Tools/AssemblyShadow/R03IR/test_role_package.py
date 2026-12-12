"""File-backed mutations of the retained post-build records. All build calls are stubs."""
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import role_package as role
import supervised_build as build
import test_supervised_build as fixtures
from batch_contract import ContractError


class PackageTests(unittest.TestCase):
    def setUp(self):
        fixture = fixtures.ObservationTests()
        fixture.setUp()
        self.addCleanup(fixture.doCleanups)
        self.root, self.project = fixture.root, fixture.project
        self.image = fixture.native()
        self.trial = self.root.parent/'trial'
        fixture.project = self.trial/'builds/candidate-release'
        old, self.graph = fixture.signing_graph(self.image)
        self.app = self.root/old.name
        # The staged preferences source was removed after generation. Only this exact
        # resource may use its original copy. Make it a real expected signing input.
        prefs = old/role.PREFS
        prefs.parent.mkdir(parents=True)
        prefs.write_text('original')
        payload = Path(self.graph['PayloadsFile'])
        node = self.graph['Nodes'][-2]
        source = Path(node['Outputs'][0])
        info = build.read(source)
        info[build.INFO]['inputs'].append(str(prefs))
        source.write_text(json.dumps(info))
        node['PayloadLength'] = source.stat().st_size
        payload.write_bytes(payload.read_bytes()[:node['PayloadOffset']] + source.read_bytes())
        self.graph['Nodes'].append(dict(Annotation='CopyFiles', Inputs=['removed'], Outputs=[str(prefs)]))
        with patch.object(build, 'verify'):
            files, modes = build.package(self.root, self.project, old, self.graph, self.image, fixture.actions)
        self.sources = build.read(self.root/'native-inputs.json')
        self.index = dict(actions=fixture.actions, packageSha256=build.fingerprint(dict(files=files, modes=modes)))
        self.record = dict(trial=str(self.trial), files=files, modes=modes,
                           records={p.name: build.sha(p) for p in self.root.iterdir() if p.is_file()})
        self.signs = [n for n, act in fixture.actions.items() if act['kind'] == 'sign']
        for p in (self.root/fixture.bee).iterdir():
            p.unlink()

    def check(self):
        return role.verify(self.root, self.project, self.graph, self.record, self.index, self.sources)

    def rewrite(self, name, row):
        path = self.root/name
        path.write_text(json.dumps(row))
        self.record['records'][name] = build.sha(path)
        for item in self.index['actions'].values():
            if name in item['records']:
                item['records'][name] = build.sha(path)

    def test_reconcile_retired(self):
        before = build.inventory(self.root)
        with patch.object(build, 'invoke', side_effect=AssertionError), \
                patch.object(build, 'verify', side_effect=AssertionError):
            result = self.check()
        self.assertEqual(build.inventory(self.root), before)
        self.assertFalse(self.image.exists())
        self.assertEqual(result['signedImages'], {p: build.identity(self.app/p) for p in role.IMAGES})
        self.assertEqual(result['unsignedSha256'], build.read(self.root/'selection.json')['linked'])
        self.assertEqual(result['retained'], [role.PREFS])
        self.assertEqual([result[k] for k in ('objects', 'libraries', 'tracedMembers', 'mappedMembers')], [1]*4)

    def test_rebound_selection(self):
        row = build.read(self.root/'selection.json')
        for key in ('mapped', 'traced', 'libraries', 'trace', 'linkMap', 'linked'):
            self.rewrite('selection.json', dict(row, **{key: []}))
            with self.subTest(key=key), self.assertRaisesRegex(ContractError, 'Selection summary'):
                self.check()

    def test_undeclared_object_in_map(self):
        path = self.root/'link.map'
        path.write_bytes(b'[9] wrong.o\n'+path.read_bytes())
        identity = build.identity(path)
        self.index['actions']['link']['outputs'][str(path)] = identity
        self.record['records']['link.map'] = identity['sha256']
        self.rewrite('selection.json', dict(build.read(self.root/'selection.json'), linkMap=identity['sha256']))
        with self.assertRaisesRegex(ContractError, 'Link selection'):
            self.check()

    def test_rebound_commands(self):
        for name in ['link', *self.signs]:
            key = name+'.command.json'
            row = build.read(self.root/key)
            for changes in (dict(argv=row['argv']+['other']), dict(cwd=str(self.project)), dict(start=True)):
                self.rewrite(key, dict(row, **changes))
                with self.subTest(key=key, changes=changes), self.assertRaisesRegex(ContractError, 'Action command'):
                    self.check()
            self.rewrite(key, row)

    def test_undeclared_fallback(self):
        name = 'copy-inputs.json'
        row = build.read(self.root/name)
        self.rewrite(name, dict(row, retained=[]))
        with self.assertRaisesRegex(ContractError, 'Copy evidence'):
            self.check()

    def test_modified_payload(self):
        path = Path(self.graph['PayloadsFile'])
        data = path.read_bytes()
        path.write_bytes(b'X'+data[1:])
        with self.assertRaisesRegex(ContractError, 'Info.plist'):
            self.check()
        path.write_bytes(data[:-1]+b'X')
        with self.assertRaisesRegex(ContractError, 'Signing parameters'):
            self.check()

    def test_rebound_signed_input(self):
        name = self.signs[0]+'.inputs.json'
        row = build.read(self.root/name)
        row[str(self.image)]['sha256'] = '1'*64
        self.rewrite(name, row)
        act = self.index['actions'][self.signs[0]]
        act['afterSha256'] = act['beforeSha256'] = build.fingerprint(row)
        with self.assertRaisesRegex(ContractError, 'Action manifest'):
            self.check()

    def test_rebound_recipe(self):
        name = self.signs[-1]+'.info'
        row = build.read(self.root/name)
        row[build.INFO]['inputs'].remove(str(self.app/role.PREFS))
        self.rewrite(name, row)
        with self.assertRaisesRegex(ContractError, 'Changed signing recipe'):
            self.check()

    def test_replaced_app_file(self):
        path = self.app/role.GAME
        path.rename(self.root/'other')
        path.write_bytes((self.root/'other').read_bytes())
        path.chmod(self.record['modes'][role.GAME])
        with self.assertRaisesRegex(ContractError, 'Signed output'):
            self.check()

    def test_link_node_and_artifact_binding(self):
        row = build.read(self.root/'link-inputs.json')
        for change in (dict(node=999), dict(artifacts={}), dict(libraries={})):
            self.rewrite('link-inputs.json', dict(row, **change))
            with self.subTest(change=change), self.assertRaisesRegex(ContractError, 'Action manifest'):
                self.check()
