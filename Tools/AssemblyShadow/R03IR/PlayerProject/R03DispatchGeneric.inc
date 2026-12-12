// Inserted in the diagnostic namespace only. No changes to the AOT or shadow DLLs.
static Il2CppClass* JArgument(const Il2CppGenericInst* inst)
{
    Check(inst && inst->type_argc == 1 && inst->type_argv, 140);
    auto* type = inst->type_argv[0];
    Check(type && type->type == IL2CPP_TYPE_CLASS && !type->byref && type->data.typeHandle, 141);
    return AssemblyShadowTypeKey::RawDefinition(type);
}

static Il2CppClass* JClose(Il2CppClass* definition, Il2CppClass* node)
{
    Check(definition && definition->image == Image::GetCorlib() && definition->is_generic &&
          definition->genericContainerHandle && MetadataCache::GetGenericContainerCount(
              definition->genericContainerHandle) == 1, 142);
    const Il2CppType* arg = &node->byval_arg;
    auto* closed = MetadataCache::GetGenericInstanceType(definition, &arg, 1);
    Check(closed && closed != definition && closed->generic_class &&
          AssemblyShadowTypeKey::RawDefinition(closed->generic_class->type) == definition &&
          !closed->generic_class->context.method_inst &&
          JArgument(closed->generic_class->context.class_inst) == node, 143);
    return closed;
}

static Il2CppClass* JListDefinition()
{
    return Image::ClassFromName(Image::GetCorlib(), "System.Collections.Generic", "List`1");
}

static Il2CppClass* CaptureList(Il2CppClass* baseline)
{
    // Construct metadata only. Looking up a method on this list would initialize it.
    AssemblyShadowTypeMetadataScope scope;
    auto* saved = JClose(JListDefinition(), baseline);
    Check(!saved->initialized && !saved->cctor_started && !baseline->cctor_started, 144);
    return saved;
}

static const MethodInfo* JInterface(std::ostringstream& out, Il2CppObject* list, Il2CppClass* contract,
    const char* name, Il2CppClass* node, bool add)
{
    auto* concrete = list->klass;
    auto* method = Class::GetMethodFromName(contract, name, 1);
    Check(method && method->klass == contract && Class::IsInterface(contract) &&
          (method->flags & METHOD_ATTRIBUTE_VIRTUAL) && !(method->flags & METHOD_ATTRIBUTE_STATIC) &&
          method->slot < contract->method_count && concrete->interfaceOffsets, 145);
    int offset = -1;
    for (uint16_t i = 0; i < concrete->interface_offsets_count; ++i)
    {
        const auto& row = concrete->interfaceOffsets[i];
        if (row.interfaceType != contract) continue;
        Check(offset == -1 && row.offset >= 0 && row.offset < concrete->vtable_count, 146);
        offset = row.offset;
    }
    const int slot = offset + method->slot;
    Check(offset >= 0 && slot < concrete->vtable_count, 147);
    auto* entry = concrete->vtable[slot].method;
    auto* impl = Object::GetVirtualMethod(list, method);
    Check(impl && impl != method && impl == entry && impl->klass == concrete &&
          impl == Class::GetMethodFromName(concrete, name, 1), 148);
    for (const auto* m : {method, impl})
    {
        Check(m->is_inflated && !m->is_generic && m->genericMethod &&
              !m->genericMethod->context.method_inst && JArgument(m->genericMethod->context.class_inst) == node &&
              !(m->flags & METHOD_ATTRIBUTE_STATIC) && m->parameters_count == 1 && m->parameters &&
              m->parameters[0] && !m->parameters[0]->byref && m->return_type && !m->return_type->byref, 149);
        auto* type = add ? m->parameters[0] : m->return_type;
        Check(type->type == IL2CPP_TYPE_CLASS && AssemblyShadowTypeKey::RawDefinition(type) == node &&
              (add ? m->return_type->type == IL2CPP_TYPE_VOID : m->parameters[0]->type == IL2CPP_TYPE_I4), 150);
    }
    out << "{\"contract\":\"" << contract << "\",\"declaration\":\"" << method
        << "\",\"implementation\":\"" << impl << "\",\"entry\":\"" << entry
        << "\",\"slot\":" << method->slot << ",\"offset\":" << offset
        << ",\"index\":" << slot << ",\"owner\":\"" << impl->klass << "\"}";
    return impl;
}

