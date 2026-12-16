        [Serializable] internal sealed class Capture
        {
            public FileHash[] before, after, assetsBefore, assetsConfigured, settingsBefore, settingsConfigured;
            public string receiptHash, arguments, nonce;
            public int pid;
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

        [Serializable] internal sealed class PackageRow
        {
            public string name, version, packageId, assetPath, resolvedPath;
            public int source;
            public bool direct;
        }

        [Serializable] internal sealed class ImportProof
        {
            public string phase, nonce, project, editor, version, manifest, lockHash, cache;
            public int pid;
            public PackageRow[] packages;
        }

        // The supervisor must validate this record independently while the same
        // Editor waits. The nonce correlates observations and grants no authority.
        internal static ImportProof InspectImport(string nonce)
        {
            string project = Path.GetFullPath(SettingsUtil.ProjectDir);
            if (project != @IMPORT_ROOT@ || !Guid.TryParseExact(nonce, "N", out var id) ||
                id == Guid.Empty || id.ToString("N") != nonce)
                throw new BuildFailedException("Invalid import identity.");
            CheckInputs(project);
            var rows = UnityEditor.PackageManager.PackageInfo.GetAllRegisteredPackages()
                .OrderBy(p => p.name, StringComparer.Ordinal)
                .Select(p => new PackageRow { name = p.name, version = p.version,
                    packageId = p.packageId, source = (int)p.source, direct = p.isDirectDependency,
                    assetPath = p.assetPath, resolvedPath = p.resolvedPath }).ToArray();
            if (rows.Length != 36 || rows.Select(p => p.name).Distinct().Count() != 36)
                throw new BuildFailedException("Unexpected package roster.");
            return new ImportProof { phase = "import-only", nonce = nonce, project = project,
                editor = EditorApplication.applicationPath, version = Application.unityVersion,
                pid = System.Diagnostics.Process.GetCurrentProcess().Id,
                manifest = ShadowHash.File(Path.Combine(project, "Packages/manifest.json")),
                lockHash = ShadowHash.File(Path.Combine(project, "Packages/packages-lock.json")),
                cache = ShadowHash.File(Path.Combine(project, "Library/PackageManager/ProjectCache")),
                packages = rows };
        }

        private static void CheckImport(string nonce, string reviewedJson)
        {
            if (JsonUtility.ToJson(InspectImport(nonce)) != reviewedJson)
                throw new BuildFailedException("Reviewed import changed.");
        }

        // A future independently admitted controller must own the project and capture.
        // There is intentionally no parameterless Unity invocation entry.
        internal static Capture InstallOnly(string admittedProject, string nonce, string reviewedJson, Action checkPermit)
        {
            string project = Path.GetFullPath(SettingsUtil.ProjectDir);
            if (project != @ROOT@ || admittedProject != project ||
                Application.unityVersion != "2022.3.62f2" ||
                Application.platform != RuntimePlatform.OSXEditor ||
                EditorUserBuildSettings.activeBuildTarget != BuildTarget.StandaloneOSX ||
                Directory.Exists(SettingsUtil.HybridCLRDataDir))
                throw new BuildFailedException("Require a fresh isolated install project.");
            CheckInputs(project);
            CheckImport(nonce, reviewedJson);
            var config = new BuildConfig { schemaVersion = 1, featureEnabled = true,
                diagnosticsLevel = 2, cppConfiguration = "Release" };
            var initialAssets = Inventory(Path.Combine(project, "Assets"));
            var initialSettings = Inventory(Path.Combine(project, "ProjectSettings"));
            Configure(config);
            var configuredAssets = Inventory(Path.Combine(project, "Assets"));
            var configuredSettings = Inventory(Path.Combine(project, "ProjectSettings"));
            var added = new[] { "R03.unity", "R03.unity.meta" };
            if (initialAssets.Any(f => added.Contains(f.path)) ||
                !added.All(name => configuredAssets.Any(f => f.path == name && f.size > 0)) ||
                !initialAssets.Select(f => f.path + ":" + f.sha256).SequenceEqual(
                    configuredAssets.Where(f => !added.Contains(f.path)).Select(f => f.path + ":" + f.sha256)))
                throw new BuildFailedException("Unexpected asset change.");
            var allowed = new[] { "ProjectSettings.asset", "EditorBuildSettings.asset", "HybridCLRSettings.asset", "SceneTemplateSettings.json" };
            CheckFile(project, "ProjectSettings/SceneTemplateSettings.json", "5baf593374ad67246277a435d8d0ded7167696eef6e05d2d245670e490625d8c");
            if (!initialSettings.All(f => configuredSettings.Any(g => g.path == f.path)) ||
                !initialSettings.Where(f => !allowed.Contains(f.path)).Select(f => f.path + ":" + f.sha256)
                    .SequenceEqual(configuredSettings.Where(f => !allowed.Contains(f.path))
                        .Select(f => f.path + ":" + f.sha256)))
                throw new BuildFailedException("Unexpected project setting change.");
            CheckInputs(project);
            CheckImport(nonce, reviewedJson);
            checkPermit();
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
            CheckImport(nonce, reviewedJson);
            return new Capture { nonce = nonce, pid = System.Diagnostics.Process.GetCurrentProcess().Id,
                assetsBefore = initialAssets, assetsConfigured = configuredAssets,
                settingsBefore = initialSettings, settingsConfigured = configuredSettings,
                before = before, after = after, receiptHash = installed,
                arguments = PlayerSettings.GetAdditionalIl2CppArgs() };
        }
