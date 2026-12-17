using System;
using System.Linq;
using System.IO;
using HybridCLR;
using Code = HybridCLR.AssemblyShadowErrorCode;
using Runtime = HybridCLR.AssemblyShadowRuntime;

namespace AssemblyShadow.Startup
{
    public static class FixedStartup
    {
        // Invoke from the pinned native bootstrap. Return nonzero to native on failure.
        // Resume only the returned instance from the fixed scene callback.
        public static Startup Activate(Anchor anchor, IFixedHost host, string privateRoot,
            Func<Stream> fetch, Action<string> log)
        {
#if UNITY_STANDALONE_OSX && ENABLE_IL2CPP && !UNITY_EDITOR
            var boot = new Startup(new Native(), host, log);
            return boot.Activate(anchor, privateRoot, fetch) ? boot : null;
#else
            throw new PlatformNotSupportedException();
#endif
        }

        // Synchronous hosts must already have exclusive pre-use ordering.
        public static void Run(Anchor anchor, IFixedHost host, Func<System.IO.Stream> fetch, Action<string> log)
        {
#if UNITY_STANDALONE_OSX && ENABLE_IL2CPP && !UNITY_EDITOR
            string root = System.IO.Path.Combine(UnityEngine.Application.persistentDataPath, "AS09");
            if (!new Startup(new Native(), host, log).Run(anchor, root, fetch))
            {
                UnityEngine.Application.Quit(3);
                throw new InvalidOperationException("Startup terminated");
            }
#else
            throw new PlatformNotSupportedException();
#endif
        }
    }

    internal sealed class Native : ITransaction
    {
        Anchor trust;
        public Code Configure(Anchor anchor)
        {
            anchor.RequireNativeContract();
            trust = anchor;
            return Runtime.ConfigureCandidates(anchor.Build, anchor.Candidates, anchor.Stable);
        }

        public Code Begin(VersionSet set) => Runtime.BeginTransaction(set.Patch, trust.Build, set.Order, 2);
        public Code Reserve(long[] sizes, long ordinary)
        {
            string json;
            var result = Runtime.GetMetadataCapacityJson(sizes.Concat(new[] { ordinary }).ToArray(), out json);
            if (result != Code.Success) return result;
            if (!Fits(json, sizes, ordinary))
                return Code.MetadataCapacityExceeded;
            return Runtime.ReserveMetadataBudget(sizes, 2);
        }
        internal static bool Fits(string json, long[] sizes, long ordinary)
        {
            var plan = AssemblyShadowMetadataCapacityProfile2.Parse(json);
            return plan.fitsPreliminary && plan.acceptedImages == (ulong)sizes.Length + 1 &&
                plan.firstFailingSize == 0 && plan.aggregateInputDllBytes == checked((ulong)(sizes.Sum() + ordinary)) &&
                sizes.Concat(new[] { ordinary }).All(n => n > 0 && (ulong)n <= plan.maximumDllBytes);
        }

        public Code Register(byte[] bytes)
        {
            var code = RuntimeApi.LoadMetadataForAOTAssembly(bytes, HomologousImageMode.Consistent);
            if (code != LoadImageErrorCode.OK) throw new InvalidOperationException("Consistent " + code);
            return Code.Success;
        }
        public Code Ordinary(string name, byte[] bytes)
        {
            var image = System.Reflection.Assembly.Load(bytes);
            return image.GetName().Name == name ? Code.Success : Code.AssemblyNameMismatch;
        }
        public Code Stage(byte[] bytes) => Runtime.StageAssembly(bytes, null);
        public Code Validate() => Runtime.ValidateTransaction();
        public Code Commit() => Runtime.CommitTransaction();
        public Code Abort() => Runtime.AbortTransaction();

        public Facts Observe()
        {
            string info, diagnostics;
            AssemblyShadowState state;
            if (Runtime.GetRecoveryInfoJson(out info) != Code.Success ||
                Runtime.GetDiagnosticsJson(out diagnostics) != Code.Success ||
                Runtime.GetState(out state) != Code.Success) throw new InvalidOperationException("Native observation unavailable");
            var r = AssemblyShadowRecoveryInfo.Parse(info);
            // Capability negotiation already validates the full JSON document.
            // Check the pinned native serializer's canonical header without JsonUtility.
            string prefix = "{\"schemaVersion\":1,\"enabled\":true,\"runtimeAbiVersion\":2," +
                "\"metadataBudgetCapabilityVersion\":2,\"recoveryCapabilityVersion\":1," +
                "\"startupCandidateSchemaVersion\":1,\"startupObservationMode\":\"EarlyTracking\"," +
                "\"startupCandidateNames\":[\"" + string.Join("\",\"", trust.Candidates) +
                "\"],\"state\":\"" + r.state + "\",\"stateCode\":" + r.stateCode + ",";
            string generation = r.published ? "1" : "0";
            if (!r.enabled || (int)state!=r.stateCode || !diagnostics.StartsWith(prefix,StringComparison.Ordinal) ||
                !diagnostics.Contains(",\"baselineBuildId\":\"" + trust.Build + "\",") ||
                !diagnostics.Contains(",\"generation\":" + generation + ",\"expected\":"))
                throw new InvalidDataException("Gateway identity");
            return new Facts { State=r.stateCode, Disposition=r.dispositionCode, Abort=r.abortAllowed,
                Published=r.published, Generation=ulong.Parse(generation) };
        }
    }
}
