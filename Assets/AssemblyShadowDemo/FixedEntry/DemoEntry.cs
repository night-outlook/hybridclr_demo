using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Security.Cryptography;
using AssemblyShadow.Startup;
using UnityEngine;

namespace AssemblyShadowDemo.FixedEntry
{
    // Construct only in the fixed startup scene. Never register a business
    // object, resolve a candidate type or touch a bundle in the constructor.
    public sealed class DemoEntry : IFixedHost
    {
        const string Internal = "AssemblyA.Implementation.Internal";
        const string ComponentName = Internal + ".VersionedPrefabComponent";
        const string Prefab = "versioned-prefab.bundle";
        readonly Dictionary<string, string> baseline;
        readonly Func<string, byte[]> readEmbedded;
        readonly List<AssetBundle> loaded = new List<AssetBundle>();
        Type component;
        GameObject prefab, instance;
        VersionSet world;
        string expected;
        int[] previous;
        bool stopped, begun;

        public DemoEntry(Dictionary<string, string> embeddedHashes, Func<string, byte[]> read)
        {
            baseline = new Dictionary<string, string>(embeddedHashes, StringComparer.Ordinal);
            readEmbedded = read;
            Require(baseline.Count == 8 && baseline.ContainsKey("catalog") && baseline.ContainsKey(Prefab));
        }

        static void Require(bool ok)
        {
            if (!ok) throw new InvalidDataException("Demo startup contract failed");
        }

        public void Warmup(VersionSet selected)
        {
            Require(!stopped && !begun);
            begun = true;
            world = selected;
            string id = selected?.Patch;
            Require(id == null || new[] { "P01", "P02", "P03", "P04", "P05" }.Contains(id));
            string marker = id == null || id == "P02" ? "M07-BASELINE" : "M07-" + id;
            expected = id == "P02" ? "PATCH-P02-EXT|BASELINE-INTERNAL|1234" :
                id == null || id == "P05" ? "BASELINE-EXT|BASELINE-INTERNAL|1234" :
                "BASELINE-EXT|PATCH-P01-INTERNAL|1234";
            component = Assembly.Load(Internal).GetType(ComponentName, true);
            Require((string)Call("M07PatchMarker", null) == marker);
        }

        object Call(string name, Component target)
        {
            var flags = BindingFlags.Public | (target == null ? BindingFlags.Static : BindingFlags.Instance);
            MethodInfo method = component.GetMethod(name, flags, null, Type.EmptyTypes, null);
            Require(method != null && !method.ContainsGenericParameters &&
                    method.ReturnType == (name == "ReadM07LifecycleCounts" ? typeof(int[]) : typeof(string)));
            return method.Invoke(target, null);
        }

        AssetBundle Load(string name)
        {
            Require(!stopped && baseline.ContainsKey(name));
            byte[] bytes;
            if (world == null)
            {
                bytes = (byte[])readEmbedded(name).Clone();
                using (var sha = SHA256.Create())
                    Require(BitConverter.ToString(sha.ComputeHash(bytes)).Replace("-", "").ToLowerInvariant() == baseline[name]);
            }
            else bytes = world.Read("resource/" + name);
            AssetBundle bundle = AssetBundle.LoadFromMemory(bytes);
            Require(bundle != null);
            loaded.Add(bundle);
            return bundle;
        }

        public void Resources(VersionSet selected)
        {
            Require(begun && !stopped && ReferenceEquals(selected, world) && loaded.Count == 0);
            var manifest = Load("catalog").LoadAllAssets<AssetBundleManifest>().Single();
            string[] names = manifest.GetAllAssetBundles();
            Require(names.Length == 7 && names.Distinct().Count() == 7 &&
                    names.All(n => n != "catalog" && baseline.ContainsKey(n)));
            var bundles = new Dictionary<string, AssetBundle>();
            foreach (string name in names) bundles.Add(name, Load(name));
            prefab = bundles[Prefab].LoadAllAssets<GameObject>().Single(o => o.GetComponent(component) != null);
            Require(prefab.activeSelf);
        }

        public void Enter(VersionSet selected)
        {
            Require(!stopped && ReferenceEquals(world, selected) && prefab != null && instance == null);
            previous = (int[])Call("ReadM07LifecycleCounts", null);
            instance = UnityEngine.Object.Instantiate(prefab);
        }

        public bool Ready()
        {
            if (stopped || instance == null || !instance.activeInHierarchy) return false;
            var live = instance.GetComponent(component);
            var counters = (int[])Call("ReadM07LifecycleCounts", null);
            return live != null && previous.Length >= 2 && counters.Length == previous.Length &&
                counters[0] > previous[0] && counters[1] > previous[1] &&
                (string)Call("GetCombinedText", live) == expected;
        }

        public void Stop()
        {
            stopped = true;
            // No business callbacks during teardown. FixedStartup requests exit.
        }
    }
}
