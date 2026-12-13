// GM-IR-01. All types come through the production decoder. Clearing the
// single-threaded sets does not retire any descriptor or invalidate a row.
static const char* unproven = "ShadowMethodSignatureUnsupported UnprovenTypeShape";
static const char* absent = "ShadowMethodNotFound";

static void SetImageToken(Il2CppImage& image, uint32_t id)
{
    int32_t token = 0;
    Check(Runtime::Encode(id, 0, token) == Runtime::Error::None, "image token");
    image.token = token;
}

static void ResetSets()
{
    s_GenericInstSet.clear();
    s_GenericClassSet.clear();
}

static Bytes Ranked(const Bytes& shape, uint8_t modifier = 0, unsigned nesting = 0)
{
    Bytes t = {0x15, 0x12, 5, 1};
    if (nesting == 1) t.insert(t.end(), {0x15, 0x12, 5, 1});
    if (nesting == 2) t.push_back(0x1d);
    if (nesting == 3) t.push_back(0x0f);
    t.push_back(0x14);
    if (modifier) t.insert(t.end(), {modifier, 9});
    t.push_back(8);
    t.insert(t.end(), shape.begin(), shape.end());
    return t;
}

static Bytes Definition(const Bytes& type, unsigned position = 1)
{
    Bytes bytes = {0x20, 2};
    for (unsigned i = 0; i < 3; ++i)
        if (i == position) bytes.insert(bytes.end(), type.begin(), type.end());
        else bytes.push_back(8);
    return bytes;
}

static const Il2CppType* Seed(const Bytes& type)
{
    BlobReader reader(type.data(), type.size());
    const auto* t = Image().ReadType(reader, nullptr, nullptr);
    Check(reader.IsEmpty(), "trailing seed bytes");
    return t;
}

