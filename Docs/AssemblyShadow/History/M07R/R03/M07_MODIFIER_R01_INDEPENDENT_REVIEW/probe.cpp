// Supplemental source-host probes. The adapter and production extracts are
// materialized by challenge.py in a temporary directory for each build.
#include <cstdlib>
#include "hybridclr/metadata/AssemblyShadowBridge.h"
namespace hybridclr { namespace metadata {
struct BadImage;
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
static bool simulatedStaging = false;
bool AssemblyShadowBridge::IsStaging() { return simulatedStaging; }
#endif
}}
namespace il2cpp { namespace vm {
struct Exception
{
    static const char* GetBadImageFormatException(const char* message) { return message; }
    static void Raise(const char*);
};
}}
static const char* modifierName = "IsVolatile";
static const char* modifierSpace = "System.Runtime.CompilerServices";
#define main SubmittedHostMain
#define HYBRIDCLR_CALLOC std::calloc
#include "adapter.inc"
#undef main
#include "array.inc"
void il2cpp::vm::Exception::Raise(const char* message) { throw hybridclr::metadata::BadImage(message); }
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW && REVIEW_NEW
#include "metadata/Il2CppGenericInstHash.h"
#include "metadata/Il2CppGenericInstCompare.h"
#include "hybridclr/metadata/InterpreterMetadataIndexCodec.h"
#endif

static void Observe(const char* label, const Bytes& sig)
{
    InterpreterImage image;
    BlobReader reader(sig.data(), sig.size());
    Il2CppMethodDefinition def = {};
    std::vector<ParamDetail> params;
    image.ReadMethodDefSig(reader, nullptr, nullptr, def, params);
    Check(reader.IsEmpty() && params.size() == 1, "signature boundary");
    const auto ret = image.types.at(def.returnType);
    auto arg = image.types.at(params.at(0).paramDef.typeIndex);
    std::string key, reason;
    int code = -1;
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
    using namespace il2cpp::vm;
    static Il2CppClass owner = {};
    MethodInfo m = {};
    m.klass = &owner;
    m.name = "Keep";
    m.return_type = ret;
    m.parameters_count = 1;
    m.parameters = &arg;
    m.flags = 454;
    try { key = assembly_shadow_evolution::LogicalMethodKey(&m); code = 0; }
    catch (const ShadowTypeResolutionFailure& err)
    {
        code = static_cast<int>(err.error);
        reason = err.what();
    }
#endif
    std::cout << label << '|' << image.types.size() << '|' << ret->num_mods << '|'
              << arg->num_mods << '|' << code << '|' << key << '|' << reason << '\n';
}

static Bytes Mixed(unsigned count)
{
    Bytes b;
    for (unsigned i = 0; i < count; ++i)
        b.insert(b.end(), {static_cast<uint8_t>(32 - i%2),9});
    b.push_back(8);
    return b;
}

static void DecoderChecks()
{
    // Only a TypeRef #2 can resolve in the adapter. These longer optional
    // tokens must be consumed completely without calling the resolver.
    for (Bytes b : {Bytes{32,0x80,0x81,8}, Bytes{32,0xc0,0,0x40,1,8}})
    {
        auto t = Decode(b);
        Check(t->type == IL2CPP_TYPE_I4 && t->num_mods == 1 && !t->attrs, "optional token");
    }
    for (uint8_t m : {31,32})
        for (Bytes b : {Bytes{m}, Bytes{m,0x80}, Bytes{m,0xc0,0,0}, Bytes{m,0xff}})
        {
            try { Decode(b); throw std::runtime_error("malformed accepted"); }
            catch (const CompressedReadFailure&) {}
        }
    auto byref = Decode({31,9,16,8});
    Check(byref->byref && !byref->valuetype && byref->num_mods == 1, "modified byref");
    auto c = Decode({31,9,18,9});
    Check(c->type == IL2CPP_TYPE_CLASS && c->num_mods == 1, "class prefix");
    modifierSpace = "System.Runtime.InteropServices";
    for (auto item : {std::make_pair("InAttribute", PARAM_ATTRIBUTE_IN),
                      std::make_pair("OutAttribute", PARAM_ATTRIBUTE_OUT),
                      std::make_pair("OptionalAttribute", PARAM_ATTRIBUTE_OPTIONAL)})
    {
        modifierName = item.first;
        auto r = Decode({31,9,8});
        auto o = Decode({32,9,8});
        Check(r->attrs == item.second && r->num_mods == 1 && !o->attrs && o->num_mods == 1,
              "required versus optional attributes");
        auto clone = MetadataPool::ShallowCloneIl2CppType(r);
        clone->attrs = 1;
        Check(clone->num_mods == 1 && r->attrs == item.second, "clone");
    }
    modifierSpace = "System.Runtime.CompilerServices";
    modifierName = "IsVolatile";
    std::cout << "tokens=2 long optional,8 malformed; modified byref,class; attribute pairs=3\n";
}

