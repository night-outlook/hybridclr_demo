// Included in r03_retained in the isolated dispatch probe only. Read the
// exception's captured frames after unwind, never a new stack of the observer.
static std::string Stack(Il2CppObject* obj, const MethodInfo* old, const MethodInfo* active)
{
    Check((mode == 3 || mode == 4) && active && old && old != active, 150);
    const MethodInfo* input = mode == 3 ? active : old;
    Il2CppException* error = nullptr;
    Il2CppObject* value = nullptr;
    if (mode == 3)
    {
        try { value = Runtime::InvokeWithThrow(input, obj, nullptr); }
        catch (const Il2CppExceptionWrapper& ex) { error = ex.ex; }
    }
    else
        value = Runtime::Invoke(input, obj, nullptr, &error);
    Check(!value && error && error->klass && error->klass->image == il2cpp_defaults.corlib &&
          error->klass->namespaze && error->klass->name, 151);
    const uint32_t handle = il2cpp::gc::GCHandle::New(error, true);
    Check(handle && il2cpp::gc::GCHandle::GetTarget(handle) == error, 152);
    const auto* trace = error->trace_ips;
    const auto* raw = error->native_trace_ips;
    auto vectorShape = [](const Il2CppArray* array) {
        return array && array->klass && array->klass->rank == 1 && !array->bounds &&
               array->klass->element_size == sizeof(void*) && array->max_length <= 1024;
    };
    // Exception::PrepareExceptionForThrow uses IntPtr[] without symbols or
    // StackFrame[] via Reflection::GetMethodObject with symbols. That second
    // representation reports resolved identity, not pre-projection pointers.
    Check(!raw || (vectorShape(raw) && raw->klass->element_class == il2cpp_defaults.int_class), 153);
    Check(!trace || vectorShape(trace), 154);
    const bool frames = trace && trace->klass->element_class == il2cpp_defaults.stack_frame_class;
    Check(!trace || frames || trace->klass->element_class == il2cpp_defaults.int_class, 155);
    std::ostringstream out;
    out << "{\"input\":\"" << static_cast<const void*>(input)
        << "\",\"exception\":" << AssemblyShadowDiagnostics::Quote(
               std::string(error->klass->namespaze) + "." + error->klass->name)
        << ",\"representation\":\"" << (!trace ? "Absent" : frames ? "StackFrame" : "IntPtr")
        << "\",\"nativeDepth\":" << (raw ? raw->max_length : 0)
#if IL2CPP_ENABLE_STACKTRACE_SENTRIES
        << ",\"sentries\":true"
#else
        << ",\"sentries\":false"
#endif
#if IL2CPP_MONO_DEBUGGER
        << ",\"monoDebugger\":true"
#else
        << ",\"monoDebugger\":false"
#endif
        << ",\"frames\":[";
    for (size_t i = 0; trace && i < trace->max_length; ++i)
    {
        const uint8_t* slot = reinterpret_cast<const uint8_t*>(trace) + kIl2CppSizeOfArray + i * sizeof(void*);
        const MethodInfo* method = nullptr;
        if (frames)
        {
            const Il2CppStackFrame* frame = nullptr;
            std::memcpy(&frame, slot, sizeof(frame));
            Check(frame && frame->obj.klass == il2cpp_defaults.stack_frame_class && frame->method, 156);
            method = frame->method->method;
        }
        else
            std::memcpy(&method, slot, sizeof(method));
        if (i) out << ',';
        out << '"' << static_cast<const void*>(method) << '"';
    }
    il2cpp::gc::GCHandle::Free(handle);
    out << "]}";
    return out.str();
}
