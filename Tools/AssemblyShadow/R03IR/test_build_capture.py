"""Synthetic observer tests. No SDK, Unity or Player invocation."""
import json
import unittest
from unittest.mock import patch

import build_capture as bc
import test_build_provenance as fixtures
from batch_contract import ContractError, sha
from test_build_provenance import put, inventory


class CaptureTests(unittest.TestCase):
    def setUp(self):
        case = fixtures.BuildProvenanceContracts()
        case.setUp()
        self.addCleanup(case.doCleanups)
        self.case = case
        self.root, self.project, self.native = case.root, case.project, case.native
        self.role = self.project.name
        build = self.root / 'builds' / self.role
        self.app = build / 'R03Isolated.app'
        self.main = self.app / 'Contents/MacOS/R03Isolated'
        self.game = self.app / 'Contents/Frameworks/GameAssembly.dylib'
        self.config = dict(featureEnabled=True, diagnosticsLevel=2, cppConfiguration='Release',
                           projectPath=str(self.project), outputPath=str(self.app),
                           overlaySha256=case.receipt['testOverlaySha256'], sourceManifestSha256='f'*64)
        put(build / 'config.json', self.config)
        pins = self.project / bc.sources.PINS
        put(self.root / 'prepared.json', dict(kind='R03BuildInputs', role=dict(id=self.role),
            repositories=case.repositories, configSha256=sha(build / 'config.json'),
            projectFiles={bc.sources.PINS: sha(pins)}))
        self.capture = bc.Capture(self.root, self.role, sha(self.root / 'prepared.json'))
        self.pkg = (self.project / case.pins['hybridclrUnity']['localPath']).resolve()
        self.pkg.mkdir(parents=True)
        self.src = self.native / 'vm/Core.cpp'
        self.expected = {'vm/Core.cpp': {'sha256': sha(self.src)}}
        self.saved = self.root / 'copy'
        self.native.rename(self.saved)
        for name in ('clang', 'ld', 'strip', 'codesign', 'SDKSettings.json'):
            put(self.root / name, name)
        self.sdk = self.root / 'SDKSettings.json'
        self.obj = self.project / 'core.o'
        self.rsp = self.project / 'compile.rsp'
        self.flags = ('-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW=1 '
                      '-DHYBRIDCLR_ASSEMBLY_SHADOW_DIAGNOSTICS_LEVEL=2 -DHYBRIDCLR_R03_RUNTIME_PROBE=1')
        put(self.rsp, self.flags)

    def before(self, package=None):
        with patch.object(bc.sources, 'local_pins', return_value=self.case.pins), \
             patch.object(bc.sources, 'source_inventory', return_value=self.expected):
            self.capture.before_install(None, package or self.pkg)

    def install(self):
        self.before()
        self.saved.rename(self.native)
        (self.native / bc.OVERLAY).unlink()
        for name in bc.GENERATED:
            put(self.native / name, 'installed')
        self.case.receipt['installedBefore'] = inventory(self.native)

    def generate(self):
        self.install()
        self.capture.installed()
        put(self.native / bc.OVERLAY, 'synthetic diagnostic probe')
        put(self.native / 'hybridclr/generated/MethodBridge.cpp', 'generated')

    def ready(self):
        self.generate()
        self.capture.generated()

    def compile(self, responses=('compile.rsp',)):
        return self.capture.begin('compile', self.project, [str(self.root / 'clang'),
            '-isysroot', str(self.root), '@compile.rsp', '-c', str(self.src), '-o', str(self.obj)],
            responses=responses, sdk_settings=self.sdk)

    def link(self, obj, image, extra=()):
        return self.capture.begin('link', self.project, [str(self.root / 'ld'), '-syslibroot',
            str(self.root), str(obj), *extra, '-o', str(image)], sdk_settings=self.sdk)

    def images(self, already_ready=False):
        if not already_ready:
            self.ready()
        token = self.compile()
        put(self.obj, 'object')
        self.capture.end(token, 0)
        for image in (self.main, self.game):
            token = self.link(self.obj, image)
            put(image, 'linked')
            self.capture.end(token, 0)
            for kind, command in [('strip', ['strip']), ('sign', ['codesign', '--sign', '-'])]:
                token = self.capture.begin(kind, self.project,
                    [str(self.root / command[0]), *command[1:], str(image)])
                put(image, kind)
                self.capture.end(token, 0)
        self.case.receipt.update(self.config, result='Passed', errors=0, architecture='arm64',
                                 installedAfter=inventory(self.native))
        self.receipt = self.capture.build / 'build-receipt.json'
        put(self.receipt, self.case.receipt)

    def test_complete_observations_never_accept(self):
        self.images()
        self.capture.finish(self.main, self.game)
        previous = None
        for path in sorted(self.capture.directory.glob('*.json')):
            row = json.loads(path.read_text())
            self.assertFalse(row['runtimeAcceptance'])
            self.assertEqual(row['previousSha256'], previous)
            previous = sha(path)
        self.assertFalse(row['buildAccepted'])
        self.assertEqual(self.capture.state, 'closed')
        self.assertEqual((self.capture.directory / sha(self.rsp)).read_bytes(), self.rsp.read_bytes())

    def test_wrong_package(self):
        with self.assertRaisesRegex(ContractError, 'UPM'):
            self.before(self.project)

    def test_installed_drift(self):
        self.install()
        put(self.src, 'different')
        with self.assertRaisesRegex(ContractError, 'Installed bytes'):
            self.capture.installed()

    def test_unexpected_overlay(self):
        self.generate()
        put(self.native / bc.OVERLAY, 'wrong probe')
        with self.assertRaisesRegex(ContractError, 'mutation'):
            self.capture.generated()

    def test_missing_response(self):
        self.ready()
        with self.assertRaisesRegex(ValueError, 'Unretained'):
            self.compile(())
        self.assertEqual(self.capture.state, 'failed')

    def test_changed_response(self):
        self.ready()
        token = self.compile()
        put(self.rsp, 'changed')
        with self.assertRaisesRegex(ContractError, 'Input changed'):
            self.capture.end(token, 0)

    def test_wrong_definitions(self):
        self.ready()
        put(self.rsp, self.flags + ' -UHYBRIDCLR_R03_RUNTIME_PROBE')
        with self.assertRaisesRegex(ContractError, 'definitions'):
            self.compile()

    def test_old_object(self):
        self.ready()
        put(self.obj, 'old')
        with self.assertRaisesRegex(ContractError, 'Unobserved'):
            self.link(self.obj, self.game)

    def test_cross_role(self):
        self.ready()
        other = self.project.parent / 'candidate-debug/other.o'
        put(other, 'foreign')
        with self.assertRaisesRegex(ContractError, 'Unobserved'):
            self.link(other, self.game)

    def test_archive_requires_more_evidence(self):
        self.ready()
        with self.assertRaisesRegex(ContractError, 'Indirect'):
            self.link(self.obj, self.game, ['other.a'])

    def test_signed_replacement(self):
        self.images()
        put(self.game, 'changed')
        with self.assertRaisesRegex(ContractError, 'replaced'):
            self.capture.finish(self.main, self.game)

    def test_false_builder_before(self):
        self.images()
        self.case.receipt['installedBefore'][-1]['sha256'] = 'e'*64
        put(self.receipt, self.case.receipt)
        with self.assertRaises(ContractError):
            self.capture.finish(self.main, self.game)

    def test_launch_event(self):
        self.ready()
        with self.assertRaisesRegex(ContractError, 'launch'):
            self.capture.begin('player', self.project, [str(self.main)])
        self.assertEqual(self.capture.state, 'failed')

    def test_failed_action(self):
        self.ready()
        with self.assertRaisesRegex(ContractError, 'Action failed'):
            self.capture.end(self.compile(), 1)
        with self.assertRaisesRegex(ContractError, 'stopped'):
            self.compile()

    def test_failed_observer(self):
        self.ready()
        with self.assertRaisesRegex(RuntimeError, 'lost observation'):
            self.capture.stop('lost observation')
        with self.assertRaisesRegex(ContractError, 'stopped'):
            self.capture.finish(self.main, self.game)

    def test_tampered_event(self):
        self.images()
        path = self.capture.directory / '000001.json'
        row = json.loads(path.read_text())
        row['nativeAbsent'] = False
        put(path, row)
        with self.assertRaisesRegex(ContractError, 'chain changed'):
            self.capture.finish(self.main, self.game)

    def test_tampered_response_store(self):
        self.images()
        put(self.capture.directory / sha(self.rsp), 'changed')
        with self.assertRaisesRegex(ContractError, 'Response store changed'):
            self.capture.finish(self.main, self.game)

    def test_reused_output(self):
        self.images()
        self.game.unlink()
        with self.assertRaisesRegex(ContractError, 'Stale'):
            self.link(self.obj, self.game)

    def test_implicit_library(self):
        self.ready()
        with self.assertRaisesRegex(ContractError, 'Indirect'):
            self.link(self.obj, self.game, ['-lOther'])

    def test_config_changed(self):
        self.images()
        put(self.capture.build / 'config.json', {})
        with self.assertRaisesRegex(ContractError, 'Staging identity'):
            self.capture.finish(self.main, self.game)

    def test_pending_action(self):
        self.ready()
        self.compile()
        with self.assertRaisesRegex(ContractError, 'Unfinished'):
            self.capture.finish(self.main, self.game)

    def archive(self, corrupt=False):
        self.ready()
        token = self.compile()
        put(self.obj, 'object')
        self.capture.end(token, 0)
        self.lib = self.project / 'native.a'
        put(self.root / 'ar', 'ar')
        token = self.capture.begin('archive', self.project,
            [str(self.root / 'ar'), 'rcs', str(self.lib), str(self.obj)])
        data = b'core.o\0\0' + (b'broken' if corrupt else self.obj.read_bytes())
        self.lib.write_bytes(b'!<arch>\n' + b'#1/8'.ljust(48) + str(len(data)).encode().ljust(10)
                             + b'`\n' + data)
        self.capture.end(token, 0)

    def indirect(self, member='core.o', mutate=False):
        self.archive()
        listing = self.project / 'link list.txt'
        put(listing, str(self.lib) + '\n')
        link_map = self.project / 'link.map'
        self.linked = self.project / 'linked.dylib'
        token = self.capture.begin('link', self.project, [str(self.root / 'clang'),
            '-isysroot', str(self.root), '-Wl,-filelist,' + str(listing), '-Xlinker', '-map',
            '-Xlinker', str(link_map), '-o', str(self.linked)], sdk_settings=self.sdk)
        if mutate:
            put(listing, 'different.a')
        put(self.linked, 'linked')
        put(link_map, f'# Path: {self.linked}\n# Arch: arm64\n# Object files:\n'
            f'[  0] linker synthesized\n[  1] {self.lib}[2]({member})\n# Sections:\n')
        self.capture.end(token, 0)

    def package(self, tamper=False):
        self.indirect()
        put(self.root / 'cp', 'cp')
        launcher = self.root.parent / 'UnityPlayer'
        put(launcher, 'pinned launcher')
        self.capture.prebuilt_launcher(launcher, sha(launcher))
        for src, dst in [(launcher, self.main), (self.linked, self.game)]:
            token = self.capture.begin('copy', self.project, [str(self.root / 'cp'), str(src), str(dst)])
            put(dst, src.read_text())
            self.capture.end(token, 0)
        signer = str(self.root / 'codesign')
        token = self.capture.begin('sign', self.project, [signer, '--sign', '-', str(self.game)])
        put(self.game, 'signed')
        self.capture.end(token, 0)
        token = self.capture.begin('bundle', self.project, [signer, '--sign', '-', str(self.app)])
        put(self.main, 'signed launcher')
        put(self.app / 'Contents/_CodeSignature/CodeResources', 'signed resources')
        if tamper:
            put(self.game, 'changed')
        self.capture.end(token, 0)
        self.case.receipt.update(self.config, result='Passed', errors=0, architecture='arm64',
                                 installedAfter=inventory(self.native), playerFiles=inventory(self.app))
        put(self.capture.build / 'build-receipt.json', self.case.receipt)

    def verify_bundle(self):
        token = self.capture.begin('verify', self.project,
            [str(self.root / 'codesign'), '--verify', '--deep', '--strict', str(self.app)])
        self.capture.end(token, 0)

    def test_packaged_archive_chain(self):
        self.package()
        self.verify_bundle()
        self.capture.finish(self.main, self.game)
        rows = [bc.read(p) for p in sorted(self.capture.directory.glob('*.json'))]
        selected, = [row['members'] for row in rows if row['event'] == 'selection']
        self.assertEqual(selected[0]['sha256'], sha(self.obj))
        self.assertTrue(rows[-1]['bundleVerified'])
        self.assertFalse(rows[-1]['buildAccepted'])

    def test_archive_corruption(self):
        with self.assertRaisesRegex(ContractError, 'member bytes'):
            self.archive(corrupt=True)

    def test_archive_without_map(self):
        self.archive()
        with self.assertRaisesRegex(ContractError, 'link map'):
            self.link(self.lib, self.game)

    def test_unrecognized_map_member(self):
        with self.assertRaisesRegex(ContractError, 'Unknown linked member'):
            self.indirect('stale.o')

    def test_rewritten_file_list(self):
        with self.assertRaisesRegex(ContractError, 'Input changed'):
            self.indirect(mutate=True)

    def test_bundle_nested_mutation(self):
        with self.assertRaisesRegex(ContractError, 'bundle mutation'):
            self.package(tamper=True)

    def test_missing_bundle_verify(self):
        self.package()
        with self.assertRaisesRegex(ContractError, 'Unverified'):
            self.capture.finish(self.main, self.game)

    def test_replaced_resource(self):
        self.package()
        self.verify_bundle()
        put(self.app / 'Contents/_CodeSignature/CodeResources', 'different')
        with self.assertRaisesRegex(ContractError, 'replaced bundle'):
            self.capture.finish(self.main, self.game)

    def test_reject_wrong_launcher(self):
        self.ready()
        launcher = self.root.parent / 'UnityPlayer'
        put(launcher, 'wrong launcher')
        with self.assertRaisesRegex(ContractError, 'Unknown launcher'):
            self.capture.prebuilt_launcher(launcher, '0'*64)

    def test_staged_barriers_require_verified_package(self):
        import install_checkpoints as checkpoints
        prepared = self.root / 'prepared.json'
        row = bc.read(prepared)
        helper = 'Assets/Editor/R03Checkpoint.cs'
        put(self.project / helper, 'helper')
        row['projectFiles'][helper] = sha(self.project / helper)
        put(prepared, row)
        self.capture.binding['preparedSha256'] = sha(prepared)
        phases = iter(enumerate(checkpoints.PHASES))
        def editor(_):
            i, phase = next(phases)
            if phase == 'installed':
                self.saved.rename(self.native)
                (self.native / bc.OVERLAY).unlink()
                for name in bc.GENERATED:
                    put(self.native / name, 'installed')
            if phase == 'generated':
                put(self.native / bc.OVERLAY, 'synthetic diagnostic probe')
            put(self.capture.build / 'checkpoints' / (phase + '.json'),
                dict(phase=phase, configSha256=row['configSha256'], nonce=str(i)*32, package=str(self.pkg)))
        with patch.object(bc.sources, 'local_pins', return_value=self.case.pins), \
             patch.object(bc.sources, 'source_inventory', return_value=self.expected), \
             patch('install_checkpoints.time.sleep', side_effect=editor):
            checkpoints.serve(self.capture, 'snapshot')
        self.assertEqual(self.capture.barriers, list(checkpoints.PHASES))
        self.assertEqual(self.capture.state, 'building')
        self.images(already_ready=True)
        with self.assertRaisesRegex(ContractError, 'Packaged application observation required'):
            self.capture.finish(self.main, self.game)
