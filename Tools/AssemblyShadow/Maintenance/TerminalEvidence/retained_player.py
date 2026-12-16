"""Single PI diagnostic for the LV06-B retained Player. No Editor or build."""
from contextlib import ExitStack
import hashlib
import importlib.abc
import importlib.util
import json
import os
from pathlib import Path
import plistlib
import shutil
import subprocess as sp
import sys
import time
import uuid

HERE = Path(__file__).resolve().parent
DEMO = HERE.parents[3]
WORK = DEMO.parent
POOL = WORK.parent/'.assembly-shadow-outputs'
COORD = WORK.parent/'.assembly-shadow-coordination'
PI = '01a27ca1-c076-7701-8f18-1b1f64c324f1'
TASK = 'c92877ab-d402-4c2a-8ccb-d73b5c265f04'
RUN = POOL/TASK
MOUNT = Path('/private/tmp/ash-'+TASK)
IMAGE = RUN/'cases.sparseimage'
CONTROL = POOL/'43f26493-75a3-4c2e-9133-e3ef83fde527'
APP = CONTROL/'R03Isolated.app'
PIN = '18a19322328aa279530061f39dd4434b22b8c4e06a20471feeeb54e120ab1c34'
INDEX = '633ed358c60ce6d07ab7985494f9fbe5f71606ecb34005f9b9dd8daafa8ea921'
ROSTER = '18d8e0ff5b27ad080141ea9117af1f44467d659b645647bf34ef6d04b9741b72'
OLD, CURRENT = 16777231, 16777235
RAW, HOLDS = 40123641856, 112074752
MIB = 1024**2
LIMIT = 320*MIB
PROFILE = ('(version 1)(allow default)(deny network-outbound (remote ip "*:*"))'
           '(deny file-write*)(allow file-write-data (literal "/dev/null"))'
           '(allow file-write* (subpath (param "SCRATCH"))')
MODES = ('initializer-control', 'initializer-failure', 'captured-generic')
IR = HERE.parents[1]/'R03IR'
sys.path[:0] = [str(IR), str(HERE.parent)]


def need(ok, why):
    if not ok:
        raise ValueError(why)


def git(*args, cwd=DEMO):
    return sp.check_output(['/usr/bin/git', '--no-replace-objects', *args], cwd=cwd, timeout=30)


