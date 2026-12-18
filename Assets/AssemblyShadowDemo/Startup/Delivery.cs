using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;

namespace AssemblyShadow.Startup
{
    // Created by the fixed host, never from a delivery or its cache.
    public sealed class Anchor
    {
        public string Target, Build;
        public string[] Candidates, Stable, Ordinary, Resources, Metadata;
        public Dictionary<string, byte[]> PublicModuli;
        public long Floor;
        // Fixed admission digests cover ordered closure, catalog, exact ordinary,
        // metadata and every payload size and hash, independent of the signature.
        public Dictionary<string, string> Admissions;

        internal Anchor Snapshot()
        {
            var copy = new Anchor {
                Target = Target, Build = Build, Candidates = Candidates.ToArray(), Stable = Stable.ToArray(),
                Ordinary = Ordinary.ToArray(), Resources = Resources.ToArray(), Metadata = Metadata.ToArray(),
                Floor = Floor, PublicModuli = PublicModuli.ToDictionary(x => x.Key, x => x.Value.ToArray()),
                Admissions = Admissions.ToDictionary(x => x.Key, x => x.Value)
            };
            if (string.IsNullOrEmpty(Build) || string.IsNullOrEmpty(Target) || Floor < 1 ||
                copy.Ordinary.Length != 1 || copy.Resources.Length == 0 ||
                new[] { copy.Candidates, copy.Stable, copy.Ordinary, copy.Resources, copy.Metadata }
                    .Any(a => a.Distinct(StringComparer.OrdinalIgnoreCase).Count() != a.Length))
                throw new InvalidDataException("Fixed policy");
#if UNITY_STANDALONE_OSX && !UNITY_EDITOR
            copy.Target = PlayerTarget(copy.Build, copy.Target);
#endif
            return copy;
        }

#if UNITY_STANDALONE_OSX && !UNITY_EDITOR
        [System.Runtime.InteropServices.DllImport("libSystem.B.dylib")]
        static extern int _NSGetExecutablePath(byte[] buffer, ref uint size);

        static string PlayerTarget(string build, string contract)
        {
            // The native bootstrap runs before Application.dataPath is available.
            uint size = 4096;
            var path = new byte[size];
            if (_NSGetExecutablePath(path, ref size) != 0) throw new IOException("Executable path");
            string exe = new UTF8Encoding(false, true).GetString(path, 0, Array.IndexOf(path, (byte)0));
            string root = Directory.GetParent(Path.GetFullPath(exe)).Parent.FullName;
            if (Path.GetFileName(root) != "Contents") throw new IOException("Player layout");
            var binding = new StringBuilder("AS09-mac-arm64-abi2-budget2-recovery1");
            binding.Append('\n').Append(build).Append('\n').Append(contract);
            foreach (string name in new[] { "GameAssembly.dylib", "global-metadata.dat" })
            {
                var file = Directory.GetFiles(root, name, SearchOption.AllDirectories).Single();
                using (var sha = SHA256.Create())
                using (var input = File.OpenRead(file))
                    binding.Append('\n').Append(BitConverter.ToString(sha.ComputeHash(input)).Replace("-", "").ToLowerInvariant());
            }
            return Delivery.Hash(Encoding.UTF8.GetBytes(binding.ToString()));
        }
#endif
        internal void RequireNativeContract()
        {
            if (Target.Length != 64 || !Target.All(Uri.IsHexDigit))
                throw new InvalidDataException("Native contract digest");
        }
    }

    public sealed class VersionSet
    {
        internal readonly Dictionary<string, byte[]> Images = new Dictionary<string, byte[]>();
        internal string[] Order;
        internal long Sequence;
        internal string Digest;
        public string Patch { get; internal set; }
        public byte[] Read(string name) => (byte[])Images[name].Clone();
    }

    // AS09/1: length-prefixed printable ASCII, RSA-2048/SHA256, then raw
    // members. No archive extraction, optional fields or filename resolution.
    internal static class Delivery
    {
        internal const int Limit = 128 * 1024 * 1024;
        static void Check(bool valid)
        {
            if (!valid) throw new InvalidDataException("Invalid AS09 envelope");
        }

        internal static string Hash(byte[] data)
        {
            using (var sha = SHA256.Create())
                return BitConverter.ToString(sha.ComputeHash(data)).Replace("-", "").ToLowerInvariant();
        }

        static long Number(string text, long max)
        {
            long n;
            Check(long.TryParse(text, NumberStyles.None, CultureInfo.InvariantCulture, out n) &&
                  n > 0 && n <= max && n.ToString(CultureInfo.InvariantCulture) == text);
            return n;
        }

