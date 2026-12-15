"""Reconcile one closed focused matrix against external package and matrix hashes."""
import argparse
from pathlib import Path
from focused_player import (POOL, LAYOUT, CUMULATIVE, METHODS, GENERIC, CALLER, CORRECTED, check_matrix, cases, tail_mode, request_for, project_tail, verify_raw,
                            read, sha, file, require, supervised)
import publication_boundary as boundary
import retained_handles as handles
import dispatch_matrix as dispatch
from release_player import same_birth, check_exit, binding
from batch_contract import fields, integer


def process(root, app, request, mode, held):
    images = [str(app/'Contents'/p) for p in ('MacOS/R03Isolated', 'Frameworks/UnityPlayer.dylib',
                                             'Frameworks/GameAssembly.dylib')]
    command = [images[0], '-batchmode', '-nographics', '-r03Request', str(root/'request.json'),
               '-r03Output', str(root/'raw.json'), '-r03RunId', request['runId'], '-logFile', str(root/'Player.log')]
    if mode:
        command.extend(['-r03NativeTail', mode])
    return check_process(root, app, images, command, held, [d['path'] for d in request['dlls']])


def check_process(root, app, images, command, held, fixtures):
    """Check the exact command, live Darwin process, three image mappings and held files."""
    launch, end = (read(root/name) for name in ('launch.json', 'exit.json'))
    fields(launch, 'command env cwd parent startNs deadlineNs runtimeAcceptance', 'Pre-launch record')
    fields(end, 'command env cwd parent startNs deadlineNs runtimeAcceptance pid observation exitCode '
                'waitedNs expired remainingGroup', 'Process exit')
    pid = end['pid']
    require(integer(pid, 1) and integer(end['parent'], 1) and end['runtimeAcceptance'] is False and
            integer(end['exitCode']) and end['expired'] is end['remainingGroup'] is False,
            'Invalid exit fields')
    require(end['command'] == command and end['cwd'] == str(root) and
            all(end[k] == v for k,v in launch.items()), 'Launch mismatch')
    handles.exact(launch, {k: end[k] for k in launch}, 'Launch field type mismatch')
    obs = end['observation']
    check_exit(end['exitCode'], end['expired'], end['remainingGroup'], obs)
    require(all(integer(end[k], 1) for k in ('startNs', 'waitedNs', 'deadlineNs')) and
            integer(obs['observedNs'], 1) and end['startNs'] < obs['observedNs'] <= end['waitedNs'] < end['deadlineNs']
            == end['startNs'] + 180_000_000_000, 'Mapping outside budget')
    require(same_birth(obs['before'], obs['after']) and set(obs['mappings']) == set(images), 'Mapping identity')
    for sample in (obs['before'], obs['after']):
        birth = sample['birth']
        require(sample['source'] == 'DarwinProcBsdInfo' and type(birth) is list and len(birth) == 2 and
                integer(birth[0], 1) and integer(birth[1]) and birth[1] < 1000000 and integer(sample['uid']) and
                sample['pid'] == pid == sample['group'] and sample['parent'] == end['parent']
                and sample['exiting'] is sample['zombie'] is False, 'Wrong process')
    for path,row in obs['mappings'].items():
        require(row['n'] == path and row['f'] == 'txt' and int(row['D'],16) == held[path]['device']
                and int(row['i']) == held[path]['inode'], 'Image binding')
    require(set(held) == {*images, str(root/'request.json'), str(app.parent/'supervised.json'),
                          *fixtures}, 'Input roster')
    for path, record in held.items():
        with file(Path(path)).open('rb') as stream:
            require(binding(stream) == record, 'Input drift')
    return end


