using System;
using System.Linq;
using HybridCLR;
using Code = HybridCLR.AssemblyShadowErrorCode;
using Runtime = HybridCLR.AssemblyShadowRuntime;

namespace AssemblyShadow.Startup
{
    public static class FixedStartup
    {
        public static Startup Create(IFixedHost host, Action<string> log) => new Startup(new Native(), host, log);
    }

    internal sealed class Native : ITransaction
    {
        Anchor trust;
        public Code Configure(Anchor anchor)
        {
            trust = anchor;
            return Runtime.ConfigureCandidates(anchor.Build, anchor.Candidates, anchor.Stable);
        }

        public Code Begin(VersionSet set) => Runtime.BeginTransaction(set.Patch, trust.Build, set.Order, 2);
        public Code Reserve(long[] sizes) => Runtime.ReserveMetadataBudget(sizes, 2);
        public Code Register(byte[] bytes)
        {
            var code = RuntimeApi.LoadMetadataForAOTAssembly(bytes, HomologousImageMode.Consistent);
            if (code != LoadImageErrorCode.OK) throw new InvalidOperationException("Consistent " + code);
            return Code.Success;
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
            var d = AssemblyShadowDiagnostics.Parse(diagnostics);
            if (!r.enabled || !d.enabled || d.schemaVersion != 1 || d.runtimeAbiVersion != 2 ||
                d.metadataBudgetCapabilityVersion != 2 || d.recoveryCapabilityVersion != 1 ||
                d.baselineBuildId != trust.Build || d.stateCode != r.stateCode || (int)state != r.stateCode ||
                d.state != r.state || !d.startupCandidateNames.OrderBy(x => x, StringComparer.Ordinal)
                    .SequenceEqual(trust.Candidates.OrderBy(x => x, StringComparer.Ordinal)))
                throw new InvalidOperationException("Native identity mismatch");
            return new Facts { State = r.stateCode, Published = r.published, Abort = r.abortAllowed,
                Generation = d.generation, Disposition = r.dispositionCode };
        }
    }
}
