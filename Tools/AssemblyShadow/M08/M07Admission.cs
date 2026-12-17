using System;
using System.IO;
using System.Linq;
using HybridCLR.Editor.AssemblyShadow;
using UnityEditor;
using UnityEngine;

namespace AssemblyShadowDemo.Editor
{
    // Copy beside M07Build in an isolated export. Keep the original cumulative defines.
    public static class M07Admission
    {
        public static void CheckPlanMutation()
        {
            string root = Path.GetFullPath("Library/M08PlanProbe");
            var target = EditorUserBuildSettings.activeBuildTarget;
            var arch = AssemblyShadowSettings.Instance.architecture;
            var plan = ShadowGenerationPlan.ReadAndVerify(root, target, arch);
            string unexpected = Path.Combine(root, "Snapshot", ShadowLinkedPlayerEvidence.DirectoryName);
            if (Directory.Exists(unexpected)) throw new InvalidOperationException(unexpected);
            Directory.CreateDirectory(unexpected);
            try
            {
                ExpectUnexpected(plan.VerifyUnchanged);
                ExpectUnexpected(() => ShadowGenerationPlan.ReadAndVerify(root, target, arch));
            }
            finally { Directory.Delete(unexpected); }
            plan.VerifyUnchanged();
            Debug.Log("Plan mutation rejected by instance and independent open");
        }

        static void ExpectUnexpected(Action verify)
        {
            try { verify(); }
            catch (ShadowBuildException e) when (e.Code == "UnexpectedLinkedEvidence") { return; }
            throw new InvalidOperationException("Accepted forbidden linked directory");
        }

        public static void PrepareWithoutSymbols() { WithoutSymbols(ShadowDelivery.Prepare); }
        public static void ReopenWithoutSymbols() { WithoutSymbols(ShadowDelivery.Reopen); }

        static void WithoutSymbols(Action action)
        {
            var settings = AssemblyShadowSettings.Instance;
            bool prior = settings.includePdbInDevelopmentPatch;
            try { settings.includePdbInDevelopmentPatch = false; action(); }
            finally { settings.includePdbInDevelopmentPatch = prior; }
        }

        public static void RejectPrepare() { Reject(false); }
        public static void RejectReopen() { Reject(true); }

