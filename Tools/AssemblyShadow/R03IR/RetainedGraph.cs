using System;
using System.IO;
using System.Linq;
using dnlib.DotNet;
using HybridCLR.Editor.AssemblyShadow;

// Recompute identity with the production semantic hasher. No Unity acquisition
// calls or managed execution of fixture code are needed for these checks.
internal static class RetainedGraph
{
    static AssemblyDescriptor Describe(string path)
    {
        var bytes = File.ReadAllBytes(path);
        using (var module = ModuleDefMD.Load(bytes))
            return new AssemblyDescriptor {
                name = module.Assembly.Name, mvid = module.Mvid.ToString(),
                sha256 = ShadowHash.Bytes(bytes), semanticHash = AssemblySemanticHasher.Compute(module).semanticHash,
                references = module.GetAssemblyRefs().Select(r => r.Name.String).ToArray(),
                classification = AssemblyClassification.Runtime, isShadowCapable = true, capabilityDeclared = true
            };
    }

    static int Main(string[] args)
    {
        int count = int.Parse(args[1]);
        if (count < 1 || args.Length != 2 + 2 * count) throw new ArgumentException();
        var before = args.Skip(2).Take(count).Select(Describe).ToArray();
        var after = args.Skip(2 + count).Select(Describe).ToArray();
        var roots = AssemblyReferenceGraph.DetectChangedRoots(before, after);
        if (args[0].StartsWith("P", StringComparison.Ordinal))
        {
            // Mirror R03CompletionBuild, keeping the semantic-only comparison visible.
            Console.WriteLine("semanticRoots\t" + string.Join(",", roots));
            string[] requested;
            switch (args[0])
            {
                case "P03": requested = after.Select(d => d.name).ToArray(); break;
                case "P02": requested = new[] { "AssemblyA.Implementation.Extensibility" }; break;
                case "P01": case "P04": case "P05":
                    requested = new[] { "AssemblyA.Implementation.Internal" }; break;
                default: throw new ArgumentException();
            }
            roots = AssemblyReferenceGraph.DetectChangedRoots(before, after, requested);
        }
        if (args[0] == "ordinary" || args[0] == "ordinary-flag")
        {
            var consumer = after.Single(d => d.name == "A");
            consumer.classification = AssemblyClassification.NormalHotUpdate;
            consumer.isShadowCapable = args[0] == "ordinary-flag";
            roots = new[] { "B" };
        }
        if (args[0] == "removed")
        {
            if (!before.Single(d => d.name == "A").references.Contains("B") ||
                after.Single(d => d.name == "A").references.Contains("B")) throw new InvalidDataException();
            roots = new[] { "B" };
        }
        foreach (var d in before) Console.WriteLine("before\t" + d.name + "\t" + d.semanticHash);
        foreach (var d in after) Console.WriteLine("after\t" + d.name + "\t" + d.semanticHash);
        Console.WriteLine("roots\t" + string.Join(",", roots));
        var graph = new AssemblyReferenceGraph(after, null, new AssemblyReferenceGraph(before).Edges);
        try
        {
            var closure = graph.ReverseClosure(roots);
            Console.WriteLine("closure\t" + string.Join(",", closure));
            Console.WriteLine("order\t" + string.Join(",", graph.LoadOrder(closure)));
        }
        catch (ShadowBuildException e)
        {
            Console.WriteLine("rejection\t" + e.Code);
        }
        return 0;
    }
}
