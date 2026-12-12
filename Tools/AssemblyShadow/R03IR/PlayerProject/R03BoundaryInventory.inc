// Isolated boundary Player only, after the canary and before the final diagnostic.
// This second walk shares public visibility filtering with the diagnostic. It
// checks the projection independently of the diagnostic collector/serializer.
struct R03Inventory
{
    struct Row
    {
        std::string owner, namespaze, name;
        bool interpreter, constructed, staged;
    };
    std::vector<Row> rows;
    size_t remaining = 16 * 1024 * 1024; // Capture budget. Put also caps encoded bytes.

    static void Collect(Il2CppClass* klass, void* context)
    {
        auto& inventory = *static_cast<R03Inventory*>(context);
        const auto* owner = klass && klass->image ? klass->image->assembly : nullptr;
        if (!owner || !owner->image || !owner->aname.name || !klass->name) std::_Exit(97);
        const char* ns = klass->namespaze ? klass->namespaze : "";
        size_t cost = sizeof(Row) + std::strlen(owner->aname.name) + std::strlen(ns) + std::strlen(klass->name);
        if (cost > inventory.remaining) std::_Exit(98);
        inventory.remaining -= cost;
        // Own raw labels. Never resolve generic arguments or keep class pointers.
        inventory.rows.push_back({owner->aname.name, ns, klass->name, Interpreter(owner),
            klass->generic_class != nullptr, AssemblyShadowVisibility::ClassUsesStagedMetadata(klass)});
    }

    void Append(std::string& out)
    {
        uint64_t generation;
        {
            os::FastAutoLock lock(&g_MetadataLock);
            generation = AssemblyShadow::ActiveGeneration();
            il2cpp_class_for_each(Collect, this);
            if (rows.empty() || generation != AssemblyShadow::ActiveGeneration()) std::_Exit(99);
        }
        out += ",\"classInventory\":{\"generation\":" + std::to_string(generation) + ",\"rows\":[";
        for (const Row& row : rows)
        {
            if (&row != &rows.front()) out += ',';
            out += "[" + AssemblyShadowDiagnostics::Quote(row.owner) + "," +
                AssemblyShadowDiagnostics::Quote(row.namespaze) + "," + AssemblyShadowDiagnostics::Quote(row.name);
            out += row.interpreter ? ",true" : ",false";
            out += row.constructed ? ",true" : ",false";
            out += row.staged ? ",true]" : ",false]";
        }
        out += "]}";
    }
};
