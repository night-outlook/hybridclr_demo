// Append after the committed physical probe in an isolated Release ON build.
#if HYBRIDCLR_R03_RUNTIME_PROBE && HYBRIDCLR_ENABLE_ASSEMBLY_SHADOW
namespace r03_call_samples {
static int fd = -1;
static int next = 0;
static char request[65] = {};
static std::string recovery;
}


extern "C" IL2CPP_EXPORT int32_t R03_CapturedBoundary(int32_t step, int32_t end)
{
    using namespace r03_call_samples;
    static int32_t sequence = 0;
    if (r03_calls::current() != r03_calls::thread || !r03_calls::thread ||
        step < 1 || step > 4 || end < 0 || end > 1 ||
        step != next || sequence != (step-1)*2+end) return 0;
    if (std::fprintf(stderr, "[R03Attempt] pid=%d tid=%llu step=%d end=%d request=%s\n",
        static_cast<int>(::getpid()), static_cast<unsigned long long>(r03_calls::thread),
        step, end, request) < 0 || std::fflush(stderr)) return 0;
    ++sequence;
    return 1;
}

extern "C" IL2CPP_EXPORT int32_t R03_SampleOpen(const char* path, const char* digest)
{
    namespace sample = r03_call_samples;
    if (!path || path[0] != '/' || !digest || std::strlen(digest) != 64 ||
        std::strspn(digest, "0123456789abcdef") != 64 || sample::fd != -1 || sample::next != 0)
        return 0;
    std::memcpy(sample::request, digest, 65);
    sample::fd = ::open(path, O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW | O_CLOEXEC, 0600);
    return sample::fd >= 0 ? 1 : 0;
}

extern "C" IL2CPP_EXPORT int32_t R03_Sample(int32_t step, int32_t caught, int32_t canary)
{
    using namespace il2cpp::vm;
    namespace sample = r03_call_samples;
    const int fd = sample::fd;
    if (fd < 0 || step != sample::next || step < 0 || step > 4 ||
        caught != (step > 0 && step < 4 ? 1 : 0) || canary != 1) return 0;
    sample::next = -1;
    if (R03_CapturedCheckpoint(3 + step) != 1) return 0;
    try
    {
        int32_t field = -1;
        std::string recovery, general, execution;
        if (R03_IR_ReadActiveField(&field) != 1 || field != 2 ||
            AssemblyShadow::GetRecoveryInfoJson(recovery) != AssemblyShadowError::Success ||
            recovery.empty() || recovery.size() > 8192) return 0;
        if (!step) sample::recovery = recovery;
        if (sample::recovery != recovery) return 0;
        if (step == 4)
        {
            if (AssemblyShadow::GetDiagnosticsJson(general) != AssemblyShadowError::Success ||
                general.empty() || general.size() > 16*1024*1024 ||
                AssemblyShadow::GetExecutionDiagnosticsJson(execution) != AssemblyShadowError::Success ||
                execution.empty() || execution.size() > 16*1024*1024) return 0;
            std::string end;
            if (AssemblyShadow::GetRecoveryInfoJson(end) != AssemblyShadowError::Success ||
                end != recovery) return 0;
        }
        char header[384];
        int n = std::snprintf(header, sizeof header,
            "{\"pid\":%d,\"request\":\"%s\",\"step\":%d,\"caught\":%d,"
            "\"field\":%d,\"canary\":%d,\"recovery\":",
            static_cast<int>(::getpid()), sample::request, step, caught, field, canary);
        if (n <= 0 || static_cast<size_t>(n) >= sizeof header) return 0;
        std::string row(header);
        row += recovery;
        if (step == 4) row += ",\"general\":" + general + ",\"execution\":" + execution;
        row += "}\n";
        if (!r03_irg_captured::WriteAll(fd, row.data(), row.size()) || ::fsync(fd)) return 0;
        if (step == 4)
        {
            sample::fd = -1;
            if (::close(fd)) return 0;
        }
        if (std::fprintf(stderr, "[R03CallSample] pid=%d step=%d request=%s\n",
            static_cast<int>(::getpid()), step, sample::request) < 0 || std::fflush(stderr)) return 0;
        sample::next = step + 1;
        return 1;
    }
    catch (...) { return 0; }
}
#endif
