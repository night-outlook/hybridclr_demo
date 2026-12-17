// Single-threaded source-host test. Supply allocation, locks, token resolution
// and image routing only. Use both VM lookup bodies and their real comparers.
#include <cstdlib>
#include <memory>
#include <vector>
#include <unordered_set>
#include "il2cpp-class-internals.h"
#include "metadata/Il2CppGenericInstHash.h"
#include "metadata/Il2CppGenericInstCompare.h"
#include "metadata/Il2CppGenericClassHash.h"
#include "metadata/Il2CppGenericClassCompare.h"
#include "hybridclr/metadata/AssemblyShadowBridge.h"
#include "hybridclr/metadata/InterpreterMetadataIndexRuntime.h"

namespace il2cpp {
namespace os { struct FastAutoLock { explicit FastAutoLock(int*) {} }; }
namespace metadata {
struct GenericMetadata
{
    static Il2CppGenericClass* GetGenericClass(const Il2CppType*, const Il2CppGenericInst*);
};
}}
namespace hybridclr { namespace metadata {
enum class TableType : uint32_t { TYPEDEF = 2, METHOD = 6 };
static TableType DecodeTokenTableType(uint32_t token) { return TableType(token >> 24); }
static unsigned DecodeTokenRowIndex(uint32_t token) { return token & 0xffffff; }
}}
#define R03_GENERIC_HOST
static void* MetadataMalloc(size_t size);
#define HYBRIDCLR_CALLOC(count, size) MetadataMalloc((count) * (size))
#include "ModifierCacheHost.cpp"

static int g_MetadataLock, s_GenericClassMutex;
static struct { unsigned generic_instance_count, generic_class_count; } il2cpp_runtime_stats;
static void* MetadataMalloc(size_t size)
{
    static std::vector<std::unique_ptr<void, decltype(&std::free)>> arena;
    arena.emplace_back(std::calloc(1, size), std::free);
    return arena.back().get();
}
static Il2CppGenericClass* MetadataAllocGenericClass() { return MetadataMallocT<Il2CppGenericClass>(); }
using namespace il2cpp::metadata;
using il2cpp::os::FastAutoLock;
static std::unordered_set<const Il2CppGenericInst*, Il2CppGenericInstHash, Il2CppGenericInstCompare> s_GenericInstSet;
using Il2CppGenericClassSet = std::unordered_set<Il2CppGenericClass*, Il2CppGenericClassHash, Il2CppGenericClassCompare>;
static Il2CppGenericClassSet s_GenericClassSet;
#include "tuple.inc"
namespace il2cpp { namespace metadata {
#include "class.inc"
}}

#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
static Il2CppImage physical = {}, aot = {};

namespace hybridclr { namespace metadata {
InterpreterImage* AssemblyShadowBridge::GetPrivateImage(uint32_t) { return nullptr; }
bool AssemblyShadowBridge::IsPublicImage(uint32_t, InterpreterImage*) { Unexpected(); }
static bool IsInterpreterImage(const Il2CppImage* image) { return static_cast<int32_t>(image->token) < -1; }
struct MetadataModule
{
    static InterpreterImage* GetImage(const MethodInfo* method)
    {
        using R = InterpreterMetadataIndexRuntime;
        R::Codec::DecodedData data;
        if (R::Decode(method->klass->image->token, data) != R::Error::None) return nullptr;
        auto* image = R::GetConstructionImage(data.imageId);
        return image ? image : R::GetPublishedImage(data.imageId);
    }
};
}}
namespace il2cpp { namespace vm { namespace assembly_shadow_evolution {
#include "provider.inc"
}}}
using namespace il2cpp::vm;
using namespace il2cpp::vm::assembly_shadow_evolution;
using Runtime = InterpreterMetadataIndexRuntime;
static const char* modified = "ShadowMethodSignatureUnsupported CustomModifierOrPinned";
static const char* missing = "ShadowInvalidMethodSignature MissingDefinitionSignature";
static std::string Key(const MethodInfo& method, const char* error = nullptr)
{
    try
    {
        const std::string key = LogicalMethodKey(&method);
        Check(!error && key.find("LogicalMethodKeyV1:") == 0, "unexpected key success");
        return key;
    }
    catch (const ShadowTypeResolutionFailure& failure)
    {
        Check(error && static_cast<int>(failure.error) == 13 && std::string(failure.what()) == error,
              failure.what());
        return {};
    }
}
#endif

