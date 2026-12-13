"""Metadata-only Assembly.Load controls alongside the existing Layout baseline.

The M matrix alone observes native modifier counts. IL2CPP RuntimeModule::GetGuidInternal
is a no-op, so the MVID here is explicitly from the same checked bytes passed to Load.
"""
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import uuid

from build_capture import HERE, canonical_path, file, read, require, sha
from batch_contract import integer, loads, verify_raw
import focused_tail
from m04_metadata import read_identity_bytes
from retained_handles import exact

CASES = ('M07-ordinary-baseline', 'M07-ordinary-target')
INPUTS = {
    CASES[0]: ('baseline', 'M07OrdPlain', 976),
    CASES[1]: ('target', 'M07OrdModRq', 1024),
}
PLAYER = HERE.parent/'R03/PlayerProject/R03Player.cs'
RELATIVE = 'Assets/R03Player.cs'
CLASS = """
        [Serializable] private sealed class OrdinaryLoad
        {
            public string kind = "M07OrdinaryLoad";
            public string inputMvid, inputSha256, assembly, owner, method, parameter, returnType;
            public int token;
        }
"""
BRANCH = """
                if (request.caseId == "M07-ordinary-baseline" || request.caseId == "M07-ordinary-target")
                {
                    result.phase = "OrdinaryLoad";
                    bool plain = request.caseId == "M07-ordinary-baseline";
                    string name = plain ? "M07OrdPlain" : "M07OrdModRq";
                    if (!request.noPatch || request.invokeAssembly != "Layout" || request.observeMethod ||
                        request.oldExecutionGuard || request.producerControl || bytes.Count != 1 ||
                        request.dlls[0].name != name || request.roots.Length != 1 || request.roots[0] != name ||
                        bytes[0].Length != 2048 || AppDomain.CurrentDomain.GetAssemblies().Any(a => a.GetName().Name == name))
                        throw new InvalidDataException("Wrong ordinary input or assembly already loaded.");
                    byte[] guid = new byte[16];
                    Buffer.BlockCopy(bytes[0], plain ? 976 : 1024, guid, 0, guid.Length);
                    Assembly loaded = Assembly.Load(bytes[0]);
                    Type node = loaded.GetType("R03.Node", true);
                    MethodInfo keep = node.GetMethod("Keep", BindingFlags.Instance | BindingFlags.Public | BindingFlags.DeclaredOnly);
                    if (loaded.GetName().Name != name || node.Assembly != loaded || keep == null ||
                        keep.DeclaringType != node || keep.IsGenericMethod || keep.GetParameters().Length != 1)
                        throw new InvalidDataException("Wrong ordinary method.");
                    result.nativeMethod = JsonUtility.ToJson(new OrdinaryLoad {
                        inputMvid = new Guid(guid).ToString("D"), inputSha256 = Hash(bytes[0]),
                        assembly = loaded.GetName().Name, owner = keep.DeclaringType.FullName, method = keep.Name,
                        token = keep.MetadataToken, parameter = keep.GetParameters()[0].ParameterType.FullName,
                        returnType = keep.ReturnType.FullName
                    });
                }
"""


def _player(focused):
    source = file(PLAYER)
    text, origin = source.read_text(), 'Primary source'
    if focused:
        for anchor, insert in (('        private static bool started;', focused_tail.ARM),
                               ('                if (!Call("Validate",', focused_tail.REJECT),
                               ('                    byte[] buffer = new byte[16384];', focused_tail.GUARD)):
            require(text.count(anchor) == 1, 'Unexpected focused Player source')
            text = text.replace(anchor, insert + anchor)
        origin = dict(kind='IsolatedNativeTail', sourceSha256=sha(source),
                      instrumentSha256=sha(file(focused_tail.__file__)))
    original = text.encode()
    for anchor, insert in (('        private static bool started;', CLASS),
                           ('                if (request.noPatch)', BRANCH)):
        require(text.count(anchor) == 1, 'Unexpected ordinary Player source')
        text = text.replace(anchor, insert + anchor)
    return original, origin, text.encode()


def _validate(project, config, focused, *, staged):
    player, manifest = file(project/RELATIVE), file(project/'source-inputs.json')
    data = config if type(config) is dict else read(config)
    require(project.name in ('candidate-release', 'candidate-off') and
            focused is (project.name == 'candidate-release') and data['featureEnabled'] is focused and
            data['cppConfiguration'] == 'Release' and data['diagnosticsLevel'] == (2 if focused else 0) and
            data['projectPath'] == str(project) and data['sourceManifestSha256'] == sha(manifest),
            'Wrong ordinary project or manifest')
    record = read(manifest)
    rows = [r for r in record['files'] if r['path'] == RELATIVE]
    original, origin, instrumented = _player(focused)
    updated = dict(kind='M07OrdinaryLoad', original=origin, sourceSha256=hashlib.sha256(original).hexdigest(),
                   instrumentSha256=sha(file(__file__)))
    require(len(rows) == 1 and player.read_bytes() == (instrumented if staged else original) and
            rows[0] == dict(path=RELATIVE, sha256=sha(player), origin=updated if staged else origin),
            'Wrong ordinary Player or origin')
    return player, instrumented, rows[0], updated, manifest, record, data


def instrument(project, config):
    file(project/'.r03-isolated-project')
    focused = project.name == 'candidate-release'
    player, text, row, origin, manifest, record, data = _validate(project, config, focused, staged=False)
    require(all(p.stat().st_nlink == 1 for p in (player, manifest, file(config))), 'Linked project input')
    player.write_bytes(text)
    row.update(sha256=sha(player), origin=origin)
    manifest.write_text(json.dumps(record, indent=2, sort_keys=True)+'\n')
    data['sourceManifestSha256'] = sha(manifest)
    config.write_text(json.dumps(data, indent=2, sort_keys=True)+'\n')
    check(project, config, focused)


