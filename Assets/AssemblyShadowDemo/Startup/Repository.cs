using System;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Text;

namespace AssemblyShadow.Startup
{
    // Private local macOS volume. One installer and one startup owner.
    internal sealed class Repository : IDisposable
    {
        [DllImport("libc")] static extern int rename(string from, string to);
        [DllImport("libc")] static extern int open(string path, int flags);
        [DllImport("libc")] static extern int close(int fd);
        [DllImport("libc")] static extern int fsync(int fd);
        [DllImport("libc")] static extern int flock(int fd, int flags);
        readonly string root;
        readonly Anchor anchor;
        readonly Action<string> log;
        int dir = -1;
        long serial;
        string ready = "-", good = "-", attempt = "-";
        string FileAt(string name) => Path.Combine(root, name);
        static void Require(bool ok) { if (!ok) throw new IOException("AS09 persistent state"); }

        public Repository(string path, Anchor trust, Action<string> trace)
        {
            anchor = trust;
            log = trace;
            root = Path.GetFullPath(path);
            Directory.CreateDirectory(root);
            Require((File.GetAttributes(root) & FileAttributes.ReparsePoint) == 0);
            dir = open(root, 0x100); // Darwin O_NOFOLLOW
            try
            {
                Require(dir >= 0 && flock(dir, 2 | 4) == 0);
                foreach (string entry in Directory.GetFileSystemEntries(root))
                    Require((File.GetAttributes(entry) & FileAttributes.ReparsePoint) == 0);
                File.Delete(FileAt("incoming"));
                if (Directory.GetFileSystemEntries(root, "state").Length != 0)
                {
                    Require(new FileInfo(FileAt("state")).Length <= 512);
                    string[] f = File.ReadAllText(FileAt("state")).Split(' ');
                    Require(f.Length == 6 && long.TryParse(f[0], NumberStyles.None, CultureInfo.InvariantCulture, out serial));
                    ready = f[1]; good = f[2]; attempt = f[3];
                    Require(f[5] == Delivery.Hash(Encoding.ASCII.GetBytes(string.Join(" ", f.Take(5)))));
                    Require(new[] { ready, good }.All(x => x == "-" || (x.Length == 64 && x.All(Uri.IsHexDigit))));
                    if (attempt != "-")
                    {
                        log("Interrupted " + f[4]);
                        Require(attempt == "baseline" || attempt == ready || attempt == good);
                        Failed();
                    }
                }
                foreach (string slot in Directory.GetFiles(root, "*.complete"))
                {
                    string id = Path.GetFileNameWithoutExtension(slot);
                    if (id.Length == 64 && id.All(Uri.IsHexDigit) && id != good && id != ready) File.Delete(slot);
                }
            }
            catch { Dispose(); throw; }
        }

        void Publish(string tmp, string dest)
        {
            Require(rename(FileAt(tmp), FileAt(dest)) == 0 && fsync(dir) == 0);
        }

        FileStream New(string name)
        {
            File.Delete(FileAt(name));
            return new FileStream(FileAt(name), FileMode.CreateNew, FileAccess.Write, FileShare.None);
        }

        public void Save(string phase)
        {
            string payload = string.Join(" ", serial.ToString(CultureInfo.InvariantCulture), ready, good, attempt, phase);
            byte[] bytes = Encoding.ASCII.GetBytes(payload + " " + Delivery.Hash(Encoding.ASCII.GetBytes(payload)));
            using (var file = New("state.tmp"))
            {
                file.Write(bytes, 0, bytes.Length);
                file.Flush(true);
            }
            Publish("state.tmp", "state");
            log(phase);
        }

        public void Install(Func<Stream> fetch)
        {
            if (fetch == null) return;
            VersionSet set = null;
            for (int i = 0; i < 2; i++)
            {
                try
                {
                    using (var output = New("incoming"))
                    using (var source = fetch())
                    {
                        set = Delivery.Verify(source, anchor, output);
                        output.Flush(true);
                    }
                    break;
                }
                catch (Exception e) when (e is IOException || e is InvalidDataException ||
                    e is System.Security.Cryptography.CryptographicException || e is System.Net.WebException)
                {
                    set = null;
                    log("Rejected " + e.GetType().Name);
                }
            }
            if (set == null || set.Sequence <= serial) { File.Delete(FileAt("incoming")); return; }
            log("Verified");
            serial = set.Sequence;
            if (set.Order.Length == 0)
            {
                ready = good = "-";
                Save("Disabled");
                File.Delete(FileAt("incoming"));
                return;
            }
            ready = set.Digest;
            Publish("incoming", ready + ".complete");
            log("Complete");
            Save("Ready");
        }

        public VersionSet Select()
        {
            foreach (string id in new[] { ready, good })
            {
                if (id == "-") continue;
                try
                {
                    VersionSet set;
                    using (var input = File.OpenRead(FileAt(id + ".complete")))
                        set = Delivery.Verify(input, anchor);
                    Require(set.Digest == id && set.Order.Length > 0 && set.Sequence <= serial);
                    return set;
                }
                catch (Exception e) when (e is IOException || e is InvalidDataException ||
                    e is System.Security.Cryptography.CryptographicException)
                {
                    log("Corrupt " + id);
                    attempt = id;
                    Failed();
                }
            }
            return null;
        }

        public void Start(VersionSet set)
        {
            attempt = set?.Digest ?? "baseline";
            Save("Starting");
        }

        public void Failed()
        {
            if (attempt == ready) ready = "-";
            if (attempt == good) good = "-";
            attempt = "-";
            Save("Failed");
        }

        public void Healthy()
        {
            if (attempt != "baseline") good = attempt;
            ready = attempt = "-";
            Save("Healthy");
        }

        public void Dispose()
        {
            if (dir >= 0) close(dir);
            dir = -1;
        }
    }
}
