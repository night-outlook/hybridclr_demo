// Composed after the physical retention helpers, with R03Contract as the owner.
static std::string MethodPointer(const void* value)
{
    if (!value) return "null";
    std::ostringstream out;
    out << '"' << value << '"';
    return out.str();
}

// Read the active definition independently. Public lookup would hide a
// private method and signature filtering could turn a mismatch into absence.
static const MethodInfo* ActiveKeep(Il2CppClass* owner)
{
    il2cpp::os::FastAutoLock lock(&g_MetadataLock);
    AssemblyShadowTypeMetadataScope scope;
    const MethodInfo* found = nullptr;
    for (uint32_t i = 0; i < owner->method_count; ++i)
    {
        const auto raw = MetadataCache::GetMethodInfo(owner, i);
        const auto* m = MetadataCache::GetMethodInfoFromMethodHandle(raw.handle);
        Check(m && m->name && m->klass == owner, 126);
        if (std::strcmp(m->name, "Keep")) continue;
        Check(!found, 127);
        found = m;
    }
    return found;
}

// Read production keys on real physical definitions. A custom modifier
// can reject key construction locally without poisoning the transaction.
static std::string MethodShape(const MethodInfo* m)
{
    il2cpp::os::FastAutoLock lock(&g_MetadataLock);
    AssemblyShadowTypeMetadataScope scope;
    using namespace assembly_shadow_evolution;
    std::string key, reason;
    int code = 0;
    const auto generic = GenericContract(m->is_generic ? m->genericContainerHandle : nullptr, m);
    try { key = LogicalMethodKey(m); }
    catch (const ShadowTypeResolutionFailure& failure)
    {
        code = static_cast<int>(failure.error);
        reason = failure.what();
    }
    std::ostringstream out;
    out << "{\"key\":" << AssemblyShadowDiagnostics::Quote(key)
        << ",\"generic\":" << AssemblyShadowDiagnostics::Quote(generic)
        << ",\"code\":" << code << ",\"reason\":" << AssemblyShadowDiagnostics::Quote(reason)
        << ",\"parameters\":[";
    Check(m->parameters_count <= 1 && (!m->parameters_count || m->parameters), 130);
    if (m->parameters_count)
    {
        const auto* p = m->parameters[0];
        Check(p != nullptr, 131);
        out << "{\"type\":" << static_cast<int>(p->type) << ",\"byref\":" << p->byref
            << ",\"attrs\":" << p->attrs << ",\"mods\":" << p->num_mods
            << ",\"pinned\":" << p->pinned << ",\"valuetype\":" << p->valuetype << "}";
    }
    out << "]}";
    return out.str();
}

static std::string MethodFacts(const MethodInfo* m)
{
    if (!m) return "null";
    Check(m->name && m->klass && m->return_type, 128);
    const auto* r = m->return_type;
    std::ostringstream out;
    out << "{\"ptr\":" << MethodPointer(m) << ",\"owner\":" << MethodPointer(m->klass)
        << ",\"name\":" << AssemblyShadowDiagnostics::Quote(m->name)
        << ",\"ownerKey\":" << AssemblyShadowDiagnostics::Quote(AssemblyShadowTypeKey::Make(m->klass).ToString())
        << ",\"token\":" << m->token << ",\"slot\":" << m->slot
        << ",\"flags\":" << m->flags << ",\"iflags\":" << m->iflags
        << ",\"returnType\":" << static_cast<int>(r->type)
        << ",\"valuetype\":" << r->valuetype << ",\"byref\":" << r->byref
        << ",\"mods\":" << r->num_mods << ",\"pinned\":" << r->pinned << ",\"attrs\":" << r->attrs
        << ",\"params\":" << static_cast<int>(m->parameters_count)
        << ",\"isGeneric\":" << static_cast<int>(m->is_generic)
        << ",\"isInflated\":" << static_cast<int>(m->is_inflated)
        << ",\"shape\":" << MethodShape(m) << "}";
    return out.str();
}

