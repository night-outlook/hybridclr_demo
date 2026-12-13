// Source-host companion to ModifierCacheHost.cpp. Only the staging switch,
// ordinary VM exception and the original adapter dependencies are substitutes.
#include <algorithm>
#include "hybridclr/metadata/AssemblyShadowBridge.h"
#include "hybridclr/metadata/InterpreterMetadataIndexRuntime.h"

static bool staging = false;
namespace il2cpp { namespace vm {
struct Exception
{
    struct FormatError { const char* detail; };
    static FormatError GetBadImageFormatException(const char* detail);
    static void Raise(FormatError error);
};
}}

#define main ModifierCacheMain
#include "adapter.inc"
#undef main

il2cpp::vm::Exception::FormatError il2cpp::vm::Exception::GetBadImageFormatException(const char* detail)
{
    Check(!staging, "managed exception requested during staging");
    return {detail};
}
void il2cpp::vm::Exception::Raise(FormatError error) { throw BadImage(error.detail); }

#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
namespace hybridclr { namespace metadata {
bool AssemblyShadowBridge::IsStaging() { return staging; }
InterpreterImage* AssemblyShadowBridge::GetPrivateImage(uint32_t) { Unexpected(); }
bool AssemblyShadowBridge::IsPublicImage(uint32_t, InterpreterImage*) { Unexpected(); }
}}

static void Overflow(const Bytes& signature, size_t stop)
{
    InterpreterImage image;
    BlobReader reader(signature.data(), signature.size());
    Il2CppMethodDefinition method = {};
    std::vector<ParamDetail> parameters;
    const std::string detail = "Image::ReadType too many custom modifiers";
    try
    {
        image.ReadMethodDefSig(reader, nullptr, nullptr, method, parameters);
        throw std::runtime_error("accepted modifier 32");
    }
    catch (const StagedMetadataFailure& e)
    {
        Check(staging && e.what() == detail, "wrong staged error");
    }
    catch (const BadImage& e)
    {
        Check(!staging && e.what() == detail, "wrong ordinary error");
    }
    Check(reader.GetReadPosition() == stop, "read token 32 before overflow");
    Check(parameters.empty() && image.indices.size() == 1 && image.types.size() == 1 &&
          image.types.at(method.returnType) == Decode({8}), "overflow leaked a parameter");
}
#endif

static void Signatures(const Bytes& baseline, const Bytes& target)
{
    Keep(baseline, 0);
    Keep(target, HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW);
    // The target has seeded the shared pool with one modified Int32.
    Bytes maximum = {32, 1, 8};
    for (int i = 0; i < 31; ++i)
        maximum.insert(maximum.end(), {static_cast<uint8_t>(31 + i % 2), 9});
    maximum.push_back(8);
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
    Keep(maximum, 31);
#else
    Check(Decode(Bytes(maximum.begin() + 3, maximum.end())) == Decode({31, 9, 8}),
          "OFF pooled count changed");
    Keep(maximum, 0);
#endif
    for (uint8_t prefix : {31, 32})
    {
        Bytes overflow = maximum;
        overflow.back() = prefix;
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
        // Both a missing token and a valid token must fail at the prefix.
        Overflow(overflow, maximum.size());
        overflow.insert(overflow.end(), {9, 8});
        Overflow(overflow, maximum.size());
#else
        overflow.insert(overflow.end(), {9, 8});
        Check(Decode(Bytes(overflow.begin() + 3, overflow.end())) == Decode({8}),
              "OFF five-bit wrap changed");
        Keep(overflow, 0);
#endif
    }
}

using Runtime = InterpreterMetadataIndexRuntime;
using Codec = Runtime::Codec;
using Error = Runtime::Error;

static void Ledger(uint32_t images, uint32_t charged, uint32_t mapped)
{
    Codec::Stats stats;
    Check(Runtime::GetStats(stats) == Error::None && stats.reservationCount == images &&
          stats.reservedPages == charged && stats.nextPageSlot == charged &&
          stats.mappedPages == mapped, "unexpected process credits");
}

static void ExhaustCredits()
{
    // One image already owns one credit. Charge the remainder as a synthetic
    // low range without allocating metadata or mapping any of those pages.
    std::vector<Runtime::Reservation> other;
    Check(Runtime::ReserveImages(1, other) == Error::None, "reserve other image");
    InterpreterImage image;
    Runtime::ScopedConstruction scope(other.at(0), &image);
    const uint64_t end = uint64_t(Codec::kMaxChargedPages - 1) * Codec::kPageSize;
    Check(Runtime::Finalize(other[0].imageId, end) == Error::None, "charge remaining credits");
    Ledger(2, Codec::kMaxChargedPages, 1);
    Check(Runtime::Abort(other[0]) == Error::None, "abort other image");
    Ledger(2, Codec::kMaxChargedPages, 1);
}

