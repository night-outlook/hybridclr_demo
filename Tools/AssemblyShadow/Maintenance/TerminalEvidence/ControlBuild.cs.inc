using System;
using System.IO;
using HybridCLR.Editor;
using HybridCLR.Editor.Commands;
using HybridCLR.Editor.AssemblyShadow;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEngine;

namespace AssemblyShadow.R03.Editor
{
    public static class DiagnosticBuild
    {
        public static void Run()
        {
            string project = Path.GetFullPath(SettingsUtil.ProjectDir);
            string root = Directory.GetParent(project).FullName;
            if (project != @PROJECT@ || Application.unityVersion != "2022.3.62f2" ||
                EditorUserBuildSettings.activeBuildTarget != BuildTarget.StandaloneOSX ||
                File.Exists(Path.Combine(root, "started")))
                throw new BuildFailedException("Control project mismatch");
            string native = Path.Combine(SettingsUtil.LocalIl2CppDir, "libil2cpp");
            string vm = Path.Combine(native, "vm/AssemblyShadow.cpp");
            string probe = Path.Combine(native, "vm/AssemblyShadowR03Probe.cpp");
            string output = Path.Combine(root, "Diagnostic.app");
            if (ShadowHash.File(vm) != @VM@ || ShadowHash.File(probe) != @PROBE@ || Directory.Exists(output))
                throw new BuildFailedException("Control inputs");
            File.WriteAllText(Path.Combine(root, "started"), Application.unityVersion);
            EditorUserBuildSettings.development = true;
            EditorUserBuildSettings.allowDebugging = false;
            EditorUserBuildSettings.connectProfiler = false;
            UnityEditor.OSXStandalone.UserBuildSettings.architecture = OSArchitecture.ARM64;
            PlayerSettings.SetIl2CppCompilerConfiguration(NamedBuildTarget.Standalone,
                Il2CppCompilerConfiguration.@CPP@);
            PlayerSettings.SetAdditionalIl2CppArgs(@ARGS@);
            if (PlayerSettings.GetScriptingBackend(NamedBuildTarget.Standalone) != ScriptingImplementation.IL2CPP ||
                PlayerSettings.GetAdditionalIl2CppArgs() != @ARGS@ ||
                PlayerSettings.GetIl2CppCompilerConfiguration(NamedBuildTarget.Standalone) != Il2CppCompilerConfiguration.@CPP@)
                throw new BuildFailedException("Control settings");
            PrebuildCommand.GenerateAll();
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions {
                scenes = new[] { "Assets/R03.unity" }, locationPathName = output,
                target = BuildTarget.StandaloneOSX, targetGroup = BuildTargetGroup.Standalone,
                options = BuildOptions.Development | BuildOptions.DetailedBuildReport });
            var s = report.summary;
            File.WriteAllText(Path.Combine(root, "result.txt"), s.result + " " + s.totalErrors + " " + s.totalWarnings);
            if (s.result != BuildResult.Succeeded || s.totalErrors != 0 ||
                ShadowHash.File(vm) != @VM@ || ShadowHash.File(probe) != @PROBE@)
                throw new BuildFailedException("Control build failed or changed");
        }
    }
}
