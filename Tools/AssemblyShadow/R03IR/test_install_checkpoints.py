"""Editor protocol tests using temporary files only."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

from install_checkpoints import instrument, serve, PHASES
from build_capture import read, sha, HERE
from batch_contract import ContractError
from test_build_provenance import put


class InstallationTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name).resolve()
        self.config = self.project / 'config.json'
        put(self.config, {})
        self.capture = Mock(build=self.project, state='new', config_sha=sha(self.config), barriers=[])
        self.folder = self.project / 'checkpoints'

    def test_staged_order_and_hashes(self):
        builder = self.project / 'Assets/Editor/R03Build.cs'
        put(builder, (HERE.parent / 'R03/PlayerProject/R03Build.cs').read_text())
        manifest = self.project / 'source-inputs.json'
        put(manifest, dict(files=[dict(path='Assets/Editor/R03Build.cs', sha256=sha(builder))]))
        instrument(self.project, self.config)
        points = ['Configure(config);', '"beforeInstall"', 'PinnedSourceInstaller.Install();',
                  '"installed"', 'File.Copy(config.overlayPath', 'GenerateAll();', '"generated"',
                  'BuildPipeline.BuildPlayer(']
        for marker in ('-DHYBRIDCLR_R03_RUNTIME_PROBE=1 -MD', 'Read(message, "CmdLine")', 'Read(node, "NodeIndex")'):
            self.assertIn(marker, builder.read_text())
        positions = [builder.read_text().index(s) for s in points]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(read(self.config)['sourceManifestSha256'], sha(manifest))
        for row in read(manifest)['files']:
            self.assertEqual(row['sha256'], sha(self.project / row['path']))
        with self.assertRaises(ContractError):
            instrument(self.project, self.config)

    def run_protocol(self, replay=False, drift=False):
        phases = iter(enumerate(PHASES))
        def publish(_):
            i, name = next(phases)
            if i:
                ack = self.folder / (PHASES[i-1] + '.ack')
                self.assertEqual(ack.read_text(), str(i-1)*32)
            put(self.folder / (name + '.json'), dict(phase=name, nonce=str(0 if replay else i)*32,
                configSha256=sha(self.config), package='/wrong' if drift and i else '/package'))
        with patch('install_checkpoints.time.sleep', side_effect=publish):
            serve(self.capture, 'snapshot')

    def test_checkpoints(self):
        self.run_protocol()
        self.capture.before_install.assert_called_once_with('snapshot', '/package')
        self.capture.installed.assert_called_once_with()
        self.capture.generated.assert_called_once_with()
        self.assertEqual((self.folder / 'generated.ack').read_text(), '2'*32)

    def test_replayed_nonce(self):
        with self.assertRaisesRegex(ContractError, 'identity'):
            self.run_protocol(replay=True)
        self.assertFalse((self.folder / 'installed.ack').exists())

    def test_package_drift(self):
        with self.assertRaisesRegex(ContractError, 'package changed'):
            self.run_protocol(drift=True)
        self.capture.installed.assert_not_called()

    def test_failed_snapshot_never_acknowledged(self):
        self.capture.installed.side_effect = RuntimeError('failed snapshot')
        with self.assertRaisesRegex(RuntimeError, 'failed snapshot'):
            self.run_protocol()
        self.assertFalse((self.folder / 'installed.ack').exists())
        self.assertTrue((self.folder / 'installed.rejected').is_file())
        self.capture.generated.assert_not_called()

    def test_no_editor(self):
        with self.assertRaisesRegex(ContractError, 'Missing checkpoint'):
            serve(self.capture, 'snapshot', timeout=0)
        self.capture.stop.assert_called_once()
