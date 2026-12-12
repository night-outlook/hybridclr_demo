"""Reconcile one closed focused matrix against external package and matrix hashes."""
import argparse
from pathlib import Path
from focused_player import (POOL, cases, tail_mode, request_for, project_tail, verify_raw,
                            read, sha, file, require, supervised)
import publication_boundary as boundary
from release_player import same_birth, check_exit, binding


def process(root, app, request, mode, held):
    launch, end = (read(root/name) for name in ('launch.json', 'exit.json'))
    pid = end['pid']
    images = [str(app/'Contents'/p) for p in ('MacOS/R03Isolated', 'Frameworks/UnityPlayer.dylib',
                                             'Frameworks/GameAssembly.dylib')]
    command = [images[0], '-batchmode', '-nographics', '-r03Request', str(root/'request.json'),
               '-r03Output', str(root/'raw.json'), '-r03RunId', request['runId'], '-logFile', str(root/'Player.log')]
    if mode:
        command.extend(['-r03NativeTail', mode])
    require(end['command'] == command and end['cwd'] == str(root) and
            all(end[k] == v for k,v in launch.items()), 'Launch mismatch')
    obs = end['observation']
    check_exit(end['exitCode'], end['expired'], end['remainingGroup'], obs)
    require(end['startNs'] < obs['observedNs'] <= end['waitedNs'] < end['deadlineNs']
            == end['startNs'] + 180_000_000_000, 'Mapping outside budget')
    require(same_birth(obs['before'], obs['after']) and set(obs['mappings']) == set(images), 'Mapping identity')
    for sample in (obs['before'], obs['after']):
        require(sample['pid'] == pid == sample['group'] and sample['parent'] == end['parent']
                and not sample['exiting'] and not sample['zombie'], 'Wrong process')
    for path,row in obs['mappings'].items():
        require(row['n'] == path and row['f'] == 'txt' and int(row['D'],16) == held[path]['device']
                and int(row['i']) == held[path]['inode'], 'Image binding')
    require(set(held) == {*images, str(root/'request.json'), str(app.parent/'supervised.json'),
                          *(d['path'] for d in request['dlls'])}, 'Input roster')
    for path, record in held.items():
        with file(Path(path)).open('rb') as stream:
            require(binding(stream) == record, 'Input drift')
    return end


def replay(root, matrix_sha, control, package_sha, role, producer=False):
    index = file(root/'matrix.json')
    require(root.parent == POOL and sha(index) == matrix_sha, 'Wrong matrix')
    matrix = read(index)
    profile = {'candidate-release':'candidate-tailrelease', 'candidate-debug':'candidate-taildebug',
               'candidate-off':'candidate-off', boundary.ROLE:boundary.ROLE}[role]
    package = supervised(control, package_sha, profile)
    trial = Path(read(control/'supervised.json')['trial'])
    require(trial.parent == POOL and sha(file(trial/'trial.json')) == package['trial'], 'Generation changed')
    rows = cases(role, producer)
    require(matrix['role'] == role and matrix['runtimeAcceptance'] is False and
            [r['case'] for r in matrix['cases']] == [c['id'] for c in rows], 'Wrong cases')
    seen = set()
    last = 0
    for case, verdict in zip(rows, matrix['cases']):
        path = root/case['id']
        require(verdict == read(path/'diagnostic.json') and verdict['receipt'] == package_sha and
                verdict['profile'] == profile and verdict['result'] == 'Observed' and
                verdict['runtimeAcceptance'] is False and verdict['nativeTail'] == tail_mode(case), 'Wrong verdict')
        hashes = {p.name:sha(file(p)) for p in path.iterdir() if p.name != 'diagnostic.json'}
        require(hashes == verdict['hashes'], 'Output drift')
        req = read(path/'request.json')
        expected = request_for(case, trial/'host/player-fixtures')
        expected['runId'] = verdict['runId']
        require(req == expected and req['runId'] not in seen, 'Wrong request')
        seen.add(req['runId'])
        end = process(path, control/'R03Isolated.app', req, tail_mode(case), read(path/'inputs.json'))
        require(last < end['startNs'] and end['pid'] == verdict['pid'], 'Overlap or PID mismatch')
        last = end['waitedNs']
        raw = read(path/'raw.json')
        if case.get('boundary'):
            boundary.check_denial(case['id'], file(path/'Player.log').read_bytes())
            result = boundary.verify(req, raw, hashes['request.json'], end['pid'], package_sha)
        else:
            if tail_mode(case):
                raw = project_tail(raw, case, end['pid'])
            result = verify_raw(req, raw, case, hashes['request.json'], end['pid'])
        require(result == verdict['semantic'], 'Changed semantic result')
    if producer:
        require(sum(v['semantic']['warmWindow']['identifiedLoopAdmissions'] for v in matrix['cases']) > 0,
                'Missing producer')
    return len(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('root', 'matrix_sha', 'control', 'package_sha', 'role'):
        parser.add_argument(name, type=Path if name in ('root','control') else str)
    parser.add_argument('--producer', action='store_true')
    print(replay(**vars(parser.parse_args())))
