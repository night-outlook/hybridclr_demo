        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        private delegate int CaptureDelegate();
        private static readonly CaptureDelegate capture = Capture;
        [DllImport("__Internal", CallingConvention = CallingConvention.Cdecl)]
        private static extern int R03_RegisterPair(CaptureDelegate fn);
        private static object receiver;
        private static MethodInfo keep;
        private static Func<int> cached;

        [AOT.MonoPInvokeCallback(typeof(CaptureDelegate))]
        private static int Capture()
        {
            int stage = 0;
            try
            {
                var witness = Type.GetType("R03.TerminalWitness, Methods", true);
                stage = 1;
                receiver = witness.GetField("Instance").GetValue(null);
                cached = (Func<int>)witness.GetField("CachedKeep").GetValue(null);
                stage = 2;
                var node = receiver.GetType();
                keep = node.GetMethod("Keep", Type.EmptyTypes);
                var field = node.GetField("stable", BindingFlags.Instance | BindingFlags.NonPublic);
                Need(ReferenceEquals(cached.Target, receiver) && keep != null &&
                     (int)field.GetValue(receiver) == 3, "Published callback target");
                stage = 3;
                int reflected = (int)keep.Invoke(receiver, null);
                int first = (int)field.GetValue(receiver);
                stage = 4;
                int delegated = cached();
                int last = (int)field.GetValue(receiver);
                R03_IRW_Trace(303, reflected, first, delegated, last);
                return reflected == 42 && first == 4 && delegated == 42 && last == 5 ? 1 : -1;
            }
            catch (Exception) { R03_IRW_Trace(304, stage, 0, 0, 0); return -2; }
        }
