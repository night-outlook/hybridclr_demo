using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;

namespace AssemblyShadow.Startup
{
    // Offline only. This assembly has no Unity, Native or Assembly.Load dependency.
    class OfflineSet
    {
        public static int Main(string[] argv)
        {
            string[] policy = File.ReadAllLines(argv[0]);
            var trust = new Anchor {
                Build = policy[0], Target = policy[1], Candidates = policy[2].Split(' '),
                Stable = Array.Empty<string>(), Ordinary = policy[3].Split(' '),
                Resources = policy[4].Split(' '), Metadata = policy[5].Split(' '),
                PublicModuli = new Dictionary<string, byte[]> { {"offline",Convert.FromBase64String(policy[6])} },
                Admissions = new Dictionary<string, string> { {policy[7],policy[8]} }, Floor = 1
            }.Snapshot();
            using (var input = File.OpenRead(argv[1]))
            {
                var set = Delivery.Verify(input, trust);
                if (!set.Order.SequenceEqual(policy[9].Split(' ')) || set.Patch != policy[7])
                    throw new InvalidDataException("closure");
                foreach (var pair in set.Images)
                    Console.WriteLine(pair.Key + " " + Delivery.Hash(set.Read(pair.Key)));
            }
            return 0;
        }
    }
}
