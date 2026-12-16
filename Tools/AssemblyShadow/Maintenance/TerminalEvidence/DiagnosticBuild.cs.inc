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
            string native = Path.Combine(SettingsUtil.LocalIl2CppDir, "libil2cpp");
            var config = JsonUtility.FromJson<BuildConfig>(File.ReadAllText(Path.Combine(root, "build.json")));
            if (project != config.projectPath || project != @PROJECT@)
                throw new BuildFailedException("Diagnostic project mismatch");
            Debug.Log("Before explicit profile: development=" + EditorUserBuildSettings.development +
                " architecture=" + UnityEditor.OSXStandalone.UserBuildSettings.architecture);
            EditorUserBuildSettings.development = true;
            EditorUserBuildSettings.allowDebugging = false;
            EditorUserBuildSettings.connectProfiler = false;
            UnityEditor.OSXStandalone.UserBuildSettings.architecture = OSArchitecture.ARM64;
            if (
                Application.unityVersion != "2022.3.62f2" ||
                EditorUserBuildSettings.activeBuildTarget != BuildTarget.StandaloneOSX ||
                !EditorUserBuildSettings.development ||
                PlayerSettings.GetScriptingBackend(NamedBuildTarget.Standalone) != ScriptingImplementation.IL2CPP ||
                PlayerSettings.GetIl2CppCompilerConfiguration(NamedBuildTarget.Standalone) != Il2CppCompilerConfiguration.Release ||
                UnityEditor.OSXStandalone.UserBuildSettings.architecture != OSArchitecture.ARM64 ||
                PlayerSettings.GetAdditionalIl2CppArgs() != @ARGS@ ||
                config.outputPath != Path.Combine(root, "Diagnostic.app") ||
                Directory.Exists(config.outputPath) || File.Exists(Path.Combine(root, "started")))
                throw new BuildFailedException("Diagnostic configuration mismatch");
            File.WriteAllText(Path.Combine(root, "started"), Application.unityVersion);
            string vm = Path.Combine(native, "vm/AssemblyShadow.cpp");
            string probe = Path.Combine(native, "vm/AssemblyShadowR03Probe.cpp");
            if (ShadowHash.File(vm) != @VM@ || ShadowHash.File(probe) != config.overlaySha256)
                throw new BuildFailedException("Diagnostic input drift");
            PrebuildCommand.GenerateAll();
            var bridge = R03InitializerBridge.Generate(config, native);
            File.WriteAllText(Path.Combine(root, "bridge.json"), JsonUtility.ToJson(bridge));
            var report = BuildPipeline.BuildPlayer(new BuildPlayerOptions {
                scenes = new[] { "Assets/R03.unity" }, locationPathName = config.outputPath,
                target = BuildTarget.StandaloneOSX, targetGroup = BuildTargetGroup.Standalone,
                options = BuildOptions.Development | BuildOptions.DetailedBuildReport });
            var summary = report.summary;
            File.WriteAllText(Path.Combine(root, "result.txt"),
                summary.result + " " + summary.totalErrors + " " + summary.totalWarnings);
            if (summary.result != BuildResult.Succeeded || summary.totalErrors != 0 ||
                ShadowHash.File(vm) != @VM@ || ShadowHash.File(probe) != config.overlaySha256 ||
                ShadowHash.File(Path.Combine(native, "hybridclr/generated/MethodBridge.cpp")) !=
                    bridge.generatedSourceAfterSha256)
                throw new BuildFailedException("Diagnostic build or identity failure");
        }
    }
}
