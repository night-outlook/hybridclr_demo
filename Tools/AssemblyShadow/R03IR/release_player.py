"""Bounded observation of ordinary terminal diagnostics. No build or retry."""
import argparse
from contextlib import ExitStack
import hashlib
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
import uuid

from reproduce_release import original, TRIAL, POOL, BUILD, MAIN, UNITY, GAME, HERE, MAIN_SHA, UNITY_SHA, GAME_SHA
from build_capture import read, file, sha, require, write
from run_terminal_local import IR_TARGET_SHA256, IR_TARGET_MVID, verify_ir, verify_engine
from command_lifetime import group_exists
from terminal_variants import VARIANTS, GENERIC, target, verify_variant
sys.path.insert(0, str(HERE.parent / 'R02'))
from process_identity import kernel_identity, same_birth

FIXTURE = ('a618f010c4a6468ac3b9cac7a84800ff77b98691:Docs/AssemblyShadow/History/M07R/R03/'
           'local-validation-20261010-ir-r03-02-e-native-receipt/batch/host/ir-side-effect/')
FIXTURE_RECEIPT = '8858b101c5188f0acf0dd076cf05d04134bcfcff0f7fdfd1db86b8f7703f1c0c'
CASES = {'baseline-owner': 'IR-R03-02-release-baseline', 'type-resolution': 'IR-R03-02-release-type',
         'engine-unhandled': 'IR-R03-02-release-engine'}
IMAGES = (MAIN, UNITY, GAME)


def sync(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def save(path, data):
    write(path, data)
    sync(path)
    sync(path.parent)


def fixture(root, trial=None):
    trial = TRIAL if trial is None else trial
    for name, digest in [('Methods.dll', IR_TARGET_SHA256), ('ir-target.json', FIXTURE_RECEIPT)]:
        data = subprocess.check_output(['git', '-C', HERE.parents[2], 'show', FIXTURE + name], timeout=15)
        require(hashlib.sha256(data).hexdigest() == digest, 'Changed fixture ' + name)
        with (root / name).open('xb') as stream:
            stream.write(data)
        (root / name).chmod(0o400)
        sync(root / name)
    row = read(root / 'ir-target.json')
    dll = root / 'Methods.dll'
    require(row['sha256'] == IR_TARGET_SHA256 and row['mvid'] == IR_TARGET_MVID and
            row['size'] == dll.stat().st_size and row['kind'] == 'R03IRSideEffectFixture' and
            row['expectedIncrementPerCall'] == 1 and row['sideEffectInstructionsVerified'] is True and
            row['layoutEditorAdmission'] == 'Passed' and row['runtimeAcceptance'] is False and
            all(sha(file(trial / 'host/player-fixtures' / folder / 'Methods.dll')) != IR_TARGET_SHA256
                for folder in ['baseline', 'virtual-slot']), 'Fixture binding failed')
    return dll


def binding(stream):
    st = os.fstat(stream.fileno())
    require(os.path.samestat(st, file(stream.name).stat()), 'Replaced input: ' + stream.name)
    stream.seek(0)
    h = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024*1024), b''):
        h.update(chunk)
    return dict(device=st.st_dev, inode=st.st_ino, size=st.st_size, sha256=h.hexdigest())


def mapped(text, pid, images):
    lines = text.splitlines()
    require(lines and lines[0] == 'p' + str(pid), 'Wrong process observation')
    matches, current = {}, {}
    for line in lines[1:]:
        if line.startswith('f'):
            current = {'f': line[1:]}
        elif line[:1] in ('D', 'i', 'n'):
            current[line[0]] = line[1:]
            if line.startswith('n') and line[1:] in images and current.get('f') == 'txt':
                path = line[1:]
                row = images[path]
                require(int(current['D'], 16) == row['device'] and int(current['i']) == row['inode'],
                        'Image mapping identity mismatch')
                matches[path] = dict(current)
    return matches


def live(info, pid):
    require(info and info['pid'] == pid and info['parent'] == os.getpid() and info['group'] == pid
            and info['uid'] == os.getuid() and not info['zombie'] and not info['exiting'],
            'Missing live owned birth')


