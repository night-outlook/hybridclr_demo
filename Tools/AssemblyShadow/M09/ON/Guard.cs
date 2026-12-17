using Mono.Cecil;
using System;
using System.Linq;
class Guard
{
    static void Main(string[] args)
    {
        using (var a=AssemblyDefinition.ReadAssembly(args[0]))
        {
            var ordinary=a.MainModule.GetType("AssemblyShadow.Startup.Native").Methods.Single(x=>x.Name=="Ordinary");
            foreach (var ins in ordinary.Body.Instructions) Console.WriteLine(ins);
            var calls=ordinary.Body.Instructions.Select(x=>x.Operand).OfType<MethodReference>();
            var guard=calls.Single(x=>x.DeclaringType.Scope==a.MainModule && x.ReturnType.FullName=="System.Reflection.Assembly").Resolve();
            foreach (var ins in guard.Body.Instructions) Console.WriteLine(ins);
        }
    }
}
