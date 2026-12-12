// Diagnostic overlay on one isolated Release lump. No production hooks.
namespace r03_retained
{
using namespace il2cpp::vm;
static int mode = -1;

static void Check(bool ok, int code)
{
    if (!ok) std::_Exit(code);
}

static void State(AssemblyShadowState expected, uint64_t generation)
{
    AssemblyShadowState state;
    Check(AssemblyShadow::GetState(state) == AssemblyShadowError::Success &&
          state == expected && AssemblyShadow::ActiveGeneration() == generation, 100);
}

static bool Signature(const MethodInfo* m)
{
    return m && m->klass && m->name && !std::strcmp(m->name, "Keep") &&
        (m->flags & METHOD_ATTRIBUTE_VIRTUAL) && !(m->flags & (METHOD_ATTRIBUTE_STATIC | METHOD_ATTRIBUTE_FINAL)) &&
        m->parameters_count == 0 && m->return_type && m->return_type->type == IL2CPP_TYPE_I4;
}

// Release both guards before commit. Never construct or invoke a baseline object.
static const MethodInfo* Retain()
{
    il2cpp::os::FastAutoLock lock(&g_MetadataLock);
    AssemblyShadowTypeMetadataScope scope;
    auto* physical = MetadataCache::GetAotAssemblyByNamePhysical("Methods");
    Check(physical && physical->image, 101);
    const MethodInfo* saved = nullptr;
    for (uint32_t i = 0; i < physical->image->typeCount; ++i)
    {
        auto h = MetadataCache::GetAssemblyTypeHandle(physical->image, i);
        auto name = MetadataCache::GetTypeNamespaceAndName(h);
        if (std::strcmp(name.first, "R03") || std::strcmp(name.second, "Node")) continue;
        auto* owner = MetadataCache::GetTypeInfoFromHandle(h);
        Check(owner && owner->image == physical->image && !owner->cctor_started, 102);
        for (uint32_t j = 0; j < owner->method_count; ++j)
        {
            auto raw = MetadataCache::GetMethodInfo(owner, j);
            auto* method = MetadataCache::GetMethodInfoFromMethodHandle(raw.handle);
            Check(method && method->klass == owner && method->name, 103);
            if (std::strcmp(method->name, "Keep")) continue;
            Check(!saved && Signature(method), 104);
            saved = method;
        }
    }
    Check(saved && !saved->klass->cctor_started, 105);
    return saved;
}

static std::string First()
{
    assembly_shadow_first_failure_v2::Snapshot value;
    if (!AssemblyShadow::TryReadFirstFailureV2(value))
    {
        Check(AssemblyShadow::FirstFailureV2Status() == assembly_shadow_first_failure_v2::State::Empty, 106);
        return "null";
    }
    return "{\"code\":" + std::to_string(value.code) + ",\"origin\":" +
        std::to_string(static_cast<int>(value.origin)) + ",\"reason\":" +
        AssemblyShadowDiagnostics::Quote(std::string(value.reason, value.length)) + "}";
}

static int32_t UnboxResult(Il2CppObject* box)
{
    Check(box && box->klass == il2cpp_defaults.int32_class, 107);
    int32_t value;
    std::memcpy(&value, Object::Unbox(box), sizeof(value));
    return value;
}

static std::string Measure()
{
    State(AssemblyShadowState::Validated, 0);
    const MethodInfo* old = Retain();
    const auto token = old->token;
    const auto slot = old->slot;
    auto* baseline = old->klass;
    Check(AssemblyShadow::CommitTransaction() == AssemblyShadowError::Success, 108);
    State(AssemblyShadowState::Committed, 1);
    auto* owner = AssemblyShadow::ResolveClassDefinition(baseline);
    Check(owner && owner != baseline && owner->image && AssemblyShadow::IsActiveShadow(owner->image->assembly) &&
          AssemblyShadow::IsShadowedBaseline(baseline->image->assembly) &&
          !std::strcmp(owner->namespaze, "R03") && !std::strcmp(owner->name, "Node"), 109);
    Il2CppObject* obj = Object::New(owner);
    Check(obj && obj->klass == owner, 110);
    auto pin = il2cpp::gc::GCHandle::New(obj, true);
    Check(pin && il2cpp::gc::GCHandle::GetTarget(pin) == obj, 111);
    Il2CppException* error = nullptr;
    Runtime::ObjectInitException(obj, &error);
    Check(!error, 112);
    auto* field = Class::GetFieldFromName(owner, "stable");
    Check(field && field->parent == owner && field->type && field->type->type == IL2CPP_TYPE_I4 &&
          !(field->type->attrs & FIELD_ATTRIBUTE_STATIC) && field->offset >= static_cast<int32_t>(sizeof(Il2CppObject)) &&
          static_cast<uint64_t>(field->offset) + sizeof(int32_t) <= owner->instance_size, 113);
    const auto offset = field->offset;
    auto count = [=]() {
        Check(il2cpp::gc::GCHandle::GetTarget(pin) == obj && obj->klass == owner, 114);
        int32_t value;
        std::memcpy(&value, reinterpret_cast<const uint8_t*>(obj) + offset, sizeof(value));
        return value;
    };
    const MethodInfo* active = Class::GetMethodFromName(owner, "Keep", 0);
    Check(Signature(active) && active->klass == owner && old != active && active->slot < owner->vtable_count, 115);
    const int pre = count();
    int result, repeat = -1;
    const MethodInfo* mapped = nullptr;
    const MethodInfo* dispatched = nullptr;
    if (mode == 1)
    {
        // Invoke the saved pointer itself before any explicit remap of Keep.
        auto* box = Runtime::Invoke(old, obj, nullptr, &error);
        Check(!error, 116);
        result = UnboxResult(box);
        mapped = AssemblyShadow::ResolveReflectionMethod(old);
        Check(mapped == active && AssemblyShadow::ResolveReflectionMethod(old) == active, 117);
    }
    else if (mode == 2)
    {
        mapped = AssemblyShadow::ResolveReflectionMethod(old);
        Check(mapped == active, 118);
        dispatched = Object::GetVirtualMethod(obj, mapped);
        Check(dispatched == active, 119);
        result = UnboxResult(Runtime::InvokeWithThrow(dispatched, obj, nullptr));
    }
    else
        result = UnboxResult(Runtime::InvokeWithThrow(active, obj, nullptr));
    const int mid = count();
    Check(First() == "null", 120);
    State(AssemblyShadowState::Committed, 1);
    bool caught = false, denied = false;
    if (mode == 1)
    {
        auto* box = Runtime::Invoke(old, obj, nullptr, &error);
        Check(!error, 121);
        repeat = UnboxResult(box);
    }
    if (mode == 3 || mode == 4)
    {
        try
        {
            if (mode == 3) (void)Object::GetVirtualMethod(obj, old);
            else (void)Runtime::InvokeWithThrow(old, obj, nullptr);
        }
        catch (const Il2CppExceptionWrapper& ex) { caught = ex.ex != nullptr; }
    }
    const int post = count();
    const auto frozen = First();
    std::string recovery;
    Check(AssemblyShadow::GetRecoveryInfoJson(recovery) == AssemblyShadowError::Success && !recovery.empty(), 122);
    if (caught)
    {
        // Retry only the known-good active method, under the sealed terminal policy.
        try { (void)Runtime::InvokeWithThrow(active, obj, nullptr); }
        catch (const Il2CppExceptionWrapper& ex) { denied = ex.ex != nullptr; }
    }
    const int last = count();
    il2cpp::gc::GCHandle::Free(pin);
    Check(old->klass == baseline && old->token == token && old->slot == slot, 123);
    std::ostringstream out;
    out << "{\"mode\":" << mode << ",\"old\":\"" << static_cast<const void*>(old)
        << "\",\"active\":\"" << static_cast<const void*>(active) << "\",\"oldToken\":" << token
        << ",\"oldSlot\":" << slot << ",\"activeToken\":" << active->token << ",\"activeSlot\":" << active->slot
        << ",\"baselineCctor\":" << baseline->cctor_started << ",\"mapped\":" << (mapped == active)
        << ",\"virtual\":" << (dispatched == active) << ",\"result\":" << result << ",\"repeat\":" << repeat
        << ",\"pre\":" << pre << ",\"mid\":" << mid << ",\"post\":" << post << ",\"last\":" << last
        << ",\"caught\":" << caught << ",\"denied\":" << denied << ",\"first\":" << frozen
        << ",\"after\":" << First() << ",\"recoveryBefore\":" << AssemblyShadowDiagnostics::Quote(recovery) << "}";
    return out.str();
}
}
