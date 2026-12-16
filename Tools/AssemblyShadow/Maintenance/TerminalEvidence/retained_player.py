"""Single PI diagnostic for the LV06-B retained Player. No Editor or build."""
from contextlib import ExitStack
import hashlib
import importlib.abc
import importlib.util
import json
import os
from pathlib import Path
import resource
import threading
import stat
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
TASK = '934b52cb-a10c-44e7-bbed-65d6ef38e074'
RUN = POOL/TASK
CONTROL = POOL/'43f26493-75a3-4c2e-9133-e3ef83fde527'
APP = CONTROL/'R03Isolated.app'
PIN = '18a19322328aa279530061f39dd4434b22b8c4e06a20471feeeb54e120ab1c34'
INDEX = '633ed358c60ce6d07ab7985494f9fbe5f71606ecb34005f9b9dd8daafa8ea921'
ROSTER = '0fc987246f6ec5587d4a09c8a41ec8a28709c9e5aa558939a3a7bd0fb2d7e668'
OLD, CURRENT = 16777231, 16777235
RAW, HOLDS = 40123809792, 112074752
MIB = 1024**2
LIMIT = 128*MIB
PROFILE = ('(version 1)(allow default)(deny process-fork)(deny network*)'
           '(deny file-read* (subpath (param "WORK")))(allow file-read* (subpath (param "APP"))'
           '(subpath (param "CASE")))(deny file-write*)'
           '(allow file-write-data (literal "/dev/null"))(allow file-write-create file-write-data')
SCOPE = 'LV06B-fixed-output-v3'
BUDGET = [38912, 8192, 128, 2]
HELPERS = 'dd0202b901ed6501d752848131e8fdd930064dc9'
TOOLS = {
    '/Library/Frameworks/Python.framework/Versions/3.14/bin/python3': '07919b0fbf82742c24420d7dcadbd459f61bc1feb638eca02b81dccab2daf4d5',
    '/usr/bin/sandbox-exec': '8290e4be7387a0df83cd1559e86afd880464f269450573d012795761fe298f16',
    '/usr/sbin/lsof': '28c36d6b6dfcce1f544717b0d1961aa03441ee0a736fee3e1eaeb215c0fbff4c',
    '/usr/bin/git': '179301dcb41ea78accc3fa0048a7e6f6710d891945a751a34addd622020c1818',
    '/usr/bin/codesign': '214d455584d19abc0d74d02b9cbc7d3da6bdcb0596c235e6156dd9ed2f4e1ba7',
    '/bin/ps': '472992c470606d28f577590decfecd7f4a20f832fd92c671bebc6d44790b5d02',
    '/usr/bin/du': '95c489cf0c0e84cf235ab073500576efc6b681c7d8dcd0936cee4ebaefc15553',
}
MODES = ('initializer-control', 'initializer-failure', 'captured-generic')
IR = HERE.parents[1]/'R03IR'
sys.path[:0] = [str(IR), str(HERE.parent)]


def need(ok, why):
    if not ok:
        raise ValueError(why)


def git(*args, cwd=DEMO):
    return sp.check_output(['/usr/bin/git', '--no-replace-objects', *args], cwd=cwd, timeout=30)


