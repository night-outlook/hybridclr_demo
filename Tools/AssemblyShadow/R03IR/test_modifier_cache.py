"""Run M07 signature bytes through the source decoder, both caches and the logical key.

Host only. The C++ fixture supplies VM dependencies and standard containers.
No Player, metadata installation, class publication or method invocation.
"""
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from admission_inventory import DEMO, fixture
from m06_execution_metadata import ExecutionMetadata

HERE = Path(__file__).resolve().parent
HYBRID = DEMO.parent / 'hybridclr'
META = HYBRID / 'hybridclr/metadata'
VM = DEMO.parent / 'il2cpp_plus/libil2cpp'


def section(name, start, end):
    # Keep production bodies intact. Require a unique start and take the
    # next closing boundary at the expected indentation.
    source = (META / name).read_text()
    if source.count(start) != 1:
        raise ValueError(f'{name}: missing or ambiguous {start}')
    begin = source.index(start)
    return source[begin:source.index(end, begin)]


def prepare(root):
    # These units normally include the Unity SDK and external sparsehash.
    # Use the real metadata structures, hashes, decoder, pool and insertion.
    parts = {
        'shallow': section('MetadataUtil.h', '    class Il2CppTypeHashShallow', '\n}'),
        'pool': section('MetadataPool.cpp', '\tusing il2cpp::utils::HashUtils;', '\n}'),
        'decoder': section('Image.cpp', '    const Il2CppType* Image::ReadType(BlobReader&',
                           '    const Il2CppType* Image::ReadTypeFromResolutionScope('),
        'signature': section('InterpreterImage.cpp', '\tvoid InterpreterImage::ReadMethodDefSig(',
                             '\tconst Il2CppType* InterpreterImage::GetModuleIl2CppType('),
        'reader': section('BlobReader.h', '    class BlobReader\n', '\n}'),
        'param': section('InterpreterImage.h', '\tstruct ParamDetail\n', '\n\t};') + '\n\t};',
    }
    for name, body in parts.items():
        (root / (name + '.inc')).write_text(body + '\n')
    # The real logical method header includes this dependency. The host
    # substitutes throwing generic operations declared in the fixture.
    (root / 'vm').mkdir()
    (root / 'vm/MetadataCache.h').write_text('#pragma once\n')


class ModifierCacheTests(unittest.TestCase):
    def run_profile(self, enabled):
        compiler = os.environ.get('CXX') or shutil.which('clang++') or shutil.which('g++')
        self.assertTrue(compiler, 'C++11 compiler required')
        with TemporaryDirectory() as directory:
            root = Path(directory)
            prepare(root)
            inputs = []
            for side, parameter in [('baseline', 'System.Int32'),
                                    ('target', 'System.Int32 modreq(System.Runtime.CompilerServices.IsVolatile)')]:
                image = ExecutionMetadata(fixture('M07', side)['data'])
                tables = image.tables
                row = tables.row(6, 2)
                self.assertEqual(tables.string(row[3]), 'Keep')
                convention, arity, result, params = image.method_signature(row[4])
                self.assertEqual((convention, arity, result.full, [p.full for p in params]),
                                 (32, 0, 'System.Int32', [parameter]))
                path = root / (side + '.sig')
                path.write_bytes(tables.blob(row[4]))
                inputs.append(path)
            exe = root / 'modifier'
            flags = ['-std=c++11', '-O2', '-DHYBRIDCLR_UNITY_2021_OR_NEW=1',
                     f'-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW={int(enabled)}']
            if os.environ.get('R03_SANITIZERS') == '1':
                flags += ['-fsanitize=address,undefined', '-fno-sanitize-recover=undefined',
                          '-fno-omit-frame-pointer']
            subprocess.run([compiler, *flags, '-I', root, '-I', HYBRID, '-isystem', VM,
                            HERE/'NativeDiagnostics/ModifierCacheHost.cpp', '-o', exe],
                           check=True, timeout=90)
            subprocess.run([exe, *inputs], check=True, timeout=15)

    def test_signature_and_cache_on(self):
        self.run_profile(True)

    def test_ordinary_metadata_off(self):
        self.run_profile(False)


if __name__ == '__main__':
    unittest.main()
