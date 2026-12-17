"""Source-host MethodDef classification across the real tuple and class lookups."""
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import test_modifier_cache
from admission_inventory import git

from test_modifier_cache import HERE, HYBRID, META, VM, prepare, section


def extract(root, resolver=VM/'vm/AssemblyShadowTypeResolver.cpp'):
    prepare(root)
    # The hash implementation imports the unused StringUtils name via the SDK.
    (root / 'utils').mkdir()
    (root / 'utils/StringUtils.h').write_text('namespace il2cpp { namespace utils { class StringUtils; }}')
    inputs = {
        'generic': ('Image.cpp', '    const Il2CppType* Image::ReadArrayType(',
                    '    const Il2CppType* Image::ReadType(BlobReader&'),
        'reference': ('Image.cpp', '    void Image::ReadMethodRefSig(BlobReader&', '    void Image::ReadMemberRefSig('),
        'tuple': (VM/'vm/MetadataCache.cpp', 'const Il2CppGenericInst* il2cpp::vm::MetadataCache::GetGenericInst(const Il2CppType* const*',
                  '\nstatic baselib::ReentrantLock'),
        'class': (VM/'metadata/GenericMetadata.cpp', '    Il2CppGenericClass* GenericMetadata::GetGenericClass(const Il2CppType* genericTypeDefinition,',
                  '\n    const MethodInfo* GenericMetadata::Inflate('),
        'remap_failure': (resolver, 'void Fail(const char* label,', '\nbool Private()'),
        'remap': (resolver, 'std::string MethodSignature(const MethodInfo* method)', '\nconst Il2CppGenericInst* ResolveMethodInstantiation('),
        'provider': (resolver, 'bool RequireRepresentableDefinition(', '\n}\n\nnamespace {'),
        'definition': ('InterpreterImage.h', '        BlobReader::SignatureKind GetDefinitionSignatureKind(', '\n#endif'),
        'capture': ('InterpreterImage.cpp', '_methodSignatures[rawMethodStart + m] = ', '\n#endif'),
        'initialize': ('InterpreterImage.cpp', '_methodSignatures.assign(', '\n#endif'),
    }
    for name, args in inputs.items():
        (root / (name + '.inc')).write_text(section(*args) + '\n')
    (root / 'records.inc').write_text("""
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
    std::vector<BlobReader::SignatureKind> _methodSignatures;
    std::vector<Il2CppMethodDefinition> _methodDefines;
    std::vector<Il2CppTypeDefinition> _typesDefines;
    uint32_t _index = 0;
    Il2CppImage* _il2cppImage = nullptr;
    #include "definition.inc"
    void Initialize(unsigned count)
    {
        struct { unsigned rowNum; } methodTb = { count };
        _methodDefines.resize(count);
        _typesDefines.resize(1);
        #include "initialize.inc"
    }
    void Capture(unsigned rawMethodStart, unsigned m, BlobReader& methodSigReader)
    {
        // The host rows describe non-generic instance methods.
        const bool instanceDefinition = true, genericDefinition = false;
        #include "capture.inc"
    }
#endif
""")


class ModifierGenericTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        directory = TemporaryDirectory()
        cls.addClassCleanup(directory.cleanup)
        cls.root = Path(directory.name)
        cls.executables = {}

    def run_host(self, enabled, scenario):
        historical = scenario == 'original'
        profile = (enabled, historical)
        if profile not in self.executables:
            root = self.root / ('original' if historical else 'on' if enabled else 'off')
            root.mkdir()
            if historical:
                # Run the same host against the four replaced source inputs at
                # N2/V2. Keep all current bindings and both worktrees intact.
                n2 = 'b4a01098ad8409b4a67076e97329b28f78b24253'
                v2 = 'abd8adb01a3693a3d0ba85e54324c5899afd5b31'
                for name in ('BlobReader.h', 'Image.cpp', 'InterpreterImage.cpp', 'InterpreterImage.h',
                             'MetadataPool.cpp', 'MetadataUtil.h'):
                    (root/name).write_bytes(git(HYBRID, 'cat-file', 'blob', n2 + ':hybridclr/metadata/' + name))
                resolver = root/'AssemblyShadowTypeResolver.cpp'
                resolver.write_bytes(git(VM.parent, 'cat-file', 'blob', v2 + ':libil2cpp/vm/' + resolver.name))
                with patch.object(test_modifier_cache, 'META', root):
                    extract(root, resolver)
            else:
                extract(root)
            compiler = os.environ.get('CXX') or shutil.which('clang++') or shutil.which('g++')
            self.assertTrue(compiler, 'C++11 compiler required')
            exe = root / 'generic'
            flags = ['-std=c++11', '-O2', '-pthread', '-DHYBRIDCLR_UNITY_2021_OR_NEW=1',
                     f'-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW={int(enabled)}']
            if os.environ.get('R03_SANITIZERS') == '1':
                flags += ['-fsanitize=address,undefined', '-fno-sanitize-recover=undefined',
                          '-fno-omit-frame-pointer']
            vm_sources = [VM/'metadata'/('Il2Cpp' + shape + op + '.cpp')
                          for shape in ['Type', 'GenericInst', 'GenericClass'] for op in ['Hash', 'Compare']]
            subprocess.run([compiler, *flags, '-I', root, '-I', HYBRID, '-isystem', VM,
                            HERE/'NativeDiagnostics/ModifierGenericHost.cpp', *vm_sources,
                            VM/'metadata/Il2CppGenericContextHash.cpp',
                            META/'InterpreterMetadataIndexRuntime.cpp', '-o', exe], check=True, timeout=90)
            self.executables[profile] = exe
        subprocess.run([self.executables[profile], scenario], check=True, timeout=20)

    def test_empty(self):
        self.run_host(True, 'empty')

    def test_tuple_preseeded(self):
        self.run_host(True, 'tuple')

    def test_class_preseeded(self):
        self.run_host(True, 'class')

    def test_both_preseeded(self):
        self.run_host(True, 'both')

    def test_physical_definition_and_boundaries(self):
        self.run_host(True, 'boundary')

    def test_original_false_match(self):
        self.run_host(True, 'original')

    def test_bounds_and_definition_search(self):
        for mode in ('empty', 'tuple', 'class', 'both'):
            with self.subTest(cache=mode):
                self.run_host(True, 'bounds-' + mode)

    def test_cross_image_and_publication(self):
        self.run_host(True, 'images')

    def test_erased_and_malformed_shapes(self):
        self.run_host(True, 'erased')

    def test_off(self):
        self.run_host(False, 'off-plain')
        self.run_host(False, 'off-decorated')


if __name__ == '__main__':
    unittest.main()