static void Boundary(uint32_t end, uint32_t floor, bool sparse, bool deny,
                     uint32_t expectedPages, uint32_t expectedMapped)
{
    static_assert(Codec::kPageSize == 4096, "page boundary changed");
    std::vector<Runtime::Reservation> reservations;
    Check(Runtime::ReserveImages(1, reservations) == Error::None, "reserve image");
    const uint32_t id = reservations.at(0).imageId;
    InterpreterImage image;
    Runtime::ScopedConstruction scope(reservations[0], &image);
    Ledger(1, 1, 0);
    auto encode = [&](uint32_t raw) {
        int32_t token = 0;
        Error status = Runtime::Encode(id, raw, token);
        if (status != Error::None) throw status;
        Codec::DecodedData data;
        Check(Runtime::Decode(token, data) == Error::None && data.imageId == id &&
              data.rawIndex == raw, "encoded index did not round trip");
        return static_cast<uint32_t>(token);
    };
    auto add = [&](const Il2CppType* type) {
        return InterpreterTypeCacheInsertion::GetOrInsert(image.types, image.indices, type, encode);
    };
    // Distinct synthetic attributes fill real pool, map and vector entries.
    // The last two inputs are the plain return and modified parameter.
    const auto plain = Decode({8});
    const auto modified = Decode({31, 9, 8});
    Check(plain != modified && !plain->num_mods && modified->num_mods == 1,
          "page test requires distinct pooled inputs in both profiles");
    for (uint32_t i = 1; i <= end - 2; ++i)
    {
        Il2CppType filler = *plain;
        filler.attrs = i;
        add(MetadataPool::GetPooledIl2CppType(filler));
    }
    const auto first = add(plain);
    Check(image.types.size() == end - 1 && add(plain) == first, "plain insertion or hit");
    Ledger(1, 1, 1);
    Codec::FootprintStats footprint;
    if (deny)
    {
        ExhaustCredits();
        for (int attempt = 0; attempt < 2; ++attempt)
        {
            try { add(modified); throw std::runtime_error("growth was allowed"); }
            catch (Error e) { Check(e == Error::PageLimit, "wrong growth refusal"); }
            Check(image.indices.size() == 4096 && image.types.size() == 4096 &&
                  image.types.back() == plain && !image.indices.count(modified) &&
                  add(plain) == first, "denial changed the cache");
        }
        Check(Runtime::Finalize(id, end) == Error::PageLimit, "seal exceeded budget");
        Check(Runtime::GetFootprint(id, footprint) == Error::None && !footprint.sealed &&
              !footprint.requiredPages && !footprint.lowEnd, "failed seal committed");
    }
    else
    {
        const auto second = add(modified);
        Il2CppType copy = *modified;
        Check((second != first) == HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW && add(&copy) == second,
              "unexpected alias or duplicate");
        const uint32_t size = HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW ? end : end - 1;
        Check(image.types.size() == size && image.indices.size() == size, "wrong cache sizes");
        const uint32_t lowEnd = std::max(size, floor);
        if (sparse) encode(lowEnd); // page base exactly outside [0, lowEnd)
        Check(Runtime::Finalize(id, lowEnd) == Error::None, "seal failed");
        Check(Runtime::GetFootprint(id, footprint) == Error::None && footprint.sealed &&
              footprint.lowEnd == lowEnd && footprint.requiredPages == expectedPages,
              "incorrect final footprint");
    }
    Check(footprint.chargedPages == expectedPages && footprint.mappedPages == expectedMapped,
          "wrong image credits");
    Check(Runtime::Abort(reservations[0]) == Error::None, "abort image");
    Codec::DecodedData data;
    Check(Runtime::Decode(static_cast<int32_t>(first), data) == Error::InvalidState,
          "aborted token still valid");
    Check(Runtime::GetFootprint(id, footprint) == Error::None &&
          footprint.chargedPages == expectedPages, "aborted image refunded");
    Ledger(deny ? 2 : 1, deny ? Codec::kMaxChargedPages : expectedPages, expectedMapped);
    if (deny)
        Check(Runtime::ReserveImages(1, reservations) == Error::PageLimit, "reused aborted credit");
}

int main(int argc, char** argv)
{
    try
    {
        Check(argc == 4, "expected scenario and signatures");
        const std::string scenario = argv[1];
        staging = scenario == "staged";
        if (scenario == "ordinary" || staging) Signatures(Read(argv[2]), Read(argv[3]));
        else if (scenario == "4095") Boundary(4095, 0, false, false, 1, 1);
        else if (scenario == "4096") Boundary(4096, 0, false, false, 1, 1);
        else if (scenario == "4097")
        {
            const uint32_t pages = HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW ? 2 : 1;
            Boundary(4097, 0, false, false, pages, pages);
        }
        else if (scenario == "floor") Boundary(4096, 8192, false, false, 2, 1);
        else if (scenario == "sparse") Boundary(4096, 8192, true, false, 3, 2);
        else if (scenario == "denied") Boundary(4097, 0, false, true, 1, 1);
        else Unexpected();
        return 0;
    }
    catch (Error e) { std::cerr << "index runtime error " << static_cast<int>(e) << '\n'; }
    catch (const std::exception& e) { std::cerr << e.what() << '\n'; }
    return 1;
}