static void MixedBounds(InterpreterImage& image, Il2CppClass& owner, const std::string& mode, bool historical)
{
    // The pair always has equal rank and element, and distinct shape fields.
    const std::pair<Bytes, Bytes> shapes[] = {
        {{1, 1, 5, 0}, {1, 1, 6, 0}},             // review counterexample
        {{1, 0, 0}, {1, 1, 5, 0}},                // lost/polluted size count
        {{1, 0, 0}, {1, 0, 1, 0}},                // missing vs explicit lower bound 0
        {{1, 0, 1, 127}, {1, 0, 1, 2}},           // -1 vs +1
        {{2, 2, 5, 7, 2, 0, 0}, {2, 2, 5, 8, 2, 0, 0}},
        {{2, 2, 5, 7, 2, 0, 0}, {2, 2, 5, 7, 2, 0, 127}},
    };
    Il2CppClass oldOwner = {};
    oldOwner.image = &aot;
    unsigned checked = 0, refusals = 0;
    for (auto& pair : shapes)
    for (bool reverse : {false, true})
    for (unsigned nesting = 0; nesting < 4; ++nesting)
    for (unsigned position = 0; position < 3; ++position)
    {
        const auto& a = reverse ? pair.second : pair.first;
        const auto& b = reverse ? pair.first : pair.second;
        const Bytes plain = Ranked(a, 0, nesting);
        const Bytes different = Ranked(b, 0, nesting);
        Row clean, wrong;
        ResetSets();
        clean.Read(image, owner, 0, Definition(plain, position));
        ResetSets();
        wrong.Read(image, owner, 1, Definition(different, position));
        clean.method.klass = wrong.method.klass = &oldOwner;
        const auto expected = Key(clean.method), other = Key(wrong.method);
        Check(expected != other, "clean shapes merged");
        if (&pair == shapes && !reverse)
        {
            Check(expected.find(":rank=1:sizes=1:5:bounds=0") != std::string::npos &&
                  other.find(":rank=1:sizes=1:6:bounds=0") != std::string::npos, "size control");
        }
        for (uint8_t mod : {0x1f, 0x20, 0})
        for (bool differentFirst : {true, false})
        for (bool seedB : {false, true})
        {
            const bool preseed = mode != "empty";
            if (!preseed && seedB) continue;
            ResetSets();
            const auto competing = Ranked(b, mod, nesting);
            if (preseed)
            {
                Seed(seedB ? competing : plain);
                if (mode == "class") s_GenericInstSet.clear();
                if (mode == "tuple") s_GenericClassSet.clear();
            }
            Row rows[2];
            for (unsigned i = 0; i < 2; ++i)
            {
                const unsigned which = differentFirst ^ i;
                rows[which].Read(image, owner, i + 2, Definition(which ? competing : plain, position));
            }
            const bool retainedB = preseed ? seedB : differentFirst;
            const auto* t = position ? rows[0].args.at(position - 1) : rows[0].result;
            const auto* u = position ? rows[1].args.at(position - 1) : rows[1].result;
            Check(t == u && s_GenericClassSet.size() == (nesting == 1 ? 2 : 1) &&
                  s_GenericInstSet.size() == s_GenericClassSet.size(), "expected a shared type");
            Check(Count(t) == unsigned(retainedB && mod != 0), "mixed seed lost modifier");
            if (historical)
            {
                if (position != 1) continue;
                Check(retainedB && mod == 0x1f && Key(rows[0].method) == other, "N2/V2 wrong-key control");
                Remap(wrong.method, rows[0].method);
                Remap(clean.method, rows[0].method, absent);
                std::cout << "N2/V2 reproduced size-5 -> size-6 mapping and size-5 miss" << std::endl;
                return;
            }
            const auto& candidate = rows[0].method;
            if (retainedB)
            {
                Check(Key(candidate, unproven).empty(), "accepted inherited shape");
                Remap(wrong.method, candidate, unproven);
                Remap(clean.method, candidate, unproven);
                ++refusals;
            }
            else
            {
                Check(Key(candidate) == expected, "uncontaminated key changed");
                Remap(clean.method, candidate);
                Remap(wrong.method, candidate, absent);
            }
            if (mod)
            {
                Key(rows[1].method, modified);
                Remap(wrong.method, rows[1].method, modified);
            }
            else if (retainedB) Check(Key(rows[1].method) == other, "second clean shape");
            else Key(rows[1].method, unproven);
            // Same explicit bounds, only the modifier differs. This must work
            // even if the descriptor carrying the modifier was retained.
            Row same;
            same.Read(image, owner, 3, Definition(retainedB ? different : plain, position));
            Check(Key(same.method) == (retainedB ? other : expected), "same bounds refused");
            Remap(retainedB ? wrong.method : clean.method, same.method);
            ++checked;
        }
    }
    Check(checked == (mode == "empty" ? 864u : 1728u) && refusals * 2 == checked, "matrix coverage");
    std::cout << mode << " mixed shapes=" << checked << " refused=" << refusals << std::endl;
}