        // Only mutate APFS copies made by the isolated harness. The unmodified
        // candidate was prepared by another Editor before the Reopen probes.
        static void Reject(bool reopen)
        {
            var settings = AssemblyShadowSettings.Instance;
            string prior = settings.patchOutputRoot;
            string baseline = Path.GetFullPath("Library/H3Probe/Baseline");
            string patches = Path.GetFullPath("Library/H3Probe/Patches");
            string root = Path.Combine(patches, "StandaloneOSX");
            string resources = Path.Combine(root, "P05/ResourceTarget/Bundles");
            string fixedImage = Directory.GetFiles(Path.Combine(baseline, "PlayerInputs/ReflectionBindings/Images"), "*.dll.bytes").Single();
            string ready = Path.Combine(root, "Development/P05");
            string candidate = Path.Combine(root, "Candidates/P05");
            if (AssemblyShadowBuildCommands.Argument("-shadowPatchId", "") != "P05" ||
                AssemblyShadowBuildCommands.Argument("-shadowBaselineManifest", "") != Path.Combine(baseline, "baseline-manifest.json") ||
                Directory.Exists(candidate) != reopen || Directory.Exists(ready))
                throw new InvalidOperationException("Requires isolated P05 copies");
            string phase = reopen ? "Reopen" : "Prepare";
            string record = Path.GetFullPath("Library/H3Probe/" + phase + ".tsv");
            if (File.Exists(record)) throw new IOException(record);
            try
            {
                settings.patchOutputRoot = patches;
                void Probe(string label, string path, string code, Func<byte[], byte[]> mutate)
                {
                    byte[] original = File.ReadAllBytes(path);
                    byte[] changed = mutate((byte[])original.Clone());
                    if (changed != null && changed.SequenceEqual(original)) throw new InvalidOperationException(label);
                    try
                    {
                        if (changed == null) File.Delete(path);
                        else File.WriteAllBytes(path, changed);
                        try
                        {
                            if (reopen) ShadowDelivery.Reopen();
                            else ShadowDelivery.Prepare();
                            throw new InvalidOperationException("Unexpected publication " + label);
                        }
                        catch (ShadowBuildException e) when (e.Code == code)
                        {
                            if (Directory.Exists(ready) || Directory.Exists(candidate) != reopen ||
                                Directory.GetFiles(root, "development-ready.json", SearchOption.AllDirectories).Length != 0)
                                throw new InvalidOperationException("Unexpected receipt " + label);
                            string row = string.Join("\t", phase, label, e.Code, ShadowHash.Bytes(original),
                                changed == null ? "absent" : ShadowHash.Bytes(changed),
                                changed == null ? "0" : changed.Length.ToString(), "no-ready",
                                string.Join(",", Directory.GetFileSystemEntries(root).Select(Path.GetFileName).OrderBy(x => x)));
                            File.AppendAllText(record, row + "\n");
                            Debug.Log("H3 rejected " + row + " " + e.Message);
                        }
                    }
                    finally
                    {
                        File.WriteAllBytes(path, original);
                        if (!original.SequenceEqual(File.ReadAllBytes(path))) throw new IOException(path);
                    }
                }
                byte[] Flip(byte[] x) { x[x.Length - 1] ^= 1; return x; }
                Probe("ordinary-larger", fixedImage, "DeliveryFixedOrdinary", x => x.Concat(new byte[1]).ToArray());
                Probe("ordinary-same-size", fixedImage, "DeliveryFixedOrdinary", Flip);
                Probe("ordinary-missing", fixedImage, "DeliveryOrdinaryMissing", x => null);
                Probe("capacity", fixedImage, "DeliveryOrdinaryCapacity", x => File.ReadAllBytes("Library/H3Probe/AssemblyShadowBaseline.HotUpdate.dll"));
                Probe("provider", Path.Combine(baseline, "PlayerInputs/LinkedPlayer/Assemblies/mscorlib.dll"),
                    "LinkedFileHashMismatch", x => null);
                Probe("inventory", Path.Combine(baseline, "Inventory/MethodBridge.cpp"), "GenerationOutputMutation", Flip);
                Probe("native", Path.Combine(baseline, "Native/GameAssembly.dylib"), "WorkflowBridgeLink", Flip);
                string bundle = Path.Combine(resources, "scriptable-object.bundle");
                Probe("missing", bundle, "DeliveryResourceBinding", x => null);
                Probe("mixed", bundle, "DeliveryResourceBinding", x => File.ReadAllBytes(Path.Combine(resources, "mixed-assets.bundle")));
                Probe("same-size", bundle, "DeliveryResourceBinding", Flip);
                if (reopen)
                {
                    Probe("missing-metadata", Path.Combine(candidate, "Content/Metadata/mscorlib.dll.bytes"), "DeliveryCandidate", x => null);
                    Probe("missing-closure", Path.Combine(candidate, "Content/DLLs/AssemblyA.Implementation.Internal.dll"), "DeliveryCandidate", x => null);
                    Probe("candidate", Path.Combine(candidate, "Content/Bundles/scriptable-object.bundle"), "DeliveryCandidate", Flip);
                }
            }
            finally { settings.patchOutputRoot = prior; }
        }

        public static void Analyze()
        {
            string patch = AssemblyShadowBuildCommands.Argument("-shadowPatchId", "");
            string[] defines;
            switch (patch)
            {
                case "P01": defines = new[] { M07Build.P01Define }; break;
                case "P02": defines = new[] { M07Build.P02Define }; break;
                case "P03": defines = new[] { M07Build.P01Define, M07Build.P03Define }; break;
                case "P04": defines = new[] { M07Build.P01Define, M07Build.P04Define }; break;
                case "P05":
#if ASSEMBLY_SHADOW_P05
                    M02StructuralPatchCompilation.GetValidationRunDirectory();
                    defines = new[] { M07Build.P05Define };
                    break;
#else
                    throw new InvalidOperationException("Requires staged P05 domain");
#endif
                default: throw new ArgumentException(patch);
            }
            var target = EditorUserBuildSettings.activeBuildTarget;
            var settings = AssemblyShadowSettings.Instance;
            var output = ShadowWorkflow.CompileAndAnalyze(Path.Combine(settings.patchOutputRoot, target.ToString()),
                patch, ShadowBuildSession.Load().baselineManifestPath, settings.sourcePinFile, target, settings.architecture,
                AssemblyShadowSettingsUtil.CreatePolicyConfiguration(target), defines, patch != "P05",
                patch != "P04" && settings.includePdbInDevelopmentPatch, true, patch == "P05" ? M07SourceAssets.ValidateExisting(true) : null,
                replaceAllBundles: patch == "P05");
            Debug.Log("M07 verified analysis " + output);
        }
    }
}
