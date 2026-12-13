"""Three retained Release ON terminal processes. The surrounding driver audits the build."""
from pathlib import Path
import re
import sys

import release_player as player
import generic_space as space
import modifier_binding as mb
import replay_focused
import role_replay as roles
from batch_contract import fields, integer
from build_capture import file, read, require, sha
from complete_general_diagnostic import PREFIX
from retained_handles import exact

REQUEST_ROLE = 'candidate-release'
OUTPUTS = {'Methods.dll', 'ir-target.json', 'request.json', 'inputs.json', 'launch.json', 'exit.json',
           'raw.json', 'Player.log', 'stdout.log', 'stderr.log'}


def _package(run, control, digest, binding, *, fresh=False):
    require(getattr(binding, 'generic', False) is True and binding.role == mb.methods.ROLE,
            'Expected LV03 Release ON native binding')
    trial = Path(binding.trial)
    require(len({run, control, trial}) == 3, 'Reused task')
    mb.task(run, fresh=fresh)
    mb.task(control)
    mb.task(trial)
    package = player.supervised(control, digest, binding.role, binding=binding)
    require(package['role'] == mb.methods.ROLE and len(package['files']) == 22 and
            package['trial'] == sha(file(trial/'trial.json')) and package['receipt'] == digest,
            'Terminal package drift')
    return package


def _matrix(rows, digest, binding):
    return dict(kind='R03TerminalMatrixV1', cases=rows, binding=binding.fingerprint(),
                supervised=digest, runtimeAcceptance=False)


def capture(run, control, digest, binding):
    require(sys.platform == 'darwin', 'Mac required')
    package = _package(run, control, digest, binding, fresh=True)
    run.mkdir(mode=0o700)
    player.sync(run.parent)
    rows = []
    for stimulus in player.CASES:
        space.before_case(run)
        folder = run/stimulus
        player.run_case(folder, stimulus, (control, digest, REQUEST_ROLE), terminal_binding=binding)
        row = read(folder/'diagnostic.json')
        require(row['stimulus'] == stimulus and row['result'] == 'Observed' and
                all(r['pid'] != row['pid'] and r['runId'] != row['runId'] for r in rows),
                'Incomplete or repeated terminal process')
        rows.append(row)
        player.sync(run)
    exact(_package(run, control, digest, binding), package, 'Package changed during capture')
    player.save(run/'matrix.json', _matrix(rows, digest, binding))


def _hashes(folder, roster):
    require({p.name for p in folder.iterdir()} == {*roster, 'diagnostic.json'}, 'Terminal output roster')
    return {name:sha(file(folder/name)) for name in roster}


