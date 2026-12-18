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
                // Uncommitted health always recovers the prior BusinessStarted attempt.
                if (Exists("health.pending")) RestoreAttempt();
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
                if (Exists("control.pending"))
                {
                    VersionSet control;
                    using (var input = File.OpenRead(FileAt("control.pending")))
                        control = Delivery.Verify(input, anchor, recoverControl: true);
                    Disable(control);
                }
                foreach (string slot in Directory.GetFiles(root, "*.complete"))
                {
                    string id = Path.GetFileNameWithoutExtension(slot);
                    if (id.Length == 64 && id.All(Uri.IsHexDigit) && id != good && id != ready) File.Delete(slot);
                }
            }
            catch { Dispose(); throw; }
        }

        static string Journal(string payload)
            => payload + " " + Delivery.Hash(Encoding.ASCII.GetBytes(payload));

        void RestoreAttempt()
        {
            Require(new FileInfo(FileAt("health.pending")).Length <= 512 &&
                    new FileInfo(FileAt("state")).Length <= 512);
            string backup = File.ReadAllText(FileAt("health.pending"));
            string visible = File.ReadAllText(FileAt("state"));
            string[] f = backup.Split(' ');
            Require(f.Length == 6 && f[4] == "BusinessStarted" && f[3] != "-" &&
                    backup == Journal(string.Join(" ", f.Take(5))));
            string selected = f[3] == "baseline" ? f[2] : f[3];
            Require(visible == backup || visible == Journal(f[0] + " - " + selected + " - Healthy"));
            Publish("health.pending", "state");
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

        bool Exists(string name) => Directory.GetFileSystemEntries(root, name).Length != 0;

        void Backup(string name, byte[] bytes)
        {
            using (var file = New("pending.tmp"))
            {
                file.Write(bytes, 0, bytes.Length);
                file.Flush(true);
            }
            Publish("pending.tmp", name);
        }

        void ClearControl()
        {
            File.Delete(FileAt("control.pending"));
            Require(fsync(dir) == 0);
        }

        void Disable(VersionSet control)
        {
            if (control.Sequence > serial)
            {
                serial = control.Sequence;
                ready = good = "-";
                Save("Disabled");
            }
            // Also sync a rename left uncertain by the previous process.
            Require(fsync(dir) == 0);
            log("ControlClear");
            ClearControl();
        }

        public void Save(string phase)
        {
            string payload = string.Join(" ", serial.ToString(CultureInfo.InvariantCulture), ready, good, attempt, phase);
            byte[] bytes = Encoding.ASCII.GetBytes(Journal(payload));
            using (var file = New("state.tmp"))
            {
                file.Write(bytes, 0, bytes.Length);
                file.Flush(true);
            }
            if (phase == "Healthy" || phase == "Disabled") log(phase + "BeforeRename");
            Require(rename(FileAt("state.tmp"), FileAt("state")) == 0);
            if (phase == "Healthy" || phase == "Disabled") log(phase + "DirectorySync");
            Require(fsync(dir) == 0);
            if (phase != "Healthy") log(phase);
        }

        public void Install(Func<Stream> fetch)
        {
            if (fetch == null) return;
            VersionSet set = null;
            for (int i = 0; i < 2; i++)
            {
                bool fenced = false;
                try
                {
                    using (var output = New("incoming"))
                    using (var source = fetch())
                    {
                        set = Delivery.Verify(source, anchor, output, bytes =>
                        {
                            fenced = true;
                            Backup("control.pending", bytes);
                            log("ControlCaptured");
                        }, () =>
                        {
                            ClearControl();
                            fenced = false;
                        }, beforeControlCopy: () => log("ControlCopy"));
                        if (fenced) log("ControlFlush");
                        output.Flush(true);
                        if (fenced) log("ControlDispose");
                    }
                    break;
                }
                catch (Exception e) when (e is IOException || e is InvalidDataException ||
                    e is System.Security.Cryptography.CryptographicException || e is System.Net.WebException)
                {
                    if (fenced) throw; // Never retry or select over an unresolved control.
                    set = null;
                    log("Rejected " + e.GetType().Name);
                }
            }
            if (set != null && set.Order.Length == 0)
            {
                log("Verified");
                Disable(set);
                File.Delete(FileAt("incoming"));
                return;
            }
            if (set == null || set.Sequence <= serial) { File.Delete(FileAt("incoming")); return; }
            log("Verified");
            serial = set.Sequence;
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
            Backup("health.pending", File.ReadAllBytes(FileAt("state")));
            if (attempt != "baseline") good = attempt;
            ready = attempt = "-";
            Save("Healthy");
            // Logical commit for process restart. No power-loss guarantee.
            log("HealthUnlink");
            File.Delete(FileAt("health.pending"));
            try { log("Healthy"); } catch { /* committed */ }
        }

        public void Dispose()
        {
            if (dir >= 0) close(dir);
            dir = -1;
        }
    }
}
