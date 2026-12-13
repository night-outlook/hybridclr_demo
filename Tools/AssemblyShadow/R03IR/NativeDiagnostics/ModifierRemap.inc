// Single-threaded host adapter for the production definition search. Only the
// target slot represents a live Row. Other slots model an unrelated family
// with no representable signature, which the resolver must skip before keying.
namespace remap_host {
struct Search;
static Search* current = nullptr;

struct Search
{
    const MethodInfo& target;
    MethodInfo unrelated = {};
    Il2CppMethodDefinition otherDef = {};
    bool visited = false;

    explicit Search(const MethodInfo& method) : target(method)
    {
        Check(!current && target.klass && target.klass->methods && target.methodMetadataHandle,
              "invalid remap fixture");
        unrelated.klass = target.klass;
        unrelated.name = "Unrelated";
        unrelated.parameters_count = target.parameters_count;
        unrelated.methodMetadataHandle = reinterpret_cast<Il2CppMetadataMethodDefinitionHandle>(&otherDef);
        current = this;
    }
    ~Search() { current = nullptr; }
};

struct MetadataCache : il2cpp::vm::MetadataCache
{
    static Il2CppMetadataMethodInfo GetMethodInfo(const Il2CppClass* owner, TypeMethodIndex index)
    {
        Check(owner == current->target.klass && index >= 0 && index < owner->method_count,
              "invalid remap slot");
        Il2CppMetadataMethodInfo raw = {};
        raw.handle = owner->methods[index] == &current->target ?
            current->target.methodMetadataHandle : current->unrelated.methodMetadataHandle;
        return raw;
    }
    static const MethodInfo* GetMethodInfoFromMethodHandle(Il2CppMetadataMethodDefinitionHandle handle)
    {
        if (handle == current->unrelated.methodMetadataHandle) return &current->unrelated;
        Check(handle == current->target.methodMetadataHandle, "unexpected remap handle");
        current->visited = true;
        return &current->target;
    }
};

#include "remap_failure.inc"
#include "remap.inc"
}

static void Remap(const MethodInfo& baseline, const MethodInfo& target, const char* error = nullptr)
{
    remap_host::Search search(target);
    const auto signature = Key(baseline);
    try
    {
        const auto* match = remap_host::FindMethodDefinition(&baseline, target.klass);
        Check(!error && match == &target, "unexpected definition mapping");
    }
    catch (const ShadowTypeResolutionFailure& failure)
    {
        Check(error && static_cast<int>(failure.error) == 13, failure.what());
        std::string expected(error);
        if (expected == "ShadowMethodNotFound") expected += " " + signature;
        Check(expected == failure.what(), failure.what());
    }
    Check(search.visited, "definition search never reached target");
}
