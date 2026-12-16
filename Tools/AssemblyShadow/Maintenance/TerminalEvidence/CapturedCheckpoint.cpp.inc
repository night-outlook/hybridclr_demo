// macOS-only metadata observations, local to the isolated diagnostic copy.
#include <pthread.h>
#include "vm/Reflection.h"
namespace r03_calls {
static uint64_t thread = 0;
static const MethodInfo *wrapper = nullptr, *keep = nullptr;
static uint64_t current()
{
    uint64_t tid = 0;
    return pthread_threadid_np(nullptr, &tid) == 0 ? tid : 0;
}
static Il2CppReflectionMethod* reflected(void* handle)
{
    uintptr_t id = reinterpret_cast<uintptr_t>(handle);
    if (!id || id > UINT32_MAX) return nullptr;
    auto obj = il2cpp::gc::GCHandle::GetTarget(static_cast<uint32_t>(id));
    if (!obj || !obj->klass || obj->klass != il2cpp::vm::Class::FromName(
        il2cpp_defaults.corlib, "System.Reflection", "RuntimeMethodInfo")) return nullptr;
    return reinterpret_cast<Il2CppReflectionMethod*>(obj);
}
static bool recordBindings()
{
    const auto touch = r03_irg_captured::witness.inflated;
    if (!touch || !wrapper || !keep || current() != thread) return false;
    return std::fprintf(stderr, "[R03Bindings] pid=%d tid=%llu wrapper=%p keep=%p touch=%p\n",
        static_cast<int>(::getpid()), static_cast<unsigned long long>(thread),
        static_cast<const void*>(wrapper), static_cast<const void*>(keep),
        static_cast<const void*>(touch)) > 0 && std::fflush(stderr) == 0;
}
}
extern "C" IL2CPP_EXPORT int32_t R03_CapturedBind(void* active, void* canary)
{
    using namespace il2cpp::vm;
    using namespace r03_calls;
    auto first = reflected(active);
    auto second = reflected(canary);
    if (!first || !second || thread) return 0;
    auto a = Reflection::GetMethod(first);
    auto b = Reflection::GetMethod(second);
    auto invoke = Class::GetMethodFromName(first->object.klass, "Invoke", 5);
    if (!a || !b || !invoke || invoke->klass != first->object.klass ||
        a->klass != r03_ir_observe::witness.owner || !a->klass ||
        std::strcmp(a->name, "Keep") || a->parameters_count ||
        !b->klass || std::strcmp(b->klass->name, "R03CapturedGenericPlayer") ||
        std::strcmp(b->klass->namespaze, "AssemblyShadow.R03.IR") ||
        std::strcmp(b->name, "CountCall") || b->parameters_count) return 0;
    wrapper = invoke;
    keep = a;
    thread = current();
    return thread ? 1 : 0;
}
// Isolated diagnostic only. Each sample is local, not a VM-wide epoch.
extern "C" IL2CPP_EXPORT int32_t R03_CapturedCheckpoint(int32_t point)
{
    using il2cpp::vm::AssemblyShadow;
    namespace first = il2cpp::vm::assembly_shadow_first_failure_v2;
    static std::atomic<int32_t> next{0};
    int32_t expected = point;
    if (point < 0 || point > 7 || !next.compare_exchange_strong(expected, -1)) return 0;
    static const char reason[] =
        "ShadowCapturedBaselineType Assembly=Assembly-CSharp "
        "Type=AssemblyShadow.R03.IR.R03CapturedGenericAotOwner Method=Touch "
        "Site=R03IR:PhysicalCapturedAotOwner CapturedArgumentAssembly=Methods "
        "Context=method_inst TypePath=/arg[0] Reason=CapturedBaselineType";
    int32_t state = -1;
    if (point == 1 && !r03_calls::recordBindings()) return 0;
    const bool healthy = point < 2;
    const auto status = healthy ? first::State::Empty : first::State::Frozen;
    if (!r03_irg_captured::State(healthy ? 6 : 9, state) ||
        AssemblyShadow::ActiveGeneration() != 1 ||
        AssemblyShadow::FirstFailureV2Status() != status) return 0;
    first::Snapshot snap{};
    if (AssemblyShadow::TryReadFirstFailureV2(snap) != !healthy ||
        AssemblyShadow::FirstFailureV2Status() != status) return 0;
    if (!healthy && (snap.code != 15 || snap.origin != first::Origin::Guard ||
        snap.length != sizeof(reason)-1 || std::memcmp(snap.reason, reason, snap.length))) return 0;
    if (std::fprintf(stderr, "[R03Checkpoint] pid=%d point=%d generation=1 state=%d first=%d\n",
        static_cast<int>(::getpid()), point, state, static_cast<int>(status)) < 0 ||
        std::fflush(stderr)) return 0;
    next.store(point + 1);
    return 1;
}