def witness(proc, images, deadline):
    pid = proc.pid
    first = kernel_identity(pid)
    live(first, pid)
    while time.monotonic() < deadline:
        before = kernel_identity(pid)
        live(before, pid)
        require(same_birth(first, before), 'Changed birth')
        remaining = deadline - time.monotonic()
        require(remaining > 0, "Observation expired")
        sample = subprocess.run(['/usr/sbin/lsof', '-nP', '-a', '-p', str(pid), '-d', 'txt', '-FpfiDn'],
                                capture_output=True, text=True, timeout=min(3, remaining))
        after = kernel_identity(pid)
        live(after, pid)
        require(same_birth(before, after) and sample.returncode == 0, 'Incomplete mapping sample')
        matches = mapped(sample.stdout, pid, images)
        if matches.keys() == images.keys():
            require(time.monotonic() < deadline, "Late mapping sample")
            return dict(before=before, after=after, mappings=matches, observedNs=time.monotonic_ns())
        time.sleep(.01)
    raise RuntimeError('No complete live image observation')


def check_exit(code, expired, remaining, observed):
    require(code == 0 and not expired and not remaining and observed, 'Exit or live observation failed')


def settle_player(proc,result):
    # A long monitor callback can outlive the child. Poll and reap first.
    if proc.poll() is None:
        result.update(groupSignalAttempt=int(signal.SIGKILL),groupSignalTarget=proc.pid)
        try:
            os.killpg(proc.pid,signal.SIGKILL)
        except OSError as error:
            result.update(groupSignalError=str(error),groupSignalErrno=error.errno)
            if proc.poll() is None:
                result.update(childSignalAttempt=int(signal.SIGKILL),childSignalTarget=proc.pid)
                try:
                    os.kill(proc.pid,signal.SIGKILL)
                except OSError as fallback:
                    result.update(childSignalError=str(fallback),childSignalErrno=fallback.errno)
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            result['cleanupTimedOut']=True
        except OSError as error:
            result['cleanupWaitError']=str(error)
    try:
        remaining=group_exists(proc.pid)
    except OSError as error:
        result['groupCheckError']=str(error)
        remaining=True
    result.update(exitCode=proc.returncode,waitedNs=time.monotonic_ns(),
                  expired=time.monotonic()>=result['deadlineNs']/1e9,remainingGroup=remaining)


def launch(root, argv, images, *, environment=None, monitor=None, started=None):
    env = {k: os.environ[k] for k in ('HOME', 'USER', 'LOGNAME', 'TMPDIR', 'LANG') if k in os.environ}
    env['PATH'] = '/usr/bin:/bin:/usr/sbin:/sbin'
    if environment is not None:
        env = environment
    start = time.monotonic_ns()
    deadline = start / 1e9 + 180
    result = dict(command=argv, env=env, cwd=str(root), parent=os.getpid(), startNs=start,
                  deadlineNs=start+180_000_000_000, runtimeAcceptance=False)
    save(root / 'launch.json', result)
    with (root / 'stdout.log').open('xb') as stdout, (root / 'stderr.log').open('xb') as stderr:
        require(time.monotonic() < deadline, "Launch expired")
        proc = subprocess.Popen(argv, env=env, cwd=root, start_new_session=True, stdin=subprocess.DEVNULL,
                                stdout=stdout, stderr=stderr, close_fds=True)
        result['pid'] = proc.pid
        try:
            if started is not None:
                started(root,proc.pid,start)
            try:
                result['observation'] = witness(proc, images, min(deadline, time.monotonic()+10))
            except Exception as exc:
                result['observationError'] = str(exc)
            if monitor is not None:
                while proc.poll() is None:
                    monitor()
                    remaining = deadline-time.monotonic()
                    require(remaining > 0, 'Player monitor expired')
                    try:
                        proc.wait(timeout=min(1,remaining))
                    except subprocess.TimeoutExpired:
                        pass
            proc.wait(timeout=max(0, deadline-time.monotonic()))
        finally:
            settle_player(proc,result)
            save(root / 'exit.json', result)
    require('groupSignalAttempt' not in result,'Player required cleanup')
    check_exit(result['exitCode'], result['expired'], result['remainingGroup'], result.get('observation'))
    return result

def closed_outputs(root):
    result = {}
    for path in sorted(root.iterdir()):
        if not path.is_file() or path.is_symlink():
            raise RuntimeError('Unexpected evidence entry')
        require(path.stat().st_size <= 64 * 1024 * 1024, 'Oversize evidence')
        sync(file(path))
        result[path.name] = sha(path)
    sync(root)
    check = subprocess.run(['/usr/sbin/lsof', '-nP', '-Fpa', *[str(root/n) for n in result]],
                           capture_output=True, timeout=10)
    require(check.returncode == 1 and not check.stdout and not check.stderr, 'Unresolved output handles')
    return result


CONTROLS = {
    'candidate-debug': {'baseline-owner': 'IR-R03-02-debug-baseline'},
    'candidate-off': {'off': 'IR-R03-02-off'},
    'candidate-release': CASES,
    'candidate-variants': {name: 'IR-R03-02-' + name for name in VARIANTS},
}


