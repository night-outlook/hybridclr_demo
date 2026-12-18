// Standalone Mono test, compiled with fixtures.py's public TestKey.cs.
using System;
using System.IO;
using System.Collections.Generic;

namespace AssemblyShadow.Startup
{
    sealed class RepositoryFaults
    {
        sealed class BrokenClose : MemoryStream
        {
            internal BrokenClose(byte[] data) : base(data) { }
            protected override void Dispose(bool disposing)
            {
                base.Dispose(disposing);
                if (disposing) throw new IOException("source dispose");
            }
        }

        static void Check(bool condition)
        {
            if (!condition) throw new Exception("Unexpected repository outcome");
        }

        public static void Main(string[] args)
        {
            var policy = new Anchor {
                Admissions = TestAdmission.Rows(), Target = "mac-arm64-test-v1", Build = "fixture",
                Candidates = new[] { "A", "B" }, Stable = new string[0], Metadata = new string[0],
                Ordinary = new[] { "Hot" }, Resources = new[] { "catalog", "scene" },
                PublicModuli = new Dictionary<string, byte[]> { { "dev", Convert.FromBase64String(TestKey.Modulus) } },
                Floor = 1
            }.Snapshot();
            string silent = Path.Combine(args[1], "silent");
            Check(!Directory.Exists(silent));
            bool dropped = false;
            using (var storage = new Repository(silent, policy, line => {
                if (line == "Healthy") { dropped = true; throw new IOException("lost"); }
                Console.WriteLine(line);
            }))
            {
                storage.Install(() => File.OpenRead(Path.Combine(args[0], "old")));
                storage.Start(storage.Select());
                storage.Save("BusinessStarted");
                storage.Healthy();
            }
            using (var storage = new Repository(silent, policy, Console.WriteLine))
                Check(dropped && storage.Select().Patch == "old");
            Console.WriteLine("PASS missing Healthy line");

            var off = File.ReadAllBytes(Path.Combine(args[0], "off"));
            foreach (string phase in new[] { "ready", "good" })
            foreach (int position in new[] { 1, 2 })
            {
                string root = Path.Combine(args[1], phase + position);
                Check(!Directory.Exists(root));
                using (var storage = new Repository(root, policy, Console.WriteLine))
                {
                    storage.Install(() => File.OpenRead(Path.Combine(args[0], "old")));
                    if (phase == "good")
                    {
                        storage.Start(storage.Select());
                        storage.Save("BusinessStarted");
                        storage.Healthy();
                    }
                    int calls = 0;
                    try
                    {
                        storage.Install(() => {
                            if (++calls < position) throw new IOException("transport");
                            if (calls > position) throw new IOException("unexpected retry");
                            return new BrokenClose(off);
                        });
                        throw new Exception("fallthrough");
                    }
                    catch (IOException e) { Check(e.Message == "source dispose" && calls == position); }
                }
                using (var storage = new Repository(root, policy, Console.WriteLine))
                {
                    Check(storage.Select() == null);
                    storage.Install(() => File.OpenRead(Path.Combine(args[0], "new")));
                    Check(storage.Select() == null);
                    Check(File.ReadAllText(Path.Combine(root,"state")).StartsWith("3 - - - Disabled "));
                }
                Console.WriteLine("PASS " + phase + position);
            }
        }
    }
}
