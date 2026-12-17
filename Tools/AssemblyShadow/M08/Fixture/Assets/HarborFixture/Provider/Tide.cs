namespace Harbor.Provider
{
    public static class Tide
    {
        public static int Read()
        {
#if HARBOR_PATCH_V2
            return 20;
#else
            return 10;
#endif
        }
    }
}