static std::string Measure()
{
    State(AssemblyShadowState::Validated, 0);
    const auto* old = Retain();
    auto* baseline = old->klass;
    const auto saved = MethodFacts(old);
    Check(First() == "null" && !old->is_generic && !old->is_inflated, 108);
    Check(AssemblyShadow::CommitTransaction() == AssemblyShadowError::Success, 109);
    State(AssemblyShadowState::Committed, 1);
    auto* owner = AssemblyShadow::ResolveClassDefinition(baseline);
    Check(owner && owner != baseline && owner->image && AssemblyShadow::IsActiveShadow(owner->image->assembly) &&
          AssemblyShadow::IsShadowedBaseline(baseline->image->assembly) &&
          AssemblyShadowTypeKey::Make(owner) == AssemblyShadowTypeKey::Make(baseline), 110);
    const auto* active = ActiveKeep(owner);
    // M06-M11 use different host baselines. Observe each side on its own
    // active definition. Never map the unrelated installed Keep in these rows.
    const bool shapeOnly = mode >= 100;
    const bool positive = mode == 1 || mode == 2 || mode == 15;
    Check(shapeOnly || positive || mode == 3 || mode == 4 || mode == 5 || mode == 12 || mode == 13, 111);
    auto* obj = Object::New(owner);
    Check(obj && obj->klass == owner, 112);
    auto pin = il2cpp::gc::GCHandle::New(obj, true);
    Check(pin && il2cpp::gc::GCHandle::GetTarget(pin) == obj, 113);
    Il2CppException* error = nullptr;
    Runtime::ObjectInitException(obj, &error);
    Check(!error && MethodFacts(old) == saved, 114);
    const auto current = MethodFacts(active);
    const auto before = First();
    Check(before == "null", 115);
    State(AssemblyShadowState::Committed, 1);
    const MethodInfo* mapped = nullptr;
    const MethodInfo* mappedAgain = nullptr;
    int result = -1, repeat = -1;
    bool caught = false;
    if (positive)
    {
        Check(Signature(active) && active->klass == owner && !active->is_generic && !active->is_inflated, 116);
        // Exercise the saved pointer before any explicit remapping of Keep.
        auto* box = Runtime::Invoke(old, obj, nullptr, &error);
        Check(!error, 117);
        result = UnboxResult(box);
        mapped = AssemblyShadow::ResolveReflectionMethod(old);
        Check(mapped == active, 118);
        box = Runtime::Invoke(old, obj, nullptr, &error);
        Check(!error, 119);
        repeat = UnboxResult(box);
        mappedAgain = AssemblyShadow::ResolveReflectionMethod(old);
    }
    else if (!shapeOnly)
    {
        // This public wrapper records terminal failure. Never invoke a
        // potentially incompatible definition, even on unexpected success.
        try { mapped = AssemblyShadow::ResolveReflectionMethod(old); }
        catch (const Il2CppExceptionWrapper& ex) { caught = ex.ex != nullptr; }
    }
    const auto first = First();
    std::string recovery;
    Check(AssemblyShadow::GetRecoveryInfoJson(recovery) == AssemblyShadowError::Success && !recovery.empty(), 120);
    Check(il2cpp::gc::GCHandle::GetTarget(pin) == obj && obj->klass == owner &&
          old->klass == baseline && (!active || active->klass == owner), 121);
    std::ostringstream out;
    out << "{\"mode\":" << mode << ",\"old\":" << saved << ",\"active\":" << current
        << ",\"activeClass\":" << MethodPointer(owner) << ",\"receiver\":" << MethodPointer(obj)
        << ",\"mapped\":" << MethodPointer(mapped) << ",\"mappedAgain\":" << MethodPointer(mappedAgain)
        << ",\"result\":" << result << ",\"repeat\":" << repeat << ",\"caught\":" << caught
        << ",\"baselineCctor\":" << baseline->cctor_started
        << ",\"generation\":" << AssemblyShadow::ActiveGeneration()
        << ",\"before\":" << before << ",\"first\":" << first << ",\"after\":" << First()
        << ",\"recoveryBefore\":" << AssemblyShadowDiagnostics::Quote(recovery) << "}";
    il2cpp::gc::GCHandle::Free(pin);
    return out.str();
}
} // namespace r03_retained
