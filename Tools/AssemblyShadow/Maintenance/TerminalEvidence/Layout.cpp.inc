#include "AssemblyShadowAllocationProof.h"
#include "AssemblyShadowObservationMemo.h"
using namespace il2cpp::vm::assembly_shadow_r02;
struct Il2CppClass;
using Cert = AllocationCertificate<Il2CppClass>;
extern "C" size_t fixedAdmission(){return sizeof(AllocationProofCache<Il2CppClass>);}
extern "C" size_t fixedCounterpart(){return sizeof(AdmissionCache<Il2CppClass*>);}
extern "C" size_t certificate(){return AdmissionCache<Cert>::EntryBytes();}
extern "C" size_t dependency(){return sizeof(Cert::Dependency);}
extern "C" size_t counterpart(){return AdmissionCache<Il2CppClass*>::EntryBytes();}
extern "C" size_t storage(){return ObservationCounters::RetainedBytes();}
extern "C" size_t memo(){return ObservationMemo::TlsBytesPerThread();}
extern "C" size_t capacity(){return ObservationCounters::kThreadCapacity;}
