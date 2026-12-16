"""Generate only the isolated captured-generic test inputs from pinned templates."""
from pathlib import Path
from hashlib import sha256

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1] / 'R03IR/PlayerProject'
PLAYER = 'R03CapturedGenericPlayer.cs'
OWNER = 'R03CapturedGenericAotOwner.cs'
PROBE = 'R03CapturedGenericPhysicalProbe.cpp'
PINS = {
    PLAYER: 'db534c3698593da6c506d7c7c8be565e746a624b76c4cb537d463854af5f8c34',
    OWNER: '0547ce057f4aee55364c0d96441a899e135632208ddd624c6f4f9cbbda036804',
    PROBE: 'fd161321743ef82afead59cdd69be32a6a69c0353fcba938c6bea762b41e0b42',
}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def read(path):
    require(path.resolve(strict=True) == path and path.is_file(), 'source path')
    return path.read_bytes()


def render():
    parts = {name: read(PROJECT / name) for name in PINS}
    for name, value in parts.items():
        require(sha256(value).hexdigest() == PINS[name], name)
    text = parts[PLAYER].decode()
    text = 'using System.Reflection;\n' + text
    text = text.replace('        private static bool s_started;',
                        read(HERE / 'CapturedEntry.cs.inc').decode() + '        private static bool s_started;')
    text = text.replace('                var request = JsonUtility.FromJson<Request>(\n'
                        '                    Encoding.UTF8.GetString(File.ReadAllBytes(path)));',
                        '                byte[] requestBytes = File.ReadAllBytes(path);\n'
                        '                var request = JsonUtility.FromJson<Request>(Encoding.UTF8.GetString(requestBytes));')
    start = text.index('                // A2:')
    end = text.index('\n', text.index('                R03_IR_Exit(0);', start))
    text = text[:start] + read(HERE / 'CapturedCalls.cs.inc').decode() + text[end:]
    require(text.count('File.ReadAllBytes(path)') == 1 and text.count('Hash(requestBytes)') == 1,
            'request binding')
    parts[PLAYER] = text.encode()
    probe = parts[PROBE]
    def insert(anchor, fragment):
        nonlocal probe
        require(probe.count(anchor) == 1, 'physical template anchor')
        probe = probe.replace(anchor, fragment + b'\n' + anchor)
    anchor = b'} // namespace r03_irg_captured'
    require(probe.count(anchor) == 1, 'checkpoint anchor')
    probe = probe.replace(anchor, anchor + b'\n' + read(HERE / 'CapturedCheckpoint.cpp.inc'))
    insert(b'    witness.guardAllowed = AssemblyShadow::AssertMethodIsActive(',
           b'    if (R03_CapturedCheckpoint(1) != 1) return Fault(-31);')
    insert(b'    if (!State(9, witness.afterState) || witness.guardAllowed)',
           b'    if (R03_CapturedCheckpoint(2) != 1) return Fault(-32);')
    parts[PROBE] = probe + b'\n' + read(HERE / 'CapturedSamples.cpp.inc')
    return parts


def render_vm():
    """Only annotate the existing diagnostic line in an isolated macOS copy."""
    source = read(HERE.parents[4] / 'il2cpp_plus/libil2cpp/vm/AssemblyShadow.cpp')
    require(sha256(source).hexdigest() ==
            '597f2ecb1d0a564a6d513f907345fc99fa5d77b675d67cafbb3f32c72f6b206a',
            'unexpected VM source')
    original = (b'                std::fprintf(stderr,\n'
                b'                    "[R03TerminalDenied] ordinal=%llu site=')
    replacement = (b'                uint64_t diagnosticTid = 0;\n'
                   b'                if (pthread_threadid_np(nullptr, &diagnosticTid)) diagnosticTid = 0;\n'
                   b'                std::fprintf(stderr,\n'
                   b'                    "[R03TerminalDenied] pid=%d tid=%llu ordinal=%llu site=')
    argument = b'                    static_cast<unsigned long long>(ordinal), site ? site : "null",'
    require(source.count(original) == source.count(argument) == 1, 'diagnostic log anchors')
    return (b'#include <pthread.h>\n#include <unistd.h>\n' +
            source.replace(original, replacement).replace(argument,
                b'                    static_cast<int>(::getpid()), static_cast<unsigned long long>(diagnosticTid),\n'
                + argument))


BASE = HERE.parents[1] / 'R03/PlayerProject'
SOURCES = {
    BASE/'R03Player.cs': '50084f29f61cfc8a0284b4d9f9dc04c6f5063354a2389f4a0491938c09164847',
    BASE/'AssemblyShadowR03Probe.cpp': '3c9290dcf231306a771a4b8a26f03112add1aeb7c0b44ff0e7a01330e47f4387',
    PROJECT/'R03TerminalPlayer.cs': '948c5f6f853525daa1e45cfb3200333a1bbecb62fd5a7552b43928029d0e5600',
    PROJECT/'R03EngineFrameDispatcher.cs': '5cb22fb7764115b8264d99026e920c6f2d79d3329846267f0112e83c1dafbc22',
    PROJECT/'R03InitializerObservationPlayer.cs': '8a709ccca64b654d3cb3b4f3d09c0aaadf7d6023ff34554b5059a216d2590514',
    PROJECT/'R03InitializerPreparedProbe.cpp': '6d1925c34f5fc13975d0bc011190abc1a69a54ed196a0fb85a1b3d986734705f',
    PROJECT/'R03InitializerObservationWriter.cpp': '81c6d268fd3e6cf884abedde27566bc9528e68a585958cba531082aa28241752',
    PROJECT/'R03FirstErrorB1Probe.cpp': 'e80e82a6e87cdeb6990d2f84c4f9210e3426ea7706e90fd331181cea0d8fa445',
}


def composite():
    """Return test-only compilation units in memory. No project installation."""
    files = render()
    for path, digest in SOURCES.items():
        data = read(path)
        require(sha256(data).hexdigest() == digest and path.name not in files, path.name)
        files[path.name] = data
    source = files.pop('AssemblyShadowR03Probe.cpp')
    for name in ('R03InitializerPreparedProbe.cpp', 'R03InitializerObservationWriter.cpp'):
        source += b'\n// Source-bound separate initializer part: ' + name.encode() + b'\n' + files.pop(name)
    source += (b'\n// Source-bound physical captured generic A2 extension '
               b'(test-only, no original source mutation)\n' + files.pop(PROBE) +
               b'\n// Source-bound native B1 originating-first-error witness '
               b'(test-only, not V2 transport)\n' + files.pop('R03FirstErrorB1Probe.cpp'))
    require(len(files) == 6 and all(k.endswith('.cs') for k in files), 'managed roster')
    return {**files, 'AssemblyShadowR03Probe.cpp': source, 'AssemblyShadow.cpp': render_vm()}
