        [Serializable] internal sealed class Capture
        {
            public FileHash[] before, after;
            public string receiptHash, arguments;
        }

        private static void CheckFile(string root, string relative, string expected)
        {
            string path = Path.Combine(root, relative);
            if ((File.GetAttributes(path) & FileAttributes.ReparsePoint) != 0 ||
                ShadowHash.File(path) != expected)
                throw new BuildFailedException("Install input mismatch: " + relative);
        }

        private static void CheckInputs(string project)
        {
@CHECKS@        }

        // A future independently admitted controller must own the project and capture.
        // There is intentionally no parameterless Unity invocation entry.
        internal static Capture InstallOnly(string admittedProject)
        {
            string project = Path.GetFullPath(SettingsUtil.ProjectDir);
            if (project != @ROOT@ || admittedProject != project ||
                Application.unityVersion != "2022.3.62f2" ||
                Application.platform != RuntimePlatform.OSXEditor ||
                EditorUserBuildSettings.activeBuildTarget != BuildTarget.StandaloneOSX ||
                Directory.Exists(SettingsUtil.HybridCLRDataDir))
                throw new BuildFailedException("Require a fresh isolated install project.");
            CheckInputs(project);
            var config = new BuildConfig { schemaVersion = 1, featureEnabled = true,
                diagnosticsLevel = 2, cppConfiguration = "Release" };
            Configure(config);
            CheckInputs(project);
            PinnedSourceInstaller.Install();
            string native = Path.GetFullPath(Path.Combine(SettingsUtil.LocalIl2CppDir, "libil2cpp"));
            if (native != Path.Combine(project, "HybridCLRData/LocalIl2CppData-OSXEditor/il2cpp/libil2cpp"))
                throw new BuildFailedException("Unexpected native root.");
            string receipt = Path.Combine(native, "assembly-shadow-install.json");
            string installed = ShadowHash.File(receipt);
            CheckFile(native, "vm/AssemblyShadow.cpp", "@VM@");
            CheckFile(native, "hybridclr/generated/libil2cpp-version.txt",
                "21ff4a6aabf9e962c439c0508dd64f3a6c1a42337c79e872eb02f46b6f89160a");
            var before = Inventory(native);
            if (before.Length != 1030)
                throw new BuildFailedException("Unexpected installed file count.");
            const string probe = "vm/AssemblyShadowR03Probe.cpp";
            CheckInputs(project);
            File.Copy(Path.Combine(project, "diagnostic", probe), Path.Combine(native, probe), false);
            var after = Inventory(native);
            VerifyCore(before, after);
            CheckFile(native, probe, "@PROBE@");
            CheckFile(native, "assembly-shadow-install.json", installed);
            if (after.Length != before.Length + 1 ||
                !before.Select(f => f.path + ":" + f.sha256).SequenceEqual(
                    after.Where(f => f.path != probe).Select(f => f.path + ":" + f.sha256)))
                throw new BuildFailedException("Only the probe may be added.");
            CheckInputs(project);
            return new Capture { before = before, after = after, receiptHash = installed,
                arguments = PlayerSettings.GetAdditionalIl2CppArgs() };
        }