def check(project, config, focused):
    _validate(project, config, focused, staged=True)


@lru_cache(maxsize=2)
def _fixture(label):
    from admission_inventory import fixture
    require(label in INPUTS, 'Unknown ordinary case')
    side, name, offset = INPUTS[label]
    source = fixture('M07', side)
    old = source['data']
    require(old.count(b'R03Contract') == 2 and old.count(b'R03Contract.dll\0') == 1 and
            old.count(b'R03Contract\0') == 1 and len(name) == len('R03Contract'),
            'Wrong ordinary rename sites')
    data = old.replace(b'R03Contract', name.encode())
    identity = read_identity_bytes(old)
    identity.update(name=name, fullName=identity['fullName'].replace('R03Contract', name))
    require(read_identity_bytes(data) == identity and
            uuid.UUID(bytes_le=data[offset:offset+16]) == uuid.UUID(source['mvid']),
            'Changed M07 metadata or input GUID offset')
    return data, source['sha256'], source['mvid']


def target(folder, label, create=False):
    data, _, _ = _fixture(label)
    name = INPUTS[label][1]
    if create:
        canonical_path(folder.parent, directory=True)
        folder.mkdir(mode=0o700, exist_ok=True)
    parent = canonical_path(folder, directory=True)/label
    path = parent/(name+'.dll')
    if create:
        parent.mkdir(mode=0o700)
        with path.open('xb') as stream:
            stream.write(data)
        path.chmod(0o400)
    require(file(path).read_bytes() == data, 'Changed ordinary DLL')
    return dict(name=name, path=str(path), sha256=hashlib.sha256(data).hexdigest())


def _state(raw, enabled, name):
    code = 0 if enabled else 1
    exact([raw[k] for k in ('finalState', 'diagnosticsCode', 'recoveryCode', 'exception', 'exceptionType',
                            'exceptionStack', 'rejectionProbe', 'invocationResult', 'delegateResult', 'warmAllocationCount')],
          [0, code, code, '', '', '', '', 41, 41, 10000], 'Wrong ordinary baseline')
    diag = loads(raw['diagnostics'])
    expected = dict(schemaVersion=1, enabled=enabled, runtimeAbiVersion=2, stateCode=0, state='Disabled',
                    lastError=code, detail='', baselineBuildId='', patchId='', generation=0, expected=0,
                    staged=0, retainedBytes=0, closureLoadOrder=[], commitOrder=[], events=[], assemblies=[])
    exact({k: diag.get(k) for k in expected}, expected, 'Unexpected Shadow activity')
    if enabled:
        exact([a for a in diag['ordinaryAssemblies'] if a['name'] == name],
              [dict(name=name, isInterpreter=True)], 'Ordinary interpreter assembly missing')
        for key in ('beforeWarm', 'afterWarm'):
            info = loads(raw[key])
            exact([info['logicalAssembly'], info['executionModeCode'], info['executionMode']],
                  ['Layout', 0, 'AotBaseline'], 'Wrong baseline invocation')
        recovery = loads(raw['recovery'])
        exact([recovery[k] for k in ('enabled', 'stateCode', 'published', 'terminalFailureCode', 'disposition')],
              [True, 0, False, 0, 'BaselineUnselected'], 'Wrong ordinary recovery')
    else:
        exact([diag['ordinaryAssemblies'], raw['beforeWarm'], raw['afterWarm'], raw['recovery']],
              [[], '', '', ''], 'Unexpected feature-off diagnostics')
        exact(loads(raw['runtimeProbe']), dict(schemaVersion=1, available=False, runtimeAcceptance=False),
              'Unexpected feature-off probe')


def verify(req, raw, case, digest, pid):
    label, role = case['id'], case['role']
    require(label in CASES and role in ('candidate-release', 'candidate-off') and integer(pid, 1) and
            integer(raw['pid'], 1) and re.fullmatch('[0-9a-f]{32}', req['runId']) and
            type(req['dlls']) is list and len(req['dlls']) == 1, 'Wrong ordinary load identity')
    exact(case, dict(id=label, role=role, dlls=[], invoke='Layout', noPatch=True, outcome='baseline',
                     ordinary=True), 'Wrong ordinary baseline template')
    dll = target(file(req['dlls'][0]['path']).parent.parent, label)
    name = dll['name']
    exact(req, dict(schemaVersion=1, caseId=label, runId=req['runId'], baselineId='R03-Isolated-'+role,
          candidates=['A','B','Layout','Methods','R03Contract'], stable=['mscorlib'], roots=[name], dlls=[dll],
          invokeAssembly='Layout', observeMethod=False, oldExecutionGuard=False, noPatch=True,
          producerControl=False), 'Wrong ordinary request')
    result = verify_raw(req, raw, case, digest, pid)
    _state(raw, role == 'candidate-release', name)
    _, source_sha, mvid = _fixture(label)
    require(type(raw['nativeMethod']) is str and raw['nativeMethod'], 'Missing ordinary observation')
    observed = loads(raw['nativeMethod'])
    exact(observed, dict(kind='M07OrdinaryLoad', inputMvid=mvid, inputSha256=dll['sha256'],
          assembly=name, owner='R03.Node', method='Keep', token=0x06000002, parameter='System.Int32',
          returnType='System.Int32'), 'Wrong ordinary load observation')
    return dict(result, case=label, role=role, ordinary=observed, sourceSha256=source_sha,
                scope='OrdinaryMetadataOnly', modifierCountObserved=False, runtimeAcceptance=False)
