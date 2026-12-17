// Isolated diagnostic tail for H2. No production entry points added.
namespace r03_retained
{
static Il2CppClass* Physical(const char* name)
{
    il2cpp::os::FastAutoLock lock(&g_MetadataLock);
    AssemblyShadowTypeMetadataScope scope;
    auto* physical = MetadataCache::GetAotAssemblyByNamePhysical("Methods");
    Check(physical && physical->image, 141);
    for (uint32_t i = 0; i < physical->image->typeCount; ++i)
    {
        auto h = MetadataCache::GetAssemblyTypeHandle(physical->image, i);
        auto n = MetadataCache::GetTypeNamespaceAndName(h);
        if (!std::strcmp(n.first, "R03") && !std::strcmp(n.second, name))
            return MetadataCache::GetTypeInfoFromHandle(h);
    }
    std::_Exit(142);
}

static Il2CppClass* Closed(Il2CppClass* definition, Il2CppClass* argument)
{
    AssemblyShadowTypeMetadataScope scope;
    const Il2CppType* arg = &argument->byval_arg;
    return Class::GetInflatedGenericInstanceClass(definition, &arg, 1);
}

static std::string Stats()
{
    std::string json;
    Check(AssemblyShadow::GetExecutionDiagnosticsJson(json) == AssemblyShadowError::Success, 143);
    return json;
}

static std::string Measure()
{
    State(AssemblyShadowState::Validated, 0);
    auto* old = Retain();
    auto* value = Physical("Payload");
    auto* generic = Physical("Cell`1");
    auto* nullable = mode==2 || mode==5 ? Closed(il2cpp_defaults.generic_nullable_class,value) : nullptr;
    auto* number = mode==3 || mode==6 ? Closed(generic,il2cpp_defaults.int32_class) : nullptr;
    Check(value && generic && (mode!=2 && mode!=5 || nullable) && (mode!=3 && mode!=6 || number), 144);
    if (mode==5 || mode==6)
    {
        AssemblyShadowTypeMetadataScope scope;
        auto* source=mode==5 ? nullable : number;
        Class::SetupFields(source);
        Check(source->size_inited && !source->initialized && !source->cctor_started,156);
    }
    auto status = AssemblyShadow::CommitTransaction();
    if (status != AssemblyShadowError::Success)
    {
        std::string recovery;
        AssemblyShadow::GetRecoveryInfoJson(recovery);
        std::fprintf(stderr,"H2 commit %d %s\n",int(status),recovery.c_str());
        Check(false,145);
    }
    State(AssemblyShadowState::Committed,1);
    auto* input = mode == 2 || mode == 5 ? nullable : mode == 3 || mode == 6 ? number : value;
    alignas(16) int32_t data[16] = { 1, 42 };
    std::ostringstream out;
    out << "{\"mode\":" << mode << ",\"input\":\"" << input << "\",\"generation\":"
        << AssemblyShadow::ActiveGeneration() << ",\"before\":" << Stats();
    int allocations = 0;
    if (mode >= 4 && mode <= 6)
    {
        if (mode==5 || mode==6)
        {
            auto* activeValue=AssemblyShadow::ResolveClassDefinition(value);
            auto* activeGeneric=AssemblyShadow::ResolveClassDefinition(generic);
            auto* activeInput=mode==5 ? Closed(il2cpp_defaults.generic_nullable_class,activeValue) :
                Closed(activeGeneric,il2cpp_defaults.int32_class);
            AssemblyShadowTypeMetadataScope scope;
            Class::SetupFields(activeInput);
            Check(activeInput!=input && activeInput->size_inited,157);
        }
        auto* mapped = AssemblyShadow::ResolveAllocationClass(input,"H2.warm");
        Check(mapped && mapped != input,146);
        Class::Init(mapped);
        for (int i=0;i<3;++i)
            Check(AssemblyShadow::ResolveAllocationClass(input,"H2.warm")==mapped,147);
    }
    out << ",\"prepared\":" << Stats();
    bool caught = false, produced = false;
    try
    {
        if (mode == 0)
        {
            auto* active = AssemblyShadow::ResolveClassDefinition(value);
            Check(active && active != value,148);
            auto* ordinary = Object::Box(il2cpp_defaults.int32_class, data);
            Check(ordinary && ordinary->klass == il2cpp_defaults.int32_class && UnboxResult(ordinary)==1,149);
            auto* box = Object::Box(active,data);
            Check(box && box->klass == active && *static_cast<int32_t*>(Object::Unbox(box))==1,150);
            auto* target = AssemblyShadow::ResolveClassDefinition(generic);
            Check(target && target != generic,151);
            auto* a = Closed(target,il2cpp_defaults.int32_class);
            auto* b = Closed(target,il2cpp_defaults.int64_class);
            Check(a && b && a!=b && a->image==target->image && b->image==target->image,152);
            for (auto* klass : {a,b})
            {
                for (int i=0;i<3;++i)
                {
                    auto* obj=Object::New(klass);
                    Check(obj && obj->klass==klass,153);
                    ++allocations;
                }
            }
            auto* receiver = Object::New(old->klass);
            Check(receiver && receiver->klass!=old->klass,154);
            auto* method=AssemblyShadow::ResolveReflectionMethod(old);
            Check(method && method->klass==receiver->klass,155);
            produced=true;
        }
        else if (mode==7)
            produced = AssemblyShadow::ResolveReflectionMethod(old)!=nullptr;
        else
            produced = Object::Box(input,data)!=nullptr;
    }
    catch (const Il2CppExceptionWrapper& error) { caught=error.ex!=nullptr; }
    out << ",\"caught\":" << int(caught) << ",\"produced\":" << int(produced)
        << ",\"allocations\":" << allocations << ",\"failure\":" << First()
        << ",\"after\":" << Stats() << "}";
    return out.str();
}
}