def _observation(folder, stimulus, row, control, package, signed):
    import terminal_checks
    digest = package['receipt']
    case = player.CASES[stimulus]
    raw_path = file(folder/'raw.json')
    raw = read(raw_path)
    roster = OUTPUTS
    if stimulus != 'engine-unhandled' and raw['finalDiagnostics'].startswith(PREFIX):
        roster = roster | {'raw.json.general.json'}
    hashes = _hashes(folder, roster)
    require(hashes['Methods.dll'] == player.IR_TARGET_SHA256 and
            hashes['ir-target.json'] == player.FIXTURE_RECEIPT and
            hashes['request.json'] == raw['requestSha256'] and
            file(folder/'Player.log').stat().st_size > 0, 'Terminal fixture, log or request mismatch')
    req = read(folder/'request.json')
    nonce = req['runId']
    require(re.fullmatch('[0-9a-f]{32}', nonce), 'Malformed run ID')
    exact(req, dict(schemaVersion=1, runId=nonce, caseId=case, baselineId='R03IR-Isolated-'+REQUEST_ROLE,
                    dllPath=str(folder/'Methods.dll'), dllSha256=player.IR_TARGET_SHA256,
                    stimulus=stimulus), 'Wrong terminal request')
    inputs = read(folder/'inputs.json')
    fields(inputs, 'pinned build', 'Terminal inputs')
    exact(inputs['build'], package, 'Wrong retained build')
    app = control/'R03Isolated.app'
    images = [str(app/path) for path in (roles.package.MAIN, roles.package.UNITY, roles.package.GAME)]
    command = [images[0], '-batchmode', '-nographics', '-r03IrRequest', str(folder/'request.json'),
               '-r03IrOutput', str(raw_path), '-r03IrRunId', nonce, '-logFile', str(folder/'Player.log')]
    held = inputs['pinned']
    end = replay_focused.check_process(folder, app, images, command, held,
                                       [req['dllPath'], str(folder/'ir-target.json')])
    env = end['env']
    require(type(env) is dict and set(env) <= {'HOME','USER','LOGNAME','TMPDIR','LANG','PATH'} and
            all(type(v) is str for v in env.values()) and env.get('PATH') == '/usr/bin:/bin:/usr/sbin:/sbin',
            'Wrong launch environment')
    require(held[str(control/'supervised.json')]['sha256'] == digest and
            all(held[str(folder/name)]['sha256'] == hashes[name]
                for name in ('Methods.dll','ir-target.json','request.json')), 'Changed terminal inputs')
    for name, identity in signed.items():
        require(package['files'][name] == identity['sha256'], 'Wrong signed image')
    token = roles.images(app, signed, held, end)
    semantic = terminal_checks.verify(raw, req, end, digest, raw_path, file(folder/'Player.log').read_text())
    require(semantic['result'] == 'Passed' and integer(raw['processId'], 1) and
            raw['processId'] == end['pid'] and raw['caseId'] == case and raw['runId'] == nonce,
            'Missing terminal observation')
    record = dict(stimulus=stimulus, runtimeAcceptance=False, buildAccepted=False, result='Observed',
                  verifier=semantic, hashes=hashes, pid=end['pid'], runId=nonce)
    exact(row, record, 'Wrong matrix entry')
    exact(read(folder/'diagnostic.json'), record, 'Wrong terminal verdict')
    exact(_hashes(folder, roster), hashes, 'Evidence changed during observation replay')
    return dict(case=case, stimulus=stimulus, pid=end['pid'], birth=end['observation']['before']['birth'],
                runId=nonce, imagesSha256=token, rawSha256=hashes['raw.json'], exitSha256=hashes['exit.json'],
                semantic=semantic), end


def replay(run, matrix, control, digest, binding):
    package = _package(run, control, digest, binding)
    index = file(run/'matrix.json')
    require(sha(index) == matrix and {p.name for p in run.iterdir()} == {'matrix.json', *player.CASES},
            'Wrong terminal matrix or run roster')
    report = read(index)
    rows = report['cases']
    exact(report, _matrix(rows, digest, binding), 'Wrong matrix binding')
    exact([r['stimulus'] for r in rows], list(player.CASES), 'Terminal case order')
    signed = {key:roles.build.identity(control/'R03Isolated.app'/key) for key in roles.package.IMAGES}
    observations = []
    previous = 0
    parent = None
    for stimulus, row in zip(player.CASES, rows, strict=True):
        observation, end = _observation(run/stimulus, stimulus, row, control, package, signed)
        require(end['startNs'] > previous and parent in (None, end['parent']), 'Mixed or overlapping launches')
        previous, parent = end['waitedNs'], end['parent']
        observations.append(observation)
    for name in ('pid','runId','rawSha256','exitSha256','birth'):
        require(len({str(r[name]) for r in observations}) == 3, 'Repeated '+name)
    exact(_package(run, control, digest, binding), package, 'Package changed during replay')
    require(sha(file(index)) == matrix, 'Changed terminal matrix')
    return dict(kind='R03TerminalReplayV1', result='Reconciled', matrix=matrix, supervised=digest,
                binding=binding.fingerprint(), processes=3, sampledMappings=9, observations=observations,
                continuousMappingProven=False, buildAccepted=False, runtimeAcceptance=False)
