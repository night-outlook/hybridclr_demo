using System;
using System.IO;
using System.Linq;
using dnlib.DotNet;

// Only the signature header or ClassLayout size changes in the negative pairs.
internal static class H2Fixture
{
    public static void Main(string[] args)
    {
        using (var module = ModuleDefMD.Load(args[0]))
        {
            var value = new TypeRefUser(module, "System", "ValueType", module.CorLibTypes.AssemblyRef);
            foreach (var name in new[] { "Payload", "Cell`1" })
            {
                var type = new TypeDefUser("R03", name, value) {
                    Attributes = TypeAttributes.Public | TypeAttributes.SequentialLayout |
                                 TypeAttributes.Sealed | TypeAttributes.BeforeFieldInit
                };
                module.Types.Add(type);
                type.Fields.Add(new FieldDefUser("number", new FieldSig(module.CorLibTypes.Int32), FieldAttributes.Public));
                if (name == "Cell`1")
                {
                    type.GenericParameters.Add(new GenericParamUser(0, (GenericParamAttributes)0, "T"));
                    if (args[2] == "size") type.ClassSize = 32;
                }
            }
            if (args[2] == "vararg")
                module.GetTypes().Single(t => t.Name == "Node").Methods.Single(m => m.Name == "Keep")
                    .MethodSig.CallingConvention |= CallingConvention.VarArg;
            module.Write(args[1]);
        }
    }
}
