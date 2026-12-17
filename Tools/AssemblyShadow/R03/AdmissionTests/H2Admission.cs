using System;
using System.IO;
using System.Linq;
using dnlib.DotNet;
using HybridCLR.Editor.AssemblyShadow;
using HybridCLR.Editor.AssemblyShadow.Tests;

internal static class H2Admission
{
    static byte[] Variant(byte[] bytes, Action<TypeDef> change)
    {
        using (var module = ModuleDefMD.Load(bytes))
        using (var stream = new MemoryStream())
        {
            change(module.GetTypes().Single(t => t.Name == "Node"));
            module.Write(stream);
            return stream.ToArray();
        }
    }

    static void Check(string name, byte[] before, byte[] after, string expected)
    {
        File.WriteAllBytes(name + ".before.dll", before);
        File.WriteAllBytes(name + ".after.dll", after);
        string result;
        try
        {
            var report = NativeLayoutAdmissionValidator.Analyze(before, after);
            result = report.editorAccepted ? "accepted" :
                report.types.Single(t => t.decision == "Rejected").reasons.Single();
        }
        catch (ShadowBuildException error) { result = error.Code; }
        if (result != expected) throw new Exception(name + " returned " + result);
        Console.WriteLine(name + " " + result);
    }

    public static void Main()
    {
        byte[] plain = null;
        foreach (var id in R03EvolutionContractCases.CaseIds)
            R03EvolutionContractCases.Run(id, (file, data) => {
                if (id.StartsWith("L01-") && file == "baseline.dll") plain = data;
            });
        Console.WriteLine("Prior cases " + R03EvolutionContractCases.CaseIds.Length);
        var vararg = Variant(plain, t => t.Methods.Single(m => m.Name == "Keep").MethodSig.CallingConvention |= CallingConvention.VarArg);
        var mismatch = Variant(plain, t => t.Methods.Single(m => m.Name == "Keep").IsStatic = true);
        var generic = Variant(plain, t => {
            t.Name = "Node`1";
            t.GenericParameters.Add(new GenericParamUser(0, (GenericParamAttributes)0, "T"));
        });
        var sized = Variant(plain, t => {
            t.Name = "Node`1";
            t.GenericParameters.Add(new GenericParamUser(0, (GenericParamAttributes)0, "T"));
            t.ClassSize = 32;
        });
        Check("plain", plain, plain, "accepted");
        Check("toVararg", plain, vararg, "UnsupportedMethodConvention");
        Check("fromVararg", vararg, plain, "UnsupportedMethodConvention");
        Check("staticMismatch", plain, mismatch, "UnsupportedMethodConvention");
        Check("genericDefault", generic, generic, "accepted");
        Check("genericGrowth", generic, sized, "OpenGenericExplicitSize");
        Check("genericRemoval", sized, generic, "OpenGenericExplicitSize");
        Check("genericExplicit", sized, sized, "OpenGenericExplicitSize");
    }
}