def replay(root, matrix_sha, control, package_sha, role, producer=False, *, capture_finding=False, binding=None):
    index = file(root/'matrix.json')
    require(root.parent == POOL and sha(index) == matrix_sha, 'Wrong matrix')
    matrix = read(index)
    fields(matrix, 'cases role runtimeAcceptance', 'Focused matrix')
    check_matrix(role, binding, control, package_sha, root)
    if binding is not None:
        require(CORRECTED.get(role) == binding.role and not producer, 'Wrong modifier matrix')
    profile = binding.role if binding is not None else {'candidate-release':'candidate-tailrelease', 'candidate-debug':'candidate-taildebug',
               'candidate-off':'candidate-off', boundary.ROLE:boundary.ROLE, handles.ROLE:handles.ROLE,
               dispatch.ROLE:dispatch.ROLE, LAYOUT:'candidate-tailrelease',
               CUMULATIVE:'candidate-tailrelease', METHODS:METHODS}[role]
    package = supervised(control, package_sha, profile, binding=binding)
    trial = Path(read(control/'supervised.json')['trial'])
    require(trial.parent == POOL and sha(file(trial/'trial.json')) == package['trial'], 'Generation changed')
    if role in (LAYOUT, CUMULATIVE):
        import layout_controls as layout
        layout.check_package(control, package_sha, package)
    if role in (METHODS, GENERIC):
        import method_contracts
        from role_sources import TRIAL
        require(trial == (POOL/TRIAL if binding is None else Path(binding.trial)) and len(package['files']) == 22, 'Wrong method generation')
    rows = cases(role, producer)
    require(matrix['role'] == role and matrix['runtimeAcceptance'] is False and
            [r['case'] for r in matrix['cases']] == [c['id'] for c in rows], 'Wrong cases')
    seen, pids = set(), set()
    last = 0
    for case, verdict in zip(rows, matrix['cases']):
        path = root/case['id']
        handles.exact(verdict, read(path/'diagnostic.json'), 'Wrong diagnostic')
        require(verdict['role'] == case['role'] and verdict['receipt'] == package_sha and
                verdict['profile'] == profile and verdict['result'] == 'Observed' and
                verdict['runtimeAcceptance'] is False and verdict['nativeTail'] == tail_mode(case), 'Wrong verdict')
        hashes = {p.name:sha(file(p)) for p in path.iterdir() if p.name != 'diagnostic.json'}
        require(hashes == verdict['hashes'] and set(hashes) == {
            'inputs.json', 'request.json', 'raw.json', 'Player.log', 'launch.json', 'exit.json',
            'stdout.log', 'stderr.log'}, 'Output drift')
        req = read(path/'request.json')
        expected = request_for(case, trial/'host/player-fixtures', control, root/'fixtures')
        expected['runId'] = verdict['runId']
        handles.exact(req, expected, 'Wrong request')
        require(req['runId'] not in seen, 'Repeated run')
        seen.add(req['runId'])
        end = process(path, control/'R03Isolated.app', req, tail_mode(case), read(path/'inputs.json'))
        if getattr(binding,'installed',False) or getattr(binding,'current_off',False):
            import lv09
            handles.exact(end['env'],lv09.environment(path),'Wrong LV09 Player environment')
        require(last < end['startNs'] and end['pid'] == verdict['pid'] and end['pid'] not in pids,
                'Overlap or PID mismatch')
        pids.add(end['pid'])
        last = end['waitedNs']
        raw = read(path/'raw.json')
        if case.get('ordinary'):
            import modifier_ordinary
            result = modifier_ordinary.verify(req, raw, case, hashes['request.json'], end['pid'])
        elif case.get('methods'):
            result = method_contracts.observe(req, raw, hashes['request.json'], end['pid'],
                                              file(path/'Player.log').read_bytes(), nested=case.get('nested', False))
        elif case.get('caller'):
            import caller_player
            result = caller_player.verify(req, raw, case, hashes['request.json'], end['pid'])
        elif case.get('cumulative'):
            import cumulative_player
            result = cumulative_player.verify(req, raw, case, hashes['request.json'], end['pid'])
        elif case.get('layout'):
            result = layout.verify(req, raw, case, hashes['request.json'], end['pid'])
        elif case.get('dispatch'):
            result = dispatch.verify(req, raw, hashes['request.json'], end['pid'], file(path/'Player.log').read_bytes(), control)
        elif case.get('handles'):
            result = handles.verify(req, raw, hashes['request.json'], end['pid'], file(path/'Player.log').read_bytes())
        elif case.get('boundary'):
            boundary.check_denial(case['id'], file(path/'Player.log').read_bytes())
            result = boundary.verify(req, raw, hashes['request.json'], end['pid'], package_sha)
        else:
            if tail_mode(case):
                raw = project_tail(raw, case, end['pid'])
            result = verify_raw(req, raw, case, hashes['request.json'], end['pid'])
            if getattr(binding,'current_off',False):
                import lv12
                lv12.baseline(raw,case)
        if getattr(binding,'current_off',False):
            import lv12
            lv12.disabled(raw)
        handles.exact(result, verdict['semantic'], 'Changed semantic result')
    if role == CALLER:
        caller_player.compare(matrix['cases'])
    if role in (METHODS, GENERIC):
        status = method_contracts.recipe(binding).compare(matrix['cases'])
        require(status == 'Reconciled' or capture_finding, 'ReturnRequired M07RequiredModifierLost')
    if producer:
        require(sum(v['semantic']['warmWindow']['identifiedLoopAdmissions'] for v in matrix['cases']) > 0,
                'Missing producer')
    require(sha(index) == matrix_sha and supervised(control, package_sha, profile, binding=binding) == package,
            'Matrix or package changed during replay')
    return len(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('root', 'matrix_sha', 'control', 'package_sha', 'role'):
        parser.add_argument(name, type=Path if name in ('root','control') else str)
    parser.add_argument('--producer', action='store_true')
    print(replay(**vars(parser.parse_args())))
