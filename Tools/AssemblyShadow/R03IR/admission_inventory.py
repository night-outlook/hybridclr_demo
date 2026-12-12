"""Read the S admission host records and compare selected committed source files. No host rerun."""
import hashlib
import json
import os
import subprocess

from audit_s_graph import BASE, HASHES, INDEX
from batch_contract import fields, integer, loads, require
from build_capture import HERE
from m04_metadata import read_identity_bytes

DEMO = HERE.parents[2]
S = BASE.parent.relative_to(DEMO).as_posix()
TREE = '2acdcc0ec3c0f15dea11f99bc9c5d6d0f431de79'
FOLDER = BASE/'host/admission'
INDEX_PATHS = {p.relative_to(FOLDER).as_posix() for p in HASHES if p.parts[:len(FOLDER.parts)] == FOLDER.parts}
RESULT = '670086b015674336c69e3baf080a4b46dc0b44713cd81dd5605b3d480583a39b'
# AdmissionTests.csproj and every explicitly compiled source, including the fixture generator.
# The S source snapshot does not contain the referenced dnlib binary.
SOURCES = {
    'hybridclr_demo': ['Tools/AssemblyShadow/R03/' + p for p in (
        'AdmissionTests/AdmissionTests.csproj', 'AdmissionTests/Program.cs', 'HostTests/EnvironmentBoundaries.cs')],
    'hybridclr_unity': ['Tests/Editor/AssemblyShadow/R03EvolutionContractCases.cs'] +
        ['Editor/AssemblyShadow/' + p + '.cs' for p in (
            'Model/ShadowConfiguration', 'Hashing/CanonicalSignatureWriter', 'Metadata/AssemblyIdentityUtil',
            'Metadata/EvolutionSignature', 'Metadata/NativeLayoutIdentityContext',
            'Metadata/NativeLayoutAdmissionValidator', 'Metadata/LogicalMethodIdentity')],
    'il2cpp_plus': ['libil2cpp/vm/AssemblyShadow' + p for p in (
        '.cpp', 'LogicalMethod.h', 'TypeResolver.h', 'TypeResolver.cpp', 'TypeKey.h', 'TypeKey.cpp')],
}
# Matches the expectations in R03EvolutionContractCases, not a prediction of native behavior.
GROUPS = {
    'layoutRejected': 'L01 L02 L04 L05 L06 L07 L08 L09 L12 L13 L16 L17',
    'layoutRequiresPrePublicationProof': 'L03 L14 L15',
    'layoutUnchangedAllocationProofRequired': 'L10 L11 L18',
    'addedType': 'L19',
    'analysisWithoutLoading': 'L20',
    'methodCompatible': 'M01 M02 M09 M11 M15',
    'sameKeyIncompatible': 'M03 M04 M08 M10 M14',
    'differentKey': 'M05 M06 M07 M12',
    'missingMethod': 'M13',
}


def git(repo, *args):
    # No implicit downloads in partial clones. Read committed objects even in sparse worktrees.
    proc = subprocess.run(['git', '-C', str(repo), *args], capture_output=True, timeout=30,
                          env=dict(os.environ, GIT_NO_LAZY_FETCH='1', GIT_ALLOW_PROTOCOL=''))
    require(proc.returncode == 0, 'Local Git data required for ' + repo.name + ' ' + args[-1])
    return proc.stdout


def sources():
    rows, changed = {}, {}
    for repo, paths in SOURCES.items():
        snapshot = [f'{TREE}:source-snapshot/{repo}/{p}' for p in paths]
        old = git(DEMO, 'rev-parse', *snapshot).decode().splitlines()
        current = git(DEMO.parent/repo, 'rev-parse', *['HEAD:' + p for p in paths]).decode().splitlines()
        require(len(old) == len(current) == len(paths), 'Missing source identity')
        for path, a, b in zip(paths, old, current):
            key = repo + '/' + path
            rows[key] = [a, b]
            if a != b:
                changed[key] = [a, b]
    return dict(compared=len(rows), differentBlobsSAndHead=changed, dnlibBinaryCompared=False,
                allPairsSha256=hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(',', ':')).encode()).hexdigest())


