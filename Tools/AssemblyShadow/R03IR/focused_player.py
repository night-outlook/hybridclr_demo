"""Current candidate R03 matrix on fresh supervised packages, one process per case."""
import argparse
from contextlib import ExitStack
from pathlib import Path
import subprocess
import sys
import uuid

from release_player import (POOL, HERE, file, sha, read, save, sync, supervised, binding as stream_binding,
                            closed_outputs, launch, require)
from batch_contract import verify_raw
from focused_tail import project_tail
import publication_boundary as boundary
import retained_handles as handles
import dispatch_matrix as dispatch
from ir_original_fixtures import validate_inventory

INVENTORY = 'bcb4fba174fdcf1368a66357d1220b83e8bcc7ba0825431be704bafd4b57071b'
LAYOUT = 'candidate-layout'
CUMULATIVE = 'candidate-cumulative'
METHODS = 'candidate-methods'
GENERIC = 'generic-methods'
CALLER = 'caller-switch'
LOADS = 'modifier-loads'
DISABLED = 'modifier-off'
CORRECTED = {METHODS: METHODS, GENERIC: METHODS, CALLER: METHODS, LOADS: METHODS, DISABLED: 'candidate-off'}
ROLES = {'candidate-release': 10, 'candidate-debug': 3, 'candidate-off': 1}


def check_matrix(role, binding, control=None, digest=None, root=None):
    if getattr(binding,'current_off',False):
        import lv12
        lv12.check(role,binding,control,digest,root)
        return
    if getattr(binding,'installed',False):
        import lv09
        lv09.check(role,binding,control,digest,root)
        return
    caller = getattr(binding, 'caller', False) is True
    require((role == CALLER) == caller and
            (role in (GENERIC, CALLER)) == (getattr(binding, 'generic', False) is True),
            'Generic methods require their own native binding')
    if getattr(binding, 'candidate', None) is not None:
        require(role in (METHODS, GENERIC, CALLER), 'Native comparison only admits M diagnostics or LV04')


def cases(role, controls=False):
    if role == CALLER:
        import caller_player
        require(not controls, 'No producer on caller controls')
        return caller_player.cases()
    if role in (LOADS, DISABLED):
        import modifier_ordinary
        require(not controls, 'Wrong ordinary control selection')
        source = 'candidate-release' if role == LOADS else 'candidate-off'
        baseline, = [r for r in cases(source) if r.get('noPatch')]
        loads = [dict(baseline, id=label, ordinary=True) for label in modifier_ordinary.CASES]
        return loads if role == LOADS else [baseline, *loads]
    if role == GENERIC:
        import generic_fixtures
        direct = cases(METHODS, controls)
        return direct + [dict(direct[0], id=label, nested=True) for label in generic_fixtures.CASES]
    if role == CUMULATIVE:
        import cumulative_player
        require(not controls, 'No producer on cumulative controls')
        return cumulative_player.cases()
    if role == METHODS:
        import method_contracts
        require(not controls, 'No producer on method controls')
        template, = [r for r in cases('candidate-release') if r['id'] == 'C08-interface-change']
        return [dict(template, id=label, methods=True, outcome='method-contract')
                for label in method_contracts.CASES]
    if role == LAYOUT:
        import layout_controls as layout
        require(not controls, 'No producer on layout controls')
        template, = [r for r in cases('candidate-release') if r['id'] == 'C08-interface-change']
        return [dict(template, id=label, layout=True) for label in layout.CASES]
    if role in (boundary.ROLE, handles.ROLE, dispatch.ROLE):
        require(not controls, 'No producer control on instrumented package')
        template, = [r for r in cases('candidate-release') if r['id'] == 'C03-moved-slot']
        if role == dispatch.ROLE:
            return [dict(template, id=label, dispatch=True, warmCertificate=False) for label in dispatch.CASES]
        if role == handles.ROLE:
            return [dict(template, id=label, handles=True, warmCertificate=False) for label in handles.CASES]
        return [dict(template, id=label, boundary=True) for label in boundary.CASES]
    require(role in ROLES, 'Candidate package required')
    rows = [r for r in read(HERE.parent/'R03/player-cases.json')['cases'] if r['role'] == role]
    require(len(rows) == ROLES[role] == len({r['id'] for r in rows}), 'Changed matrix')
    if controls:
        require(role == 'candidate-release', 'Natural producer controls require Release ON')
        names = ['C03-moved-slot', 'C04-old-AOT-guard', 'C05-direction-reversal', 'C07-private-primitive-append']
        by_name = {r['id']: r for r in rows}
        rows = [dict(by_name[n], id='PC-' + n, producerControl=True) for n in names]
    return rows


