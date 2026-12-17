using System.IO;
using HybridCLR.Editor;
using HybridCLR.Editor.AssemblyShadow;
using HybridCLR.Editor.Commands;
using HybridCLR.Editor.Settings;
using UnityEditor;
using UnityEngine;

namespace Harbor.Fixture.Editor
{
    public static class OrdinarySetup
    {
        public static void Build()
        {
            var project = AssemblyShadowBuildCommands.Argument("-harborSetupProject", "");
            if (!Application.isBatchMode || !Path.IsPathRooted(project) ||
                Path.GetFullPath(project) != Directory.GetParent(Application.dataPath).FullName ||
                !File.Exists("Assets/Ordinary/Module/Harbor.Ordinary.asmdef"))
                throw new InvalidDataException("Expected isolated Harbor OFF project.");
            var normal = HybridCLRSettings.Instance;
            normal.hotUpdateAssemblies = new[] { "Harbor.Ordinary" };
            HybridCLRSettings.Save();
            var target = EditorUserBuildSettings.activeBuildTarget;
            CompileDllCommand.CompileDll(target, true);
            var source = Path.Combine(SettingsUtil.GetHotUpdateDllsOutputDirByTarget(target), "Harbor.Ordinary.dll");
            var destination = Path.Combine(Application.streamingAssetsPath, "Harbor.Ordinary.dll.bytes");
            Directory.CreateDirectory(Application.streamingAssetsPath);
            File.Copy(source, destination, false);
            AssetDatabase.Refresh();
            ShadowPlayerWorkflow.BuildOffControl();
            if (ShadowHash.File(source) != ShadowHash.File(destination))
                throw new InvalidDataException("Ordinary DLL changed during generation.");
        }
    }
}
