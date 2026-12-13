// Standalone adapter for test_modifier_cache.py. Exercise the exact M07
// signature, without a Unity install. Unused VM paths must fail the test.
#include <cstdio>
#include <cstring>
#include <deque>
#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <unordered_map>
#include <unordered_set>
#include <vector>
#include "il2cpp-class-internals.h"
#include "il2cpp-tabledefs.h"
#include "vm/GlobalMetadataFileInternals.h"
#include "utils/HashUtils.h"
#include "hybridclr/metadata/BlobReaderBounds.h"
#include "hybridclr/metadata/InterpreterTypeCacheInsertion.h"

static void Check(bool ok, const char* message)
{
    if (!ok) throw std::runtime_error(message);
}
[[noreturn]] static void Unexpected() { throw std::runtime_error("unexpected VM call"); }
#undef IL2CPP_ASSERT
#define IL2CPP_ASSERT(condition) Check((condition), #condition)
#define TEMP_FORMAT(name, format, ...) char name[256]; std::snprintf(name, sizeof(name), format, __VA_ARGS__)

namespace il2cpp { namespace vm {
struct GlobalMetadata
{
#ifdef R03_GENERIC_HOST
    static const Il2CppType* GetIl2CppTypeFromIndex(int i)
    {
        Check(i == 5, "unexpected generic type index");
        static Il2CppTypeDefinition generic = {};
        generic.byvalTypeIndex = 5;
        static Il2CppType base = {};
        base.type = IL2CPP_TYPE_CLASS;
        base.data.typeHandle = reinterpret_cast<Il2CppMetadataTypeHandle>(&generic);
        return &base;
    }
#else
    static const Il2CppType* GetIl2CppTypeFromIndex(int) { Unexpected(); }
#endif
    static Il2CppMetadataGenericParameterHandle GetGenericParameterFromIndex(
        Il2CppMetadataGenericContainerHandle, uint32_t) { Unexpected(); }
    static const char* GetStringFromIndex(int i)
    {
        Check(i == 1 || i == 2, "unexpected string");
        return i == 1 ? "IsVolatile" : "System.Runtime.CompilerServices";
    }
};
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW || defined(R03_GENERIC_HOST)
struct MetadataCache
{
#ifdef R03_GENERIC_HOST
    static const Il2CppGenericInst* GetGenericInst(const Il2CppType* const*, uint32_t);
#endif
    using Param = Il2CppMetadataGenericParameterHandle;
    using Container = Il2CppMetadataGenericContainerHandle;
    static Param GetGenericParameterFromIndex(Container, uint32_t) { Unexpected(); }
    static const MethodInfo* GetParameterDeclaringMethod(Param) { Unexpected(); }
    static Il2CppGenericParameterInfo GetGenericParameterInfo(Param) { Unexpected(); }
    static uint32_t GetGenericContainerCount(Container) { Unexpected(); }
    static int16_t GetGenericConstraintCount(Param) { Unexpected(); }
    static uint16_t GetGenericParameterFlags(Param) { Unexpected(); }
    static const Il2CppType* GetGenericParameterConstraintFromIndex(Param, int) { Unexpected(); }
};
#endif
}}

#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
#include "vm/AssemblyShadowLogicalMethod.h"
namespace il2cpp { namespace vm {
#ifndef R03_GENERIC_HOST
// Direct descriptor tests have no interpreter MethodDef.
namespace assembly_shadow_evolution {
bool RequireRepresentableDefinition(const MethodInfo*) { return false; }
}
#endif
// The formatter and declaring class are stand-ins. Modified inputs
// reaching Format instead of failing in MethodTypeShape must fail the test.
ShadowTypeKey AssemblyShadowTypeKey::Make(const Il2CppClass*) { return {}; }
std::string ShadowTypeKey::ToString() const { return "type(11:r03contract/3:R03/4:Node@0)"; }
std::string AssemblyShadowTypeKey::Format(const Il2CppType* type)
{
#ifdef R03_GENERIC_HOST
    if (type->type == IL2CPP_TYPE_I && !type->num_mods && !type->pinned)
        return "type(8:mscorlib/6:System/6:IntPtr@0)";
    if (type->type == IL2CPP_TYPE_CLASS && !type->num_mods && !type->pinned)
        return "type(4:host/4:Test/4:List@1)";
#endif
    Check(type->type == IL2CPP_TYPE_I4 && !type->num_mods && !type->pinned, "unsupported formatter input");
    return "type(8:mscorlib/6:System/5:Int32@0)";
}
}}
#endif

