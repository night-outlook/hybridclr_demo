// Test host compiled only in the isolated development export.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using UnityEngine;
using HybridCLR;
using AssemblyShadowDemo.FixedEntry;
using Code = HybridCLR.AssemblyShadowErrorCode;
using Runtime = HybridCLR.AssemblyShadowRuntime;

namespace AssemblyShadow.Startup
{
    sealed class OnProbe : ITransaction, IFixedHost
    {
        readonly Native native = new Native();
        DemoEntry demo;
        string root, fault, attempt;
        [System.Runtime.InteropServices.DllImport("libc")] static extern int getpid();
        [System.Runtime.InteropServices.DllImport("libc")] static extern void _exit(int code);
        int index, fetches;
        byte[] first;
        Stream Fetch()
        {
            Log("Fetch " + ++fetches);
            if (fault.StartsWith("retry-") && fetches == 1) throw new IOException();
            return File.OpenRead(input);
        }
        Startup boot;
        string guid, engine, expectedTarget;
        static OnProbe current;
        Anchor anchor;
        string input;

        void Log(string line)
        {
            File.AppendAllText(attempt + ".trace", line + "\n");
            if (fault == "io-" + line || fault == "retry-" + line) throw new IOException(line);
            if (fault == "kill-" + line)
            {
                File.WriteAllText(attempt + ".paused", line);
                System.Threading.Thread.Sleep(60000);
                throw new TimeoutException();
            }
            if (fault == "precommit" && line == "CommitStarted") throw new IOException();
            if (fault == "health-write" && line == "BusinessStarted")
                Directory.CreateDirectory(Path.Combine(root,"state.tmp"));
        }

        [UnityEngine.Scripting.Preserve]
        public static int Early()
        {
            var p = current = new OnProbe();
            try
            {
                p.Prepare();
                Func<Stream> fetch = null;
                if (p.input != "-") fetch = p.Fetch;
                p.boot = new Startup(p,p,p.Log) { OmitLastForValidationTest = p.fault == "validate" };
                if (p.boot.Activate(p.anchor,p.root,fetch)) return 0;
                p.Log("STOP");
            }
            catch (Exception e)
            {
                try { if (p.root != null) p.Log("Fatal " + e); } catch { }
            }
            return 1;
        }

