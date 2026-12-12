// Focused test only. Pre-open before an operation which can deny all later
// managed calls, including encoders, logging and Unity's managed quit handler.
#if HYBRIDCLR_R03_RUNTIME_PROBE && HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
namespace r03_terminal_tail
{
using namespace il2cpp::vm;
static int fd = -1;
static char first[131072], second[131072];

static void Put(const std::string& data)
{
    if (fd < 0 || data.size() > 16 * 1024 * 1024) std::_Exit(81);
    size_t n = 0;
    while (n < data.size())
    {
        const ssize_t written = ::write(fd, data.data() + n, data.size() - n);
        if (written < 0 && errno == EINTR) continue;
        if (written <= 0) std::_Exit(82);
        n += static_cast<size_t>(written);
    }
}

static std::string Capture()
{
    AssemblyShadowState state;
    std::string diagnostics, recovery;
    if (AssemblyShadow::GetState(state) != AssemblyShadowError::Success ||
        AssemblyShadow::GetDiagnosticsJson(diagnostics) != AssemblyShadowError::Success ||
        AssemblyShadow::GetRecoveryInfoJson(recovery) != AssemblyShadowError::Success ||
        diagnostics.empty() || recovery.empty()) std::_Exit(83);
    return "{\"stateCode\":" + std::to_string(static_cast<int>(state)) +
        ",\"diagnosticsCode\":0,\"diagnostics\":" + AssemblyShadowDiagnostics::Quote(diagnostics) +
        ",\"recoveryCode\":0,\"recovery\":" + AssemblyShadowDiagnostics::Quote(recovery) + "}";
}

static void Probe(const char* name, char* bytes, int capacity)
{
    int32_t count = R03_ReadRuntimeProbe(bytes, capacity);
    Put(std::string(",\"") + name + "Return\":" + std::to_string(count));
    if (count < 1 || count >= capacity) std::_Exit(84);
    Put(std::string(",\"") + name + "\":" + AssemblyShadowDiagnostics::Quote(std::string(bytes, count)));
}
}

extern "C" IL2CPP_EXPORT int32_t R03_TailOpen(const char* path, const char* prior)
{
    using namespace r03_terminal_tail;
    if (!path || !prior || fd != -1) return 0;
    fd = ::open(path, O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW, 0600);
    if (fd < 0) return 0;
    try
    {
        Put(std::string("{\"kind\":\"R03FocusedNativeTailV1\",\"pid\":") +
            std::to_string(::getpid()) + ",\"prior\":" + prior);
        return ::fsync(fd) == 0 ? 1 : 0;
    }
    catch (...) { return 0; }
}

extern "C" IL2CPP_EXPORT void R03_TailFinish(int32_t guard, int32_t code)
{
    using namespace r03_terminal_tail;
    try
    {
        if (guard == 1)
        {
            char method[16384];
            int n = R03_ObserveMethod("Methods", "R03", "Node", "Keep", 1, method, sizeof(method));
            if (n < 1 || n >= static_cast<int>(sizeof(method))) std::_Exit(85);
            Put(",\"method\":" + AssemblyShadowDiagnostics::Quote(std::string(method, n)));
            Probe("first", first, sizeof(first));
            Put(",\"phase\":\"Completed\"");
        }
        else
        {
            Put(",\"validateCode\":" + std::to_string(code) + ",\"before\":" + Capture());
            char small[16];
            const int result = R03_ReadRuntimeProbe(small, sizeof(small));
            Put(",\"smallCapacity\":16,\"smallReturn\":" + std::to_string(result) +
                ",\"afterSmall\":" + Capture());
            Probe("first", first, sizeof(first));
            Put(",\"afterFirst\":" + Capture());
            Probe("second", second, sizeof(second));
            Put(",\"afterSecond\":" + Capture());
        }
        Put(",\"final\":" + Capture() + "}\n");
        if (::fsync(fd) || ::close(fd)) std::_Exit(86);
        std::_Exit(0);
    }
    catch (...) { std::_Exit(87); }
}
#endif