namespace hybridclr { namespace metadata {
using byte = uint8_t;
template<class T, class H, class E> using Il2CppHashSet = std::unordered_set<T,H,E>;
template<class T> T* MetadataMallocT()
{
    static std::deque<T> arena;
    arena.emplace_back();
    return &arena.back();
}
static void SET_IL2CPPTYPE_VALUE_TYPE(Il2CppType& t, bool flag) { t.valuetype = flag; }
static void COPY_IL2CPPTYPE_VALUE_TYPE_FLAG(Il2CppType& t, const Il2CppType& u) { t.valuetype = u.valuetype; }
struct MetadataPool
{
    static void Initialize();
    static const Il2CppType* GetPooledIl2CppType(const Il2CppType&);
    static Il2CppType* ShallowCloneIl2CppType(const Il2CppType*);
    static const Il2CppArrayType* GetPooledIl2CppArrayType(const Il2CppType*, uint32_t);
};
#include "pool.inc"
#include "shallow.inc"

struct BadImage : std::runtime_error { using std::runtime_error::runtime_error; };
static void RaiseBadImageException(const char* reason) { throw BadImage(reason); }
static void RaiseExecutionEngineException(const char*) { Unexpected(); }
static void RaiseNotSupportedException(const char*) { Unexpected(); }
static uint16_t GetU2LittleEndian(const byte*) { Unexpected(); }
static int32_t GetI4LittleEndian(const byte*) { Unexpected(); }
static int64_t GetI8LittleEndian(const byte*) { Unexpected(); }
#include "reader.inc"
#include "param.inc"

enum class MethodSigFlags { GENERIC = 0x10 };
#ifdef R03_GENERIC_HOST
enum class SigType { GENERIC = 0x10, VARARG = 5 };
struct MethodRefSig
{
    uint32_t flags, genericParamCount;
    const Il2CppType* returnType;
    std::vector<const Il2CppType*> params;
};
#else
struct MethodRefSig {};
#endif
static unsigned DecodeTypeDefOrRefOrSpecCodedIndexTableType(unsigned i) { return i & 3; }
static unsigned DecodeTypeDefOrRefOrSpecCodedIndexRowIndex(unsigned i) { return i >> 2; }
struct Image
{
    using Container = const Il2CppGenericContainer*;
    const Il2CppType* ReadType(BlobReader&, Container, Container);
#ifdef R03_GENERIC_HOST
    const Il2CppType* ReadArrayType(BlobReader&, Container, Container);
    const Il2CppGenericClass* ReadGenericClass(BlobReader&, Container, Container);
    void ReadMethodRefSig(BlobReader&, MethodRefSig&);
#else
    const Il2CppType* ReadArrayType(BlobReader&, Container, Container) { Unexpected(); }
    const Il2CppGenericClass* ReadGenericClass(BlobReader&, Container, Container) { Unexpected(); }
    void ReadMethodRefSig(BlobReader&, MethodRefSig&) { Unexpected(); }
#endif
    const Il2CppType* ReadTypeFromToken(Container, Container, unsigned tag, unsigned row)
    {
#ifdef R03_GENERIC_HOST
        if ((tag == 1 || tag == 2) && row == 1)
            return il2cpp::vm::GlobalMetadata::GetIl2CppTypeFromIndex(5);
#endif
        Check(tag == 1 && row == 2, "unexpected modifier TypeRef");
        static Il2CppTypeDefinition def = {};
        def.nameIndex = 1;
        def.namespaceIndex = 2;
        static Il2CppType type = {};
        type.type = IL2CPP_TYPE_CLASS;
        type.data.typeHandle = reinterpret_cast<Il2CppMetadataTypeHandle>(&def);
        return &type;
    }
};
#ifdef R03_GENERIC_HOST
#include "generic.inc"
#include "reference.inc"
#endif
#include "decoder.inc"

struct InterpreterImage : Image
{
    std::vector<const Il2CppType*> types;
    std::unordered_map<const Il2CppType*, uint32_t, Il2CppTypeHashShallow, Il2CppTypeEqualityComparerShallow> indices;
    uint32_t EncodeWithIndex(uint32_t i) { return i; }
    uint32_t DecodeMetadataIndex(uint32_t i) const { return i; }
#ifdef R03_GENERIC_HOST
#include "records.inc"
#endif
    Il2CppGenericContainer* GetGenericContainerByRawIndex(uint32_t) { Unexpected(); }
    uint32_t AddIl2CppTypeCache(const Il2CppType* t)
    {
        return InterpreterTypeCacheInsertion::GetOrInsert(types, indices, t, [](uint32_t i) { return i; });
    }
    void ReadMethodDefSig(BlobReader&, Container, Container, Il2CppMethodDefinition&, std::vector<ParamDetail>&);
};
#include "signature.inc"
}}