def filehash(path):
    with open(path, 'rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def bootstrap():
    need(sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize and sys.dont_write_bytecode,
         'use -I -S -B')
    need(sys.executable == next(iter(TOOLS)), 'unexpected interpreter')
    for path, expected in TOOLS.items():
        need(filehash(path) == expected, 'tool drift '+path)
    need(git('show', 'HEAD:'+str(Path(__file__).resolve().relative_to(DEMO))) ==
         Path(__file__).read_bytes(), 'runner drift')


class Committed(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    """Resolve project modules only from the frozen Git commit, including late imports."""
    def find_spec(self, fullname, path, target=None):
        spec = importlib.machinery.PathFinder.find_spec(fullname, path)
        if not spec or not spec.origin:
            return None
        location = Path(spec.origin)
        if not location.is_relative_to(DEMO):
            return None
        need(location.suffix == '.py' and location.is_relative_to(DEMO/'Tools')
             and location.resolve(strict=True) == location, 'unexpected project module')
        return importlib.util.spec_from_file_location(fullname, location, loader=self)

    def exec_module(self, module):
        path = Path(module.__file__)
        data = git('show', HELPERS+':'+str(path.relative_to(DEMO)))
        exec(compile(data, str(path), 'exec'), module.__dict__)


def load():
    global player, replay, read, sha, inventory, identity, verify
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
         len(paths) == (110 if entry else 111) and all(p.resolve(strict=True) == p and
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


def wrapper(folder, mode, app=APP):
    allowed = ['Player.log', 'raw.json', replay.B1]
    if mode != player.GENERIC:
        allowed += [replay.TRACE, replay.RECOVERY]
    prefix = ['/usr/bin/sandbox-exec', '-D', 'WORK='+str(WORK.parent),
              '-D', 'APP='+str(app), '-D', 'CASE='+str(folder)]
    rule = PROFILE
    for i, name in enumerate(allowed):
        prefix += ['-D', f'OUT{i}={folder/name}']
        rule += f'(literal (param "OUT{i}"))'
    return prefix + ['-p', rule+')']


PROCESSES = []


def checked_witness(proc, images, item):
    """Wait in short slices so a blocked lsof never postpones owner shutdown."""
    outcome = []
    def sample():
        try:
            outcome.append(player.witness(proc, images, time.monotonic()+10))
        except BaseException as exc:
            outcome.append(exc)
    thread = threading.Thread(target=sample, daemon=True)
    item['mappingFinished'] = item['mappingComplete'] = False
    thread.start()
    try:
        while thread.is_alive():
            live_check()
            thread.join(.05)
        live_check()
        if isinstance(outcome[0], BaseException):
            raise outcome[0]
        need(len(images) == 3 and set(outcome[0]['mappings']) == set(images), 'mapping roster')
        item['mappingComplete'] = True
        return outcome[0]
    finally:
        item['mappingFinished'] = not thread.is_alive()


def process_settled(item):
    result = item.get('exit', {})
    path = RUN/item['mode']/'exit.json'
    need(item.get('mappingFinished') is True and item.get('mappingComplete') is True
         and len(result.get('observation', {}).get('mappings', {})) == 3
         and not item.get('cleanupErrors') and not any(key.endswith(('Error','Errno','TimedOut','SignalAttempt'))
                                                   for key in result)
         and type(result.get('exitCode')) is int and result.get('remainingGroup') is False
         and result.get('pid') == item['pid'] and not result.get('cleanupTimedOut')
         and result.get('waitedNs', 0) > result['startNs'] and record(path) == result
         and not player.group_exists(item['pid']), 'unresolved child or inconsistent exit')


def close_process(proc, item, result, folder):
    try:
        player.settle_player(proc, result)
    except BaseException as exc:
        item['cleanupErrors'].append(['settle', repr(exc)[:512]])
    for key, value in result.items():
        if key.endswith(('Error','Errno','TimedOut','SignalAttempt')):
            item['cleanupErrors'].append([key, str(value)[:512]])
    item['exit'] = result
    try:
        player.save(folder/'exit.json', result)
    except BaseException as exc:
        item['cleanupErrors'].append(['exit record', repr(exc)[:512]])


def launch(folder, command, images, streams):
    env = dict(PATH='/usr/bin:/bin:/usr/sbin:/sbin', HOME=str(folder), TMPDIR=str(folder),
               USER=os.environ['USER'], LOGNAME=os.environ['USER'], LANG='C')
    prefix = wrapper(folder, folder.name)
    journal('wrapper', mode=folder.name, prefix=prefix, command=command)
    barrier(streams)
    start = time.monotonic_ns()
    result = dict(command=command, env=env, cwd=str(folder), parent=os.getpid(),
                  startNs=start, deadlineNs=start+180_000_000_000, runtimeAcceptance=False)
    player.save(folder/'launch.json', result)
    with (folder/'stdout.log').open('xb') as out, (folder/'stderr.log').open('xb') as err:
        live_check()
        item = dict(mode=folder.name, cleanupErrors=[], pid=None)
        PROCESSES.append(item)
        proc = sp.Popen(prefix+command, cwd=folder, env=env, start_new_session=True,
                        stdin=sp.DEVNULL, stdout=out, stderr=err, close_fds=True)
        try:
            item['pid'] = result['pid'] = proc.pid
            journal('started', pid=proc.pid, mode=folder.name)
            result['observation'] = checked_witness(proc, images, item)
            while proc.poll() is None:
                live_check()
                need(time.monotonic_ns() < result['deadlineNs'], 'timeout')
                try:
                    proc.wait(timeout=.1)
                except sp.TimeoutExpired:
                    pass
        except BaseException as exc:
            item['primary'] = repr(exc)[:1024]
            raise
        finally:
            close_process(proc, item, result, folder)
    process_settled(item)
    need('groupSignalAttempt' not in result, 'forced shutdown')
    player.check_exit(result['exitCode'], result['expired'], result['remainingGroup'], result.get('observation'))
    live_check()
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
        observed = launch(folder, command, {str(p):held[str(p)] for p in images}, streams)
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


OWNER = COORD/'LOCKS/workspace/owner.json'
APPROVAL = COORD/'maintenance'/(TASK+'.json')
ERRORS = []
STOP = threading.Event()
ROOTS = {}
SLOT = 128*1024


def record(path):
    need(path.resolve(strict=True) == path and path.stat().st_nlink == 1, 'redirected authority')
    return json.loads(path.read_bytes())


def authority():
    owner = record(OWNER)
    reg = record(COORD/'SESSION/PRIMARY_IMPLEMENTATION.json')
    need(owner['pid'] == os.getppid() and owner['role'] == reg['role'] == 'PRIMARY_IMPLEMENTATION'
         and owner['sessionIdentifier'] == reg['sessionIdentifier'] == PI == os.environ.get('CODEX_THREAD_ID')
         and reg['status'] == 'READY', 'locked PI')
    state = record(COORD/'STATE.json')
    need(not state['activeTasks'] and state['developmentEnabled'] and not state['H2Passed']
         and not state['R03Accepted'] and not state['ReadyForHumanReviewGate']
         and state['controlledExecution']=='SCOPED_OWNER_AUTHORIZED_DIAGNOSTICS' and state['stage']=='M07R/R03', 'state')
    release = record(APPROVAL)
    workspace = record(COORD/'WORKSPACE.json')
    need(release['scope'] == SCOPE and release['task'] == TASK and release['workspace'] == workspace
         and release['operator'] == PI and release['runner'] == filehash(Path(__file__))
         and release['budgetMiB'] == BUDGET and release['approved'] is True and
         release['owner'] == owner and reg == release['registration'], 'one-use approval')
    for role in ('INDEPENDENT_REVIEW','LOCAL_VALIDATION'):
        ref = release['reviews'][role]
        item = COORD/'RESULTS'/(ref['id']+'.json')
        result = record(item)
        need(result['taskId'] == ref['id'] and ref['id'] in state['processedTasks'] and
             result['role'] == role and filehash(item) == ref['sha'] and result['status'] == 'COMPLETED'
             and result['actualSHA'] == {k:v['sha'] for k,v in workspace['repositories'].items()}
             and result['reviewedProposalTaskId'] == TASK and result['reviewedScope'] == SCOPE
             and result['reviewedBudgetMiB'] == BUDGET and result['reviewedRunnerSHA256'] == release['runner']
             and result['readyForScopedPlayer'] is True, 'independent release review')
    return release


def operator():
    owner = record(OWNER)
    reg = record(COORD/'SESSION/PRIMARY_IMPLEMENTATION.json')
    state = record(COORD/'STATE.json')
    ws = record(COORD/'WORKSPACE.json')
    need(set(ws['repositories']) == {'hybridclr','hybridclr_unity','il2cpp_plus','hybridclr_demo'}
         and ws['workspaceRoot'] == reg['workspaceRoot'] == str(WORK) and
         state['controlledExecution'] == 'SCOPED_OWNER_AUTHORIZED_DIAGNOSTICS'
         and state['stage'] == 'M07R/R03' and not state['activeTasks'] and state['developmentEnabled']
         and not any(state[k] for k in ('H2Passed','R03Accepted','ReadyForHumanReviewGate')), 'state/pins')
    need(owner['pid'] == os.getppid() and owner['role'] == reg['role'] == 'PRIMARY_IMPLEMENTATION'
         and owner['sessionIdentifier'] == reg['sessionIdentifier'] == PI == os.environ.get('CODEX_THREAD_ID')
         and not os.environ.get('PI_SESSION_ID') and reg['status']=='READY', 'Codex PI required')
    birth = sp.check_output(['/bin/ps','-p',str(os.getppid()),'-o','lstart='],timeout=5).decode().strip()
    need(birth and owner['birth'] == birth, 'PI parent birth')
    for repo, spec in ws['repositories'].items():
        need(WORK/repo == Path(spec['path']) and
             git('rev-parse','HEAD',cwd=WORK/repo).decode().strip() == spec['sha'], 'source pin')
    return dict(owner=owner, birth=birth, registration=reg, workspace=ws, toolPins=TOOLS)


def initial():
    global RELEASE
    live = operator()
    RELEASE = authority()
    need(RELEASE['parentBirth'] == live['birth'] and live['owner']==RELEASE['owner'], 'owner change')


def directory(path):
    info = path.lstat()
    need(stat.S_ISDIR(info.st_mode) and info.st_dev == CURRENT and path.resolve() == path, 'root drift')
    return info.st_ino


def live_check():
    need(not ERRORS, str(ERRORS))
    need(authority() == RELEASE, 'authority withdrawn')
    need(shutil.disk_usage(POOL).free >= 63*1024*MIB, 'host pressure')
    need({p:directory(p) for p in POOL.iterdir()} == ROOTS, 'pool identities changed')
    allocated = 0
    for item in RUN.iterdir():
        if item.name in MODES:
            directory(item)
            allowed = replay.OUTPUTS | {'diagnostic.json', replay.TRACE, replay.RECOVERY}
            paths = list(item.iterdir())
            need(all(p.name in allowed for p in paths), 'unlisted case file')
        else:
            need(item.name in ('events.jsonl','reserve.json','first.json','pending.json','terminal.json'), 'unlisted output')
            paths = [item]
        for p in paths:
            t = p.lstat()
            need(stat.S_ISREG(t.st_mode) and t.st_nlink == 1 and t.st_dev == CURRENT and
                 t.st_size <= 2*MIB, 'output identity or size')
            allocated += t.st_blocks*512
    need(allocated <= 112*MIB, 'growth limit')


def monitor():
    while not STOP.wait(.2):
        try:
            live_check()
        except BaseException as exc:
            ERRORS.append(repr(exc))
            return


def quiet(held=None):
    check = sp.run(['/usr/sbin/lsof','-nP','-Fpfan','+D',str(RUN)], capture_output=True, timeout=10)
    need(not check.stderr and check.returncode in (0, 1), 'handle census failed')
    if held is None:
        need(not check.stdout and check.returncode == 1, 'output handles remain')
    else:
        expected = {stream.fileno(): name for name, stream in held.items()
                    if Path(name).is_relative_to(RUN)}
        need(len(expected) == 3 and {Path(n).name for n in expected.values()} ==
             {'Methods.dll','ir-target.json','request.json'}, 'held input roster')
        lines = check.stdout.decode().splitlines()
        need(len(lines) == 10 and lines[0] == 'p'+str(os.getpid()), 'foreign or absent handles')
        for i in range(1,10,3):
            fd, access, path = lines[i:i+3]
            need(fd.startswith('f') and fd[1:].isdigit() and access == 'ar'
                 and path == 'n'+expected.pop(int(fd[1:])), 'unexpected descriptor')
        need(not expected, 'missing read handle')
    processes = sp.check_output(['/bin/ps','-axo','comm='],timeout=5).decode().splitlines()
    need(not any(Path(line.strip()).name in ('R03Isolated','Unity','bee_backend','il2cpp')
                 for line in processes), 'active competing process')


def barrier(held=None):
    quiet(held)
    journal('barrier', capacity=space(False))
    live_check()


def joined(folder, mode, end):
    events = [json.loads(l) for l in (RUN/'events.jsonl').read_bytes().splitlines()]
    wrappers = [e for e in events if e['event']=='wrapper' and e['mode']==mode]
    starts = [e for e in events if e['event']=='started' and e['mode']==mode]
    need(len(wrappers)==len(starts)==1 and wrappers[0]['prefix']==wrapper(folder, mode)
         and wrappers[0]['command']==end['command'] and starts[0]['pid']==end['pid']
         and wrappers[0]['ns'] < end['startNs'] < starts[0]['ns'] < end['waitedNs'],
         'wrapper or PID join')


def durable(path, data):
    with path.open('xb') as stream:
        need(stream.write(data) == len(data), 'short write')
        stream.flush()
        os.fsync(stream.fileno())
    player.sync(path.parent)


def reserve():
    durable(RUN/'reserve.json', b'{"status":"UNRESOLVED"}'.ljust(SLOT))
    player.sync(POOL)


def terminal(result):
    data = json.dumps(result, sort_keys=True).encode()
    need(len(data) <= SLOT, 'terminal reserve')
    pending = RUN/'pending.json'
    durable(pending, data)
    need(record(pending) == result and not os.path.lexists(RUN/'terminal.json'), 'terminal conflict')
    pending.rename(RUN/'terminal.json')
    player.sync(RUN)
    need(record(RUN/'terminal.json') == result, 'settlement readback')


def resolve_processes():
    for item in PROCESSES:
        process_settled(item)
    return len(PROCESSES)


def execute():
    global ROOTS
    need(not os.path.lexists(RUN), 'spent')
    resource.setrlimit(resource.RLIMIT_FSIZE, (2*MIB, 2*MIB))
    baseline, signed = package()
    for mode in MODES:
        player.target(mode)
    first = space(True)
    RUN.mkdir(mode=0o700)
    disposition = dict(task=TASK, status='HELD', runtimeAcceptance=False, buildAccepted=False,
                       currentSourceAcceptance=False, errors=[], observations=[])
    worker = threading.Thread(target=monitor, daemon=True)
    try:
        reserve()
        ROOTS = {p:directory(p) for p in POOL.iterdir()}
        journal('spent', release=RELEASE, capacity=first, signed=signed, previousDevice=OLD,
                priorIndexIdentityMatched=False, buildAccepted=False, runtimeAcceptance=False)
        worker.start()
        previous = 0
        results = disposition['observations']
        for mode in MODES:
            barrier()
            row, end = observe(RUN/mode, mode, baseline, signed)
            joined(RUN/mode, mode, end)
            need(end['startNs'] > previous and all(row['pid'] != r['pid'] and row['runId'] != r['runId']
                 and row['birth'] != r['birth'] for r in results), 'process chain')
            previous = end['waitedNs']
            results.append(row)
            journal('case', observation=row)
            barrier()
        for mode, expected in zip(MODES, results, strict=True):
            row, end = compare(RUN/mode, mode, baseline, signed)
            joined(RUN/mode, mode, end)
            need(row == expected, 'final readback')
        need(package() == (baseline, signed), 'final app drift')
        journal('readback', codes=[x['firstFailure'] for x in results])
        events = [json.loads(l) for l in (RUN/'events.jsonl').read_bytes().splitlines()]
        need([e['observation'] for e in events if e['event']=='case'] == results, 'journal mismatch')
        barrier()
    except BaseException as exc:
        disposition['firstFailure'] = repr(exc)[:2048]
        try:
            durable(RUN/'first.json', json.dumps(dict(first=disposition['firstFailure'],
                    processes=PROCESSES, latched=ERRORS)).encode())
        except BaseException as secondary:
            disposition['errors'].append(['first record', repr(secondary)[:512]])
    finally:
        STOP.set()
        if worker.ident is not None:
            worker.join(10)
        for label, action in [('processes',resolve_processes), ('quiet',quiet), ('space',lambda:space(False)), ('authority',live_check),
                              ('journal',lambda:filehash(RUN/'events.jsonl'))]:
            try:
                disposition[label] = action()
            except BaseException as exc:
                disposition['errors'].append([label, repr(exc)[:1024]])
        if (not worker.is_alive() and not disposition['errors'] and not ERRORS
                and 'firstFailure' not in disposition and len(PROCESSES) == len(MODES)):
            disposition['status'] = 'COMPLETE'
        disposition['latched'] = ERRORS
        disposition['launches'] = PROCESSES
        terminal(disposition)
    need(disposition['status']=='COMPLETE', 'stopped, inspect terminal record')


def fixture():
    """Exercise the wrapper with an inert file writer, no Player, Editor or mount."""
    import tempfile
    code = """import os, resource, signal, sys
signal.signal(signal.SIGXFSZ, signal.SIG_IGN)
assert resource.getrlimit(resource.RLIMIT_FSIZE) == (2097152, 2097152)
for name in sys.argv[1:]:
 with open(name,'xb') as out:out.write(b'data')
for dest in ['other','stdout.log','stderr.log']:
 try:
  open(dest,'ab')
 except PermissionError:pass
 else:raise RuntimeError('extra output')
os.write(2,b'error capture')
try:
 with open('raw.json','ab',buffering=0) as f:
  f.write(b'x'*2097152)
  f.write(b'x')
except OSError as err:assert err.errno==27
else:raise RuntimeError('file cap')
try:
 os.fork()
except PermissionError:pass
else:os._exit(3)
print('ok')
"""
    resource.setrlimit(resource.RLIMIT_FSIZE, (2*MIB, 2*MIB))
    for mode in MODES:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp).resolve()
            args = wrapper(folder, mode)
            names = [Path(s.split('=', 1)[1]).name for s in args if s.startswith('OUT')]
            with (folder/'stdout.log').open('xb') as out, (folder/'stderr.log').open('xb') as err:
                sp.run([*args, sys.executable, '-I','-S','-B','-c',code,*names], cwd=folder,
                       timeout=20, stdout=out, stderr=err, check=True)
            need((folder/'stdout.log').read_bytes()==b'ok\n' and
                 (folder/'stderr.log').read_bytes()==b'error capture' and
                 {p.name for p in folder.iterdir()} == set(names) | {'stdout.log','stderr.log'}
                 and (folder/'raw.json').stat().st_size == 2*MIB, 'sandbox constraints')
            print(mode, names, 'bounded')


if __name__ == '__main__':
    bootstrap()
    if sys.argv[1:] == ['execute']:
        initial()
        load()
        execute()
    elif sys.argv[1:] == ['operator']:
        print(json.dumps(operator(),sort_keys=True))
    elif sys.argv[1:] == ['inspect']:
        load()
        print(space(True), package()[1])
        print([str(player.target(mode)) for mode in MODES])
    elif sys.argv[1:] == ['fixture']:
        load()
        fixture()
    else:
        raise ValueError('inspect, fixture or execute')
