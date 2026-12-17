using System;
using System.IO;
using Harbor.Bootstrap;
using HybridCLR.Editor.AssemblyShadow;
using HybridCLR.Editor.Settings;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Harbor.Fixture.Editor
{
    public static class HarborSetup
    {
        private const string Root = "Assets/HarborFixture";
        private const string Scene = Root + "/HarborStart.unity";
        private const string Note = Root + "/BundleInputs/harbor-note.prefab";
        private const string MapPath = "ProjectSettings/HarborResources.json";
        private const string PinsPath = "ProjectSettings/AssemblyShadowSourcePins.json";
        private const string SettingsPath = "ProjectSettings/AssemblyShadowSettings.asset";

        // Setup only: no installer, compiler, generator, player build, or bundle build.
        public static void Configure()
        {
            var actual = Path.GetDirectoryName(Path.GetFullPath(Application.dataPath));
            var expected = RequiredArgument("-harborSetupProject");
            Require(Path.IsPathRooted(expected) && string.Equals(Path.GetFullPath(expected), actual, StringComparison.Ordinal),
                "Setup is paired to the exact isolated project path.");
            Require(string.Equals(Path.GetFullPath(Directory.GetCurrentDirectory()), actual, StringComparison.Ordinal),
                "Run the editor with the isolated project as its working directory.");
            Require(Application.isBatchMode && EditorUserBuildSettings.activeBuildTarget == BuildTarget.StandaloneOSX &&
                PlayerSettings.GetScriptingBackend(NamedBuildTarget.Standalone) == ScriptingImplementation.IL2CPP,
                "Fixture requires batch mode, StandaloneOSX and IL2CPP.");
            var buildId = RequiredArgument("-harborBaselineId");
            ShadowWorkflow.Output("HybridCLRData/AssemblyShadow/Baselines/StandaloneOSX", buildId);
            Require(!Exists(Scene) && !Exists(Scene + ".meta") && !Exists(MapPath) && !Exists(SettingsPath) &&
                !Exists("HybridCLRData/AssemblyShadow/Baselines/StandaloneOSX/" + buildId),
                "Setup refuses to replace existing fixture outputs or Shadow settings.");
            ShadowSourcePins.Read(PinsPath, BuildTarget.StandaloneOSX, "arm64");
            var normal = HybridCLRSettings.Instance;
            Require(normal.enable && !normal.useGlobalIl2cpp &&
                (normal.hotUpdateAssemblies?.Length ?? 0) == 0 &&
                (normal.hotUpdateAssemblyDefinitions?.Length ?? 0) == 0 &&
                (normal.preserveHotUpdateAssemblies?.Length ?? 0) == 0,
                "Use an isolated package configuration without an ordinary hot-update list.");
            Require(!Exists(Note) && !Exists(Note + ".meta"), "Resource prefab exists.");
            var note = new GameObject("HarborNote");
            try { Require(PrefabUtility.SaveAsPrefabAsset(note, Note) != null, "Could not create fixture prefab."); }
            finally { UnityEngine.Object.DestroyImmediate(note); }

            var map = new ShadowResourceBuildMap {
                bundleDirectory = "Bundles",
                bundles = new[] { new ShadowBundleDefinition { name = "harbor-note.bundle", assets = new[] { Note } } }
            };
            ShadowResourceBaseline.ValidateMap(map);

            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            new GameObject("HarborStart").AddComponent<HarborStart>();
            Require(EditorSceneManager.SaveScene(scene, Scene), "Could not save the bootstrap-only scene.");
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(Scene, true) };

            var settings = AssemblyShadowSettings.Instance;
            settings.enableAssemblyShadow = true;
            settings.shadowAssemblyNames = new[] { "Harbor.Provider", "Harbor.Consumer" };
            settings.bootstrapAssemblyNames = new[] { "Harbor.Bootstrap" };
            settings.precompiledAssemblyCapabilities = new[] {
                new AssemblyCapability { name = "nunit.framework", isShadowCapable = false }
            };
            settings.buildId = buildId;
            settings.architecture = "arm64";
            settings.sourcePinFile = PinsPath;
            settings.resourceBuildMapPath = MapPath;
            settings.enforceResourceAbi = true;
            settings.rejectUnknownReflectionDependencies = true;
            AssemblyShadowSettingsUtil.ValidateSettingsOrThrow(settings);

            using (var stream = new FileStream(MapPath, FileMode.CreateNew, FileAccess.Write, FileShare.None))
            using (var writer = new StreamWriter(stream))
                writer.WriteLine(JsonUtility.ToJson(map, true));
            AssemblyShadowSettings.Save();
            Require(File.Exists(SettingsPath), "Shadow settings were not serialized.");
            AssetDatabase.SaveAssets();
        }

        private static bool Exists(string path) => File.Exists(path) || Directory.Exists(path);

        private static string RequiredArgument(string key)
        {
            string[] args = Environment.GetCommandLineArgs();
            int at = Array.IndexOf(args, key);
            Require(at >= 0 && at + 1 < args.Length && Array.LastIndexOf(args, key) == at &&
                !string.IsNullOrWhiteSpace(args[at + 1]) && !args[at + 1].StartsWith("-", StringComparison.Ordinal),
                "Exactly one value required for " + key);
            return args[at + 1];
        }

        private static void Require(bool condition, string message)
        {
            if (!condition) throw new InvalidOperationException(message);
        }
    }
}
