using System;
using System.IO;
using System.Linq;
using System.Reflection;
using HybridCLR;
using UnityEngine;

namespace Harbor.OffProbe
{
    public static class OffProbe
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        public static void Run()
        {
            try
            {
                AssemblyShadowState state;
                var code = AssemblyShadowRuntime.GetState(out state);
                if (code != AssemblyShadowErrorCode.FeatureDisabled || state != AssemblyShadowState.Disabled)
                    throw new InvalidOperationException("Unexpected Shadow state: " + code + "/" + state);
                if (AppDomain.CurrentDomain.GetAssemblies().Any(x => x.GetName().Name == "Harbor.Ordinary"))
                    throw new InvalidOperationException("Ordinary assembly already present.");
                var bytes = File.ReadAllBytes(Path.Combine(Application.streamingAssetsPath, "Harbor.Ordinary.dll.bytes"));
                var module = Assembly.Load(bytes);
                var entry = module.GetType("Harbor.Ordinary.Reading", true).GetMethod("Read", BindingFlags.Public | BindingFlags.Static);
                if (module.GetName().Name != "Harbor.Ordinary" || (string)entry.Invoke(null, null) != "Harbor-ordinary-43")
                    throw new InvalidOperationException("Ordinary module identity or result mismatch.");
                Debug.Log("[HarborOFF] FeatureDisabled Disabled Harbor-ordinary-43");
                Application.Quit(0);
            }
            catch (Exception e)
            {
                Debug.LogException(e);
                Application.Quit(43);
            }
        }
    }
}
