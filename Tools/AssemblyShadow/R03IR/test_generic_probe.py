"""Compile the LV03 descriptor probe with actual IL2CPP types and a test-double VM.

Only the nested diagnostic and its JSON are under test. No image load, cache
lookup in a real VM, Player execution, or method invocation is exercised.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parent
VM = HERE.parents[3]/'il2cpp_plus/libil2cpp'

HOST = r'''
#include <cstring>
#include <iostream>
#include <sstream>
#include <string>
#include "il2cpp-class-internals.h"

static void Check(bool ok, int code) { if (!ok) throw code; }
static bool g_MetadataLock, scoped;
namespace il2cpp { namespace os {
struct FastAutoLock {
    explicit FastAutoLock(bool* lock) { Check(!*lock, 10); *lock = true; }
    ~FastAutoLock() { g_MetadataLock = false; }
};
}}
struct AssemblyShadowTypeMetadataScope {
    AssemblyShadowTypeMetadataScope() { Check(g_MetadataLock, 11); scoped = true; }
    ~AssemblyShadowTypeMetadataScope() { scoped = false; }
};
struct MetadataCache {
    static Il2CppMetadataMethodInfo GetMethodInfo(const Il2CppClass* owner, TypeMethodIndex i)
    {
        Check(scoped && g_MetadataLock && i >= 0 && i < owner->method_count, 12);
        Il2CppMetadataMethodInfo raw = {};
        raw.handle = reinterpret_cast<Il2CppMetadataMethodDefinitionHandle>(owner->methods[i]);
        return raw;
    }
    static const MethodInfo* GetMethodInfoFromMethodHandle(Il2CppMetadataMethodDefinitionHandle h)
    {
        Check(scoped && g_MetadataLock, 13);
        return reinterpret_cast<const MethodInfo*>(h);
    }
};
static std::string MethodPointer(const void* ptr)
{
    std::ostringstream out;
    out << '"' << ptr << '"';
    return out.str();
}
static std::string MethodFacts(const MethodInfo* m)
{
    Check(!scoped && !g_MetadataLock, 14);
    return std::string("{\"name\":\"") + m->name + "\"}";
}
#include "R03GenericMethods.inc"

int main(int argc, char** argv)
{
    if (argc != 2) return 1;
    const std::string mode = argv[1];
    Il2CppType e = {}, arg = {}, first = {}, second = {};
    e.type = IL2CPP_TYPE_I4;
    e.valuetype = 1;
    e.num_mods = mode == "size" ? 0 : 1;
    int lower = -1, size = 5;
    Il2CppArrayType array = {&e, 1, 0, 0, nullptr, nullptr};
    if (mode == "signed") { array.numlobounds = 1; array.lobounds = &lower; }
    if (mode == "size") { array.numsizes = 1; array.sizes = &size; }
    arg.type = IL2CPP_TYPE_ARRAY;
    arg.data.array = &array;
    const Il2CppType* args[] = {&arg};
    Il2CppGenericInst tuple = {1, args};
    Il2CppGenericClass gc = {}, other = {};
    gc.context.class_inst = &tuple;
    other = gc;
    first.type = second.type = IL2CPP_TYPE_GENERICINST;
    first.data.generic_class = &gc;
    second.data.generic_class = mode == "split" ? &other : &gc;

    Il2CppClass owner = {};
    MethodInfo ctor = {}, seed = {}, keep = {};
    ctor.klass = seed.klass = keep.klass = &owner;
    ctor.name = ".ctor"; seed.name = "Seed"; keep.name = "Keep";
    const Il2CppType* seedParam = &first;
    const Il2CppType* keepParam = &second;
    seed.parameters = &seedParam; keep.parameters = &keepParam;
    seed.parameters_count = keep.parameters_count = 1;
    const MethodInfo* methods[] = {&ctor, &seed, &keep};
    if (mode == "size") { methods[1] = &keep; methods[2] = &seed; }
    owner.methods = methods;
    owner.method_count = 3;

    if (mode == "duplicate") ctor.name = "Seed";
    if (mode == "params") keep.parameters = nullptr;
    if (mode == "outer") seedParam = nullptr;
    if (mode == "context") gc.context.method_inst = &tuple;
    if (mode == "tuple") tuple.type_argv = nullptr;
    if (mode == "byref") arg.byref = 1;
    if (mode == "mods") arg.num_mods = 1;
    if (mode == "array") arg.data.array = nullptr;
    if (mode == "element") array.etype = nullptr;
    if (mode == "missing-size") array.numsizes = 1;
    if (mode == "missing-lower") array.numlobounds = 1;
    if (mode == "extra") { array.numsizes = 2; array.sizes = &size; }
    try { std::cout << Nested(&owner, &keep); }
    catch (int code) { return code; }
    return 0;
}
'''


class GenericProbeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.exe = Path(tmp.name)/'probe'
        compiler = os.environ.get('CXX') or shutil.which('clang++') or shutil.which('g++')
        if not compiler:
            raise RuntimeError('C++11 compiler required')
        flags = ['-std=c++11', '-O2', '-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW=1']
        if os.environ.get('R03_SANITIZERS') == '1':
            flags += ['-fsanitize=address,undefined', '-fno-sanitize-recover=undefined']
        subprocess.run([compiler, *flags, '-isystem', VM, '-I', HERE.parents[3]/'hybridclr', '-I', HERE/'PlayerProject',
                        '-x', 'c++', '-', '-o', cls.exe], input=HOST, text=True, check=True, timeout=60)

    def test_retained_shape_json(self):
        for mode, sizes, bounds, mods in (('signed', [], [-1], 1), ('size', [5], [], 0), ('absent', [], [], 1)):
            with self.subTest(mode=mode):
                row = json.loads(subprocess.check_output([self.exe, mode], timeout=10))
                gc, args = row.pop('genericClass'), row.pop('tuple')
                for ptr in (gc, args):
                    self.assertGreater(int(ptr, 16), 0)
                self.assertNotEqual(gc, args)
                self.assertEqual(row, dict(seed={'name': 'Seed'}, rank=1, sizes=sizes, bounds=bounds,
                                           element=8, mods=mods, byref=0, pinned=0, valuetype=1, attrs=0))

    def test_reject_invalid_descriptors_before_emitting_json(self):
        for mode, checkpoint in (
            ('duplicate', 134), ('params', 135), ('outer', 136), ('split', 137), ('context', 137),
            ('tuple', 138), ('byref', 139), ('mods', 139), ('array', 140), ('element', 140),
            ('missing-size', 140), ('missing-lower', 140), ('extra', 140),
        ):
            with self.subTest(mode=mode):
                result = subprocess.run([self.exe, mode], stdout=subprocess.PIPE, timeout=10)
                self.assertEqual((result.returncode, result.stdout), (checkpoint, b''))


if __name__ == '__main__':
    unittest.main()
