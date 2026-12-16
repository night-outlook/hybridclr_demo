"""Recheck the retained local 12-package cohort. Run as a module with the public index directory."""
import json
import subprocess as sp
import sys
from pathlib import Path as P
from uuid import UUID
from .native_replay15 import POOL, NATIVE, inventory, actions, digest, dependencies, CXX, link_inputs, trace, members, ARCHIVE, ARCHIVE_HASH, RUNTIME, RUNTIME_HASH

def get(path):
    return json.loads(path.read_bytes())

def verify(index):
    jobs = get(index / 'jobs.json')
    expected = get(index / 'runs.json')
    resource_suite, = {next((p for p in P(x[1]).parents if p.name.startswith('suite-'))) for x in expected if x[0] in ('on', 'off')}
    if not resource_suite.resolve().is_relative_to(POOL):
        raise ValueError('suite outside local pool')
    for job in jobs.values():
        for key in ('build', 'observations'):
            if key in job:
                name = job[key]
                if str(UUID(name)) != name or (POOL / name).resolve() != POOL / name:
                    raise ValueError('unexpected path')
    results = {}
    runs = []
    clock = []
    for k, v in jobs.items():
        j = POOL / v['build']
        m = get(j / 'measured.json')
        job = get(j / 'job.json')
        app, = j.glob('*.app')
        if j.name not in results:
            proj = P(job['project'])
            graph = proj / 'Library/Bee' / job['graph']
            cmds, link, install, objects = actions(graph, job['graphHash'])
            linked = get(j / 'linked.json')
            if not inventory(app) == m['application'] == get(j / 'strict.result')['after']:
                raise ValueError("inventory(app) == m['application'] == get(j / 'strict.result')['after']")
            if not m['binary'] == linked['binary'] == digest(j / 'GameAssembly.dylib') == get(j / 'native.sign')['before'][NATIVE][1]:
                raise ValueError("m['binary'] == linked['binary'] == digest(j / 'GameAssembly.dylib') == get(j / 'native.sign')['before'][NATIVE][1]")
            if not (get(j / 'native.result')['after'] == get(j / 'bundle.sign')['before'] and get(j / 'bundle.result')['after'] == get(j / 'strict.sign')['before']):
                raise ValueError("get(j / 'native.result')['after'] == get(j / 'bundle.sign')['before'] and get(j / 'bundle.result')['after'] == get(j / 'strict.sign')['before']")
            sp.run(['codesign', '--verify', '--deep', '--strict', app], check=True)
            if not all((digest(P(f)) == h for f, (_, h) in linked['files'].items())):
                raise ValueError("all((digest(P(f)) == h for f, (_, h) in linked['files'].items()))")
            for f in j.glob('*.intent'):
                e = get(f.with_suffix('.exit'))
                intent = get(f)
                if not ('monotonicNs' not in intent and 'monotonicNs' not in e or e['monotonicNs'] >= intent['monotonicNs']):
                    raise ValueError("'monotonicNs' not in intent and 'monotonicNs' not in e or e['monotonicNs'] >= intent['monotonicNs']")
                if not (e['code'] == 0 and e['log'] == digest(f.with_suffix('.log'))):
                    raise ValueError("e['code'] == 0 and e['log'] == digest(f.with_suffix('.log'))")
                if e['ns'] < get(f)['ns']:
                    clock.append([j.name, f.name, e['ns'] - get(f)['ns']])
            outputs = {}
            for i, (argv, out, kind) in cmds.items():
                p = get(j / f'{i}.product')
                a = get(j / f'{i}.intent')['command']
                if not (p['output'] == out and p['path'] == a[a.index('-o') + 1] and (digest(P(p['path'])) == p['sha256'])):
                    raise ValueError("p['output'] == out and p['path'] == a[a.index('-o') + 1] and (digest(P(p['path'])) == p['sha256'])")
                deps = set(dependencies(j / f'{i}.d'))
                before = get(j / f'{i}.inputs')
                if not (deps == set(dependencies(j / f'{i}.scan.d')) and set(before) == deps | {CXX} | ({a[a.index('-include-pch') + 1]} if '-include-pch' in a else set())):
                    raise ValueError("deps == set(dependencies(j / f'{i}.scan.d')) and set(before) == deps | {CXX} | ({a[a.index('-include-pch') + 1]} if '-include-pch' in a else set())")
                if not all((linked['files'][str(proj / f)][1] == h for f, h in before.items())):
                    raise ValueError("all((linked['files'][str(proj / f)][1] == h for f, h in before.items()))")
                outputs[out] = p['path']
            actual = [outputs[o] for o in objects]
            if not actual == [v for v in get(j / 'link.intent')['command'] if v.endswith('.o')]:
                raise ValueError("actual == [v for v in get(j / 'link.intent')['command'] if v.endswith('.o')]")
            libs, stubs = link_inputs(j / 'link.map', actual)
            allst, alllib = trace(j / 'link.log', actual)
            u = get(j / 'link.inputs')
            if not (u['selection'] == [libs, stubs, allst, alllib] and u['archive'] == {**members(ARCHIVE, ARCHIVE_HASH, alllib), **members(RUNTIME, RUNTIME_HASH, alllib)}):
                raise ValueError("u['selection'] == [libs, stubs, allst, alllib] and u['archive'] == {**members(ARCHIVE, ARCHIVE_HASH, alllib), **members(RUNTIME, RUNTIME_HASH, alllib)}")
            if not (all((h == linked['files'][f][1] for f, h in u['files'].items())) and digest(j / 'link.map') == linked['map']):
                raise ValueError("all((h == linked['files'][f][1] for f, h in u['files'].items())) and digest(j / 'link.map') == linked['map']")
            results[j.name] = dict(job=job, objects=len(objects), actions=len(cmds), archive=len(alllib), seal=digest(j / 'measured.json'), native=m['application'][NATIVE][1], linked=digest(j / 'linked.json'))
            print(k, len(cmds), flush=True)
        if 'observations' in v:
            suite = POOL / v['observations']
            if not get(suite / 'build.json')['task'] == j.name:
                raise ValueError("get(suite / 'build.json')['task'] == j.name")
            for f in suite.rglob('observed.json'):
                x = f.parent
                exitrow = get(x / 'exit.json')
                a = get(x / 'launch.json')
                r = get(f)
                if not (exitrow['pid'] == a['pgid'] == a['pid'] == r['pid'] and exitrow['groupEmpty'] and (exitrow['code'] == 0)):
                    raise ValueError("exitrow['pid'] == a['pgid'] == a['pid'] == r['pid'] and exitrow['groupEmpty'] and (exitrow['code'] == 0)")
                if not all((digest(x / n) == h for n, h in exitrow['hashes'].items())):
                    raise ValueError("all((digest(x / n) == h for n, h in exitrow['hashes'].items()))")
                paths = get(x / 'images.json')['mappings']
                if not (len(paths) == 3 and all((P(z).is_relative_to(app) for z in paths))):
                    raise ValueError('len(paths) == 3 and all((P(z).is_relative_to(app) for z in paths))')
                runs.append([k, str(x), a['pid'], digest(f)])
    shared = None
    for f in resource_suite.glob('**/verification.json'):
        v = get(f)
        cmd = P(v['commandReceipt'])
        a = get(cmd)
        p = cmd.parent
        if not (v['result'] == 'Passed' and a['pid'] == v['launchPid'] == a['pgid'] and (digest(cmd) == v['commandSha256'])):
            raise ValueError("v['result'] == 'Passed' and a['pid'] == v['launchPid'] == a['pgid'] and (digest(cmd) == v['commandSha256'])")
        if not not any((a[n] for n in ['remainingProcessGroup', 'postCleanupGroupExists', 'timeout', 'cleanupErrors'])):
            raise ValueError("not any((a[n] for n in ['remainingProcessGroup', 'postCleanupGroupExists', 'timeout', 'cleanupErrors']))")
        if not all((digest(p / (n + ext)) == a[n + 'Sha256'] for n, ext in [('mapping', '.json'), ('request', '.json'), ('stdout', '.log'), ('stderr', '.log')])):
            raise ValueError("all((digest(p / (n + ext)) == a[n + 'Sha256'] for n, ext in [('mapping', '.json'), ('request', '.json'), ('stdout', '.log'), ('stderr', '.log')]))")
        paths = get(p / 'mapping.json')['mappings']
        role, = [key for key in ('on', 'off') if all((P(z).is_relative_to(POOL / jobs[key]['build']) for z in paths))]
        if not (len(paths) == 3 and all((digest(P(z)) == h for z, h in a['outputs'].items()))):
            raise ValueError("len(paths) == 3 and all((digest(P(z)) == h for z, h in a['outputs'].items()))")
        if shared is None:
            shared = v['sourceInputHashes']
            if not all((digest(P(z)) == h for z, h in shared.items())):
                raise ValueError('all((digest(P(z)) == h for z, h in shared.items()))')
        if not shared == v['sourceInputHashes']:
            raise ValueError("shared == v['sourceInputHashes']")
        runs.append([role, str(f.parent), a['pid'], digest(f), a['exitCode']])
    if not (len(results) == 12 and sum((x['actions'] for x in results.values())) == 3704):
        raise ValueError("len(results) == 12 and sum((x['actions'] for x in results.values())) == 3704")
    if not (len(runs) == len(set((r[2] for r in runs))) == 90 and len(shared) == 10027):
        raise ValueError('len(runs) == len(set((r[2] for r in runs))) == 90 and len(shared) == 10027')
    if not (sum((len(r) == 5 for r in runs)) == 36 and sum((r[-1] == 1 for r in runs)) == 6):
        raise ValueError('sum((len(r) == 5 for r in runs)) == 36 and sum((r[-1] == 1 for r in runs)) == 6')
    if not (results == get(index / 'packages.json') and sorted(runs) == sorted(expected)):
        raise ValueError("results == get(index / 'packages.json') and sorted(runs) == sorted(expected)")
    if not sorted(clock) == sorted(get(index / 'clock.json')):
        raise ValueError("sorted(clock) == sorted(get(index / 'clock.json'))")
    print('Verified 12 packages and 90 launches. Wall clock exceptions:', clock)
if __name__ == '__main__':
    verify(P(sys.argv[1]))