struct Row
{
    const Il2CppType* result;
    std::vector<const Il2CppType*> args;
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
    MethodInfo method = {};
#endif
    void Read(InterpreterImage& image, Il2CppClass& owner, unsigned index, const Bytes& bytes, unsigned start = 0)
    {
        BlobReader reader(bytes.data(), bytes.size());
        std::vector<ParamDetail> params;
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
        auto& def = image._methodDefines.at(index);
        def.token = 0x06000001 + index;
        Check(Runtime::Encode(image._index, DecodeTokenRowIndex(owner.token) - 1, def.declaringType) == Runtime::Error::None, "encode owner");
#else
        Il2CppMethodDefinition def = {};
#endif
        image.ReadMethodDefSig(reader, nullptr, nullptr, def, params);
        Check(reader.IsEmpty(), "trailing bytes");
        result = image.types.at(def.returnType);
        for (auto& param : params) args.push_back(image.types.at(param.paramDef.typeIndex));
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
        image.Capture(start, index - start, reader);
        def.parameterCount = args.size();
        method.methodMetadataHandle = reinterpret_cast<Il2CppMetadataMethodDefinitionHandle>(&def);
        method.token = def.token;
        method.klass = &owner;
        method.name = "Keep";
        method.return_type = result;
        method.parameters_count = args.size();
        method.parameters = args.data();
        if (image._il2cppImage) owner.methods[index - start] = &method;
#endif
    }
};

static Bytes Signature(unsigned shape, unsigned position, uint8_t mod)
{
    Bytes generic = {0x15, 0x12, 5, 1}; // List<T>
    Bytes type = generic;
    if (shape == 1) type.push_back(0x1d); // T[]
    if (shape == 2) type.push_back(0x14); // T[,]
    if (shape == 3) type.insert(type.end(), generic.begin(), generic.end());
    if (mod) type.insert(type.end(), {mod, 9});
    type.push_back(8);
    if (shape == 2) type.insert(type.end(), {2, 0, 0});
    Bytes bytes = {0x20, 2};
    for (unsigned i = 0; i < 3; ++i)
    {
        if (position == i) bytes.insert(bytes.end(), type.begin(), type.end());
        else bytes.push_back(8);
    }
    return bytes;
}
static unsigned Count(const Il2CppType* t)
{
    if (t->type == IL2CPP_TYPE_GENERICINST)
        return Count(t->data.generic_class->context.class_inst->type_argv[0]);
    if (t->type == IL2CPP_TYPE_SZARRAY || t->type == IL2CPP_TYPE_PTR) return Count(t->data.type);
    if (t->type == IL2CPP_TYPE_ARRAY) return Count(t->data.array->etype);
    Check(t->type == IL2CPP_TYPE_I4, "unexpected leaf");
    return t->num_mods;
}
static void Matrix(InterpreterImage& image, Il2CppClass& owner, const std::string& mode)
{
    for (unsigned shape = 0; shape < 4; ++shape)
    for (unsigned position = 0; position < 3; ++position)
    for (uint8_t mod : {0x1f, 0x20})
    {
        const auto plain = Signature(shape, position, 0);
        const auto decorated = Signature(shape, position, mod);
        std::string expected;
        for (bool first : {false, true})
        for (bool seed : {false, true})
        {
#if !HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
            // OFF also interns primitive arrays without counts. Start each
            // insertion order in its own process with an untouched pool.
            if (first != (mode == "off-decorated")) continue;
#endif
            const bool preseed = mode == "tuple" || mode == "class" || mode == "both";
            if (!preseed && seed) continue;
            s_GenericInstSet.clear();
            s_GenericClassSet.clear();
            if (preseed)
            {
                // Simulate another image populating either or both VM sets.
                InterpreterImage other;
                Row prior;
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
                other._index = image._index;
                other.Initialize(1);
#endif
                prior.Read(other, owner, 0, seed ? decorated : plain);
                if (mode == "class") s_GenericInstSet.clear();
                if (mode == "tuple") s_GenericClassSet.clear();
            }
            Row rows[2];
            for (unsigned i = 0; i < 2; ++i)
            {
                const unsigned which = first ^ i;
                rows[which].Read(image, owner, i + 2, which ? decorated : plain);
            }
            auto argument = [position](const Row& r) { return position ? r.args.at(position - 1) : r.result; };
            const auto* shared = argument(rows[0]);
            const unsigned retained = preseed ? seed : first;
            Check(shared == argument(rows[1]) && Count(shared) == retained, "missing generic collision");
            Check(s_GenericInstSet.size() == (shape == 3 ? 2 : 1) &&
                  s_GenericClassSet.size() == s_GenericInstSet.size(), "VM identities split");
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
            // Descriptor alone still reports the first writer for both keys.
            owner.image = &aot;
            for (const auto& row : rows) Key(row.method, retained ? modified : nullptr);
            owner.image = &physical;
            for (unsigned repeat = 0; repeat < 2; ++repeat)
            {
                Key(rows[1].method, modified);
                const auto key = Key(rows[0].method);
                if (expected.empty()) expected = key;
                Check(key == expected, "plain key depends on insertion order");
            }
            Check(Count(shared) == retained, "shared descriptor mutated");
#endif
        }
    }
}

