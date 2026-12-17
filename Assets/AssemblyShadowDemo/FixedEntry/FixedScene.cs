#if ASSEMBLY_SHADOW_M09_FIXED_PLAYER
using System;
using System.IO;
using AssemblyShadow.Startup;
using UnityEngine;

namespace AssemblyShadowDemo.FixedEntry
{
    // Only compile in the isolated, empty startup scene with a build-generated
    // EmbeddedPolicy. Absence of the policy is a compile error, never a default key.
    internal static class FixedScene
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterAssembliesLoaded)]
        static void Start()
        {
            try
            {
                if (!EmbeddedPolicy.IsDevelopment || !Debug.isDebugBuild ||
                    Application.platform != RuntimePlatform.OSXPlayer ||
                    Application.unityVersion != EmbeddedPolicy.Engine)
                    throw new PlatformNotSupportedException();
                string assets = Path.Combine(Application.streamingAssetsPath, "AS09", "baseline");
                var entry = new DemoEntry(EmbeddedPolicy.Bundles(), name =>
                    File.ReadAllBytes(Path.Combine(assets, name)));
                // Offline inbox only. The transport must atomically finish the
                // download before process launch and never receives a loader API.
                string inbox = Path.Combine(Application.persistentDataPath, "AS09.download");
                Func<Stream> fetch = null;
                if (File.Exists(inbox)) fetch = () => File.OpenRead(inbox);
                FixedStartup.Run(EmbeddedPolicy.Create(), entry, fetch, message => Debug.Log(message));
            }
            catch (Exception e)
            {
                Debug.LogError("Fixed startup refused " + e.GetType().Name);
                Application.Quit(3);
            }
        }
    }
}
#endif