def request_for(case, fixtures, control=None, layout_folder=None):
    index = file(fixtures/'inventory.json')
    require(sha(index) == INVENTORY, 'Wrong S inventory')
    rows = validate_inventory(read(index))
    dlls = []
    for name in case['dlls']:
        row = rows[name]
        path = file(fixtures/name)
        require(sha(path) == row['sha256'], 'Fixture changed')
        dlls.append(dict(name=row['assembly'], path=str(path), sha256=row['sha256']))
    if case.get('ordinary'):
        import modifier_ordinary
        require(not dlls and case['noPatch'] and layout_folder is not None, 'Wrong ordinary inputs')
        dlls = [modifier_ordinary.target(layout_folder, case['id'])]
    if case.get('caller'):
        import caller_player
        require(layout_folder is not None and case['dlls'] == ['baseline/A.dll', 'baseline/B.dll'],
                'Wrong caller template')
        dlls = caller_player.targets(layout_folder, case['id'])
    if case.get('cumulative'):
        import cumulative_player
        require(layout_folder is not None and case['dlls'] == ['baseline/A.dll', 'baseline/B.dll'],
                'Wrong cumulative template')
        dlls = cumulative_player.targets(layout_folder, case['id'])
    if case.get('layout') or case.get('methods'):
        import layout_controls as layout
        name = 'baseline/R03Contract.dll'
        target = layout.target
        outcome = 'admission-reject'
        if case.get('methods'):
            if case.get('nested'):
                from generic_fixtures import target
            else:
                from method_contracts import target
            outcome = 'method-contract'
        require(layout_folder is not None and case['dlls'] == ['interface/R03Contract.dll'] and
                case['invoke'] == layout.OWNER and case['outcome'] == outcome and
                sha(file(fixtures/name)) == layout.PLAYER_SHA == rows[name]['sha256'], 'Wrong layout template')
        dlls = [target(layout_folder, case['id'])]
    if case.get('dispatch'):
        require(control is not None and case['dlls'] == ['virtual-slot/Methods.dll'], 'Wrong dispatch template')
        dlls = [dispatch.target(control, case['id'])]
    if case.get('handles'):
        require(case['dlls'] == ['virtual-slot/Methods.dll'] and case['id'] in handles.CASES and
                dlls[0]['sha256'] != handles.IR_TARGET_SHA256, 'Wrong handle template')
        dlls = [handles.target()]
    return dict(schemaVersion=1, runId=uuid.uuid4().hex, caseId=case['id'],
                baselineId='R03-Isolated-' + case['role'], candidates=['A','B','Layout','Methods','R03Contract'],
                stable=['mscorlib'], roots=case['roots'] if case.get('caller') else [d['name'] for d in dlls],
                dlls=dlls, invokeAssembly=case['invoke'],
                **{k: case.get(k, False) for k in ('observeMethod','oldExecutionGuard','noPatch','producerControl')})


def tail_mode(case):
    if case.get('boundary') or case.get('handles') or case.get('dispatch') or case.get('methods'):
        return 'reject'
    if case['outcome'] == 'admission-reject':
        return 'reject'
    if case.get('oldExecutionGuard'):
        require(case['outcome'] == 'success' and case['observeMethod'] and
                case['invoke'] == 'Methods', 'Wrong guard stimulus')
        return 'guard'
    return None


