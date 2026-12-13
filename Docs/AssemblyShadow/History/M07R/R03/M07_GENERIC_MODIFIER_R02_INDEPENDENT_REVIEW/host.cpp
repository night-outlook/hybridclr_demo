// Independent reduced source-body host. ABI, allocation, routing and locks
// are substitutes; decoder, pool, comparers, key, row getter and search bodies
// are normalized extracts from the named Git objects. No Unity runtime.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>
using byte=uint8_t; using Bytes=std::vector<byte>;
#define HYBRIDCLR_UNITY_2021_OR_NEW 1
#define HYBRIDCLR_UNITY_2019 0
#define IL2CPP_ASSERT(x) do { if(!(x)) throw std::runtime_error("assert: " #x); } while(0)
#define IL2CPP_NOT_IMPLEMENTED(x) throw std::runtime_error("not implemented")
#define TEMP_FORMAT(name,fmt,...) char name[256]; std::snprintf(name,sizeof(name),fmt,__VA_ARGS__)
#define SET_IL2CPPTYPE_VALUE_TYPE(t,v) (t).valuetype=(v)
#define COPY_IL2CPPTYPE_VALUE_TYPE_FLAG(t,v) (t).valuetype=(v).valuetype
static void Check(bool c,const char* msg){if(!c)throw std::runtime_error(msg);}
[[noreturn]] static void RaiseExecutionEngineException(const char*s){throw std::runtime_error(s);}
[[noreturn]] static void RaiseBadImageException(const char*s){throw std::runtime_error(s);}
[[noreturn]] static void RaiseNotSupportedException(const char*s){throw std::runtime_error(s);}
static uint16_t GetU2LittleEndian(const byte*){throw std::runtime_error("unused");}
static int32_t GetI4LittleEndian(const byte*){throw std::runtime_error("unused");}
static int64_t GetI8LittleEndian(const byte*){throw std::runtime_error("unused");}
static void* MetadataMalloc(size_t n){static std::vector<std::unique_ptr<void,decltype(&std::free)>> a; a.emplace_back(std::calloc(1,n),std::free);return a.back().get();}
#define HYBRIDCLR_CALLOC(n,s) MetadataMalloc((n)*(s))
template<class T> static T* MetadataMallocT(){return static_cast<T*>(MetadataMalloc(sizeof(T)));}
enum Il2CppTypeEnum : uint8_t { IL2CPP_TYPE_VOID=1,IL2CPP_TYPE_BOOLEAN=2,IL2CPP_TYPE_CHAR=3,IL2CPP_TYPE_I1=4,IL2CPP_TYPE_U1=5,IL2CPP_TYPE_I2=6,IL2CPP_TYPE_U2=7,IL2CPP_TYPE_I4=8,IL2CPP_TYPE_U4=9,IL2CPP_TYPE_I8=10,IL2CPP_TYPE_U8=11,IL2CPP_TYPE_R4=12,IL2CPP_TYPE_R8=13,IL2CPP_TYPE_STRING=14,IL2CPP_TYPE_PTR=15,IL2CPP_TYPE_BYREF=16,IL2CPP_TYPE_VALUETYPE=17,IL2CPP_TYPE_CLASS=18,IL2CPP_TYPE_VAR=19,IL2CPP_TYPE_ARRAY=20,IL2CPP_TYPE_GENERICINST=21,IL2CPP_TYPE_TYPEDBYREF=22,IL2CPP_TYPE_I=24,IL2CPP_TYPE_U=25,IL2CPP_TYPE_FNPTR=27,IL2CPP_TYPE_OBJECT=28,IL2CPP_TYPE_SZARRAY=29,IL2CPP_TYPE_MVAR=30,IL2CPP_TYPE_CMOD_REQD=31,IL2CPP_TYPE_CMOD_OPT=32,IL2CPP_TYPE_INTERNAL=33,IL2CPP_TYPE_MODIFIER=64,IL2CPP_TYPE_SENTINEL=65,IL2CPP_TYPE_PINNED=69};
enum {PARAM_ATTRIBUTE_IN=1,PARAM_ATTRIBUTE_OUT=2,PARAM_ATTRIBUTE_OPTIONAL=16,METHOD_ATTRIBUTE_STATIC=16};
struct Il2CppType; struct Il2CppGenericClass; struct Il2CppArrayType{const Il2CppType* etype; uint8_t rank,numsizes,numlobounds; int* sizes; int* lobounds;};
struct Il2CppGenericInst{uint32_t type_argc; const Il2CppType** type_argv;};
struct Il2CppGenericContext{const Il2CppGenericInst* class_inst;const Il2CppGenericInst* method_inst;};
struct Il2CppGenericClass{const Il2CppType* type; Il2CppGenericContext context;};
struct Il2CppType{union {const Il2CppType* type;const void* typeHandle;const Il2CppArrayType* array;Il2CppGenericClass* generic_class;const void* genericParameterHandle;uint32_t __genericParameterIndex;void* dummy;}data;unsigned attrs:16;Il2CppTypeEnum type:8;unsigned num_mods:5;unsigned byref:1;unsigned pinned:1;unsigned valuetype:1;};
struct Il2CppGenericContainer{bool is_method;unsigned type_argc;};
using Il2CppMetadataGenericContainerHandle=const void*;using Il2CppMetadataMethodDefinitionHandle=const void*;using Il2CppMetadataTypeHandle=const void*;
struct Il2CppImage{unsigned token;}; struct MethodInfo;
struct Il2CppTypeDefinition{uint32_t token,nameIndex,namespaceIndex;int byvalTypeIndex,methodStart;uint16_t method_count;};
struct Il2CppMethodDefinition{uint32_t token;int declaringType,returnType,genericContainerIndex;uint16_t parameterCount;};
struct Il2CppClass{Il2CppImage* image;uint32_t token;Il2CppGenericClass* generic_class;unsigned rank;Il2CppMetadataTypeHandle typeMetadataHandle;const MethodInfo** methods;uint16_t method_count;Il2CppClass* declaringType;Il2CppMetadataGenericContainerHandle genericContainerHandle;};
struct MethodInfo{Il2CppClass* klass;const char* name;const Il2CppType* return_type;const Il2CppType** parameters;uint32_t token;uint16_t flags,iflags;uint8_t parameters_count;bool is_inflated,is_generic;Il2CppMetadataMethodDefinitionHandle methodMetadataHandle;Il2CppMetadataGenericContainerHandle genericContainerHandle;};
struct Il2CppMetadataMethodInfo{Il2CppMetadataMethodDefinitionHandle handle;};
static Il2CppTypeDefinition bases[3]={{0,1,2,0,0,0},{0,1,2,1,0,0},{0,1,2,2,0,0}};
static Il2CppType basetypes[3]={};
static void InitBases(){for(unsigned i=0;i<3;++i){basetypes[i].type=IL2CPP_TYPE_CLASS;basetypes[i].data.typeHandle=&bases[i];}basetypes[2].type=IL2CPP_TYPE_VALUETYPE;basetypes[2].valuetype=1;}
namespace il2cpp {namespace utils {struct HashUtils{static size_t Combine(size_t a,size_t b){return a*486187739+b;}};}namespace os{struct FastAutoLock{explicit FastAutoLock(int*){}};}namespace vm {
struct GlobalMetadata{static const Il2CppType* GetIl2CppTypeFromIndex(int i){Check(i>=0&&i<3,"base index");return &basetypes[i];}static const char* GetStringFromIndex(int i){return i==1?"IsVolatile":"System.Runtime.CompilerServices";} static const void* GetGenericParameterFromIndex(Il2CppMetadataGenericContainerHandle c,uint32_t i){return reinterpret_cast<const void*>(reinterpret_cast<uintptr_t>(c)+i+1);}};
struct MetadataCache{static const Il2CppGenericInst* GetGenericInst(const Il2CppType* const*,uint32_t); static const MethodInfo* GetParameterDeclaringMethod(const void*){throw std::runtime_error("not tested");} struct Param{unsigned num;};static Param GetGenericParameterInfo(const void*){throw std::runtime_error("not tested");}static unsigned GetGenericContainerCount(const void*){throw std::runtime_error("not tested");}static const void* GetGenericParameterFromIndex(const void*,unsigned){throw std::runtime_error("not tested");}static int16_t GetGenericConstraintCount(const void*){throw std::runtime_error("not tested");}static unsigned GetGenericParameterFlags(const void*){throw std::runtime_error("not tested");}static const Il2CppType* GetGenericParameterConstraintFromIndex(const void*,int){throw std::runtime_error("not tested");}static Il2CppMetadataMethodInfo GetMethodInfo(const Il2CppClass*,int);static const MethodInfo* GetMethodInfoFromMethodHandle(Il2CppMetadataMethodDefinitionHandle);};
}namespace metadata{using utils::HashUtils;
#include "compare.inc"
struct Il2CppTypeEqualityComparer{static bool AreEqual(const Il2CppType*a,const Il2CppType*b){return Compare(a,b)==0;}};
struct Il2CppGenericInstCompare{bool operator()(const Il2CppGenericInst*,const Il2CppGenericInst*)const;static bool Compare(const Il2CppGenericInst*,const Il2CppGenericInst*);static bool AreEqual(const Il2CppGenericInst*,const Il2CppGenericInst*);};
struct Il2CppGenericClassCompare{bool operator()(const Il2CppGenericClass*,const Il2CppGenericClass*)const;static bool Compare(const Il2CppGenericClass*,const Il2CppGenericClass*);};
#include "tuplecmp.inc"
#include "classcmp.inc"
struct Il2CppTypeHash{size_t operator()(const Il2CppType*)const;static size_t Hash(const Il2CppType*);};
struct Il2CppGenericInstHash{size_t operator()(const Il2CppGenericInst*)const;static size_t Hash(const Il2CppGenericInst*);};
struct Il2CppGenericContextHash{size_t operator()(const Il2CppGenericContext*)const;static size_t Hash(const Il2CppGenericContext*);};
struct Il2CppGenericClassHash{size_t operator()(const Il2CppGenericClass*)const;static size_t Hash(const Il2CppGenericClass*);};
#include "typehash.inc"
#include "insthash.inc"
#include "contexthash.inc"
#include "classhash.inc"
struct GenericMetadata{static Il2CppGenericClass* GetGenericClass(const Il2CppType*,const Il2CppGenericInst*);};
}}
using namespace il2cpp::metadata;using il2cpp::os::FastAutoLock;
static int g_MetadataLock,s_GenericClassMutex;
static struct {unsigned generic_instance_count,generic_class_count;} il2cpp_runtime_stats;
static Il2CppGenericClass* MetadataAllocGenericClass(){return MetadataMallocT<Il2CppGenericClass>();}
static std::unordered_set<const Il2CppGenericInst*,Il2CppGenericInstHash,Il2CppGenericInstCompare> s_GenericInstSet;
using Il2CppGenericClassSet=std::unordered_set<Il2CppGenericClass*,Il2CppGenericClassHash,Il2CppGenericClassCompare>;
static Il2CppGenericClassSet s_GenericClassSet;
#include "tuple.inc"
namespace il2cpp{namespace metadata{
#include "class.inc"
}}
namespace hybridclr{namespace metadata{
#include "bounds.inc"
#include "reader.inc"
template<class T,class H,class E>using Il2CppHashSet=std::unordered_set<T,H,E>;
struct MetadataPool{static void Initialize();static const Il2CppType* GetPooledIl2CppType(const Il2CppType&);static Il2CppType* ShallowCloneIl2CppType(const Il2CppType*);static const Il2CppArrayType* GetPooledIl2CppArrayType(const Il2CppType*,uint32_t);};
#include "pool.inc"
#include "shallow.inc"
struct MethodRefSig{uint32_t flags,genericParamCount;const Il2CppType* returnType;std::vector<const Il2CppType*> params;};enum class SigType{GENERIC=16,VARARG=5};enum class MethodSigFlags{GENERIC=16};
static unsigned DecodeTypeDefOrRefOrSpecCodedIndexTableType(unsigned i){return i&3;}static unsigned DecodeTypeDefOrRefOrSpecCodedIndexRowIndex(unsigned i){return i>>2;}
struct Image{using C=const Il2CppGenericContainer*;const Il2CppType* ReadArrayType(BlobReader&,C,C);const Il2CppGenericClass* ReadGenericClass(BlobReader&,C,C);const Il2CppType* ReadType(BlobReader&,C,C);void ReadMethodRefSig(BlobReader&,MethodRefSig&);const Il2CppType* ReadTypeFromToken(C,C,unsigned tag,unsigned row){Check((tag==1||tag==2)&&row>=1&&row<=3,"token substitute");return &basetypes[row-1];}};
#include "decode.inc"
#include "reference.inc"
struct ParamDetail{unsigned parameterIndex;struct{int nameIndex,typeIndex;}paramDef;};
enum class TableType{METHOD=6,TYPEDEF=2};static TableType DecodeTokenTableType(uint32_t t){return TableType(t>>24);}static uint32_t DecodeTokenRowIndex(uint32_t t){return t&0xffffff;}
// Synthetic coordinate codec only, not the actual page allocator/runtime.
struct InterpreterMetadataIndexRuntime{enum class Error{None,Invalid};struct Codec{struct DecodedData{uint32_t imageId;int rawIndex;};};static Error Decode(int x,Codec::DecodedData& out){if(x<0x10000)return Error::Invalid;out={uint32_t(x)>>16,x&65535};return Error::None;}};
static int Encode(unsigned id,unsigned raw){return (id<<16)|raw;}
static unsigned DecodeMetadataIndex(int x){return x&65535;}
struct InterpreterImage:Image{std::vector<const Il2CppType*> types;std::unordered_map<const Il2CppType*,int,Il2CppTypeHashShallow,Il2CppTypeEqualityComparerShallow> indices;int AddIl2CppTypeCache(const Il2CppType* t){auto it=indices.find(t);if(it!=indices.end())return it->second;int x=types.size();types.push_back(t);indices.emplace(t,x);return x;}int EncodeWithIndex(unsigned x){return Encode(_index,x);}Il2CppGenericContainer* GetGenericContainerByRawIndex(unsigned){throw std::runtime_error("unused generic container");}
unsigned _index;Il2CppImage* _il2cppImage;std::vector<Il2CppMethodDefinition> _methodDefines;std::vector<Il2CppTypeDefinition> _typesDefines;
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
std::vector<BlobReader::SignatureKind> _methodSignatures;
#include "definition.inc"
#endif
void ReadMethodDefSig(BlobReader&,C,C,Il2CppMethodDefinition&,std::vector<ParamDetail>&);
};
#include "signature.inc"
static std::unordered_map<const Il2CppImage*,InterpreterImage*> images;
static bool IsInterpreterImage(const Il2CppImage* i){return i->token!=0;}
struct MetadataModule{static InterpreterImage* GetImage(const MethodInfo* m){auto i=images.find(m->klass->image);return i==images.end()?nullptr:i->second;}};
}}
using namespace hybridclr::metadata;
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
namespace il2cpp{namespace vm{
enum class AssemblyShadowError{ReferenceResolutionFailed=13};struct ShadowTypeResolutionFailure:std::runtime_error{AssemblyShadowError error;ShadowTypeResolutionFailure(AssemblyShadowError e,const std::string& s):std::runtime_error(s),error(e){}};
struct AssemblyShadowTypeKey{static AssemblyShadowTypeKey Make(const Il2CppClass*){return {};}std::string ToString()const{return "Test.Node";}static std::string Format(const Il2CppType*t){Check(!t->num_mods&&!t->pinned,"formatter decorated");if(t->type==IL2CPP_TYPE_CLASS||t->type==IL2CPP_TYPE_VALUETYPE){auto i=static_cast<const Il2CppTypeDefinition*>(t->data.typeHandle)-bases;Check(i>=0&&i<3,"format base");return "Test.Type"+std::to_string(i);}return "primitive"+std::to_string(t->type);}};
namespace assembly_shadow_evolution{
#include "key.inc"
#include "provider.inc"
}
#include "fail.inc"
#include "search.inc"
}}
using namespace il2cpp::vm;using namespace il2cpp::vm::assembly_shadow_evolution;
static std::unordered_map<const void*,const MethodInfo*> methods;
Il2CppMetadataMethodInfo il2cpp::vm::MetadataCache::GetMethodInfo(const Il2CppClass* c,int i){Check(c->methods[i]!=nullptr,"empty search slot");return {c->methods[i]->methodMetadataHandle};}
const MethodInfo* il2cpp::vm::MetadataCache::GetMethodInfoFromMethodHandle(Il2CppMetadataMethodDefinitionHandle h){return methods.at(h);}
static const char* unproven="ShadowMethodSignatureUnsupported UnprovenTypeShape";
static const char* modified="ShadowMethodSignatureUnsupported CustomModifierOrPinned";
static const char* missing="ShadowInvalidMethodSignature MissingDefinitionSignature";
static const char* absent="ShadowMethodNotFound";
static std::string Key(const MethodInfo&m,const char* error=nullptr){try{auto k=LogicalMethodKey(&m);Check(!error,"unexpected key success");return k;}catch(const ShadowTypeResolutionFailure&e){if(!error||static_cast<int>(e.error)!=13||e.what()!=std::string(error))throw;return {};}}
static void Remap(const MethodInfo&old,const MethodInfo& target,const char*error=nullptr){auto k=Key(old);try{auto r=FindMethodDefinition(&old,target.klass);Check(!error&&r==&target,"unexpected definition match");}catch(const ShadowTypeResolutionFailure&e){std::string expected=error?error:"";if(expected==absent)expected+=" "+k;if(!error||static_cast<int>(e.error)!=13||expected!=e.what())throw;}}
#endif
struct Fixture{InterpreterImage image;Il2CppImage physical={};Il2CppClass owner={};const MethodInfo* slots[4]={};MethodInfo unrelated={};Il2CppMethodDefinition unrelatedDef={};Fixture(unsigned id){image._index=id;image._il2cppImage=&physical;physical.token=id;images[&physical]=&image;image._methodDefines.resize(6);image._typesDefines.resize(2);
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
image._methodSignatures.assign(6,BlobReader::SignatureKind::Missing);
#endif
owner.image=&physical;owner.token=0x02000002;auto& type=image._typesDefines[1];type.token=owner.token;type.methodStart=Encode(id,2);type.method_count=owner.method_count=4;owner.typeMetadataHandle=&type;owner.methods=slots;unrelated.name="Other";unrelated.klass=&owner;unrelated.methodMetadataHandle=&unrelatedDef;
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
methods[&unrelatedDef]=&unrelated;
#endif
for(auto& p:slots)p=&unrelated;}
~Fixture(){images.erase(&physical);}
};
struct Row{const Il2CppType* result;std::vector<const Il2CppType*> args;MethodInfo method={};void Read(Fixture&f,unsigned i,const Bytes&bytes){auto& image=f.image;auto& def=image._methodDefines.at(i+2);def.token=0x06000003+i;def.declaringType=Encode(image._index,1);BlobReader reader(bytes.data(),bytes.size());std::vector<ParamDetail> params;image.ReadMethodDefSig(reader,nullptr,nullptr,def,params);Check(reader.IsEmpty(),"trailing bytes");result=image.types.at(def.returnType);for(auto& p:params)args.push_back(image.types.at(p.paramDef.typeIndex));def.parameterCount=args.size();
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
image._methodSignatures[i+2]=reader.GetSignatureKind();
#endif
method.klass=&f.owner;method.name="Keep";method.return_type=result;method.parameters=args.data();method.parameters_count=args.size();method.methodMetadataHandle=&def;method.token=def.token;f.slots[i]=&method;
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
methods[&def]=&method;
#endif
}const Il2CppType* at(unsigned p)const{return p?args.at(p-1):result;}};
static void reset(){s_GenericInstSet.clear();s_GenericClassSet.clear();}
static const Il2CppType* seed(const Bytes&t){BlobReader reader(t.data(),t.size());auto r=Image().ReadType(reader,nullptr,nullptr);Check(reader.IsEmpty(),"seed trailing");return r;}
static Bytes ranked(const Bytes&s,unsigned mod=0,unsigned nesting=0){Bytes t={0x15,0x12,5,1};if(nesting==1)t.insert(t.end(),{0x15,0x12,5,1});if(nesting==2)t.push_back(0x1d);if(nesting==3)t.push_back(0x0f);t.push_back(0x14);if(mod){t.push_back(mod);t.push_back(9);}t.push_back(8);t.insert(t.end(),s.begin(),s.end());return t;}
static Bytes sig(const Bytes&t,unsigned pos=1){Bytes r={32,2};for(unsigned p=0;p<3;p++){if(p==pos)r.insert(r.end(),t.begin(),t.end());else r.push_back(8);}return r;}
static unsigned mods(const Il2CppType*t){switch(t->type){case IL2CPP_TYPE_GENERICINST:return mods(t->data.generic_class->context.class_inst->type_argv[0]);case IL2CPP_TYPE_SZARRAY:case IL2CPP_TYPE_PTR:return mods(t->data.type);case IL2CPP_TYPE_ARRAY:return mods(t->data.array->etype);default:return t->num_mods;}}
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
static Il2CppImage aot={};static Il2CppClass oldOwner={};
static void unrelated_except(Fixture&f,const Row&r){for(auto& p:f.slots)if(p!=&r.method)p=&f.unrelated;}
static void original(bool historical){Fixture f(1);reset();Row c5,c6,decor,actual;c5.Read(f,0,sig(ranked({1,1,5,0})));reset();c6.Read(f,1,sig(ranked({1,1,6,0})));c5.method.klass=c6.method.klass=&oldOwner;reset();decor.Read(f,2,sig(ranked({1,1,6,0},31)));actual.Read(f,3,sig(ranked({1,1,5,0})));Check(actual.at(1)->data.generic_class==decor.at(1)->data.generic_class,"collision not observed");unrelated_except(f,actual);if(historical){Check(Key(actual.method)==Key(c6.method),"historical wrong key not reproduced");Remap(c6.method,actual.method);Remap(c5.method,actual.method,absent);std::cout<<"N2/V2 false match and missed match reproduced\n";}else{Key(actual.method,unproven);Remap(c6.method,actual.method,unproven);Remap(c5.method,actual.method,unproven);std::cout<<"N3/V3 both remaps refused code 13 UnprovenTypeShape\n";}}
static void matrix(){const std::pair<Bytes,Bytes> shapes[]={{{1,1,5,0},{1,1,6,0}},{{1,0,0},{1,1,5,0}},{{1,0,0},{1,0,1,0}},{{1,0,1,127},{1,0,1,2}},{{2,2,5,7,2,0,0},{2,2,5,8,2,0,0}},{{2,2,5,7,2,0,0},{2,2,5,7,2,0,127}}};unsigned total=0;for(unsigned mode=0;mode<4;mode++){unsigned n=0,refused=0;for(auto pair:shapes)for(bool reverse:{false,true})for(unsigned nesting=0;nesting<4;nesting++)for(unsigned pos=0;pos<3;pos++){Bytes a=reverse?pair.second:pair.first,b=reverse?pair.first:pair.second;Bytes A=ranked(a,0,nesting),B=ranked(b,0,nesting);Fixture clean(1);reset();Row ca,cb;ca.Read(clean,0,sig(A,pos));reset();cb.Read(clean,1,sig(B,pos));ca.method.klass=cb.method.klass=&oldOwner;auto ka=Key(ca.method),kb=Key(cb.method);Check(ka!=kb,"clean oracle equal");for(unsigned mod:{0u,31u,32u})for(bool first:{false,true})for(unsigned s=0;s<(mode?2:1);s++){Fixture f(2);reset();Bytes competing=ranked(b,mod,nesting);if(mode){seed(s?competing:A);if(mode==1)s_GenericClassSet.clear();if(mode==2)s_GenericInstSet.clear();}Row rows[2];for(unsigned i=0;i<2;i++){unsigned j=unsigned(first)^i;rows[j].Read(f,i,sig(j?competing:A,pos));}bool kept=mode?s:first;auto* t=rows[0].at(pos);auto* u=rows[1].at(pos);Check(t->data.generic_class==u->data.generic_class,"shared class missing");Check(s_GenericClassSet.size()==(nesting==1?2:1)&&s_GenericClassSet.size()==s_GenericInstSet.size(),"identity split");Check(mods(t)==unsigned(kept&&mod!=0),"modifier retention");unrelated_except(f,rows[0]);if(kept){Key(rows[0].method,unproven);Remap(ca.method,rows[0].method,unproven);Remap(cb.method,rows[0].method,unproven);refused++;}else{Check(Key(rows[0].method)==ka,"plain key drift");Remap(ca.method,rows[0].method);Remap(cb.method,rows[0].method,absent);} // restore row 1's physical slot for separate key/search
unsigned j=first?0:1;f.slots[j]=&rows[1].method;unrelated_except(f,rows[1]);if(mod){Key(rows[1].method,modified);Remap(cb.method,rows[1].method,modified);}else if(kept){Check(Key(rows[1].method)==kb,"second plain key drift");Remap(cb.method,rows[1].method);}else Key(rows[1].method,unproven);
Row same;same.Read(f,3,sig(kept?B:A,pos));unrelated_except(f,same);Check(Key(same.method)==(kept?kb:ka),"same bounds refused");Remap(kept?cb.method:ca.method,same.method);n++;}}
Check(n==(mode?1728:864)&&refused*2==n,"coverage");total+=n;std::cout<<"cache "<<mode<<" mixed="<<n<<" refused="<<refused<<"\n";}Check(total==6048,"total");}
// Independently decode the ECMA signed payload according to its actual width.
// Exhaust every one- and two-byte payload and sample four-byte sign boundaries.
static void signed_width_sweep(){
 Fixture f(5);unsigned tested=0,refused=0,accepted=0;
 auto one=[&](unsigned width,uint32_t payload){Bytes tail;unsigned bits=width==1?7:width==2?14:29;
  if(width==1)tail={static_cast<byte>(payload)};else if(width==2)tail={static_cast<byte>(0x80|(payload>>8)),static_cast<byte>(payload)};else tail={static_cast<byte>(0xc0|(payload>>24)),static_cast<byte>(payload>>16),static_cast<byte>(payload>>8),static_cast<byte>(payload)};
  int64_t expected=int64_t(payload>>1)-((payload&1)?(int64_t(1)<<(bits-1)):0);
  Bytes t={20,8,1,0,1};t.insert(t.end(),tail.begin(),tail.end());Row r;r.Read(f,0,sig(t));
  int64_t actual=r.args[0]->data.array->lobounds[0];
  if(actual!=expected || (expected<0 && ((width==2&&expected>=-64)||(width==4&&expected>=-8192)))){Key(r.method,unproven);refused++;}else{auto k=Key(r.method);Check(k.find(":bounds=1:"+std::to_string(expected))!=std::string::npos,"signed oracle mismatch");accepted++;}tested++;
 };
 for(uint32_t i=0;i<128;i++)one(1,i);for(uint32_t i=0;i<16384;i++)one(2,i);
 // Sample both signs around every legacy sign-extension branch and the four-byte endpoints.
 for(uint32_t mid:{0u,128u,16384u,0x1fffff80u,0x1fffffffu}){uint32_t lo=mid>8?mid-8:0,hi=std::min(0x1fffffffu,mid+8);for(uint32_t i=lo;i<=hi;i++)one(4,i);}
 Check(tested==accepted+refused,"signed counts");std::cout<<"signed width sweep "<<tested<<" accepted="<<accepted<<" refused="<<refused<<"\n";
}
static void negatives(){Fixture f(3);reset();seed({21,18,5,1,32,9,27,0,0,8});Row r;r.Read(f,0,sig({21,18,5,1,24}));Key(r.method,unproven);reset();Row native;native.Read(f,0,sig({21,18,5,1,24}));Key(native.method);reset();seed({21,18,5,1,69,8});Row pin;pin.Read(f,1,sig({21,18,5,1,8}));Key(pin.method,unproven);reset();Bytes s={32,2};for(auto t:{ranked({1,1,5,0}),ranked({1,1,6,0}),ranked({1,1,5,0})})s.insert(s.end(),t.begin(),t.end());Row repeated;repeated.Read(f,2,s);Key(repeated.method,unproven);
const Bytes invalid[]={ {0x81,1,0,0},{1,0x81,0,0},{1,0,0x81,0},{1,2,5,6,0},{1,0,2,0,2},{0,0,0},{1,0,1,0x80,1},{1,0,1,0xc0,0,0,1}};for(auto shape:invalid)for(bool g:{false,true}){reset();Bytes t=g?ranked(shape):Bytes{20,8};if(!g)t.insert(t.end(),shape.begin(),shape.end());Row x;x.Read(f,3,sig(t));Key(x.method,unproven);}reset();Row wide;wide.Read(f,3,sig(ranked({1,0,1,0xbf,0x7f})));Check(Key(wide.method).find(":bounds=1:-65")!=std::string::npos,"wide negative");
// More than one generic argument, with loss in the second position.
reset();Bytes two={21,18,5,2,8,20,8,1,1,6,0};seed(two);two.back()=0;two[two.size()-2]=5;Row second;second.Read(f,2,sig(two));Key(second.method,unproven);
// Recheck physical row with two distinct synthetic encoded coordinates.
reset();Fixture other(4);Row seedrow,target,compatible;seedrow.Read(f,0,sig(ranked({1,1,6,0},31)));target.Read(other,0,sig(ranked({1,1,5,0})));compatible.Read(other,1,sig(ranked({1,1,6,0})));Key(seedrow.method,modified);Key(target.method,unproven);Key(compatible.method);MethodInfo copy=compatible.method;Key(copy,missing);auto start=other.image._typesDefines[1].methodStart;other.image._typesDefines[1].methodStart=f.image._typesDefines[1].methodStart;Key(compatible.method,missing);other.image._typesDefines[1].methodStart=start;auto handle=compatible.method.methodMetadataHandle;compatible.method.methodMetadataHandle=seedrow.method.methodMetadataHandle;Key(compatible.method,missing);compatible.method.methodMetadataHandle=handle;Key(compatible.method);std::cout<<"malformed bounds, FNPTR/pin, repeated positions, second arg, cross-image getter and copies passed\n";}
#endif
int main(int argc,char**argv){InitBases();
#if HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
oldOwner.image=&aot;std::string mode=argc>1?argv[1]:"new";original(mode=="old");if(mode!="old"){matrix();negatives();signed_width_sweep();}
#else
Fixture f(1);reset();Row a,b;bool decoratedFirst=argc<2||std::string(argv[1])=="decorated";a.Read(f,0,sig(decoratedFirst?ranked({1,1,6,0},31):ranked({1,1,5,0})));b.Read(f,1,sig(decoratedFirst?ranked({1,1,5,0}):ranked({1,1,6,0},31)));Check(a.at(1)->data.generic_class==b.at(1)->data.generic_class,"OFF split");std::cout<<"OFF legacy sharing "<<mods(b.at(1))<<"\n";
#endif
}
