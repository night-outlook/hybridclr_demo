using System;
using System.Linq;
using Mono.Cecil;

class Inspect
{
    static void Main(string[] files)
    {
        foreach (string path in files)
        using (var image = AssemblyDefinition.ReadAssembly(path))
        {
            var module = image.MainModule;
            var entry = module.Types.Single(t=>t.Name=="<Module>").Methods.SingleOrDefault(m=>m.Name==".cctor");
            Console.WriteLine(string.Join("\t",path,image.Name.Name,module.Mvid.ToString(),
                string.Join(",",module.AssemblyReferences.Select(r=>r.Name)),entry==null?"none":
                string.Join(" ",entry.Body.Instructions.Select(i=>i.ToString()))));
        }
    }
}