def observe(root, case, control, digest, *, binding=None):
    if getattr(binding,'current_off',False):
        import lv12
        lv12.before_case(root,case,control,digest,binding)
    root.mkdir(mode=0o700)
    verdict = dict(result='Incomplete', case=case['id'], role=case['role'], runtimeAcceptance=False)
    try:
        role = {'candidate-release': 'candidate-tailrelease', 'candidate-debug': 'candidate-taildebug',
                'candidate-off': 'candidate-off'}[case['role']]
        mode = tail_mode(case)
        if case.get('boundary'):
            role = boundary.ROLE
        if case.get('handles'):
            role = handles.ROLE
        if case.get('dispatch'):
            role = dispatch.ROLE
        if case.get('methods') or case.get('caller') or (case.get('ordinary') and case['role'] == 'candidate-release'):
            role = METHODS
        verdict.update(profile=role, nativeTail=mode)
        before = supervised(control, digest, role, binding=binding)
        seal = control/'supervised.json'
        trial = Path(read(seal)['trial'])
        require(trial.parent == POOL and sha(file(trial/'trial.json')) == before['trial'], 'Wrong trial')
        request = request_for(case, trial/'host/player-fixtures', control, root.parent/'fixtures')
        req, raw, log = root/'request.json', root/'raw.json', root/'Player.log'
        save(req, request)
        req.chmod(0o400)
        app = control/'R03Isolated.app'
        images = [app/'Contents'/s for s in ('MacOS/R03Isolated','Frameworks/UnityPlayer.dylib',
                                             'Frameworks/GameAssembly.dylib')]
        argv = [str(images[0]), '-batchmode', '-nographics', '-r03Request', str(req), '-r03Output',
                str(raw), '-r03RunId', request['runId'], '-logFile', str(log)]
        if mode:
            argv.extend(['-r03NativeTail', mode])
        with ExitStack() as stack:
            pins = {str(p): before['files'][str(p.relative_to(app))] for p in images}
            pins.update({d['path']: d['sha256'] for d in request['dlls']})
            pins.update({str(seal): digest, str(req): sha(req)})
            streams = {p: stack.enter_context(file(p).open('rb')) for p in pins}
            held = {p: stream_binding(f) for p, f in streams.items()}
            require(read(req) == request and all(held[p]['sha256'] == h for p,h in pins.items()),
                    'Unbound launch input')
            save(root/'inputs.json', held)
            require({p.name for p in root.iterdir()} == {'inputs.json','request.json'}, 'Stale case')
            options={}
            if getattr(binding,'current_off',False):
                options['environment']=lv12.before_launch(root,case,control,digest,binding)
                options['monitor']=lv12.monitor
                options['started']=lv12.started
            elif getattr(binding,'installed',False):
                import lv09
                options['environment']=lv09.before_launch(root,case,control,digest,binding)
            exit_record = launch(root, argv, {str(p): held[str(p)] for p in images}, **options)
            require(held == {p: stream_binding(f) for p, f in streams.items()}, 'Changed launch input')
        hashes = closed_outputs(root)
        require(hashes[req.name] == pins[str(req)] and file(log).stat().st_size, 'Request or log mismatch')
        data = read(raw)
        if case.get('ordinary'):
            import modifier_ordinary
            result = modifier_ordinary.verify(request, data, case, hashes[req.name], exit_record['pid'])
        elif case.get('methods'):
            import method_contracts
            result = method_contracts.observe(request, data, hashes[req.name], exit_record['pid'],
                                              file(log).read_bytes(), nested=case.get('nested', False))
        elif case.get('caller'):
            import caller_player
            result = caller_player.verify(request, data, case, hashes[req.name], exit_record['pid'])
        elif case.get('cumulative'):
            import cumulative_player
            result = cumulative_player.verify(request, data, case, hashes[req.name], exit_record['pid'])
        elif case.get('layout'):
            import layout_controls as layout
            result = layout.verify(request, data, case, hashes[req.name], exit_record['pid'])
        elif case.get('dispatch'):
            result = dispatch.verify(request, data, hashes[req.name], exit_record['pid'], file(log).read_bytes(), control)
        elif case.get('handles'):
            result = handles.verify(request, data, hashes[req.name], exit_record['pid'], file(log).read_bytes())
        elif case.get('boundary'):
            boundary.check_denial(case['id'], file(log).read_bytes())
            result = boundary.verify(request, data, hashes[req.name], exit_record['pid'], digest)
        else:
            if mode:
                data = project_tail(data, case, exit_record['pid'])
            result = verify_raw(request, data, case, hashes[req.name], exit_record['pid'])
            if getattr(binding,'current_off',False):
                import lv12
                lv12.baseline(data,case)
        if getattr(binding,'current_off',False):
            lv12.disabled(data)
        require(supervised(control, digest, role, binding=binding) == before and closed_outputs(root) == hashes,
                'Changed package or output')
        verdict.update(result='Observed', pid=exit_record['pid'], hashes=hashes, semantic=result,
                       receipt=digest, runId=request['runId'])
    except BaseException as exc:
        verdict['error'] = repr(exc)
        raise
    finally:
        save(root/'diagnostic.json', verdict)
    require(read(root/'diagnostic.json') == verdict, 'Receipt readback mismatch')
    return verdict