static std::string Generic(Il2CppObject* obj, const MethodInfo* old, const MethodInfo* active, Il2CppClass* savedList)
{
    auto* node = active->klass;
    Check(obj->klass == node && node != old->klass && (mode == 0 || mode == 1), 151);
    std::ostringstream out;
    out << "{\"retained\":\"" << old << "\",\"baseline\":\"" << old->klass
        << "\",\"node\":\"" << node << "\",\"object\":\"" << obj << "\"";
    if (mode == 0)
    {
        Check(savedList && savedList->generic_class, 152);
        auto* savedArg = JArgument(savedList->generic_class->context.class_inst);
        auto* resolved = AssemblyShadow::ResolveClass(savedList);
        auto* fresh = JClose(JListDefinition(), node);
        Check(savedArg == old->klass && resolved != savedList && resolved == fresh &&
              AssemblyShadow::ResolveClass(savedList) == resolved, 153);
        auto* collection = JClose(il2cpp_defaults.generic_icollection_class, node);
        auto* indexer = JClose(il2cpp_defaults.generic_ilist_class, node);
        Il2CppObject* list = Object::New(resolved);
        Check(list && list->klass == resolved, 154);
        auto pin = il2cpp::gc::GCHandle::New(list, true);
        Check(pin && il2cpp::gc::GCHandle::GetTarget(pin) == list, 155);
        Il2CppException* error = nullptr;
        Runtime::ObjectInitException(list, &error);
        Check(!error && list->klass->initialized, 156);
        out << ",\"saved\":\"" << savedList << "\",\"savedArg\":\"" << savedArg
            << "\",\"resolved\":\"" << resolved << "\",\"fresh\":\"" << fresh
            << "\",\"argument\":\"" << JArgument(resolved->generic_class->context.class_inst)
            << "\",\"capacity\":" << resolved->vtable_count << ",\"add\":";
        auto* add = JInterface(out, list, collection, "Add", node, true);
        out << ",\"get\":";
        auto* get = JInterface(out, list, indexer, "get_Item", node, false);
        void* addArgs[] = {obj};
        Check(Runtime::InvokeWithThrow(add, list, addArgs) == nullptr, 157);
        int32_t index = 0;
        void* getArgs[] = {&index};
        auto* receiver = Runtime::InvokeWithThrow(get, list, getArgs);
        Check(receiver == obj && il2cpp::gc::GCHandle::GetTarget(pin) == list && !savedList->cctor_started, 158);
        il2cpp::gc::GCHandle::Free(pin);
        auto* keep = AssemblyShadow::ResolveReflectionMethod(old);
        Check(keep == active && receiver->klass == node, 166);
        int value = UnboxResult(Runtime::InvokeWithThrow(keep, receiver, nullptr));
        out << ",\"receiver\":\"" << receiver << "\",\"keep\":\"" << keep << "\",\"result\":" << value;
    }
    else
    {
        Check(!savedList, 159);
        auto* array = il2cpp_defaults.array_class;
        auto* definition = Class::GetMethodFromName(array, "Empty", 0);
        Check(definition && definition->klass == array && definition->is_generic && !definition->is_inflated &&
              (definition->flags & METHOD_ATTRIBUTE_STATIC) && definition->genericContainerHandle &&
              MetadataCache::GetGenericContainerCount(definition->genericContainerHandle) == 1, 160);
        const Il2CppType* arg = &node->byval_arg;
        auto* method = MetadataCache::GetGenericInstanceMethod(definition, &arg, 1);
        Check(method && method != definition && method->klass == array && method->is_inflated &&
              !method->is_generic && method->genericMethod && method->genericMethod->methodDefinition == definition &&
              !method->genericMethod->context.class_inst && method->parameters_count == 0 &&
              method->return_type && !method->return_type->byref && method->return_type->type == IL2CPP_TYPE_SZARRAY &&
              method->return_type->data.type && method->return_type->data.type->type == IL2CPP_TYPE_CLASS &&
              AssemblyShadowTypeKey::RawDefinition(method->return_type->data.type) == node, 161);
        auto* argument = JArgument(method->genericMethod->context.method_inst);
        Check(argument == node, 162);
        Il2CppException* error = nullptr;
        auto* result = Runtime::Invoke(method, nullptr, nullptr, &error);
        Check(!error && result && result->klass->rank == 1 && result->klass->element_class == node &&
              result->klass->byval_arg.type == IL2CPP_TYPE_SZARRAY, 163);
        auto* values = static_cast<Il2CppArray*>(result);
        auto* repeat = MetadataCache::GetGenericInstanceMethod(definition, &arg, 1);
        Check(repeat == method && !values->bounds && values->max_length == 0, 164);
        auto* again = Runtime::Invoke(repeat, nullptr, nullptr, &error);
        Check(!error && result == again, 165);
        out << ",\"definition\":\"" << definition << "\",\"method\":\"" << method
            << "\",\"repeat\":\"" << repeat << "\",\"argument\":\"" << argument
            << "\",\"array\":\"" << result << "\",\"again\":\"" << again
            << "\",\"element\":\"" << result->klass->element_class << "\",\"length\":" << values->max_length;
    }
    out << "}";
    return out.str();
}
