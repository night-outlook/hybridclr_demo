"""LV04. Bind a new graph and new processes to the existing LV03 Release ON package."""
import argparse
import json
from pathlib import Path
from struct import unpack_from
import subprocess
import sys

import modifier_space as capacity
import caller_graph as graph
import caller_player as calls
import generic_native as lv
import generic_native_return as previous
from build_capture import file, read, require, sha
from m04_metadata import read_native_metadata_bytes
from retained_handles import exact

CONTROL = '553840e1-19b7-4793-90c6-169a8d435a1b'
PACKAGE = '1f5561fb0d186933ad8fb46b3ed42c6f4a40e9fc4cc19773036044069a655bb8'
BINDING = '48b9656cef4042780ca53930cc9488472770174cdc9a83de31e8d2ef3454fe5f'


class CallerBinding(lv.GenericBinding):
    # Matrix routing alone changes. The retained package's serialized identity
    # must remain bit for bit identical to the LV03 inspection.
    caller = True


def physical(data):
    """Resolve actual AssemblyRef rows in the signed package, independently of the fixture PE files."""
    metadata = read_native_metadata_bytes(data)
    identities = metadata['nativeAssemblyIdentities']
    names = {row['assemblyIndex']: row['name'] for row in identities}
    assembly_base, = unpack_from('<i', data, 176)
    ref_base, = unpack_from('<i', data, 192)
    edges = {}
    for i, name in names.items():
        start, count = unpack_from('<ii', data, assembly_base + 64*i + 8)
        edges[name] = [names[unpack_from('<i', data, ref_base + 4*j)[0]] for j in range(start, start+count)]
    exact([edges['A'], edges['B']], [['mscorlib','B'], ['mscorlib']], 'Different installed A/B references')
    exact(sorted((name, target) for name, refs in edges.items() for target in refs if target in ('A','B')),
          [('A','B')], 'Unexpected additional installed consumer')
    return dict(metadataVersion=metadata['nativeMetadataVersion'], references={n:edges[n] for n in 'AB'},
                referenceIndex=edges['A'].index('B'))


def workspace(args):
    trial = lv.build.POOL/lv.src.TRIAL
    lv.mb.task(trial)
    return lv.mb.check_inputs(args.workspace, args.demo, trial, lv.methods.ROLE,
                              lv.pins(args.demo), previous.RETURN)


def inspect(args):
    return inspect_package(args, workspace(args))


def inspect_package(args, runner):
    # This rebuilds the LV03 identity only. Each caller checks its own runner ancestry.
    result, old, data = previous.read_archive()
    previous.reconcile(result, old, data)
    root = lv.build.POOL/CONTROL
    lv.mb.task(root)
    require(str(root) == result['control'] and result['externalSha256']['supervised.json'] == PACKAGE and
            result['binding'] == BINDING, 'Unrecognized LV03 package')
    generation = lv.reconstruct(lv.pins(previous.HANDOFF))
    binding = CallerBinding(**vars(generation.binding))
    exact(binding.report(), data['inspect']['evidence'], 'Changed build recipe')
    require(binding.fingerprint() == BINDING, 'Wrong historical binding')
    generation.binding = binding
    audit = lv.campaign.audit(root, PACKAGE, generation)
    exact(audit, data['verified'], 'Different LV03 signed package or build inputs')
    receipt = read(root/'supervised.json')
    rel, = [r for r in receipt['files'] if Path(r).name == 'global-metadata.dat']
    raw = file(root/'R03Isolated.app'/rel).read_bytes()
    digest = lv.methods.sha_bytes(raw)
    require(digest == receipt['files'][rel] and sha(file(root/'supervised.json')) == PACKAGE,
            'Changed installed metadata')
    summary = dict(kind='R03CallerInspectionV1', runner=runner, buildCandidate=binding.candidate,
                   managedGeneration=binding.repositories, binding=BINDING, control=str(root), supervised=PACKAGE,
                   index=audit['index'], package=result['packageFingerprint'], audit=result['records']['verified.json'],
                   installed=dict(physical(raw), path=rel, sha256=digest),
                   workspaceSha256=sha(file(args.workspace)), priorReturn=previous.RETURN,
                   priorResultSha256=previous.RESULT_SHA, buildAccepted=False, runtimeAcceptance=False)
    return summary, generation


