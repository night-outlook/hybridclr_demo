// Included only in the isolated build-only editor project.
using System;
using System.IO;
using System.Diagnostics;
using System.Threading;
using System.Security.Cryptography;
using UnityEditor.Build;
using UnityEditor.PackageManager;
using UnityEngine;

namespace AssemblyShadow.R03.Editor
{
    internal static class R03Checkpoint
    {
        [Serializable] private sealed class Request
        {
            public string phase, nonce, package, configSha256;
        }

        internal static void Wait(string config, Type installer, string phase)
        {
            var info = PackageInfo.FindForAssembly(installer.Assembly);
            if (info == null || info.name != "com.code-philosophy.hybridclr")
                throw new BuildFailedException("Missing resolved HybridCLR package");
            string dir = Path.Combine(Path.GetDirectoryName(config), "checkpoints");
            string request = Path.Combine(dir, phase + ".json");
            string ack = Path.Combine(dir, phase + ".ack");
            string rejected = Path.Combine(dir, phase + ".rejected");
            if (!Directory.Exists(dir) || File.Exists(request) || File.Exists(ack) || File.Exists(rejected))
                throw new BuildFailedException("Missing observer or stale checkpoint: " + phase);
            var row = new Request { phase = phase, nonce = Guid.NewGuid().ToString("N"),
                package = Path.GetFullPath(info.resolvedPath) };
            using (var hash = SHA256.Create())
                row.configSha256 = BitConverter.ToString(hash.ComputeHash(File.ReadAllBytes(config)))
                    .Replace("-", "").ToLowerInvariant();
            string temp = request + "." + row.nonce;
            File.WriteAllText(temp, JsonUtility.ToJson(row));
            File.Move(temp, request);
            var watch = Stopwatch.StartNew();
            while (watch.Elapsed.TotalSeconds < 120)
            {
                if (File.Exists(rejected))
                    throw new BuildFailedException("Observer rejected checkpoint: " + phase);
                if (File.Exists(ack))
                {
                    if (File.ReadAllText(ack) != row.nonce)
                        throw new BuildFailedException("Rejected checkpoint: " + phase);
                    return;
                }
                Thread.Sleep(50);
            }
            throw new BuildFailedException("Observer timeout: " + phase);
        }
    }
}
