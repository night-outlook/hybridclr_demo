// Physical-definition diagnostic for the derived R03Contract images.
// The two methods are never invoked. Probe only the VM's final descriptors.
static std::string Nested(Il2CppClass* owner, const MethodInfo* keep)
{
    const MethodInfo* seed = nullptr;
    {
        il2cpp::os::FastAutoLock lock(&g_MetadataLock);
        AssemblyShadowTypeMetadataScope scope;
        Check(owner && owner->method_count == 3 && keep && keep->klass == owner, 132);
        for (uint32_t i = 0; i < owner->method_count; ++i)
        {
            const auto raw = MetadataCache::GetMethodInfo(owner, i);
            const auto* m = MetadataCache::GetMethodInfoFromMethodHandle(raw.handle);
            Check(m && m->name && m->klass == owner, 133);
            if (std::strcmp(m->name, "Seed")) continue;
            Check(!seed && m != keep, 134);
            seed = m;
        }
    }
    Check(seed && seed->parameters_count == 1 && keep->parameters_count == 1 &&
        seed->parameters && keep->parameters, 135);
    const auto* a = seed->parameters[0];
    const auto* b = keep->parameters[0];
    Check(a && b && a->type == IL2CPP_TYPE_GENERICINST && b->type == IL2CPP_TYPE_GENERICINST, 136);
    const auto* gc = a->data.generic_class;
    Check(gc && gc == b->data.generic_class && !gc->context.method_inst, 137);
    const auto* args = gc->context.class_inst;
    Check(args && args->type_argc == 1 && args->type_argv, 138);
    const auto* arg = args->type_argv[0];
    Check(arg && arg->type == IL2CPP_TYPE_ARRAY && !arg->byref && !arg->pinned && !arg->num_mods, 139);
    const auto* array = arg->data.array;
    Check(array && array->etype && array->numsizes <= 1 && array->numlobounds <= 1 &&
          (!array->numsizes || array->sizes) && (!array->numlobounds || array->lobounds), 140);
    const auto* e = array->etype;
    std::ostringstream out;
    out << "{\"seed\":" << MethodFacts(seed)
        << ",\"genericClass\":" << MethodPointer(gc) << ",\"tuple\":" << MethodPointer(args)
        << ",\"rank\":" << static_cast<int>(array->rank) << ",\"sizes\":[";
    if (array->numsizes) out << array->sizes[0];
    out << "],\"bounds\":[";
    if (array->numlobounds) out << array->lobounds[0];
    out << "],\"element\":" << static_cast<int>(e->type)
        << ",\"mods\":" << e->num_mods << ",\"byref\":" << e->byref
        << ",\"pinned\":" << e->pinned << ",\"valuetype\":" << e->valuetype
        << ",\"attrs\":" << e->attrs << "}";
    return out.str();
}
