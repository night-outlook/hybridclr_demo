using System;
using System.IO;
using System.Linq;
using System.Threading;
using HybridCLR;
using Code = HybridCLR.AssemblyShadowErrorCode;

namespace AssemblyShadow.Startup
{
    internal struct Facts
    {
        internal int State, Disposition;
        internal bool Published, Abort;
        internal ulong Generation;
    }

    internal interface ITransaction
    {
        Code Configure(Anchor anchor);
        Code Begin(VersionSet set);
        Code Reserve(long[] sizes, long ordinary);
        Code Register(byte[] bytes);
        Code Ordinary(string name, byte[] bytes);
        Code Stage(byte[] bytes);
        Code Validate();
        Code Commit();
        Code Abort();
        Facts Observe();
    }

    public interface IFixedHost
    {
        // null selects the embedded baseline for every step.
        void Warmup(VersionSet selected);
        void Resources(VersionSet selected);
        void Enter(VersionSet selected);
        bool Ready();
        void Stop();
    }

    public sealed class Startup
    {
        static int claimed;
        readonly ITransaction runtime;
        readonly IFixedHost host;
        readonly Action<string> trace;
        volatile bool blocked = true;
        public bool Blocked => blocked;

        internal Startup(ITransaction native, IFixedHost fixedHost, Action<string> log)
        {
            runtime = native;
            host = fixedHost;
            trace = log;
        }

        Facts Observe(string step, Code code)
        {
            var f = runtime.Observe();
            trace(step + " " + code + " state=" + f.State + " generation=" + f.Generation +
                  " disposition=" + f.Disposition + " published=" + f.Published);
            if (f.Generation != (f.Published ? 1UL : 0UL))
                throw new InvalidOperationException("Generation");
            return f;
        }

        static void Require(bool ok)
        {
            if (!ok) throw new InvalidOperationException("Startup stopped");
        }

        static void Check(Facts f, int state)
        {
            Require(f.State == state && f.Published == (state == 6));
            if (state == 6) Require(f.Disposition == 4);
            else if (state == 1) Require(f.Disposition == 5);
            else if (state == 7) Require(f.Disposition == 3);
            else Require(f.Abort && f.Disposition == 1);
        }

        void Step(string name, Code code, int expected, bool recoverable = false)
        {
            var facts = Observe(name, code);
            if (code == Code.Success) { Check(facts, expected); return; }
            Require(recoverable && !facts.Published && facts.State >= 2 && facts.State <= 4 &&
                facts.Abort && facts.Disposition == 1 &&
                (code == Code.BadImage || code == Code.UnexpectedClosureMember ||
                 code == Code.ClosureMemberMissing || code == Code.MetadataCapacityExceeded ||
                 code == Code.MetadataBudgetMismatch));
            Code abort = runtime.Abort();
            var after = Observe("Abort", abort);
            Require(abort == Code.Success);
            Check(after, 7);
            // A clean Abort says nothing about retained private allocations.
            // No same-process business fallback after attempting Begin.
            throw new InvalidOperationException("Aborted");
        }

        // Internal isolated test host only. Never bypasses verification or VM Validate.
        internal bool OmitLastForValidationTest;

        void Publish(VersionSet set, Repository repo, Anchor trust)
        {
            Step("Begin", runtime.Begin(set), 2);
            var dlls = set.Order.Select(name => set.Images["dll/" + name]).ToArray();
            Step("Reserve", runtime.Reserve(dlls.Select(x => x.LongLength).ToArray(),
                set.Images["ordinary/" + trust.Ordinary.Single()].LongLength), 2, true);
            // Consistent registration has no inverse. After the first attempt,
            // even an otherwise correctable Stage refusal requires a restart.
            bool clean = trust.Metadata.Length == 0;
            foreach (string provider in trust.Metadata)
                Step("Consistent-" + provider, runtime.Register(set.Images["metadata/" + provider]), 2);
            for (int i = 0; i < dlls.Length - (OmitLastForValidationTest ? 1 : 0); ++i)
                Step("Stage" + i, runtime.Stage(dlls[i]), i == dlls.Length - 1 ? 3 : 2, clean);
            Step("Validate", runtime.Validate(), 4, clean);
            repo.Save("CommitStarted");
            Step("Commit", runtime.Commit(), 6);
            repo.Save("Committed");
            foreach (string name in trust.Ordinary)
                Step("Ordinary-" + name, runtime.Ordinary(name, set.Read("ordinary/" + name)), 6);
        }

        Repository repo;
        VersionSet set;
        bool pending;
        int expected, phase;

        public bool Run(Anchor trust, string root, Func<Stream> download)
            => Activate(trust, root, download) && Finish();

        internal bool Activate(Anchor trust, string root, Func<Stream> download)
        {
            if (Interlocked.Exchange(ref claimed, 1) != 0) return false;

            try
            {
                trust = trust.Snapshot();
                Step("Configure", runtime.Configure(trust), 1);
                repo = new Repository(root, trust, trace);
                repo.Install(download);
                set = repo.Select();
                trace("Selected " + (set?.Patch ?? "baseline"));
                repo.Start(set);
                pending = true;
                expected = 1;
                if (set != null)
                {
                    Publish(set, repo, trust);
                    expected = 6;
                }
                Check(Observe("Frozen", Code.Success), expected);
                Volatile.Write(ref phase, 1);
                return true;
            }
            catch (Exception error) { return Fail(error); }
        }

        public bool Finish() => Finish(true);

        internal bool Finish(bool identityConfirmed)
        {
            if (Interlocked.CompareExchange(ref phase, 2, 1) != 1) return false;
            try
            {
                Require(identityConfirmed);
                Check(Observe("Handoff", Code.Success), expected);
                host.Warmup(set);
                Check(Observe("RuntimeReady", Code.Success), expected);
                host.Resources(set);
                Check(Observe("Resources", Code.Success), expected);
                blocked = false;
                host.Enter(set);
                repo.Save("BusinessStarted");
                Check(Observe("Entry", Code.Success), expected);
                Require(host.Ready());
                Check(Observe("Readiness", Code.Success), expected);
                // If the write fails, leave the durable attempt for next boot.
                pending = false;
                repo.Healthy();
                repo.Dispose();
                return true;
            }
            catch (Exception error) { return Fail(error); }
        }

        bool Fail(Exception error)
        {
            blocked = true;
            try { if (pending) repo.Failed(); } catch { /* durable attempt remains */ }
            try { host.Stop(); } catch { /* caller must terminate */ }
            try { trace("RestartRequired " + error.GetType().Name); Observe("Stop", Code.InternalError); } catch { }
            repo?.Dispose();
            return false;
        }
    }
}