        static bool Name(string s) => s.Length > 0 && s.Length <= 128 && s[0] != '.' &&
            !s.Contains("..") && s.All(c => char.IsLetterOrDigit(c) || c == '.' || c == '_' || c == '-');

        static byte[] Take(Stream source, int size)
        {
            var bytes = new byte[size];
            for (int pos = 0; pos < size;)
            {
                int n = source.Read(bytes, pos, size - pos);
                if (n <= 0) throw new InvalidDataException("Truncated AS09");
                pos += n;
            }
            return bytes;
        }

        internal static VersionSet Verify(Stream source, Anchor anchor, Stream copy = null,
            Action<byte[]> fence = null, Action invalidSignature = null, bool recoverControl = false, Action beforeControlCopy = null)
        {
            byte[] prefix = Take(source, 4);
            int length = prefix[0] | prefix[1] << 8 | prefix[2] << 16 | prefix[3] << 24;
            Check(length > 0 && length <= 65536);
            byte[] header = Take(source, length);
            Check(header.All(c => c == 10 || (c >= 32 && c <= 126)));
            string[] rows = Encoding.ASCII.GetString(header).Split('\n');
            Check(rows.Length >= 1 && rows.Length <= 257);
            var f = rows[0].Split(' ');
            Check(f.Length == 7 && f[0] == "AS09.1" && Name(f[1]) && Name(f[2]) &&
                  Name(f[3]) && (f[6] == "install" || f[6] == "disable"));
            var set = new VersionSet { Digest = Hash(header), Patch = f[3], Sequence = Number(f[4], long.MaxValue) };
            long expiry = Number(f[5], 253402300799L);
            long total = 0;
            var names = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            var order = new List<string>();
            var sizes = new List<int>();
            for (int i = 1; i < rows.Length; ++i)
            {
                var fields = rows[i].Split(' ');
                Check(fields.Length == 3 && fields[2].Length == 64 && fields[2].All(Uri.IsHexDigit));
                var path = fields[0].Split('/');
                Check(path.Length == 2 && Name(path[1]) && names.Add(fields[0]));
                switch (path[0])
                {
                    case "dll": Check(anchor.Candidates.Contains(path[1])); order.Add(path[1]); break;
                    case "ordinary": Check(anchor.Ordinary.Contains(path[1])); break;
                    case "resource": Check(anchor.Resources.Contains(path[1])); break;
                    case "metadata": Check(anchor.Metadata.Contains(path[1])); break;
                    default: throw new InvalidDataException("Unknown AS09 role");
                }
                sizes.Add((int)Number(fields[1], 64 * 1024 * 1024));
                total += sizes.Last();
                Check(total <= Limit);
            }
            bool disabled = f[6] == "disable";
            Check(disabled ? names.Count == 0 : order.Count > 0 &&
                names.Count == order.Count + anchor.Ordinary.Length + anchor.Resources.Length + anchor.Metadata.Length);
            byte[] signature = Take(source, 256);
            byte[] modulus;
            Check(anchor.PublicModuli.TryGetValue(f[1], out modulus) && modulus.Length == 256);
            Check(f[2] == anchor.Target && set.Sequence >= anchor.Floor);
            // Only a private, previously time-checked control can be replayed after expiry.
            Check(recoverControl ? disabled : expiry > DateTimeOffset.UtcNow.ToUnixTimeSeconds());
            if (disabled)
            {
                Check(source.ReadByte() == -1);
                fence?.Invoke(prefix.Concat(header).Concat(signature).ToArray());
            }
            using (var rsa = RSA.Create())
            {
                rsa.ImportParameters(new RSAParameters { Modulus = modulus, Exponent = new byte[] { 1, 0, 1 } });
                if (!rsa.VerifyData(header, signature, HashAlgorithmName.SHA256, RSASignaturePadding.Pkcs1))
                {
                    if (disabled) invalidSignature?.Invoke();
                    throw new InvalidDataException("Signature");
                }
            }
            string admitted;
            if (!disabled)
                Check(anchor.Admissions.TryGetValue(set.Patch, out admitted) &&
                    admitted == Hash(Encoding.ASCII.GetBytes(string.Join("\n", rows.Skip(1)))));
            if (disabled) beforeControlCopy?.Invoke();
            foreach (var block in new[] { prefix, header, signature }) copy?.Write(block, 0, block.Length);
            for (int i = 1; i < rows.Length; ++i)
            {
                var fields = rows[i].Split(' ');
                byte[] data = Take(source, sizes[i - 1]);
                Check(Hash(data) == fields[2]);
                set.Images.Add(fields[0], data);
                copy?.Write(data, 0, data.Length);
            }
            if (!disabled) Check(source.ReadByte() == -1);
            set.Order = order.ToArray();
            return set;
        }
    }
}
