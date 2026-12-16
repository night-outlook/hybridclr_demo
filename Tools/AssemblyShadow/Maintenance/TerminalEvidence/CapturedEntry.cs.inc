        [DllImport("__Internal", CallingConvention = CallingConvention.Cdecl)]
        private static extern int R03_IR_BindActiveField(IntPtr handle);
        [DllImport("__Internal", CallingConvention = CallingConvention.Cdecl)]
        private static extern int R03_SampleOpen(string path, string digest);
        [DllImport("__Internal", CallingConvention = CallingConvention.Cdecl)]
        private static extern int R03_Sample(int ordinal, int caught, int canary);

        private static int counter;
        [Preserve]
        private static void CountCall() { ++counter; }
