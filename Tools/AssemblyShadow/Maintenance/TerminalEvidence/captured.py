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
    parts[PROBE] += b'\n' + read(HERE / 'CapturedSamples.cpp.inc')
    return parts
