using System;
using System.IO;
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
                settings.includePdbInDevelopmentPatch, true, patch == "P05" ? M07SourceAssets.ValidateExisting(true) : null,
                replaceAllBundles: patch == "P05");
            Debug.Log("M07 verified analysis " + output);
        }
    }
}