def supervised(root, digest, role, *, binding=None):
    from supervised_build import inventory, verify, verify_index, DERIVED_NODES, PINS
    from publication_boundary import FIRST_PACKAGE, SECOND_PACKAGE
    require(root.parent == POOL and root.resolve(strict=True) == root, 'Foreign control')
    receipt = file(root/'supervised.json')
    require(sha(receipt) == digest, 'Control receipt mismatch')
    record = read(receipt)
    require(record['role'] == role and role in PINS and record['buildAccepted'] is False and
            record['runtimeAcceptance'] is False, 'Wrong terminal control')
    generation = read(root/'generation.json')
    native = getattr(binding, 'candidate', None) is not None
    require(('native-rebuild.json' in record['records']) == native, 'Native rebuild profile mismatch')
    if native:
        require(read(root/'native-rebuild.json')['bindingSha256'] == binding.fingerprint(),
                'Different native rebuild binding')
    if binding is not None:
        binding.require_trial(Path(record['trial']), record['trialSha256'], role)
    require(record['trialSha256'] == (PINS[role][0] if binding is None else binding.digest) and
            all(generation[k] == record[k] for k in ('role', 'trial', 'trialSha256')), 'Generation drift')
    app = root/'R03Isolated.app'
    require(inventory(app) == record['files'] and
            {p: (app/p).stat().st_mode for p in record['files']} == record['modes'], 'Control app drift')
    require({p.name: sha(file(p)) for p in root.iterdir() if p.is_file() and p != receipt}
            == record['records'], 'Control evidence drift')
    legacy_boundary = role == 'candidate-boundary' and digest in (FIRST_PACKAGE, SECOND_PACKAGE)
    indexed = 'action-index.json' in record['records']
    require(indexed or (binding is None and (role not in DERIVED_NODES or legacy_boundary)), 'Missing supervised action index')
    if indexed:
        verify_index(root, record, binding=binding)
    verify(app)
    return dict(role=role, files=record['files'], receipt=digest, trial=record['trialSha256'])


