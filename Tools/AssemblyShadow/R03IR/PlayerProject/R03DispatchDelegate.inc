// Inside r03_retained, in the isolated dispatch diagnostic only.
static std::string Delegate(Il2CppObject* obj, const MethodInfo* old, const MethodInfo* active)
{
    const bool baseline = mode == 5;
    Check((baseline && !obj && !active) || (mode == 2 && obj && active), 160);
    State(baseline ? AssemblyShadowState::Validated : AssemblyShadowState::Committed, baseline ? 0 : 1);
    Check(First() == "null", 161);

    // R03Player already instantiates this exact delegate type in the retained Player.
    auto* definition = Image::ClassFromName(Image::GetCorlib(), "System", "Func`1");
    Check(definition && definition->is_generic && il2cpp_defaults.int32_class, 162);
    const Il2CppType* arg = &il2cpp_defaults.int32_class->byval_arg;
    auto* klass = MetadataCache::GetGenericInstanceType(definition, &arg, 1);
    Check(klass && klass->generic_class && klass->parent == il2cpp_defaults.multicastdelegate_class, 163);
    auto* ctor = Class::GetMethodFromName(klass, ".ctor", 2);
    Check(ctor && ctor->klass == klass && Class::GetMethodFromName(klass, "Invoke", 0), 177);
    auto* invoke = Runtime::GetDelegateInvoke(klass);
    Check(invoke && invoke->klass == klass && invoke->parameters_count == 0 &&
          invoke->return_type && invoke->return_type->type == IL2CPP_TYPE_I4, 164);

    // J05 deliberately records baseline allocation. Do not run its instance
    // constructor or Keep. No attempt to manufacture a stale delegate after commit.
    if (baseline) obj = Object::New(old->klass);
    const MethodInfo* method = baseline ? old : AssemblyShadow::ResolveReflectionMethod(old);
    Check(obj && method && obj->klass == method->klass && method->slot < obj->klass->vtable_count &&
          old->slot < obj->klass->vtable_count && (baseline || method == active), 165);
    auto pin = [](Il2CppObject* object) {
        Check(object != nullptr, 166);
        auto handle = il2cpp::gc::GCHandle::New(object, true);
        Check(handle && il2cpp::gc::GCHandle::GetTarget(handle) == object, 167);
        return handle;
    };
    // The active receiver is already pinned by the outer witness.
    const auto receiverPin = baseline ? pin(obj) : 0u;
    auto* field = Class::GetFieldFromName(obj->klass, "stable");
    Check(field && field->parent == obj->klass && field->type && field->type->type == IL2CPP_TYPE_I4 &&
          !(field->type->attrs & FIELD_ATTRIBUTE_STATIC) && field->offset >= static_cast<int32_t>(sizeof(Il2CppObject)) &&
          static_cast<uint64_t>(field->offset) + sizeof(int32_t) <= obj->klass->instance_size, 173);
    const auto offset = field->offset;
    auto count = [=]() {
        int32_t value;
        std::memcpy(&value, reinterpret_cast<const uint8_t*>(obj) + offset, sizeof(value));
        return value;
    };
    const int before = count();
    Check(before == 0, 174);
    auto* raw = Object::New(klass);
    const auto delegatePin = pin(raw);
    auto* bound = reinterpret_cast<Il2CppDelegate*>(raw);
    Type::ConstructDelegate(bound, obj, method);
    Check(bound->method == method && bound->target == obj && bound->invoke_impl &&
          count() == 0 && First() == "null", 168);

    int result = -1, commitCode = -1;
    Il2CppException* caught = nullptr;
    if (baseline)
    {
        State(AssemblyShadowState::Validated, 0);
        commitCode = static_cast<int>(AssemblyShadow::CommitTransaction());
        Check(commitCode == static_cast<int>(AssemblyShadowError::BaselineAlreadyUsed), 177);
        State(AssemblyShadowState::Validated, 0);
    }
    else
    {
        Il2CppException* error = nullptr;
        auto* box = Runtime::DelegateInvoke(bound, nullptr, &error);
        Check(!error, 169);
        result = UnboxResult(box);
        Check(result == 42 && count() == 1, 175);
        State(AssemblyShadowState::Committed, 1);
        auto* fresh = Object::New(klass);
        const auto freshPin = pin(fresh);
        Check(fresh != raw && First() == "null", 170);
        // The stale virtual owner must fail before construction. Never call the
        // second delegate, even if binding unexpectedly returns.
        try { Type::ConstructDelegate(reinterpret_cast<Il2CppDelegate*>(fresh), obj, old); }
        catch (const Il2CppExceptionWrapper& ex) { caught = ex.ex; }
        il2cpp::gc::GCHandle::Free(freshPin);
        Check(caught && count() == 1, 178);
        State(AssemblyShadowState::FailedAfterCommit, 1);
    }
    const auto first = First();
    std::string recovery;
    Check(AssemblyShadow::GetRecoveryInfoJson(recovery) == AssemblyShadowError::Success &&
          !recovery.empty(), 171);
    bool denied = false;
    if (caught)
    {
        Il2CppException* error = nullptr;
        auto* box = Runtime::DelegateInvoke(bound, nullptr, &error);
        denied = !box && error == caught; // Same preallocated terminal exception.
    }
    Check(il2cpp::gc::GCHandle::GetTarget(delegatePin) == raw &&
          (!baseline || il2cpp::gc::GCHandle::GetTarget(receiverPin) == obj), 172);
    const int after = count();
    Check(after == (baseline ? 0 : 1), 176);
    std::ostringstream out;
    out << std::boolalpha << "{\"delegate\":\"" << static_cast<const void*>(bound)
        << "\",\"receiver\":\"" << static_cast<const void*>(obj)
        << "\",\"target\":\"" << static_cast<const void*>(bound->target)
        << "\",\"targetMethod\":\"" << static_cast<const void*>(bound->method)
        << "\",\"invoke\":\"" << static_cast<const void*>(invoke)
        << "\",\"result\":" << result << ",\"commitCode\":" << commitCode
        << ",\"caught\":" << (caught != nullptr) << ",\"denied\":" << denied
        << ",\"first\":" << first << ",\"after\":" << First()
        << ",\"recoveryBefore\":" << AssemblyShadowDiagnostics::Quote(recovery);
    if (baseline) out << ",\"baselineBefore\":" << before << ",\"baselineAfter\":" << after;
    out << "}";
    il2cpp::gc::GCHandle::Free(delegatePin);
    if (baseline) il2cpp::gc::GCHandle::Free(receiverPin);
    return out.str();
}