using namespace hybridclr::metadata;
using Bytes = std::vector<uint8_t>;

#ifndef R03_GENERIC_HOST
static Bytes Read(const char* path)
{
    std::ifstream stream(path, std::ios::binary);
    Check(stream.good(), "missing signature");
    return Bytes(std::istreambuf_iterator<char>(stream), std::istreambuf_iterator<char>());
}

static const Il2CppType* Decode(const Bytes& bytes)
{
    BlobReader reader(bytes.data(), bytes.size());
    auto type = Image().ReadType(reader, nullptr, nullptr);
    Check(reader.IsEmpty(), "trailing type");
    return type;
}

#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
static void Key(const Il2CppType* result, const Il2CppType* argument, bool unsupported)
{
    using namespace il2cpp::vm;
    static Il2CppClass owner = {};
    MethodInfo method = {};
    method.klass = &owner;
    method.name = "Keep";
    method.return_type = result;
    method.parameters_count = 1;
    method.parameters = &argument;
    std::string key;
    try
    {
        key = assembly_shadow_evolution::LogicalMethodKey(&method);
        Check(!unsupported && key.find("LogicalMethodKeyV1:") == 0, "unexpected logical key success");
        if (argument->type == IL2CPP_TYPE_I4)
        {
            Check(key == "LogicalMethodKeyV1:35:type(11:r03contract/3:R03/4:Node@0)4:Keep:managed-default:0:0:1"
                         "47:t8:v1:r0:35:type(8:mscorlib/6:System/5:Int32@0)"
                         "47:t8:v1:r0:35:type(8:mscorlib/6:System/5:Int32@0)", "plain key changed");
        }
    }
    catch (const ShadowTypeResolutionFailure& e)
    {
        Check(unsupported && key.empty() && e.error == AssemblyShadowError::ReferenceResolutionFailed &&
            static_cast<int>(e.error) == 13 &&
            std::string(e.what()) == "ShadowMethodSignatureUnsupported CustomModifierOrPinned",
            "wrong logical rejection");
    }
}
#endif

static void Keep(const Bytes& bytes, unsigned expected)
{
    InterpreterImage image;
    BlobReader reader(bytes.data(), bytes.size());
    Il2CppMethodDefinition definition = {};
    std::vector<ParamDetail> parameters;
    image.ReadMethodDefSig(reader, nullptr, nullptr, definition, parameters);
    Check(reader.IsEmpty() && parameters.size() == 1, "wrong parameter count");
    const auto ret = image.types.at(definition.returnType);
    const auto arg = image.types.at(parameters[0].paramDef.typeIndex);
    std::cout << "Keep expected=" << expected << " return=" << ret->num_mods
              << " argument=" << arg->num_mods << " entries=" << image.types.size() << std::endl;
    Check(ret->type == IL2CPP_TYPE_I4 && arg->type == IL2CPP_TYPE_I4 && !ret->num_mods &&
          !arg->attrs && !arg->pinned && !arg->byref && arg->valuetype &&
          arg->num_mods == expected && image.types.size() == 1 + (expected != 0), "M07 count lost");
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
    Key(ret, arg, expected != 0);
#endif
}

