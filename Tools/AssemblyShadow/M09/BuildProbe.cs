using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEditorInternal;
using UnityEngine;

public static class BuildProbe
{
    public static void Run()
    {
        UnityEditor.OSXStandalone.UserBuildSettings.architecture = OSArchitecture.ARM64;
        PlayerSettings.SetScriptingBackend(NamedBuildTarget.Standalone, ScriptingImplementation.IL2CPP);
        PlayerSettings.SetIl2CppCompilerConfiguration(NamedBuildTarget.Standalone, Il2CppCompilerConfiguration.Debug);
        var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
        if (!EditorSceneManager.SaveScene(scene, "Assets/Empty.unity")) throw new BuildFailedException("Scene");
        var report = BuildPipeline.BuildPlayer(new[] { "Assets/Empty.unity" },
            System.IO.Path.GetFullPath("../Probe.app"), BuildTarget.StandaloneOSX, BuildOptions.Development);
        if (report.summary.result != BuildResult.Succeeded) throw new BuildFailedException("Player");
    }
}
