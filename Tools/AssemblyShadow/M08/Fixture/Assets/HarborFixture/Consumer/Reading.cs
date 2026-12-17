using Harbor.Provider;

namespace Harbor.Consumer
{
    public static class Reading
    {
#if HARBOR_PATCH_V1 && HARBOR_PATCH_V2
#error Select exactly one Harbor patch version, or neither for baseline.
#endif
        public static int Read()
        {
#if HARBOR_PATCH_V1 || HARBOR_PATCH_V2
            return Tide.Read() + 2;
#else
            return Tide.Read() + 1;
#endif
        }
    }
}