#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
static void Order(bool reverse)
{
    const auto plain = Decode({8});
    const auto modified = Decode({31,9,8});
    // A hash change alone can mask a broken comparer in separate buckets.
    Check(!Il2CppTypeEqualityComparerShallow()(plain, modified) &&
          Il2CppTypeHashShallow()(plain) != Il2CppTypeHashShallow()(modified), "image key");
    Check(!Il2CppTypeFullEqualityComparer::AreEqual(plain, modified) &&
          Il2CppTypeFullHash::Hash(plain) != Il2CppTypeFullHash::Hash(modified), "pool key");
    InterpreterImage image;
    auto first = image.AddIl2CppTypeCache(reverse ? modified : plain);
    auto second = image.AddIl2CppTypeCache(reverse ? plain : modified);
    Il2CppType copy = *modified;
    Check(first != second && image.AddIl2CppTypeCache(&copy) == (reverse ? first : second)
        && image.types.size() == 2, "insertion order or reuse");
    auto a = image.types.at(reverse ? second : first);
    auto b = image.types.at(reverse ? first : second);
    Key(a, a, false);
    Key(a, b, true);
    Key(b, a, true);
    Check(image.AddIl2CppTypeCache(Decode({16,8})) == 2 &&
          image.AddIl2CppTypeCache(Decode({69,8})) == 3, "byref or pinned aliased");
    Key(a, Decode({69,8}), true);
}

static void Counts()
{
    const auto plain = Decode({8});
    InterpreterImage image;
    for (unsigned i = 0; i <= 31; ++i)
    {
        Bytes bytes;
        for (unsigned j = 0; j < i; ++j)
            bytes.insert(bytes.end(), {static_cast<uint8_t>(31 + j % 2),9});
        bytes.push_back(8);
        auto type = Decode(bytes);
        Check(type->num_mods == i && type == Decode(bytes), "full pool count or reuse");
        Check(image.AddIl2CppTypeCache(type) == i, "image count");
        Key(plain, type, i != 0);
    }
    Key(plain, Decode({32,9,8}), true);
    for (uint8_t code : {31,32})
    {
        Bytes bytes;
        for (int i = 0; i < 32; ++i) bytes.insert(bytes.end(), {code,9});
        bytes.push_back(8);
        try { Decode(bytes); throw std::runtime_error("modifier counter wrapped"); }
        catch (const BadImage& e)
        {
            Check(std::string(e.what()) == "Image::ReadType too many custom modifiers", "wrong overflow error");
        }
    }
    // Plain primitives use the singleton table. Both attributed inputs
    // enter the full pool, as do the recursive pointer and array keys.
    Il2CppType a = *plain, b = *plain;
    a.attrs = b.attrs = PARAM_ATTRIBUTE_IN;
    b.num_mods = 1;
    Check(MetadataPool::GetPooledIl2CppType(a) != MetadataPool::GetPooledIl2CppType(b), "attributed alias");
    Check(image.AddIl2CppTypeCache(&a) != 0 && image.AddIl2CppTypeCache(&a) != image.AddIl2CppTypeCache(&b),
          "parameter attributes");
    for (uint8_t code : {15,29})
    {
        auto x = Decode({code,8});
        auto y = Decode({code,31,9,8});
        Check(x != y && !x->data.type->num_mods && y->data.type->num_mods == 1, "nested alias");
        Key(plain, x, false);
        Key(plain, y, true);
    }
    Check(MetadataPool::GetPooledIl2CppArrayType(plain, 2) !=
          MetadataPool::GetPooledIl2CppArrayType(Decode({31,9,8}), 2), "array element alias");
}
#endif

int main(int argc, char** argv)
{
    try
    {
        Check(argc == 3, "expected signature pair");
        Keep(Read(argv[1]), 0);
        Check(Decode({16,8})->byref && !Decode({16,8})->valuetype, "byref shape");
        Check(Decode({31,9,8})->num_mods == 1 && Decode({32,9,8})->num_mods == 1, "modifier decoding");
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
        Keep(Read(argv[2]), 1);
        Order(false);
        Order(true);
        Counts();
#endif
        std::cout << "Passed Shadow=" << HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW << std::endl;
        return 0;
    }
    catch (const std::exception& e)
    {
        std::cerr << e.what() << std::endl;
        return 1;
    }
}
#endif
