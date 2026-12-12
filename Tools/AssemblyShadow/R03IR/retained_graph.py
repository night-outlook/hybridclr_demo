"""Exercise current semantic hashing and graph code on indexed S DLLs under Unity Mono."""
import argparse
from pathlib import Path
import shutil
import subprocess

from audit_s_graph import BASE, ART, HASHES, CANDIDATES, checked, read, linked, require, sha
from build_capture import file, write
from release_trial import HERE, POOL, UNITY


def parse_case(stdout):
    data = dict(before={}, after={})
    for line in stdout.splitlines():
        tag, *values = line.split('\t')
        if tag in ('before', 'after'):
            require(len(values) == 2 and values[0] not in data[tag], 'Invalid graph assembly')
            data[tag][values[0]] = values[1]
        else:
            require(tag in ('semanticRoots', 'roots', 'order', 'closure', 'rejection') and
                    tag not in data and len(values) == 1, 'Invalid graph row')
            data[tag] = values[0].split(',') if values[0] else []
    require(data['before'] and data['after'] and 'roots' in data, 'Missing graph rows')
    return data


def run(output):
    require(output.parent == POOL and not output.exists() and output.resolve() == output, 'New task required')
    package = HERE.parents[3]/'hybridclr_unity'
    source = package/'Editor/AssemblyShadow'
    host = UNITY.parents[1]/'MonoBleedingEdge'
    mono = host/'bin/mono'
    csc = host/'lib/mono/4.5/csc.exe'
    files = [HERE/'RetainedGraph.cs', HERE.parent/'R03/HostTests/EnvironmentBoundaries.cs',
             source/'Model/ShadowConfiguration.cs', *sorted((source/'Hashing').glob('*.cs')),
             *[source/'Metadata'/(s+'.cs') for s in ('AssemblyReferenceGraph','AssemblyDescriptor',
                                                      'AssemblyIdentityUtil')]]
    output.mkdir(mode=0o700)
    dnlib = package/'Plugins/dnlib.dll'
    inputs = {str(p): sha(p) for p in [*files, dnlib, mono, csc]}
    write(output/'inputs.json', inputs)
    shutil.copyfile(file(dnlib), output/'dnlib.dll')
    exe = output/'RetainedGraph.exe'
    subprocess.run([mono,csc,'-nologo','-out:'+str(exe),'-r:'+str(output/'dnlib.dll'),*files],
                   cwd=output, timeout=90, check=True)
    results = {}

    def exercise(label, before, after, roots=None, order=None, reject=None, mode='normal'):
        paths = [checked(p, HASHES[p]) for p in [*before,*after]]
        result = subprocess.run([mono, exe, mode, str(len(before)), *paths], text=True,
                                capture_output=True, timeout=90, cwd=output)
        (output/(label+'.log')).write_text(result.stdout + result.stderr)
        result.check_returncode()
        data = parse_case(result.stdout)
        require(data.get('rejection') == ([reject] if reject else None), 'Unexpected decision '+label)
        if roots is not None:
            require(sorted(data['roots']) == sorted(roots), 'Semantic roots differ '+label)
        if order is not None:
            require(data['order'] == order and sorted(data['closure']) == sorted(order), 'Order '+label)
        results[label] = data
        return data

    def pair(case):
        return [BASE/'host/candidate-graph/fixtures'/case/(name+'.dll') for name in ('A','B')]
    install = pair('cumulative/baseline')
    v1, v2 = pair('cumulative/v1'), pair('cumulative/v2')
    exercise('v1', install, v1, ['A'])
    exercise('v2', install, v2, ['A','B'])
    exercise('network-only', v1, v2, ['B'])
    exercise('restored', install, pair('cumulative/rollback'), [], [])
    exercise('reversal', pair('reversal/baseline'), pair('reversal/target'), ['A','B'], ['A','B'])
    exercise('cycle', install, pair('true-cycle/target'), reject='DependencyCycle')
    exercise('removed', install, [pair('reversal/target')[0],v2[1]], ['B'], ['A','B'], mode='removed')
    for flag in ('ordinary','ordinary-flag'):
        exercise(flag, install, install, reject='NonShadowConsumer', mode=flag)

    def target(folder):
        return [folder/'Snapshot/Assemblies'/(name+'.dll') for name in sorted(CANDIDATES)]
    reference = target(ART/'return-generation')
    for row in read(ART/'integration.json')['patches']:
        name = row['patchId']
        data = exercise(name, reference, target(ART/'integration'/name/'generation'),
                        row['installedBaselineRoots'], row['loadOrder'], mode=name)
        manifest = read(linked(row,'patchManifest','patchManifestSha256'))
        require(data['roots'] == manifest['changedRoots'] and
                sorted(data['semanticRoots']) == sorted(k for k in data['after']
                                                       if data['before'][k] != data['after'][k]),
                'Explicit or semantic roots differ '+name)
        require(all(data['after'][r['name']] == r['semanticHash'] for r in manifest['closure']),
                'Semantic hash disagreement '+name)
    require(all(sha(Path(p)) == h for p,h in inputs.items()), 'Input drift')
    write(output/'results.json',dict(results=results, executable=sha(exe), runtimeAcceptance=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True, type=Path)
    run(parser.parse_args().output)
