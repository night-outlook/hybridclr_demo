"""Read the retained Release variant generation under the workspace lock. No dispatch or build."""
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from uuid import UUID

import supervised_build as build
import generic_sources as delta
import modifier_sources as compiler
from modifier_space import allocated
from admission_inventory import DEMO, git
from batch_contract import integer, loads, require, sha
from build_capture import file, read, sources
from build_provenance import (NATIVE_RELATIVE, OVERLAY, canonical_path, inventory_entries,
                              verify_installation, verify_inventory)
from prepare_initializer_sources import ABI_CONTRACT, PINNED_BRIDGE_TARGETS

LV04 = '682caa838bf1f2d3c7bc2a9e4102a68b42afe27d'
SPACE = 'Docs/AssemblyShadow/History/M07R/R03/caller-switch-373ebf540c68/final-space.json'
SPACE_SHA = '027568b9eb58a4f016b6bceadbfbecd785ee333ab98f3bee57e17b561b0ce942'
ORIGINAL = '6560a4ef66e221b1a0eb41c93ea5a80a65df4982'
# Exact R03 probe plus the initializer, physical generic and B1 parts at ORIGINAL.
PROBE_SHA = '4255095f62764e32d23e9298f3ea7607b233af1df1feca813da5ad91f95a5ba4'
BRIDGE = 'hybridclr/generated/MethodBridge.cpp'
ROLE = 'candidate-release'
TRIAL, PAYLOAD = build.PINS['candidate-variants']


def roster():
    raw = git(DEMO, 'cat-file', 'blob', LV04+':'+SPACE)
    require(sha256(raw).hexdigest() == SPACE_SHA, 'Wrong LV04 allocation record')
    return loads(raw)


def locate(pool, sample):
    require(canonical_path(pool, directory=True) == Path(sample['pool']), 'Foreign LV04 output pool')
    found = []
    for name in sorted(sample['rootAllocatedBytes']):
        require(str(UUID(name)) == name, 'Invalid LV04 task name')
        root = pool/name
        require(not root.is_symlink(), 'Linked LV04 task')
        path = root/'trial.json'
        if path.exists() or path.is_symlink():
            if sha(file(path)) == TRIAL:
                found.append(root)
    require(len(found) == 1, f'Expected one retained variants trial, found {len(found)}')
    return found[0]


def journal(root, trial):
    rows, previous = [], None
    for i, path in enumerate(sorted((root/'capture').glob('*.json')), 1):
        row = read(path)
        require(path.name == f'{i:06d}.json' and row['previousSha256'] == previous and
                row['binding'] == dict(role=ROLE, root=str(root), preparedSha256=trial['preparedSha256']),
                'Variant journal chain changed')
        rows.append(row)
        previous = sha(path)
    require(rows and previous == trial['journalTail'], 'Wrong variant journal tail')
    return rows


def bridge(config, receipt, path):
    code = file(path).read_bytes()
    require(config['initializerBridgeContract'] == ABI_CONTRACT and
            receipt['initializerBridgeSignature'] == 'Bi4' and
            receipt['initializerBridgeImportModule'] == '__InternalDynamic' and
            receipt['initializerBridgeGeneratedSha256'] == receipt['initializerBridgePostBuildSha256']
            == sha256(code).hexdigest() and code.count(b'{"Bi4", __M2NF_Bi4},') == 1 and
            code.count(b'__M2NF_Bi4') == 2 and b'typedef int32_t (CDECL *NativeMethod)();' in code,
            'Unexpected generated Bi4 bridge')
    for mode, (digest, mvid) in PINNED_BRIDGE_TARGETS.items():
        field = 'initializerBridge'+mode.split('-')[1].title()
        require(config[field+'Sha256'] == receipt[field+'Sha256'] == digest and
                config[field+'Mvid'] == mvid, 'Wrong bridge target '+mode)
    return dict(signature='Bi4', importModule='__InternalDynamic', sha256=sha256(code).hexdigest(),
                targets={k:dict(sha256=v[0], mvid=v[1]) for k,v in PINNED_BRIDGE_TARGETS.items()})


def managed(project, prepared, receipt):
    manifest = read(project/'source-inputs.json')
    files = {row['path']:row['sha256'] for row in manifest['files']}
    require(len(files) == len(manifest['files']) and manifest['repositories'] == prepared['repositories']
            and manifest['demoCommit'] == ORIGINAL, 'Unexpected variant source manifest')
    for name, digest in files.items():
        require(prepared['projectFiles'][name] == digest == sha(file(project/name)), 'Changed asset '+name)
    for name in ('R03TerminalPlayer', 'R03EngineFrameDispatcher', 'R03InitializerObservationPlayer',
                 'R03InitializerBridge', 'R03CapturedGenericAotOwner', 'R03CapturedGenericPlayer'):
        key = ('Assets/Editor/' if name == 'R03InitializerBridge' else 'Assets/')+name+'.cs'
        raw = git(DEMO, 'cat-file', 'blob', ORIGINAL+':Tools/AssemblyShadow/R03IR/PlayerProject/'+name+'.cs')
        require(files[key] == sha256(raw).hexdigest(), 'Wrong variant source '+name)
    linked = inventory_entries(receipt['linkedDlls'])
    folder = project/'Library/Bee/artifacts/MacStandalonePlayerBuildProgram/ManagedStripped'
    require('Assembly-CSharp.dll' in linked and 'Methods.dll' in linked and
            all(sha(file(folder/k)) == v['sha256'] for k,v in linked.items()), 'Changed stripped inputs')
    return dict(sourceFiles=files, linkedDlls={k:v['sha256'] for k,v in linked.items()})