#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW && REVIEW_NEW
static void PairChecks()
{
    for (unsigned a = 0; a <= 31; ++a)
        for (unsigned b = 0; b <= 31; ++b)
        {
            auto x = Decode(Mixed(a));
            auto y = Decode(Mixed(b));
            Il2CppType copy = *y;
            InterpreterImage image;
            Check(x->num_mods == a && y->num_mods == b && (x == y) == (a == b), "pool");
            Check(Il2CppTypeEqualityComparerShallow()(x,&copy) == (a==b) &&
                  Il2CppTypeFullEqualityComparer::AreEqual(x,&copy) == (a==b), "equal counts");
            Check(Il2CppTypeHashShallow()(y)==Il2CppTypeHashShallow()(&copy) &&
                  Il2CppTypeFullHash::Hash(y)==Il2CppTypeFullHash::Hash(&copy), "equal hash");
            auto first = image.AddIl2CppTypeCache(x);
            auto second = image.AddIl2CppTypeCache(y);
            Check((first == second)==(a==b) && image.AddIl2CppTypeCache(&copy)==second, "pair indices");
            Key(image.types[first],image.types[second],a || b);
        }
    simulatedStaging = true;
    for (uint8_t m : {31,32})
    {
        auto b = Mixed(31);
        b.back() = m; // Prefix 32 alone. Overflow precedes its token read.
        try { Decode(b); throw std::runtime_error("accepted 32nd prefix"); }
        catch (const StagedMetadataFailure& e)
        {
            Check(std::string(e.what())=="Image::ReadType too many custom modifiers", "staged detail");
        }
    }
    simulatedStaging = false;
    std::cout << "1024 ordered count pairs; staged overflow before either token read passed\n";
}

static void Nested()
{
    const auto i = Decode({8});
    const auto r = Decode({31,9,8});
    const auto o = Decode({32,9,8});
    Check(r == o, "same-count quotient");
    Key(i,r,true);
    Key(i,o,true);
    auto a = Decode({20,29,8,2,0,0});
    auto b = Decode({20,29,31,9,8,2,0,0});
    auto copy = Decode({20,29,31,9,8,2,0,0});
    Check(!Il2CppTypeFullEqualityComparer::AreEqual(a,b) &&
          Il2CppTypeFullEqualityComparer::AreEqual(b,copy) &&
          Il2CppTypeFullHash::Hash(b)==Il2CppTypeFullHash::Hash(copy), "ranked");
    Key(i,a,false);
    Key(i,b,true);
    Check(!Il2CppTypeEqualityComparerShallow()(b,copy), "fresh rank pointer");
    auto outer = Decode({31,9,15,8});
    auto inner = Decode({15,31,9,8});
    Check(outer != inner && outer->num_mods == 1 && inner->num_mods == 0, "placement");
    Key(i,outer,true);
    Key(i,inner,true);
    auto split = Mixed(31);
    split.pop_back();
    split.push_back(29);
    auto tail = Mixed(31);
    split.insert(split.end(),tail.begin(),tail.end());
    auto vector = Decode(split);
    Check(vector->num_mods == 31 && vector->data.type->num_mods == 31, "per-node");
    std::cout << "equal count REQD/OPT share and reject; ranked nested vector, pointer placement, 31+31 passed\n";
}

