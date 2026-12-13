// Source-body kernel with test-only type/metadata/formatter and linear-cache stand-ins.
#include <cassert>
#include <cstdint>
#include <deque>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
enum { IL2CPP_TYPE_I4=8, IL2CPP_TYPE_PTR=15, IL2CPP_TYPE_VALUETYPE=17, IL2CPP_TYPE_CLASS=18, IL2CPP_TYPE_VAR=19, IL2CPP_TYPE_ARRAY=20, IL2CPP_TYPE_GENERICINST=21, IL2CPP_TYPE_FNPTR=27, IL2CPP_TYPE_SZARRAY=29, IL2CPP_TYPE_MVAR=30 };
struct Il2CppType; struct Il2CppGenericClass;
struct Il2CppArrayType { const Il2CppType* etype; unsigned rank, numsizes, numlobounds; const int* sizes; const int* lobounds; };
struct Il2CppGenericInst { unsigned type_argc; const Il2CppType** type_argv; };
struct Il2CppGenericClass { const Il2CppType* type; struct { const Il2CppGenericInst* class_inst; const Il2CppGenericInst* method_inst; } context; };
struct Il2CppType { int type, byref=0, valuetype=0, num_mods=0, pinned=0, attrs=0; struct { const Il2CppType* type=nullptr; const void* typeHandle=nullptr; const Il2CppArrayType* array=nullptr; const Il2CppGenericClass* generic_class=nullptr; const void* genericParameterHandle=nullptr; } data; explicit Il2CppType(int k):type(k){} };
#define IL2CPP_NOT_IMPLEMENTED(x) throw runtime_error("not implemented")
#include "compare.inc"
struct Il2CppTypeEqualityComparer { static bool AreEqual(const Il2CppType* a,const Il2CppType* b){return ::Compare(a,b)==0;} };
struct Il2CppGenericInstCompare { bool operator()(const Il2CppGenericInst*,const Il2CppGenericInst*) const; static bool Compare(const Il2CppGenericInst*,const Il2CppGenericInst*); static bool AreEqual(const Il2CppGenericInst*,const Il2CppGenericInst*); };
struct Il2CppGenericClassCompare { bool operator()(const Il2CppGenericClass*,const Il2CppGenericClass*) const; static bool Compare(const Il2CppGenericClass*,const Il2CppGenericClass*); };
#include "tuple.inc"
#include "class.inc"
struct MethodInfo { bool is_generic; const void* genericContainerHandle; };
struct MetadataCache { static const MethodInfo* GetParameterDeclaringMethod(const void*){throw runtime_error("unexpected metadata");} struct Param { unsigned num; }; static Param GetGenericParameterInfo(const void*){throw runtime_error("unexpected metadata");} static unsigned GetGenericContainerCount(const void*){throw runtime_error("unexpected metadata");} };
enum class AssemblyShadowError { ReferenceResolutionFailed=13 };
struct ShadowTypeResolutionFailure : runtime_error { AssemblyShadowError code; ShadowTypeResolutionFailure(AssemblyShadowError c,const string& s):runtime_error(s),code(c){} };
struct AssemblyShadowTypeKey { static string Format(const Il2CppType* t){assert(!t->num_mods && !t->pinned);return t->type==IL2CPP_TYPE_I4?"Int32":"Test.List";} };
#include "shape.inc"
struct Cache {
  struct Tuple { const Il2CppType* arg; Il2CppGenericInst inst; explicit Tuple(const Il2CppType* a):arg(a),inst{1,&arg}{} };
  deque<Tuple> tupleStorage; deque<Il2CppGenericClass> classStorage; vector<const Il2CppGenericInst*> tuples; vector<const Il2CppGenericClass*> classes;
  const Il2CppGenericClass* intern(const Il2CppType* base,const Il2CppType* arg){Tuple probe(arg);const Il2CppGenericInst* t=nullptr;for(auto p:tuples)if(Il2CppGenericInstCompare{}(p,&probe.inst)){t=p;break;}
    if(!t){tupleStorage.emplace_back(arg);t=&tupleStorage.back().inst;tuples.push_back(t);}Il2CppGenericClass g{base,{t,nullptr}};
    for(auto p:classes)if(Il2CppGenericClassCompare{}(p,&g))return p;
    classStorage.push_back(g);classes.push_back(&classStorage.back());return classes.back();}
};
string key(const Il2CppGenericClass* g, MethodShapeSource s){Il2CppType t(IL2CPP_TYPE_GENERICINST);t.data.generic_class=g;try{return MethodTypeShape(&t,nullptr,0,s);}catch(const ShadowTypeResolutionFailure& e){assert(e.code==AssemblyShadowError::ReferenceResolutionFailed);return string("13:")+e.what();}}
int main(){Il2CppType base(IL2CPP_TYPE_CLASS),p(IL2CPP_TYPE_I4),d(IL2CPP_TYPE_I4);int tag=1;base.data.typeHandle=&tag;p.valuetype=d.valuetype=1;d.num_mods=1;Il2CppType pa(IL2CPP_TYPE_SZARRAY),da(IL2CPP_TYPE_SZARRAY);pa.data.type=&p;da.data.type=&d;
  using S=MethodShapeSource;int runs=0;for(int mode=0;mode<4;mode++)for(int first=0;first<2;first++)for(int seed=0;seed<(mode?2:1);seed++){
    Cache c;if(mode){c.intern(&base,seed?&da:&pa);if(mode==1)c.classes.clear();if(mode==2)c.tuples.clear();}
    const Il2CppGenericClass *x=nullptr,*y=nullptr;if(first){y=c.intern(&base,&da);x=c.intern(&base,&pa);}else{x=c.intern(&base,&pa);y=c.intern(&base,&da);}
    assert(x==y&&c.classes.size()==1&&c.tuples.size()==1);int retained=mode?seed:first;assert(x->context.class_inst->type_argv[0]->data.type->num_mods==retained);
    assert(key(x,S::Descriptor)==key(y,S::Descriptor));assert((key(x,S::Descriptor).find("13:")==0)==bool(retained));Cache clean;assert(key(x,S::PlainDefinition)==key(clean.intern(&base,&pa),S::PlainDefinition));assert(x->context.class_inst->type_argv[0]->data.type->num_mods==retained);runs++;
  }
  cout<<"exact-body modifier matrix "<<runs<<"/"<<runs<<"\n";
  int s5=5,s6=6;Il2CppArrayType a5{&p,1,1,0,&s5,nullptr},a6{&d,1,1,0,&s6,nullptr},a6p{&p,1,1,0,&s6,nullptr};Il2CppType t5(IL2CPP_TYPE_ARRAY),t6(IL2CPP_TYPE_ARRAY),t6p(IL2CPP_TYPE_ARRAY);t5.data.array=&a5;t6.data.array=&a6;t6p.data.array=&a6p;
  Cache c;auto seed=c.intern(&base,&t6);auto actual=c.intern(&base,&t5);assert(seed==actual);Cache clean,old;auto isolated=clean.intern(&base,&t5);auto old6=old.intern(&base,&t6p);
  auto bad=key(actual,S::PlainDefinition),good=key(isolated,S::PlainDefinition),previous=key(actual,S::Descriptor);assert(previous.find("13:")==0);assert(bad!=good&&bad==key(old6,S::PlainDefinition));cout<<"mixed bounds: previous="<<previous<<"\nborrowed="<<bad<<"\nisolated="<<good<<"\nequals-plain-size6=yes\n";
  Il2CppType pinned=p; pinned.pinned=1; Il2CppType pv=pa;pv.data.type=&pinned;Cache pin;pin.intern(&base,&pv);assert(key(pin.intern(&base,&pa),S::PlainDefinition).find("13:")==0);cout<<"nested pinned seed: conservative refusal\n";
}