#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
#include "ModifierRemap.inc"
#include "ModifierBounds.inc"

static void Boundaries(InterpreterImage& image, Il2CppClass& owner)
{
    Row plain, direct, pinned, indirect;
    for (uint8_t flags : {0x25, 0x00, 0x60})
    {
        plain.Read(image, owner, 0, {flags, 1, 8, 8});
        Key(plain.method, "ShadowMethodSignatureUnsupported CallingConvention");
    }
    plain.Read(image, owner, 0, {32, 1, 8, 8});
    direct.Read(image, owner, 1, {32, 1, 8, 31, 9, 8});
    pinned.Read(image, owner, 2, {32, 1, 8, 69, 8});
    indirect.Read(image, owner, 3, {32, 1, 8, 18, 6});
    Key(plain.method);
    Key(direct.method, modified);
    Key(pinned.method, modified);
    Key(indirect.method, "ShadowMethodSignatureUnsupported IndirectSignature");
    MethodInfo m = plain.method;
    Key(m, missing); // Copies cannot borrow the physical definition's evidence.
    plain.method.parameters = direct.method.parameters;
    Key(plain.method, modified); // A count at the root must still reject.
    plain.method.parameters = plain.args.data();
    for (unsigned token : {0x06000000, 0x06000002, 0x06000005, 0x02000001})
    {
        plain.method.token = token;
        Key(plain.method, missing);
    }
    plain.method = m;
    plain.method.methodMetadataHandle = nullptr;
    Key(plain.method, missing);
    plain.method = m;
    plain.method.parameters_count = 0;
    Key(plain.method, missing);
    plain.method = m;
    m.is_inflated = 1;
    Key(m, "ShadowInvalidMethodSignature MalformedDefinition");
    owner.rank = 1;
    Key(plain.method, missing);
    owner.rank = 0;
    owner.token++;
    Key(plain.method, missing);
    owner.token--;
    auto& def = image._methodDefines[0];
    const auto saved = def.declaringType;
    def.declaringType = 0;
    Key(plain.method, missing);
    def.declaringType = saved;
    image._index++;
    Key(plain.method, missing);
    image._index--;
    auto handle = owner.typeMetadataHandle;
    owner.typeMetadataHandle = nullptr;
    Key(plain.method, missing);
    owner.typeMetadataHandle = handle;
    image._il2cppImage = &aot;
    Key(plain.method, missing);
    image._il2cppImage = &physical;
    Key(plain.method);
    owner.method_count = 0;
    Key(plain.method, missing);
    owner.method_count = 4;
    Row pointer;
    pointer.Read(image, owner, 3, {32, 1, 8, 27, 0, 0, 8});
    Check(pointer.args.at(0)->type == IL2CPP_TYPE_I, "function pointer normalized");
    Key(pointer.method, "ShadowMethodSignatureUnsupported IndirectSignature");
    image._methodSignatures[0] = BlobReader::SignatureKind::Missing;
    Key(plain.method, missing);
    image._methodSignatures.clear();
    Key(plain.method, missing);
}
#endif

int main(int argc, char** argv)
{
    Check(argc == 2, "scenario required");
    InterpreterImage image;
    static Il2CppClass owner = {};
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
    std::vector<Runtime::Reservation> reservations;
    Check(Runtime::ReserveImages(1, reservations) == Runtime::Error::None, "reserve image");
    Runtime::ScopedConstruction scope(reservations[0], &image);
    image._index = reservations[0].imageId;
    image._il2cppImage = &physical;
    SetImageToken(physical, image._index);
    image.Initialize(4);
    owner.image = &physical;
    owner.token = 0x02000001;
    const MethodInfo* slots[4] = {};
    owner.methods = slots;
    auto& type = image._typesDefines[0];
    owner.typeMetadataHandle = reinterpret_cast<Il2CppMetadataTypeHandle>(&type);
    owner.method_count = type.method_count = 4;
    type.token = owner.token;
    Check(Runtime::Encode(image._index, 0, type.methodStart) == Runtime::Error::None, "method start");
    const std::string scenario = argv[1];
    if (scenario == "original") { MixedBounds(image, owner, "empty", true); return 0; }
    if (scenario.find("bounds-") == 0) { MixedBounds(image, owner, scenario.substr(7), false); return 0; }
    if (scenario == "images") { CrossImage(); return 0; }
    if (scenario == "erased") { ErasedShapes(image, owner); return 0; }
    if (scenario == "boundary") { Boundaries(image, owner); return 0; }
#endif
    Matrix(image, owner, argv[1]);
    std::cout << "modifier-generic " << argv[1] << " passed" << std::endl;
}
