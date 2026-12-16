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
