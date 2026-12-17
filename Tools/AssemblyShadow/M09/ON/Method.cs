using System;
using System.Linq;
using HybridCLR.AssemblyShadow.CodeGen;
using dnlib.DotNet;
class Method {
 static void Main(string[] args) {
 foreach (var path in args)
 using(var module=ModuleDefMD.Load(path)) {
 var m=module.GetTypes().Single(x=>x.FullName=="AssemblyShadow.Startup.Native").Methods.Single(x=>x.Name=="Ordinary");
 var ops=m.Body.Instructions;
 Console.WriteLine(ReflectionBindingFingerprint.Compute(m)+" "+ops.IndexOf(ops.Single(x=>x.Operand is IMethod && ((IMethod)x.Operand).Name=="Load"))+" "+path);
 }
 }
}
