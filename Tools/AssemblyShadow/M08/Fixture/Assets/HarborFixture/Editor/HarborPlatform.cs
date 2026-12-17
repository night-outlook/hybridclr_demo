using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build;
using UnityEngine;
using HybridCLR.Editor.AssemblyShadow;
using HybridCLR.Editor.Settings;

namespace Harbor.Fixture.Editor
{
    public static class HarborPlatform
    {
        public static void Configure()
        {
            string expected = AssemblyShadowBuildCommands.Argument("-harborSetupProject", "");
            if (!Application.isBatchMode || !Path.IsPathRooted(expected) ||
                Path.GetFullPath(expected) != Directory.GetParent(Application.dataPath).FullName ||
                EditorUserBuildSettings.activeBuildTarget != BuildTarget.StandaloneOSX)
                throw new InvalidOperationException("Requires an isolated macOS fixture project.");
            var target = NamedBuildTarget.Standalone;
            PlayerSettings.SetScriptingBackend(target, ScriptingImplementation.IL2CPP);
            PlayerSettings.SetArchitecture(target, 1);
#if UNITY_EDITOR_OSX
            UnityEditor.OSXStandalone.UserBuildSettings.architecture = OSArchitecture.ARM64;
            UnityEditor.OSXStandalone.UserBuildSettings.createXcodeProject = false;
#endif
            PlayerSettings.SetIl2CppCompilerConfiguration(target, Il2CppCompilerConfiguration.Debug);
            PlayerSettings.SetManagedStrippingLevel(target, ManagedStrippingLevel.Low);
            PlayerSettings.SetApiCompatibilityLevel(target, ApiCompatibilityLevel.NET_Standard);
            EditorUserBuildSettings.development = true;
            EditorUserBuildSettings.buildScriptsOnly = false;
            HybridCLRSettings.Save();
            AssetDatabase.SaveAssets();
        }
    }
}