static void ErasedShapes(InterpreterImage& image, Il2CppClass& owner)
{
    // FNPTR normalizes to native I. A decorated seed can retain valuetype=0.
    ResetSets();
    const auto* seed = Seed({0x15, 0x12, 5, 1, 0x20, 9, 0x1b, 0, 0, 8});
    const auto* native = seed->data.generic_class->context.class_inst->type_argv[0];
    Check(native->type == IL2CPP_TYPE_I && !native->valuetype && native->num_mods, "FNPTR seed");
    Row plain;
    plain.Read(image, owner, 0, Definition({0x15, 0x12, 5, 1, 0x18}));
    Check(plain.args[0] == seed || plain.args[0]->data.generic_class == seed->data.generic_class, "native alias");
    Key(plain.method, unproven);
    ResetSets();
    Row clean;
    clean.Read(image, owner, 1, Definition({0x15, 0x12, 5, 1, 0x18}));
    Key(clean.method);

    ResetSets();
    Seed({0x15, 0x12, 5, 1, 0x45, 8});
    Row pinned;
    pinned.Read(image, owner, 2, Definition({0x15, 0x12, 5, 1, 8}));
    Key(pinned.method, unproven);

    // An early loss in the same signature must survive a later exact hit.
    ResetSets();
    const auto a = Ranked({1, 1, 5, 0}), b = Ranked({1, 1, 6, 0});
    Bytes oneMethod = {0x20, 2};
    for (const auto* part : {&a, &b, &a})
        oneMethod.insert(oneMethod.end(), part->begin(), part->end());
    Row competing;
    competing.Read(image, owner, 3, oneMethod);
    Check(competing.result == competing.args[0] && competing.result == competing.args[1],
          "expected a single retained class across return and parameters");
    Key(competing.method, unproven);

    // The legacy array decoder narrows counts and infers signed width.
    // Preserve its loading behavior while refusing a lossy logical key.
    const Bytes invalid[] = {
        {0x81, 1, 0, 0}, {1, 0x81, 0, 0}, {1, 0, 0x81, 0},
        {1, 2, 5, 6, 0}, {1, 0, 2, 0, 2}, {0, 0, 0},
        {1, 0, 1, 0x80, 1}, {1, 0, 1, 0xc0, 0, 0, 1}
    };
    for (auto& shape : invalid)
    {
        ResetSets();
        Row row;
        row.Read(image, owner, 3, Definition(Ranked(shape)));
        Key(row.method, unproven);
        Bytes direct = {0x14, 8};
        direct.insert(direct.end(), shape.begin(), shape.end());
        Row directRow;
        directRow.Read(image, owner, 3, Definition(direct));
        Key(directRow.method, unproven);
    }
    ResetSets();
    Row wide;
    wide.Read(image, owner, 3, Definition(Ranked({1, 0, 1, 0xbf, 0x7f})));
    Check(Key(wide.method).find(":bounds=1:-65") != std::string::npos, "valid two-byte bound");
}

static void CrossImage()
{
    std::vector<Runtime::Reservation> reservations;
    Check(Runtime::ReserveImages(2, reservations) == Runtime::Error::None, "reserve two images");
    InterpreterImage images[2];
    Il2CppImage physicals[2] = {};
    Il2CppClass owners[2] = {};
    const MethodInfo* slots[2][2] = {};
    uint32_t ids[2] = {};
    Row rows[2], compatible;
    ResetSets();
    for (unsigned i = 0; i < 2; ++i)
    {
        auto& image = images[i];
        Runtime::ScopedConstruction scope(reservations[i], &image);
        ids[i] = image._index = reservations[i].imageId;
        image._il2cppImage = &physicals[i];
        SetImageToken(physicals[i], ids[i]);
        image.Initialize(4);
        image._typesDefines.resize(2);
        auto& type = image._typesDefines[1];
        auto& owner = owners[i];
        owner.methods = slots[i];
        owner.image = &physicals[i];
        type.token = owner.token = 0x02000002;
        owner.typeMetadataHandle = reinterpret_cast<Il2CppMetadataTypeHandle>(&type);
        owner.method_count = type.method_count = 2;
        Check(Runtime::Encode(ids[i], 2, type.methodStart) == Runtime::Error::None, "nonzero method start");
        rows[i].Read(image, owner, 2, Definition(i ? Ranked({1, 1, 5, 0}) : Ranked({1, 1, 6, 0}, 31)), 2);
        if (i) compatible.Read(image, owner, 3, Definition(Ranked({1, 1, 6, 0})), 2);
        Check(Runtime::Finalize(ids[i], 8) == Runtime::Error::None, "finalize image");
    }
    Check(ids[0] != ids[1] && Runtime::PublishBatch(ids, 2) == Runtime::Error::None, "publish image indices");
    Check(rows[0].args[0] == rows[1].args[0] ||
          rows[0].args[0]->data.generic_class == rows[1].args[0]->data.generic_class, "cross-image sharing");
    Check(Count(rows[1].args[0]) == 1, "cross-image modifier seed");
    Key(rows[0].method, modified);
    Key(rows[1].method, unproven);
    Key(compatible.method);
    auto start = images[1]._typesDefines[1].methodStart;
    images[1]._typesDefines[1].methodStart = images[0]._typesDefines[1].methodStart;
    Key(compatible.method, missing);
    images[1]._typesDefines[1].methodStart = start;
    Key(compatible.method);
}