def changes(before):
    paths = {key:DEMO.parent/name for key,name in sources.LOCAL_REPOS.items()}
    pins = dict(hybridclr=delta.HYBRID, hybridclr_unity=delta.GENERATION['hybridclr_unity'],
                il2cpp_plus=delta.IL2CPP, hybridclr_demo=git(DEMO,'rev-parse','HEAD').decode().strip())
    requested = {key:dict(revision=pins[name]) for key,name in sources.LOCAL_REPOS.items()}
    current = sources.source_inventory(requested, paths)
    changed = {k for k in before.keys() | current.keys() if before.get(k) != current.get(k)}
    require(changed == delta.FILES.keys(),
            'Different variant source delta: ' + json.dumps(sorted(changed)))
    delta.check_delta(before, current)
    return dict(repositories=pins, originalSha256=build.fingerprint(before),
                currentSha256=build.fingerprint(current), count=len(current),
                replacements=delta.FILES)


def sizes(paths):
    stats = [file(p).stat() for p in paths]
    return dict(count=len(stats), bytes=sum(x.st_size for x in stats),
                allocatedBytes=sum(x.st_blocks*512 for x in stats),
                largestBytes=max((x.st_size for x in stats), default=0))


def consumers(project, actions, deps, expected):
    """Read actual depfiles including PCH prefixes. Do not add the LV03 derived probe edge."""
    units = {}
    mapped = {}
    for name, digest in expected.items():
        path = file(project/NATIVE_RELATIVE/name)
        require(sha(path) == digest and deps.get(str(path)) == dict(resolved=str(path),sha256=digest),
                'Wrong historical variant dependency '+name)
        units[path] = name
        mapped[name] = dict(sha256=digest, compile=[], pch=[])
    for index, kind, paths in compiler._dependencies(project, actions, True):
        for unit in units.keys() & paths:
            mapped[units[unit]][kind].append(index)
    require(all(row['compile'] or (name.endswith('.h') and row['pch']) for name,row in mapped.items()),
            'Uncompiled variant input')
    return mapped


def native(project, rows, trial, repositories):
    def event(name):
        row, = [r for r in rows if r['event'] == name]
        return row
    before = event('beforeInstall')
    require(before['repositories'] == repositories, 'Variant historical source tuple changed')
    current = changes(before['sourceFiles'])
    coverage = event('beeCoverage')
    dag = file(coverage['graph'])
    graph = read(dag)
    payload = file(graph['PayloadsFile'])
    require(dag.parent == project/'Library/Bee' and payload.is_relative_to(dag.parent) and
            sha(dag) == coverage['graphSha256'] and sha(payload) == PAYLOAD, 'Variant DAG or payload drift')
    inputs = event('beeDependencies')
    deps = inputs['files']
    require(inputs['timing'] == 'post-build' and all(Path(p).resolve(strict=True) == Path(r['resolved'])
            and sha(file(r['resolved'])) == r['sha256'] for p,r in deps.items()), 'Changed Bee dependency')
    observed = [r for r in rows if r['event'] == 'beeAction']
    actions = {r['index']:r for r in observed}
    plan = {}
    for i, node in enumerate(graph['Nodes']):
        # The original collector ignores unannotated non-compiler nodes.
        kind = build.bee_events.KINDS.get((node.get('Annotation') or '').split(' ')[0])
        if kind:
            plan[i] = kind
    require(len(actions) == len(observed) == trial['actions'] == coverage['completed'] == coverage['planned']
            and plan.keys() == actions.keys() and not coverage['missing'], 'Incomplete variant Bee actions')
    outputs = {k:[] for k in ('compile','pch','link','depfiles')}
    for index,row in actions.items():
        node = graph['Nodes'][index]
        out = file(project/row['output'])
        require(integer(index) and node['Outputs'][0] == row['output'] and plan[index] == row['action']
                and row['exitCode'] == 0 and sha(out) == row['outputSha256']
                and build.compiler.split(row['command']) == build.compiler.split(node['Action']),
                'Changed variant output or command')
        outputs[row['action']].append(out)
        if row['action'] != 'link':
            outputs['depfiles'].append(Path(row['depfile']))
    require(len(outputs['link']) == 1 and outputs['compile'], 'Incomplete variant link')
    generated = event('generated')['files']
    require(event('installed')['files'].items() >= delta.BASE.items(), 'Wrong pre-generation native inputs')
    expected = {**delta.BASE, OVERLAY:PROBE_SHA, BRIDGE:generated[BRIDGE]}
    require(all(generated[k] == v for k,v in expected.items()), 'Changed variant generated source')
    mapped = consumers(project, actions, deps, expected)
    native_root = project/NATIVE_RELATIVE
    extra_sdk = [Path(p) for p in deps if Path(p).is_relative_to(native_root.parent)
                 and not Path(p).is_relative_to(native_root)]
    lumps = [Path(p) for p in deps if Path(p).is_relative_to(project/'Library/Bee') and p.endswith('.lump.cpp')]
    return dict(dagSha256=coverage['graphSha256'], payloadSha256=PAYLOAD, sourceActions=mapped,
                dependencies=len(deps), dependenciesSha256=build.fingerprint(deps),
                generatedFiles=len(generated), generatedSha256=build.fingerprint(generated),
                actionCounts=dict(Counter(plan.values())), outputs={k:sizes(v) for k,v in outputs.items()},
                extraSdkInputs=sizes(extra_sdk), lumpInputs=sizes(lumps), sourceDelta=current)


