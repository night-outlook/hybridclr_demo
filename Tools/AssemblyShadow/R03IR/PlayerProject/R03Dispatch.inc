// Composed with the tested physical lookup and pinned receiver from the H probe.
// Only the derived dispatch translation unit contains these six entry paths.
static void Pointer(std::ostringstream& out, const void* ptr)
{
    if (ptr) out << '"' << ptr << '"';
    else out << "null";
}

static std::string Report(const MethodInfo* old, const MethodInfo* active,
                          int pre, int post, const std::string& detail)
{
    std::ostringstream out;
    out << "{\"mode\":" << mode << ",\"old\":";
    Pointer(out, old);
    out << ",\"active\":";
    Pointer(out, active);
    out << ",\"oldClass\":";
    Pointer(out, old->klass);
    out << ",\"activeClass\":";
    Pointer(out, active ? active->klass : nullptr);
    out << ",\"oldToken\":" << old->token << ",\"oldSlot\":" << old->slot
        << ",\"activeToken\":" << (active ? active->token : 0)
        << ",\"activeSlot\":" << (active ? static_cast<int>(active->slot) : -1)
        << ",\"baselineCctor\":" << old->klass->cctor_started
        << ",\"generation\":" << AssemblyShadow::ActiveGeneration()
        << ",\"pre\":" << pre << ",\"post\":" << post
        << ",\"failure\":" << First() << ",\"detail\":" << detail << "}";
    return out.str();
}

static std::string Measure()
{
    State(AssemblyShadowState::Validated, 0);
    const MethodInfo* old = Retain();
    const auto token = old->token;
    const auto slot = old->slot;
    auto* baseline = old->klass;
    Check(First() == "null", 124);
    if (mode == 5)
    {
        // Delegate records the counters on its own baseline receiver.
        const std::string detail = Delegate(nullptr, old, nullptr);
        Check(old->klass == baseline && old->token == token && old->slot == slot, 125);
        return Report(old, nullptr, -1, -1, detail);
    }
    auto* savedList = mode == 0 ? CaptureList(baseline) : nullptr;
    // R03_ACTIVE_RECEIVER
    Check(First() == "null", 126);
    std::string detail;
    switch (mode)
    {
        case 0:
        case 1: detail = Generic(obj, old, active, savedList); break;
        case 2: detail = Delegate(obj, old, active); break;
        case 3:
        case 4: detail = Stack(obj, old, active); break;
        default: std::_Exit(127);
    }
    const int post = count();
    il2cpp::gc::GCHandle::Free(pin);
    Check(old->klass == baseline && old->token == token && old->slot == slot, 123);
    return Report(old, active, pre, post, detail);
}
} // namespace r03_retained
