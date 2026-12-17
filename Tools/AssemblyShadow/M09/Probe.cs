using System;
using System.IO;
using System.Linq;
using HybridCLR;
using Code = HybridCLR.AssemblyShadowErrorCode;

namespace AssemblyShadow.Startup
{
    // Fault boundary only. Never included in the distributed Startup assembly.
    sealed class Probe : ITransaction, IFixedHost
    {
        string fault, root;
        int state, index;
        bool published;
        string version;
        public Code Configure(Anchor a) { state = 1; return Code.Success; }
        public Code Begin(VersionSet s) { state = 2; return Code.Success; }
        public Code Reserve(long[] sizes, long ordinary) => fault == "budget" ? Code.MetadataCapacityExceeded : Code.Success;
        public Code Register(byte[] bytes) => fault == "metadata" ? Code.InternalError : Code.Success;
        public Code Ordinary(string name, byte[] data) =>
            fault == "ordinary" ? Code.BadImage : Code.Success;
        public Code Stage(byte[] data)
        {
            if (fault == "stage" + index || fault == "abort" || fault == "dirty") return Code.BadImage;
            if (++index == 2) state = 3;
            return Code.Success;
        }
        public Code Validate()
        {
            if (fault == "validate") return Code.ClosureMemberMissing;
            if (fault == "failed") { state = 8; return Code.InternalError; }
            state = 4;
            return Code.Success;
        }
        public Code Commit()
        {
            if (fault == "before") { state = 8; return Code.InternalError; }
            published = true;
            if (fault == "initializer") { state = 9; return Code.ModuleInitializerFailed; }
            state = 6;
            return Code.Success;
        }
        public Code Abort()
        {
            if (fault == "abort") return Code.InternalError;
            state = 7;
            return Code.Success;
        }
        public Facts Observe() => new Facts { State = state, Published = published,
            Generation = published ? 1UL : 0UL, Abort = state >= 2 && state <= 4,
            Disposition = state == 1 ? 5 : state == 7 ? 3 : state == 6 ? 4 : state >= 8 ? 0 : 1 };

        void Log(string line)
        {
            File.AppendAllText(root + ".log", line + "\n");
            if (fault == "kill-" + line)
            {
                File.WriteAllText(root + ".paused", line);
                System.Threading.Thread.Sleep(60000);
                throw new TimeoutException();
            }
            if (line == "BusinessStarted" && fault == "health-write")
                Directory.CreateDirectory(Path.Combine(root, "state.tmp"));
        }

        void Effect(string phase, VersionSet set)
        {
            string id = set?.Patch ?? "baseline";
            if (id != version) throw new Exception("mixed generation");
            Log(phase + " " + id);
            if (phase == fault) throw new IOException();
        }
        public void Warmup(VersionSet set)
        {
            version = set?.Patch ?? "baseline";
            Effect("warmup", set);
            if (set != null)
                foreach (var key in set.Images.Keys)
                    if (System.Text.Encoding.ASCII.GetString(set.Read(key)) != version + "/" + key)
                        throw new Exception("mixed payload");
        }
        public void Resources(VersionSet set) => Effect("resources", set);
        public void Enter(VersionSet set) { Effect("entry", set); if (fault == "poison") state = 9; }
        public bool Ready() => fault != "health";
        public void Stop() => Log("stopped");

        int Execute(string[] args)
        {
            root = args[0];
            fault = args[2];
            var anchor = new Anchor { Admissions = TestAdmission.Rows(), Target = "mac-arm64-test-v1", Build = "fixture",
                Candidates = new[] { "A", "B" }, Stable = new string[0],
                Metadata = fault == "dirty" || fault == "metadata" ? new[] { "Core" } : new string[0],
                Ordinary = new[] { "Hot" }, Resources = new[] { "catalog", "scene" },
                PublicModuli = new System.Collections.Generic.Dictionary<string, byte[]> {
                    { "dev", Convert.FromBase64String(TestKey.Modulus) } }, Floor = 1 };
            Func<Stream> fetch = null;
            if (args[1] != "-") fetch = () => File.OpenRead(args[1]);
            var boot = new Startup(this, this, Log);
            bool ok = boot.Run(anchor, root, fetch);
            if (boot.Run(anchor, root, fetch) || ok == boot.Blocked) throw new Exception("freeze");
            Log(ok ? "OK" : "STOP");
            return ok ? 0 : 3;
        }
#if UNITY_5_3_OR_NEWER
        [UnityEngine.RuntimeInitializeOnLoadMethod(UnityEngine.RuntimeInitializeLoadType.AfterAssembliesLoaded)]
        static void Init()
        {
            var args = Environment.GetCommandLineArgs();
            int pos = Array.IndexOf(args, "-as09");
            if (pos >= 0) UnityEngine.Application.Quit(new Probe().Execute(args.Skip(pos + 1).Take(3).ToArray()));
        }
#else
        public static int Main(string[] args) => new Probe().Execute(args);
#endif
    }
}
