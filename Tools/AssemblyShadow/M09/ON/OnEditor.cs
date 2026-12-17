using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using HybridCLR.Editor.AssemblyShadow;

namespace AssemblyShadowDemo.Editor
{
    public static class OnEditor
    {
        public static void Build()
        {
            const string path = "Assets/M09Empty.unity";
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene);
            if (!EditorSceneManager.SaveScene(scene,path)) throw new IOException(path);
            EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(path,true) };
            ShadowPlayerWorkflow.BuildBaseline();
            var session = ShadowBuildSession.Load();
            var policy = AssemblyShadowSettingsUtil.CreatePolicyConfiguration(EditorUserBuildSettings.activeBuildTarget);
            var stable = M05Build.DeriveStableAotNames(session.playerInputSnapshot,
                AssemblySnapshot.ReadAndVerify(session.playerInputSnapshot,true),policy);
            File.WriteAllLines("../stable.txt",stable.names);
        }
    }
}
