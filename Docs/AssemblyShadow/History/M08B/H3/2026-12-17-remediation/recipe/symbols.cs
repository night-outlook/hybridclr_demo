        public static void SymbolPrepare() { SymbolProbe(ShadowDelivery.Prepare, false); }
        public static void SymbolReopen() { SymbolProbe(ShadowDelivery.Reopen, true); }
        static void SymbolProbe(Action action, bool reopen)
        {
            string root = Path.GetFullPath("HybridCLRData/AssemblyShadow/Patches/StandaloneOSX");
            string source = Path.Combine(root, "P04/Compile/Snapshot/Assemblies/AssemblyA.Implementation.Internal.pdb");
            byte[] bytes = File.ReadAllBytes(source);
            foreach (bool missing in new[]{true, false})
            {
                try
                {
                    if (missing) File.Delete(source);
                    else
                    {
                        byte[] other = (byte[])bytes.Clone();
                        other[0] ^= 1;
                        File.WriteAllBytes(source, other);
                    }
                    try { action(); throw new InvalidOperationException("Accepted invalid captured symbols"); }
                    catch (FileNotFoundException e) when (missing && e.FileName == source)
                    { Debug.Log("H3 symbols missing " + e.FileName); }
                    catch (ShadowBuildException e) when (!missing && e.Code == "SnapshotPdbMismatch")
                    { Debug.Log("H3 symbols changed " + e.Message); }
                    if (Directory.Exists(Path.Combine(root,"Candidates/P04")) != reopen ||
                        Directory.Exists(Path.Combine(root,"Development/P04")) ||
                        Directory.GetFiles(root,"development-ready.json",SearchOption.AllDirectories).Length != 0)
                        throw new InvalidOperationException("Unexpected publication");
                }
                finally
                {
                    File.WriteAllBytes(source, bytes);
                    if (!bytes.SequenceEqual(File.ReadAllBytes(source))) throw new IOException(source);
                }
            }
            Debug.Log("H3 symbols restored, no ready before control " + ShadowHash.Bytes(bytes));
            action();
        }
