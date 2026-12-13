"""M07 source-host limits. No installed VM, Player, or publication.

Use the same S signatures and host dependencies as test_modifier_cache. Link
the sibling index runtime directly. Each scenario gets a fresh process ledger.
"""
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from test_modifier_cache import HERE, HYBRID, META, VM, ExecutionMetadata, fixture, prepare, section


class ModifierLimitsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.root = Path(directory.name)
        prepare(cls.root)
        # Replace only the host's unconditional throw. Leave the extracted
        # production decoder, error routing, caches and signature reader intact.
        host = (HERE / 'NativeDiagnostics/ModifierCacheHost.cpp').read_text()
        stub = 'static void RaiseBadImageException(const char* reason) { throw BadImage(reason); }'
        if host.count(stub) != 1:
            raise ValueError('missing or ambiguous BadImage stand-in')
        raise_body = section('MetadataUtil.h', '    inline void RaiseBadImageException(', '#pragma endregion')
        (cls.root / 'adapter.inc').write_text(host.replace(stub, raise_body))
        for side, expected in [('baseline', '20010808'), ('target', '2001081f0908')]:
            tables = ExecutionMetadata(fixture('M07', side)['data']).tables
            row = tables.row(6, 2)
            blob = tables.blob(row[4])
            if tables.string(row[3]) != 'Keep' or blob.hex() != expected:
                raise ValueError(f'unexpected M07 {side} MethodDef 2')
            (cls.root / (side + '.sig')).write_bytes(blob)
        cls.binaries = {}

    def run_host(self, enabled, scenario):
        if enabled not in self.binaries:
            compiler = os.environ.get('CXX') or shutil.which('clang++') or shutil.which('g++')
            self.assertTrue(compiler, 'C++11 compiler required')
            exe = self.root / f'limits-{int(enabled)}'
            flags = ['-std=c++11', '-O2', '-pthread', '-DHYBRIDCLR_UNITY_2021_OR_NEW=1',
                     f'-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW={int(enabled)}']
            if os.environ.get('R03_SANITIZERS') == '1':
                flags += ['-fsanitize=address,undefined', '-fno-sanitize-recover=undefined',
                          '-fno-omit-frame-pointer']
            subprocess.run([compiler, *flags, '-I', self.root, '-I', HYBRID, '-isystem', VM,
                            HERE / 'NativeDiagnostics/ModifierLimitsHost.cpp',
                            META / 'InterpreterMetadataIndexRuntime.cpp', '-o', exe],
                           check=True, timeout=90)
            self.binaries[enabled] = exe
        subprocess.run([self.binaries[enabled], scenario, self.root / 'baseline.sig',
                        self.root / 'target.sig'], check=True, timeout=15)

    def test_ordinary_enabled(self):
        self.run_host(True, 'ordinary')

    def test_staged_enabled(self):
        self.run_host(True, 'staged')

    def test_ordinary_disabled(self):
        self.run_host(False, 'ordinary')

    def test_page_boundaries(self):
        for scenario in ('4095', '4096', '4097', 'floor', 'sparse'):
            with self.subTest(scenario=scenario):
                self.run_host(True, scenario)

    def test_disabled_alias_stays_within_one_page(self):
        self.run_host(False, '4097')

    def test_denied_growth_and_abort(self):
        self.run_host(True, 'denied')


if __name__ == '__main__':
    unittest.main()