static void Tuples(bool reverse)
{
    using namespace il2cpp::metadata;
    auto p = Decode({29,8});
    auto m = Decode({29,31,9,8});
    Check(p != m && !p->data.type->num_mods && m->data.type->num_mods, "input distinction");
    Il2CppGenericInst plain = {}, mod = {};
    plain.type_argc = mod.type_argc = 1;
    plain.type_argv = &p;
    mod.type_argv = &m;
    Check(Il2CppGenericInstCompare()(&plain,&mod) &&
          Il2CppGenericInstHash()(&plain)==Il2CppGenericInstHash()(&mod), "VM tuple equality");
    std::unordered_set<const Il2CppGenericInst*,Il2CppGenericInstHash,Il2CppGenericInstCompare> set;
    const auto first = reverse ? &mod : &plain;
    const auto next = reverse ? &plain : &mod;
    set.insert(first);
    auto match = set.find(next);
    Check(match != set.end(), "query");
    auto retained = *match;
    Check(retained == first, "tuple reuse");
    Key(Decode({8}), retained->type_argv[0], reverse);
    std::cout << "tuple " << (reverse ? "modified-first" : "plain-first")
              << " second lookup retained mods=" << retained->type_argv[0]->data.type->num_mods << '\n';
}

static void Boundary(uint32_t offset, uint32_t limit, uint32_t floor, bool deny)
{
    using Codec = InterpreterMetadataIndexCodec;
    using Err = Codec::Error;
    Codec codec(1,limit);
    Codec::Reservation reservation;
    Check(codec.Reserve(1,1,reservation)==Err::None, "reserve");
    InterpreterImage image;
    auto encode = [&](uint32_t x) {
        int32_t token = 0;
        auto status = codec.Encode(reservation,offset+x,1,token);
        if (status == Err::QuotaExceeded)
        {
            auto grant = codec.GrantPages(reservation,1,1);
            if (grant == Err::PageLimit) throw grant;
            Check(grant == Err::None, "growth");
            status = codec.Encode(reservation,offset+x,1,token);
        }
        Codec::DecodedData back;
        Check(status == Err::None && codec.Decode(token,1,back)==Err::None &&
              back.rawIndex==offset+x, "round trip");
        return static_cast<uint32_t>(token);
    };
    auto add = [&](const Il2CppType* t) {
        return InterpreterTypeCacheInsertion::GetOrInsert(image.types,image.indices,t,encode);
    };
    auto first = add(Decode({8}));
    Check(first==add(Decode({8})), "plain hit");
    Codec::FootprintStats stats;
    try
    {
        auto second = add(Decode({31,9,8}));
        Check(!deny && second != first && image.types.size()==2, "success");
        uint32_t end = std::max(offset+2,floor);
        Check(codec.Finalize(reservation,1,end)==Err::None &&
              codec.GetFootprintStats(reservation,stats)==Err::None && stats.sealed &&
              stats.chargedPages==((end+4095)/4096), "final footprint");
        std::cout << "offset=" << offset << " lowEnd=" << end << " pages=" << stats.chargedPages << '\n';
    }
    catch (Err e)
    {
        Check(deny && e==Err::PageLimit && image.types.size()==1 && image.indices.size()==1 &&
              add(Decode({8}))==first, "no orphan");
        Check(codec.Abort(reservation)==Err::None &&
              codec.GetFootprintStats(reservation,stats)==Err::None && stats.chargedPages==1, "charge");
        std::cout << "offset=" << offset << " PageLimit entries=1 chargedAfterAbort=1\n";
    }
}
#endif

int main(int argc, char** argv)
{
    try
    {
        Check(argc==3, "signature pair");
        Observe("baseline",Read(argv[1]));
        Observe("target",Read(argv[2]));
        Observe("reverse",{32,1,31,9,8,8});
        Observe("optional",{32,1,8,32,9,8});
        DecoderChecks();
        std::cout << "mixed31=" << Decode(Mixed(31))->num_mods << '\n';
        try
        {
            auto t = Decode(Mixed(32));
            std::cout << "mixed32=" << t->num_mods << '\n';
        }
        catch (const BadImage& e) { std::cout << "mixed32=" << e.what() << '\n'; }
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW && REVIEW_NEW
        PairChecks();
        Nested();
        Tuples(false);
        Tuples(true);
        Boundary(4093,2,0,false);
        Boundary(4094,2,0,false);
        Boundary(4095,2,0,false);
        Boundary(4095,1,0,true);
        Boundary(4094,2,8192,false);
#endif
        return 0;
    }
    catch (const std::exception& e) { std::cerr << e.what() << '\n'; return 1; }
}
