        // Generated only in a fresh supervised install project.
        public static void ImportAndInstall()
        {
            const string nonce = "@NONCE@";
            string project = Path.GetFullPath(SettingsUtil.ProjectDir);
            string channel = Directory.GetParent(project).FullName;
            string json = JsonUtility.ToJson(InspectImport(nonce));
            Publish(channel, "proof", json);
            string permit = Path.Combine(channel, "continue");
            var timer = System.Diagnostics.Stopwatch.StartNew();
            while (!File.Exists(permit))
            {
                if (timer.Elapsed.TotalSeconds > 120 || File.Exists(Path.Combine(channel, "stop")))
                    throw new BuildFailedException("Import checkpoint declined or timed out.");
                Thread.Sleep(100);
            }
            if (File.ReadAllText(permit) != json)
                throw new BuildFailedException("Import checkpoint changed.");
            var receipt = InstallOnly(project, nonce, json);
            Publish(channel, "capture", JsonUtility.ToJson(receipt));
        }

        private static void Publish(string channel, string name, string json)
        {
            string path = Path.Combine(channel, name);
            using (var stream = new FileStream(path + ".tmp", FileMode.CreateNew, FileAccess.Write))
            {
                byte[] bytes = System.Text.Encoding.UTF8.GetBytes(json);
                stream.Write(bytes, 0, bytes.Length);
                stream.Flush(true);
            }
            File.Move(path + ".tmp", path);
        }