def plan_graph(root):
    lv.mb.task(root, fresh=True)
    before = lv.space.sample('player')
    plan = capacity.plan(before['freeBytes'], 256*lv.space.MIB, before['retainedBytes'], 16*lv.space.MIB)
    require(plan[1], 'Insufficient capacity for graph host')
    subprocess.run([sys.executable, '-B', str(lv.build.HERE.parent/'Maintenance/space_policy.py'), 'plan',
                    str(lv.build.POOL), '--peak-mib', '256', '--growth-mib', '16'], check=True, stdout=sys.stderr)
    result = graph.run(root)
    calls.check_graph(result)
    after = lv.space.sample('player')
    require(max(capacity.allocated(root), after['retainedBytes'] - before['retainedBytes']) <= 16*lv.space.MIB
            and after['retainedBytes'] <= lv.space.CAP and
            after['freeBytes'] >= max(50*lv.space.GIB, before['freeBytes'] - 256*lv.space.MIB),
            'Unexpected graph allocation')
    return dict(result='GraphVerified', graphSha256=sha(file(root/'results.json')),
                before=before, after=after, runtimeAcceptance=False)


def execute(args):
    if args.phase in ('graph', 'play'):
        require(sys.platform == 'darwin', 'Mac required')
    summary, generation = inspect(args)
    if args.phase == 'inspect':
        return summary
    require(lv.build.fingerprint(summary) == args.inspection, 'Different inspection')
    control = Path(summary['control'])
    if args.phase == 'graph':
        result = plan_graph(args.graph)
    else:
        lv.mb.task(args.graph)
        lv.mb.task(args.run, fresh=args.phase == 'play')
        require(len({args.graph, args.run, control, Path(generation.binding.trial)}) == 4, 'Repeated task')
        report = graph.verify(args.graph, args.graph_sha)
        calls.check_graph(report)
        if args.phase == 'play':
            with lv.space.monitor('player', args.run) as job:
                lv.campaign.player.run(args.run, control, PACKAGE, calls.ROLE, binding=generation.binding, graph=report)
            result = dict(result='Captured', run=str(args.run), matrix=sha(file(args.run/'matrix.json')),
                          storage=job.report(), runtimeAcceptance=False)
        else:
            result = lv.campaign.reconcile(args.run, args.matrix, control, PACKAGE, generation, calls.ROLE)
            result['joins'] = calls.join(report, result['profile']['observations'])
            result['kind'] = 'R03CallerReplayV1'
        exact(graph.verify(args.graph, args.graph_sha), report, 'Changed semantic plan')
        result.update(graphSha256=args.graph_sha, versions=report['versions'], relativeStatic=report['relativeStatic'])
    final, new_generation = inspect(args)
    exact(final, summary, 'Source, installation or package drift')
    require(new_generation == generation, 'Generation drift')
    return dict(result, inspection=summary, inspectionSha256=args.inspection, graph=str(args.graph))


def parse(argv):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    phases = parser.add_subparsers(dest='phase', required=True)
    for phase in ('inspect', 'graph', 'play', 'replay'):
        cmd = phases.add_parser(phase, allow_abbrev=False)
        cmd.add_argument('--workspace', type=Path, required=True)
        cmd.add_argument('--demo', required=True)
        if phase != 'inspect':
            cmd.add_argument('--inspection', required=True)
            cmd.add_argument('--graph', type=Path, required=True)
        if phase in ('play','replay'):
            cmd.add_argument('--graph-sha', required=True)
            cmd.add_argument('--run', type=Path, required=True)
        if phase == 'replay':
            cmd.add_argument('--matrix', required=True)
    return parser.parse_args(argv)


if __name__ == '__main__':
    options = parse(sys.argv[1:])
    output = execute(options)
    if options.phase == 'inspect':
        output = dict(inspection=output, inspectionSha256=lv.build.fingerprint(output))
    print(json.dumps(output, sort_keys=True, indent=2))