        void Prepare()
        {
            string[] args = Environment.GetCommandLineArgs();
            int i = Array.IndexOf(args,"-as09");
            if (i < 0 || i+5 >= args.Length)
                throw new InvalidOperationException();
            root = args[i+1]; input = args[i+2]; fault = args[i+3];
            attempt = args[i+5];
            Log("Gateway " + getpid());
            string folder = args[i+4];
            string file = Path.Combine(folder,"policy");
            var key = Convert.FromBase64String(OnKey.Modulus);
            if (new FileInfo(file).Length > 32768) throw new InvalidDataException();
            var bytes = File.ReadAllBytes(file);
            using (var rsa = RSA.Create())
            {
                rsa.ImportParameters(new RSAParameters { Modulus=key, Exponent=new byte[]{1,0,1} });
                if (!rsa.VerifyData(bytes,File.ReadAllBytes(file+".sig"),HashAlgorithmName.SHA256,RSASignaturePadding.Pkcs1))
                    throw new InvalidDataException("Policy signature");
            }
            var f = Encoding.ASCII.GetString(bytes).Split('\n');
            if (f[0] != "M09-ON-1") throw new InvalidDataException("Policy");
            guid=f[1]; engine=f[2]; expectedTarget=f[11];
            anchor = new Anchor { Build = "M07-Baseline-M09", Target = f[3],
                Candidates=f[4].Split(' '), Stable=f[5].Split(' '), Ordinary=f[6].Split(' '),
                Metadata=f[7].Split(' '), Resources=f[8].Split(' '), Floor=1,
                PublicModuli=new Dictionary<string,byte[]> { {"dev",key} },
                Admissions=f[9].Split(' ').Select(x=>x.Split('=')).ToDictionary(x=>x[0],x=>x[1]) };
            var hashes = f[10].Split(' ').Select(x=>x.Split('=')).ToDictionary(x=>x[0],x=>x[1]);
            demo = new DemoEntry(hashes,name=>File.ReadAllBytes(Path.Combine(folder,"baseline",name)));
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void Run()
        {
            bool ok = false;
            try
            {
                var p = current;
                bool identity = Debug.isDebugBuild && Application.platform == RuntimePlatform.OSXPlayer &&
                    p.guid == Application.buildGUID && p.engine == Application.unityVersion && p.fault != "handoff";
                bool ready = p.boot.Finish(identity);
                ok = ready;
                try { p.Log(ready ? "OK" : "STOP"); }
                catch (Exception) when (ok) { /* acknowledgement lost after commit */ }
            }
            finally
            {
                if (!ok) _exit(3);
            }
            Application.Quit(0);
        }

        public Code Configure(Anchor a)
        {
            if (a.Target != expectedTarget) throw new InvalidDataException("Player file binding");
            var code = native.Configure(a);
            Log("Early " + code + " " + guid + " " + a.Target);
            return code;
        }
        public Code Begin(VersionSet s) { return native.Begin(s); }
        public Code Reserve(long[] sizes,long ordinary)
        {
            if (fault=="budget")
            {
                sizes[sizes.Length-1]=long.MaxValue;
                Log("ReserveOversize " + sizes[sizes.Length-1]);
                return Runtime.ReserveMetadataBudget(sizes,2);
            }
            return native.Reserve(sizes,ordinary);
        }
        public Code Register(byte[] bytes)
        {
            Code code=native.Register(bytes);
            Log("Registered " + Delivery.Hash(bytes));
            if (fault=="duplicate")
            {
                var result=RuntimeApi.LoadMetadataForAOTAssembly(bytes,HomologousImageMode.Consistent);
                Log("DuplicateResult " + (int)result);
                if (result==LoadImageErrorCode.OK) throw new InvalidDataException("Unexpected duplicate success");
                throw new InvalidOperationException("Duplicate metadata");
            }
            return code;
        }
        public Code Stage(byte[] bytes)
        {
            int i=index++;
            if (i==0) first=bytes;
            if (fault=="repeat" && i==2) bytes=first;
            if (fault=="stage"+i) bytes=Array.Empty<byte>();
            Log("StageInput " + i + " " + Delivery.Hash(bytes));
            return native.Stage(bytes);
        }
        public Code Validate() => native.Validate();
        public Code Commit() => native.Commit();
        public Code Abort() => native.Abort();
        public Code Ordinary(string name,byte[] bytes)
        {
            if (AppDomain.CurrentDomain.GetAssemblies().Any(x=>x.GetName().Name==name))
                throw new InvalidOperationException("Duplicate ordinary");
            Log("OrdinaryInput " + Delivery.Hash(bytes));
            return native.Ordinary(name,bytes);
        }
        public Facts Observe()
        {
            string data;
            if (Runtime.GetRecoveryInfoJson(out data)!=Code.Success) throw new InvalidDataException();
            File.AppendAllText(attempt+".native",data+"\n");
            if (Runtime.GetDiagnosticsJson(out data)!=Code.Success) throw new InvalidDataException();
            File.AppendAllText(attempt+".diagnostics",data+"\n");
            return native.Observe();
        }
        void Effect(string phase, VersionSet set)
        {
            Log(phase+" "+(set?.Patch??"baseline"));
            if (fault==phase) throw new IOException(phase);
        }
        public void Warmup(VersionSet set) { Effect("warmup",set); demo.Warmup(set); }
        public void Resources(VersionSet set) { Effect("resources",set); demo.Resources(set); }
        public void Enter(VersionSet set) { Effect("entry",set); demo.Enter(set); }
        public bool Ready() => demo.Ready() && fault!="health";
        public void Stop() { demo?.Stop(); Log("stopped"); }
    }
}