def run_case(root, stimulus, control=None, *, terminal_binding=None):
    variants = getattr(terminal_binding, 'variants', False) is True
    if variants:
        require(control and control[2] == terminal_binding.role == 'candidate-variants' and
                stimulus in VARIANTS, 'Expected a bound variant request')
    elif terminal_binding is not None:
        require(control and control[2] == 'candidate-release' and stimulus in CASES and
                terminal_binding.role == 'candidate-methods' and terminal_binding.generic is True,
                'Terminal comparison requires the retained methods app')
    root.mkdir(mode=0o700)
    verdict = dict(result='Incomplete', stimulus=stimulus, runtimeAcceptance=False, buildAccepted=False)
    try:
        if control is None:
            role = 'candidate-release'
            case = CASES[stimulus]
            images = IMAGES
            digests = MAIN_SHA, UNITY_SHA, GAME_SHA
            receipt = BUILD/'build-receipt.json'
            receipt_sha = '555da8e802685ef4ca9eb7aabd79cb58380c6e6205e20c445a3962020c63b13a'
            inspect = original
        else:
            folder, receipt_sha, role = control
            case = CONTROLS[role][stimulus]
            receipt = folder/'supervised.json'
            app = folder/'R03Isolated.app'
            images = tuple(app/p.relative_to(BUILD/'R03Isolated.app') for p in IMAGES)
            def inspect():
                if terminal_binding is not None:
                    # The signed package role is independent of this managed request.
                    return supervised(folder, receipt_sha, terminal_binding.role, binding=terminal_binding)
                return supervised(*control)
        baseline = inspect()
        if control:
            digests = tuple(baseline['files'][str(p.relative_to(app))] for p in images)
        prefix = '-r03Ir'
        baseline_id = 'R03IR-Isolated-' + role
        if stimulus in VARIANTS:
            import shutil
            dll = root/'Methods.dll'
            shutil.copyfile(target(stimulus), dll)
            dll.chmod(0o400)
            sync(dll)
            digest = sha(target(stimulus))
            save(root/'ir-target.json', dict(mode=stimulus, sha256=digest))
            prefix += 'Captured' if stimulus == GENERIC else 'Initializer'
            baseline_id = ('R03CapturedGeneric-' if stimulus == GENERIC else 'R03Initializer-') + 'candidate-release'
        else:
            dll = fixture(root, Path(terminal_binding.trial)) if terminal_binding is not None else fixture(root)
            digest = IR_TARGET_SHA256
        nonce = uuid.uuid4().hex
        request = dict(schemaVersion=1, runId=nonce, caseId=case,
                       baselineId=baseline_id, dllPath='' if stimulus == 'off' else str(dll),
                       dllSha256='' if stimulus == 'off' else digest, stimulus=stimulus)
        req, raw, log = root/'request.json', root/'raw.json', root/'Player.log'
        save(req, request)
        req.chmod(0o400)
        argv = [str(images[0]), '-batchmode', '-nographics', prefix + 'Request', str(req),
                prefix + 'Output', str(raw), prefix + 'RunId', nonce, '-logFile', str(log)]
        with ExitStack() as stack:
            streams = {str(p): stack.enter_context(file(p).open('rb'))
                       for p in (*images, receipt, dll, root/'ir-target.json', req)}
            pinned = {k: binding(v) for k, v in streams.items()}
            for path, expected in zip(images, digests, strict=True):
                require(pinned[str(path)]['sha256'] == expected, 'Unexpected image bytes')
                sig = subprocess.run(['/usr/bin/codesign', '-dvv', path], capture_output=True, text=True,
                                     timeout=10, check=True)
                require('Signature=adhoc' in sig.stderr.splitlines(), 'Unexpected signing identity')
            require(read(req) == request and pinned[str(dll)]['sha256'] == digest and
                    pinned[str(receipt)]['sha256'] == receipt_sha,
                    'Wrong launch input')
            save(root/'inputs.json', dict(pinned=pinned, build=baseline))
            require({p.name for p in root.iterdir()} ==
                    {'Methods.dll', 'ir-target.json', 'request.json', 'inputs.json'}, 'Stale case evidence')
            observed = launch(root, argv, {str(p): pinned[str(p)] for p in images})
            require({k: binding(v) for k, v in streams.items()} == pinned, 'Changed launch input')
        hashes = closed_outputs(root)
        report = read(raw)
        require(hashes[req.name] == pinned[str(req)]['sha256'], 'Request digest mismatch')
        if stimulus not in VARIANTS:
            require(report['requestSha256'] == hashes[req.name], 'Raw request digest mismatch')
        if terminal_binding is not None and not variants:
            import terminal_checks
            semantic = terminal_checks.verify(report, request, observed, receipt_sha, raw, file(log).read_text())
        elif stimulus in VARIANTS:
            semantic = verify_variant(root, request, observed)
        elif stimulus == 'engine-unhandled':
            semantic = verify_engine(report, request, observed, file(log).read_text())
        else:
            semantic = verify_ir(report, request, observed, pinned[str(receipt)]['sha256'], raw_path=raw)
        require(semantic['result'] == 'Passed' and file(log).stat().st_size > 0 and inspect() == baseline,
                'Incomplete semantic result or changed app')
        require(closed_outputs(root) == hashes, 'Changed case evidence')
        verdict.update(result='Observed', verifier=semantic, hashes=hashes, pid=observed['pid'], runId=nonce)
    except BaseException as exc:
        verdict['error'] = repr(exc)
        raise
    finally:
        save(root/'diagnostic.json', verdict)
    require(read(root/'diagnostic.json') == verdict, 'Diagnostic receipt changed')


def run(root, stimuli, control=None):
    require(root.parent == POOL and root.resolve() == root and not root.exists(), 'Fresh task required')
    if control is None:
        require(stimuli in (list(CASES), ['baseline-owner']), 'Out-of-order or duplicate cases')
    else:
        require(control[2] in CONTROLS and stimuli == list(CONTROLS[control[2]]), 'Wrong control sequence')
    require(sys.platform == 'darwin', 'Darwin observations required')
    if control and control[2] == 'candidate-variants':
        for name in VARIANTS:
            target(name)
    root.mkdir(mode=0o700)
    sync(root.parent)
    for stimulus in stimuli:
        subprocess.run([sys.executable, '-B', str(HERE.parent / 'Maintenance/space_policy.py'), 'plan',
                        str(POOL), '--peak-mib', '1024', '--growth-mib', '512'], check=True)
        run_case(root / stimulus, stimulus, control)
        sync(root)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--cases', required=True, nargs='+', choices=[*CASES, 'off', *VARIANTS])
    parser.add_argument('--control', type=Path)
    parser.add_argument('--sha256')
    parser.add_argument('--role', choices=CONTROLS)
    args = parser.parse_args()
    control = args.control, args.sha256, args.role
    if any(control) and not all(control):
        parser.error('Control requires folder, digest and role')
    run(args.output, args.cases, control if all(control) else None)