def run(root, control, digest, role, controls=False, *, binding=None, graph=None):
    require(root.parent == POOL and root.resolve() == root and not root.exists() and
            sys.platform == 'darwin', 'New Darwin task required')
    rows = cases(role, controls)
    check_matrix(role, binding, control, digest, root)
    require((role == CALLER) == (graph is not None), 'Caller matrix requires the verified graph')
    if binding is not None or role in (LOADS, DISABLED):
        require(binding is not None and CORRECTED.get(role) == binding.role, 'Wrong modifier matrix')
    if role in (LOADS, DISABLED):
        import modifier_ordinary
        stage = modifier_ordinary.target
    elif role == CALLER:
        import caller_player
        require(len(supervised(control, digest, METHODS, binding=binding)['files']) == 22,
                'Wrong caller package')
        rows = caller_player.cases(graph)
        stage = caller_player.targets
    elif role in (LAYOUT, CUMULATIVE, METHODS, GENERIC):
        import layout_controls as layout
        import role_sources
        if role in (METHODS, GENERIC):
            import method_contracts
            probe = method_contracts.recipe(binding)
            package = supervised(control, digest, METHODS, binding=binding)
            require(read(control/'supervised.json')['trial'] == (
                    str(POOL/role_sources.TRIAL) if binding is None else binding.trial) and
                    len(package['files']) == 22, 'Wrong method package generation')
            for case in rows:
                probe.fixture(case['id'])
            stage = probe.target
        else:
            layout.check_package(control, digest, supervised(control, digest, role_sources.PROFILE))
            if role == CUMULATIVE:
                import cumulative_player
                cumulative_player.fixtures()
                stage = cumulative_player.targets
            else:
                for case in rows:
                    layout.pair(case['id'])
                stage = layout.target
        if binding is None:
            role_sources.generation()
    campaign=None
    if getattr(binding,'current_off',False):
        import lv12 as campaign
    elif getattr(binding,'installed',False):
        import lv09 as campaign
    if campaign:
        campaign.begin(root,role,rows)
    root.mkdir(mode=0o700)
    if campaign:
        campaign.created(root,role)
    sync(root.parent)
    if role in (LAYOUT, CUMULATIVE, METHODS, GENERIC, CALLER, LOADS, DISABLED):
        for case in rows:
            if role != DISABLED or case.get('ordinary'):
                stage(root/'fixtures', case['id'], create=True)
    outcomes = []
    for case in rows:
        if campaign:
            campaign.staged(root,role)
        elif role in (GENERIC, CALLER):
            import generic_space
            generic_space.before_case(root)
        else:
            subprocess.run([sys.executable, '-B', str(HERE.parent/'Maintenance/space_policy.py'), 'plan',
                            str(POOL), '--peak-mib', '1024', '--growth-mib', '512'], check=True, stdout=sys.stderr)
        result = observe(root/case['id'], case, control, digest, binding=binding)
        require(all(result['pid'] != row['pid'] and result['runId'] != row['runId'] for row in outcomes),
                'Non-distinct process or run')
        if campaign:
            campaign.completed(root,role,result)
        outcomes.append(result)
        sync(root)
    if controls:
        require(sum(r['semantic']['warmWindow']['identifiedLoopAdmissions'] for r in outcomes) > 0,
                'No natural producer coverage')
    if role in (METHODS, GENERIC):
        verdict = probe.compare(outcomes)
    if role == CALLER:
        caller_player.compare(outcomes)
    save(root/'matrix.json', dict(cases=outcomes, role=role, runtimeAcceptance=False))
    if role in (METHODS, GENERIC) and verdict == 'ReturnRequired':
        print('ReturnRequired M07RequiredModifierLost', file=sys.stderr)
        if role == METHODS:
            raise SystemExit(2)
    if role == GENERIC:
        # The LV03 caller closes the storage monitor before returning exit 2.
        return verdict


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--control', type=Path, required=True)
    parser.add_argument('--sha256', required=True)
    parser.add_argument('--role', choices=[*ROLES, boundary.ROLE, handles.ROLE, dispatch.ROLE, METHODS], required=True)
    parser.add_argument('--producer-controls', action='store_true')
    args = parser.parse_args()
    run(args.output, args.control, args.sha256, args.role, args.producer_controls)