class Committed(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    """Do not import paused checkout edits."""
    def find_spec(self, fullname, path, target=None):
        if fullname in ('lv08', 'prepare_build_only', 'release_trial'):
            return importlib.util.spec_from_loader(fullname, self)
        need(fullname not in ('lv13', 'managed_attempts', 'managed_replay'), 'paused input')

    def exec_module(self, module):
        path = IR/(module.__name__ + '.py')
        data = git('show', 'dd0202b901ed6501d752848131e8fdd930064dc9:' + str(path.relative_to(DEMO)))
        module.__file__ = str(path)
        exec(compile(data, str(path), 'exec'), module.__dict__)


sys.meta_path.insert(0, Committed())
import release_player as player
import variant_replay as replay
from build_capture import read, sha, inventory
from reproduce_release import identity
from supervised_build import verify


def package():
    receipt = CONTROL/'supervised.json'
    need(sha(receipt) == PIN and sha(CONTROL/'action-index.json') == INDEX, 'control pin')
    record = read(receipt)
    need(record['role'] == replay.ROLE and record['runtimeAcceptance'] is False and
         record['buildAccepted'] is False and len(record['files']) == 22, 'role')
    need(inventory(APP) == record['files'] and
         {n: (APP/n).stat().st_mode for n in record['files']} == record['modes'], 'app roster')
    need({p.name: sha(p) for p in CONTROL.iterdir() if p.is_file() and p != receipt}
         == record['records'], 'package records')
    signed = {}
    for path in CONTROL.glob('*.outputs.json'):
        for name, previous in read(path).items():
            relative = str(Path(name).relative_to(APP))
            current = identity(name)
            need(previous['device'] == OLD and current == dict(previous, device=CURRENT)
                 and current['sha256'] == record['files'][relative] and relative not in signed,
                 'signed output changed')
            signed[relative] = current
    need(set(signed) == {*replay.roles.package.IMAGES, 'Contents/_CodeSignature/CodeResources'},
         'signature output set')
    verify(APP)
    return (dict(role=replay.ROLE, files=record['files'], receipt=PIN, trial=record['trialSha256']),
            {k: signed[k] for k in replay.roles.package.IMAGES})


def space(entry):
    paths = sorted(POOL.iterdir())
    need(POOL.resolve(strict=True) == POOL and POOL.stat().st_dev == CURRENT and
         len(paths) == (109 if entry else 110) and all(p.resolve(strict=True) == p and
         p.stat().st_dev == CURRENT and p.is_dir() for p in paths), 'pool layout')
    def usage(*names):
        lines = sp.check_output(['/usr/bin/du', '-skP', *names], timeout=75).splitlines()
        result = {}
        for p, line in zip(names, lines, strict=True):
            blocks, name = line.split(b'\t', 1)
            need(bytes(p) == name, 'du path')
            result[p.name] = int(blocks)*1024
        return result
    rows = usage(*paths)
    need((TASK not in rows) == entry and sum(rows.values()) == usage(POOL)[POOL.name], 'pool sum')
    used = rows.pop(TASK, 0)
    digest = hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    free = shutil.disk_usage(POOL).free
    need(digest == ROSTER and sum(rows.values()) == RAW and 0 <= used <= LIMIT and
         RAW + HOLDS + LIMIT <= 38*1024*MIB, 'protected allocation drift')
    need(free >= (64 if entry else 63)*1024*MIB and free - 8192*MIB >= 50*1024*MIB,
         'free floor')
    return dict(free=free, used=used, raw=RAW, held=HOLDS, reserved=RAW+HOLDS+LIMIT)


def journal(event, **detail):
    line = (json.dumps(dict(event=event, ns=time.monotonic_ns(), **detail), sort_keys=True)+'\n').encode()
    path = RUN/'events.jsonl'
    with path.open('xb' if event == 'spent' else 'ab') as f:
        need(f.tell()+len(line) <= 2*MIB, 'journal cap')
        f.write(line)
        f.flush()
        os.fsync(f.fileno())


def launch(folder, command, images):
    scratch = MOUNT/('scratch-'+folder.name)
    scratch.mkdir(mode=0o700)
    env = dict(PATH='/usr/bin:/bin:/usr/sbin:/sbin', HOME=str(scratch), TMPDIR=str(scratch),
               USER=os.environ['USER'], LOGNAME=os.environ['USER'], LANG='C')
    allowed = ['Player.log', 'raw.json', replay.B1]
    if folder.name != player.GENERIC:
        allowed += [replay.TRACE, replay.RECOVERY]
    prefix = ['/usr/bin/sandbox-exec', '-D', 'SCRATCH='+str(scratch)]
    rule = PROFILE
    for i, name in enumerate(allowed):
        dest = folder/name
        need(not os.path.lexists(dest), 'output exists')
        prefix += ['-D', f'OUT{i}={dest}']
        rule += f'(literal (param "OUT{i}"))'
    prefix += ['-p', rule+')']
    journal('wrapper', mode=folder.name, prefix=prefix, command=command)
    start = time.monotonic_ns()
    result = dict(command=command, env=env, cwd=str(folder), parent=os.getpid(),
                  startNs=start, deadlineNs=start+180_000_000_000, runtimeAcceptance=False)
    player.save(folder/'launch.json', result)
    with (folder/'stdout.log').open('xb') as out, (folder/'stderr.log').open('xb') as err:
        proc = sp.Popen(prefix+command, cwd=folder, env=env, start_new_session=True,
                        stdin=sp.DEVNULL, stdout=out, stderr=err, close_fds=True)
        result['pid'] = proc.pid
        try:
            journal('started', pid=proc.pid, mode=folder.name)
            result['observation'] = player.witness(proc, images, time.monotonic()+10)
            while proc.poll() is None:
                need(time.monotonic_ns() < result['deadlineNs'] and
                     shutil.disk_usage(MOUNT).free >= 32*MIB and
                     shutil.disk_usage(POOL).free >= 63*1024*MIB, 'live floor or timeout')
                try:
                    proc.wait(timeout=.25)
                except sp.TimeoutExpired:
                    pass
        finally:
            player.settle_player(proc, result)
            player.save(folder/'exit.json', result)
    need('groupSignalAttempt' not in result, 'forced shutdown')
    player.check_exit(result['exitCode'], result['expired'], result['remainingGroup'], result.get('observation'))
    return result


def observe(folder, mode, baseline, signed):
    folder.mkdir(mode=0o700)
    src = player.target(mode)
    dll = folder/'Methods.dll'
    shutil.copyfile(src, dll)
    dll.chmod(0o400)
    player.sync(dll)
    digest = sha(src)
    player.save(folder/'ir-target.json', dict(mode=mode, sha256=digest))
    label = 'Captured' if mode == player.GENERIC else 'Initializer'
    prefix = '-r03Ir'+label
    nonce = uuid.uuid4().hex
    req = dict(schemaVersion=1, runId=nonce, caseId=player.CONTROLS[replay.ROLE][mode],
               baselineId='R03'+('CapturedGeneric' if label == 'Captured' else label)+'-candidate-release',
               dllPath=str(dll), dllSha256=digest, stimulus=mode)
    path = folder/'request.json'
    player.save(path, req)
    path.chmod(0o400)
    images = [APP/k for k in (replay.roles.package.MAIN, replay.roles.package.UNITY, replay.roles.package.GAME)]
    command = [str(images[0]), '-batchmode', '-nographics', prefix+'Request', str(path),
               prefix+'Output', str(folder/'raw.json'), prefix+'RunId', nonce, '-logFile', str(folder/'Player.log')]
    with ExitStack() as stack:
        receipt = CONTROL/'supervised.json'
        streams = {str(p): stack.enter_context(p.open('rb'))
                   for p in (*images, receipt, path, dll, folder/'ir-target.json')}
        def pins():
            return {k: player.binding(v) for k, v in streams.items()}
        held = pins()
        for name, row in signed.items():
            record = held[str(APP/name)]
            need(all(row[k] == record[k] for k in ('device','inode','sha256')), 'held image')
            info = sp.run(['/usr/bin/codesign', '-dvv', str(APP/name)], timeout=10, capture_output=True,
                          text=True, check=True)
            need('Signature=adhoc' in info.stderr.splitlines(), 'signature type')
        need(held[str(receipt)]['sha256'] == PIN and held[str(dll)]['sha256'] == digest
             and read(path) == req and package() == (baseline, signed), 'prelaunch binding')
        player.save(folder/'inputs.json', dict(pinned=held, build=baseline))
        observed = launch(folder, command, {str(p):held[str(p)] for p in images})
        need(held == pins(), 'held input drift')
    hashes = player.closed_outputs(folder)
    semantic = player.verify_variant(folder, req, observed)
    need(semantic['result'] == 'Passed' and package() == (baseline, signed)
         and hashes == player.closed_outputs(folder), 'semantic or package drift')
    player.save(folder/'diagnostic.json', dict(result='Observed', stimulus=mode, runtimeAcceptance=False,
                buildAccepted=False, verifier=semantic, hashes=hashes, pid=observed['pid'], runId=nonce))
    return compare(folder, mode, baseline, signed)


def compare(folder, mode, baseline, signed):
    hashes = player.closed_outputs(folder)
    expected = replay.OUTPUTS | {'diagnostic.json'}
    if mode != player.GENERIC:
        expected.update((replay.TRACE, replay.RECOVERY))
    need(set(hashes) == expected, 'case roster')
    row, end = replay._observation(folder, mode, CONTROL, baseline, signed, hashes)
    need(row['firstFailure'] == replay.EXPECTED[mode][0] and hashes == player.closed_outputs(folder),
         'case drift')
    return row, end


def authorize():
    need(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.dont_write_bytecode,
         'use -I -S -B')
    owner = read(COORD/'LOCKS/workspace/owner.json')
    need(os.environ.get('CODEX_THREAD_ID') == PI == owner['sessionIdentifier'] and
         owner['pid'] == os.getppid() and owner['role'] == 'PRIMARY_IMPLEMENTATION', 'locked PI')
    state = read(COORD/'STATE.json')
    need(not state['activeTasks'] and state['developmentEnabled'] and not state['H2Passed']
         and not state['R03Accepted'] and not state['ReadyForHumanReviewGate'], 'state')
    release = read(COORD/'maintenance'/(TASK+'.json'))
    workspace = read(COORD/'WORKSPACE.json')
    need(release['scope'] == 'retained-LV06B-three-process-only' and release['task'] == TASK
         and release['workspace'] == workspace and release['operator'] == PI and
         release['runner'] == sha(Path(__file__)) and release['budgetMiB'] == [38912,8192,320,256]
         and release['approved'] is True, 'one-use approval')
    for repo, spec in workspace['repositories'].items():
        need(WORK/repo == Path(spec['path']) and
             git('rev-parse','HEAD',cwd=WORK/repo).decode().strip() == spec['sha'], 'source pin')
    need(git('show','HEAD:'+str(Path(__file__).resolve().relative_to(DEMO))) ==
         Path(__file__).read_bytes(), 'runner drift')
    for name, module in tuple(sys.modules.items()):
        path = getattr(module, '__file__', None)
        if path and Path(path).is_relative_to(DEMO/'Tools') and name not in (
                'lv08', 'prepare_build_only', 'release_trial'):
            need(Path(path).read_bytes() == git('show', 'HEAD:'+str(Path(path).relative_to(DEMO))),
                 'module drift '+name)
    for role in ('INDEPENDENT_REVIEW','LOCAL_VALIDATION'):
        ref = release['reviews'][role]
        item = COORD/'RESULTS'/(ref['id']+'.json')
        result = read(item)
        need(result['taskId'] == ref['id'] and ref['id'] in state['processedTasks'] and
             result['role'] == role and sha(item) == ref['sha'] and result['status'] == 'COMPLETED'
             and result['actualSHA'] == {k:v['sha'] for k,v in workspace['repositories'].items()}
             and result['readyForScopedPlayer'] is True, 'independent release review')
    return release


def hdi(*args):
    return sp.check_output(['/usr/bin/hdiutil', *args], timeout=90, stdin=sp.DEVNULL)


def device():
    image, = [x for x in plistlib.loads(hdi('info','-plist'))['images'] if x.get('image-path') == str(IMAGE)]
    dev, = [v['dev-entry'] for v in image['system-entities'] if v.get('mount-point') == str(MOUNT)]
    need(MOUNT.is_mount() and MOUNT.resolve(strict=True) == MOUNT and
         MOUNT.stat().st_dev != CURRENT and shutil.disk_usage(MOUNT).total <= 256*MIB, 'private image')
    return dev


def execute():
    release = authorize()
    need(not os.path.lexists(RUN) and not os.path.lexists(MOUNT), 'spent or occupied')
    baseline, signed = package()
    for mode in MODES:
        player.target(mode)
    initial = space(True)
    RUN.mkdir(mode=0o700)
    journal('spent', release=release, capacity=initial, signed=signed, previousDevice=OLD,
            priorIndexIdentityMatched=False, buildAccepted=False, runtimeAcceptance=False)
    player.sync(RUN)
    player.sync(POOL)
    attached = False
    try:
        hdi('create','-size','256m','-layout','GPTSPUD','-fs','HFS+','-volname','R03ControlC928',
            '-type','SPARSE',str(IMAGE))
        MOUNT.mkdir(mode=0o700)
        hdi('attach','-nobrowse','-noautoopen','-mountpoint',str(MOUNT),'-plist',str(IMAGE))
        attached = True
        disk = device()
        results = []
        previous = 0
        for mode in MODES:
            need(device() == disk and shutil.disk_usage(MOUNT).free >= 96*MIB and
                 authorize() == release, 'launch barrier')
            journal('ready', mode=mode, capacity=space(False))
            row, end = observe(MOUNT/mode, mode, baseline, signed)
            need(end['startNs'] > previous and all(row['pid'] != r['pid'] and row['runId'] != r['runId']
                 and row['birth'] != r['birth'] for r in results), 'process chain')
            previous = end['waitedNs']
            results.append(row)
            journal('case', observation=row)
        need([compare(MOUNT/m, m, baseline, signed)[0] for m in MODES] == results and
             package() == (baseline, signed), 'final readback')
        journal('readback', codes=[x['firstFailure'] for x in results], currentSourceAcceptance=False)
    except BaseException as exc:
        journal('failed', reason=repr(exc)[:2048])
        raise
    finally:
        if attached:
            hdi('detach', device())
        journal('settlement', capacity=space(False), image=sha(IMAGE) if IMAGE.is_file() else None)
    journal('complete', runtimeAcceptance=False, buildAccepted=False)


if __name__ == '__main__':
    if sys.argv[1:] == ['inspect']:
        print(space(True), package()[1])
        print([str(player.target(mode)) for mode in MODES])
    elif sys.argv[1:] == ['execute']:
        execute()
    else:
        raise ValueError('inspect or execute')