def report():
    require(git(DEMO, 'rev-parse', 'HEAD:' + S).decode().strip() == TREE, 'Changed S checkpoint')
    data = git(DEMO, 'cat-file', 'blob', TREE + ':batch/host/admission/results.json')
    require(hashlib.sha256(data).hexdigest() == RESULT == HASHES[FOLDER/'results.json'], 'S result hash')
    return loads(data)


def pairs(row):
    fields(row, 'kind schemaVersion result failures cases files unityEditorRun nativeMethodInfoMapping '
                'nativeLayoutProof runtimeAcceptance', 'Host evidence')
    require(row['kind'] == 'R03AdmissionHostEvidence' and integer(row['schemaVersion']) and
            row['schemaVersion'] == 1 and row['result'] == 'Passed' and integer(row['failures']) and
            row['failures'] == 0 and row['unityEditorRun'] is row['runtimeAcceptance'] is False and
            row['nativeMethodInfoMapping'] == row['nativeLayoutProof'] == 'NotRun', 'Unexpected host scope')
    ids = [entry['id'] for entry in row['cases']]
    codes = sorted(code for group in GROUPS.values() for code in group.split())
    require([name.split('-', 1)[0] for name in ids] == codes and len(set(codes)) == len(codes) == 35 and
            row['cases'] == [dict(id=name, result='Passed') for name in ids], 'Host cases')
    paths = [f'inputs/{name}/{side}.dll' for name in ids for side in ('baseline', 'target')]
    require([item['path'] for item in row['files']] == paths and
            INDEX_PATHS == {*paths, 'results.json'}, 'Missing or unexpected input')
    for item in row['files']:
        fields(item, 'path size sha256', 'Host DLL')
        require(integer(item['size']) and item['size'] == 2048 and
                item['sha256'] == HASHES[FOLDER/item['path']], 'DLL index mismatch')
    return row['files']


def check_dll(item, data):
    require(len(data) == item['size'] and hashlib.sha256(data).hexdigest() == item['sha256'], 'Wrong DLL bytes')
    image = read_identity_bytes(data)
    require(image['fullName'] == 'R03Contract, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null' and
            [r['name'] for r in image['referenceIdentities']] == ['mscorlib'], 'Wrong assembly')
    return image['mvid']


def load_fixture(item):
    data = git(DEMO, 'cat-file', 'blob', TREE + ':batch/host/admission/' + item['path'])
    mvid = check_dll(item, data)
    return dict(item, name='R03Contract', mvid=mvid, data=data,
                path=(FOLDER/item['path']).relative_to(DEMO).as_posix())


def fixture(code, side='target'):
    """Read one immutable S DLL by case ID (L01–L20 or M01–M15) and side."""
    require(side in ('baseline', 'target'), 'Wrong admission side')
    files = pairs(report())
    selected = [item for item in files if item['path'].startswith(f'inputs/{code}-')
                and item['path'].endswith(f'/{side}.dll')]
    require(type(code) is str and len(code) == 3 and len(selected) == 1, 'Unknown admission case')
    return load_fixture(selected[0])


def inventory():
    files = pairs(report())
    checked = {load_fixture(item)['mvid'] for item in files}
    require(len(checked) == len(files), 'Duplicate module identity')
    return dict(scope='RetainedAdmissionHostOnly', checkpointTree=TREE, evidenceIndexSha256=INDEX,
                hostResultSha256=RESULT, passed=35, groups=GROUPS, indexedDlls=len(files),
                verifiedDllBytesAndIdentities=len(checked), sourceComparison=sources(),
                unityEditorRun=False, nativeMethodInfoMapping='NotRun', nativeLayoutProof='NotRun',
                runtimeAcceptance=False)


if __name__ == '__main__':
    print(json.dumps(inventory(), sort_keys=True))