def inspect():
    sample = roster()
    trial = locate(build.POOL, sample)
    record = read(trial/'trial.json')
    prepared = read(trial/'prepared.json')
    repositories = prepared['repositories']
    project, folder = trial/'projects'/ROLE, trial/'builds'/ROLE
    cfg, receipt = read(folder/'config.json'), read(folder/'build-receipt.json')
    app = folder/'R03Isolated.app'
    require(record['editor'] == 'ExitedCleanly' and record['completion']['clean'] is True and
            record['collector'] == 'CapturedForAnalysis' and record['storage']['state'] == 'Passed' and
            record['role'] == prepared['role']['id'] == ROLE and prepared['variants'] is True and
            repositories['hybridclr_demo'] == ORIGINAL and
            sha(file(trial/'prepared.json')) == record['preparedSha256'], 'Wrong variant generation')
    for name, digest in record['retained'].items():
        require(sha(file(trial/name)) == digest, 'Changed variant artifact '+name)
    build.check_role(ROLE, cfg)
    build.check_role(ROLE, receipt)
    require(receipt['result'] == 'Passed' and cfg['outputPath'] == str(app) == receipt['outputPath'] and
            sha(file(folder/'config.json')) == prepared['configSha256'] and
            sha(file(project/'source-inputs.json')) == cfg['sourceManifestSha256'] == receipt['sourceManifestSha256']
            and sha(file(cfg['overlayPath'])) == cfg['overlaySha256'] == receipt['testOverlaySha256'] == PROBE_SHA,
            'Changed variant build inputs')
    verify_installation(receipt, project, trial, repositories)
    verify_inventory(app, receipt['playerFiles'])
    build.verify(app)
    aot = managed(project, prepared, receipt)
    bi4 = bridge(cfg,receipt,project/NATIVE_RELATIVE/BRIDGE)
    physical = native(project, journal(trial, record), record, repositories)
    files = inventory_entries(receipt['playerFiles'])
    allocation = dict(trial=allocated(trial), project=allocated(project), app=allocated(app),
                      installed=allocated(project/NATIVE_RELATIVE), capture=allocated(trial/'capture'))
    require(sha(file(trial/'trial.json')) == TRIAL, 'Variant trial changed during inspection')
    return dict(kind='R03VariantInventoryV1', result='Reconciled', role='candidate-variants',
                trial=str(trial), trialSha256=TRIAL, preparedSha256=record['preparedSha256'],
                journalTail=record['journalTail'], repositories=repositories, bridge=bi4, managed=aot,
                native=physical, allocationBytes=allocation, lv04AllocationBytes=sample['rootAllocatedBytes'][trial.name],
                app=dict(sizes(app/key for key in files), hashes={k:v['sha256'] for k,v in files.items()}),
                configSha256=prepared['configSha256'], receiptSha256=sha(file(folder/'build-receipt.json')),
                manifestSha256=cfg['sourceManifestSha256'], executionAuthorized=False,
                historicalCompilerReadsProven=False, buildAccepted=False, runtimeAcceptance=False)


def main():
    try:
        report = inspect()
    except (OSError, KeyError, TypeError, ValueError, IndexError, RuntimeError, subprocess.SubprocessError) as error:
        report = dict(kind='R03VariantInventoryV1', result='Unavailable', error=str(error),
                      executionAuthorized=False, buildAccepted=False, runtimeAcceptance=False)
    print(json.dumps(report, sort_keys=True, indent=2))
    return 0 if report['result'] == 'Reconciled' else 2


if __name__ == '__main__':
    os.environ['GIT_OPTIONAL_LOCKS'] = '0'
    sys.exit(main())
