// Injected only into the isolated Release fixture. Never linked into normal Players.
struct R03Cut {};
static int cutPoint, beforeUnlock = -1, frozenAtUnlock = -1, enteredP6;
static std::atomic<int> signalCut{0};
static int readerState, readerActive;

static void R03Boundary(int phase)
{
    if (phase != cutPoint) return;
    signalCut.store(1);
    const auto end = std::chrono::steady_clock::now() + std::chrono::seconds(2);
    while (signalCut.load() != 2)
    {
        if (std::chrono::steady_clock::now() >= end) std::_Exit(90);
        std::this_thread::yield();
    }
    throw R03Cut{};
}

} // anonymous namespace

extern "C" void R03MeasureCut(int phase, std::string& out)
{
    const auto* assembly = MetadataCache::GetAotAssemblyByNamePhysical("Assembly-CSharp");
    if (!assembly) std::_Exit(91);
    auto* klass = Image::ClassFromName(assembly->image, "AssemblyShadow.R03.IR", "R03TerminalPlayer");
    if (!klass) std::_Exit(92);
    auto* method = Class::GetMethodFromName(klass, "TerminalAotCanary", 0);
    auto* field = Class::GetFieldFromName(klass, "s_canary");
    if (!field || !method || field->parent != klass || !field->type ||
        field->type->type != IL2CPP_TYPE_I4 || !(field->type->attrs & FIELD_ATTRIBUTE_STATIC) ||
        field->offset < 0 || static_cast<size_t>(field->offset) + sizeof(int32_t) > klass->static_fields_size) std::_Exit(93);
    Il2CppException* error = nullptr;
    Runtime::Invoke(method, nullptr, nullptr, &error);
    if (error || !klass->static_fields) std::_Exit(94);
    auto count = [=]() { int32_t value; std::memcpy(&value,
        static_cast<const uint8_t*>(klass->static_fields) + field->offset, sizeof(value)); return value; };
    const int pre = count();
    cutPoint = phase;
    std::thread reader;
    if (phase)
        reader = std::thread([] {
            while (signalCut.load() == 0) std::this_thread::yield();
            if (signalCut.load() != 1) return;
            readerState = static_cast<int>(s_state.load());
            readerActive = s_active.load() != nullptr;
            signalCut.store(2);
        });
    int returned = -1, caught = 0;
    try { returned = static_cast<int>(AssemblyShadow::CommitTransaction()); }
    catch (const R03Cut&) { caught = 1; }
    catch (...) { std::_Exit(95); }
    if (reader.joinable()) { signalCut.store(3); reader.join(); }
    auto* active = s_active.load();
    auto first = []() -> std::string {
        assembly_shadow_first_failure_v2::Snapshot value;
        if (!AssemblyShadow::TryReadFirstFailureV2(value)) return "null";
        return "{\"code\":" + std::to_string(value.code) + ",\"origin\":" +
            std::to_string(static_cast<int>(value.origin)) + ",\"reason\":" +
            AssemblyShadowDiagnostics::Quote(std::string(value.reason, value.length)) + "}";
    };
    const auto frozen = first();
    const int state = static_cast<int>(s_state.load());
    std::string recoveryBefore;
    if (AssemblyShadow::GetRecoveryInfoJson(recoveryBefore) != AssemblyShadowError::Success ||
        recoveryBefore.empty()) std::_Exit(96);
    Runtime::Invoke(method, nullptr, nullptr, &error);
    out = ",\"first\":" + frozen + ",\"after\":" + first();
    out += ",\"recoveryBefore\":" + AssemblyShadowDiagnostics::Quote(recoveryBefore);
    auto add = [&](const char* name, int n) { out += std::string(",\"") + name + "\":" + std::to_string(n); };
    add("cut", phase); add("returned", returned); add("caught", caught);
    add("readerState", readerState); add("readerActive", readerActive);
    add("beforeUnlock", beforeUnlock); add("frozenAtUnlock", frozenAtUnlock);
    add("enteredP6", enteredP6); add("state", state); add("active", active != nullptr);
    add("stableOwner", active == Current().activeOwner.get() && active == s_active.load());
    add("pre", pre); add("post", count()); add("denied", error != nullptr);
    R03Inventory().Append(out);
}

namespace {
