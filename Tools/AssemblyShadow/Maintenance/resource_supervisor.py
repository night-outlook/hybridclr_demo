"""Supervise bounded capture streams. Never launch a compiler, Unity or a Player.

Only the supervisor owns writes. A stream source must have no independent
writers. No production release is installed. Tests use a separate pool.
"""
from contextlib import contextmanager
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
from uuid import UUID

import resource_capacity as rc
from resource_capacity import Bounds, Projection, Snapshot, digest, require, size

COORD = rc.VARIANT_POOL.parent / '.assembly-shadow-coordination'
RELEASE_SHA256 = None
CHUNK = rc.MIB
SLOT = 32 * 1024
MARGIN = 256 * 1024
NEW = os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW
REPOS = {'hybridclr_demo', 'hybridclr', 'hybridclr_unity', 'il2cpp_plus'}


def identity(path):
    info = path.lstat()
    require(stat.S_ISDIR(info.st_mode) and path.resolve(strict=True) == path,
            'invalid directory')
    return info.st_dev, info.st_ino


def read(path):
    require(path.resolve(strict=True) == path, 'redirected record')
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as f:
        info = os.fstat(f.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, 'invalid record')
        data = f.read(rc.MIB + 1)
        require(len(data) <= rc.MIB, 'oversized record')
        return data


def parse(path):
    return json.loads(read(path))


def allocation(path):
    return int(subprocess.check_output(['/usr/bin/du', '-skP', str(path)],
                                       timeout=60).split()[0]) * 1024


def measure(pool, binding, logs=None, *, editor_import=False, archive=False, fixture=False, native=False, split=False, baseline=False, cold=False, replay=False, link=False, package=False, off=False, full_off=False, structural=False, integration=False, paired=False, bounded=False, gc_integration=False, players=False, player_tail=False):
    """Read a quiet pool while the sole writer is stopped at a barrier."""
    require(pool == rc.VARIANT_POOL, 'noncanonical pool')
    anchor = identity(pool)
    children = {p: identity(p) for p in pool.iterdir()}
    require(all(v[0] == anchor[0] for v in children.values()), 'foreign mount')
    require(len(children) in ((108, 109) if player_tail else (106, 107) if players else (105, 106) if gc_integration else (104, 105) if bounded else (103, 104) if paired else (102, 103) if integration else (101, 102) if structural else (100, 101) if full_off else (99, 100) if off else (98, 99) if package else (97, 98) if link else (96, 97) if replay else (95, 96) if cold else (94, 95) if baseline else (93, 94) if split else (92, 93) if native else (91, 92) if fixture else (89, 90) if archive else (88, 89) if editor_import else (86, 87)) and all(str(UUID(p.name)) == p.name for p in children),
            'unexpected pool roster')
    lines = subprocess.check_output(['/usr/bin/du', '-skP', *children],
                                    timeout=60).splitlines()
    rows = {}
    for path, line in zip(children, lines, strict=True):
        blocks, name = line.split(maxsplit=1)
        require(name == os.fsencode(path), 'wrong allocation path')
        rows[path.name] = int(blocks) * 1024
    total = allocation(pool)
    used = 0
    if logs is not None:
        require(identity(logs)[0] == anchor[0], 'foreign log volume')
        used = allocation(logs)
    require(identity(pool) == anchor and children == {p: identity(p) for p in pool.iterdir()}
            and sum(rows.values()) == total, 'inconsistent inventory')
    return Snapshot(binding, anchor[0], rows, total, shutil.disk_usage(pool).free, used)


@dataclass(frozen=True)
class Assignment:
    task: str
    operator: str
    workspace_sha256: str
    lock_sha256: str
    device: int
    # One (exact length, SHA-256) per ordered capture stream.
    streams: tuple

    def binding(self):
        require(str(UUID(self.task)) == self.task and str(UUID(self.operator)) == self.operator,
                'invalid task or operator')
        digest(self.workspace_sha256)
        digest(self.lock_sha256)
        require(size(self.device) > 0 and type(self.streams) is tuple and
                len(self.streams) == len(rc.PHASES), 'invalid capture roster')
        for pair in self.streams:
            require(type(pair) is tuple and len(pair) == 2 and size(pair[0]) > 0,
                    'missing stream bound')
            digest(pair[1])
        value = dict(scope='resource-capture-v1', phases=rc.PHASES, **vars(self))
        return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def verify_owner(job):
    owner = read(COORD/'LOCKS/workspace/owner.json')
    require(hashlib.sha256(owner).hexdigest() == job.lock_sha256, 'changed lock')
    record = json.loads(owner)
    role = 'LOCAL_VALIDATION'
    session = parse(COORD/'SESSION'/f'{role}.json')
    require(record['role'] == session['role'] == role and record['pid'] == os.getpid()
            and record['sessionIdentifier'] == session['sessionIdentifier'] == job.operator
            and session['status'] == 'RUNNING' and record['task'] == session['currentTaskId']
            == parse(COORD/'STATE.json')['activeTasks'][role] == job.task, 'stale assignment')
    data = read(COORD/'WORKSPACE.json')
    require(hashlib.sha256(data).hexdigest() == job.workspace_sha256, 'changed workspace')
    repos = json.loads(data)['repositories']
    require(set(repos) == REPOS, 'incomplete quartet')
    for name, repo in repos.items():
        require(Path(repo['path']) == Path(json.loads(data)['workspaceRoot'])/name,
                'unexpected checkout')
        identity(Path(repo['path']))
        current = subprocess.check_output(['git', '-C', repo['path'], 'rev-parse', 'HEAD'],
                                          text=True, timeout=15).strip()
        branch = subprocess.check_output(['git', '-C', repo['path'], 'branch', '--show-current'],
                                         text=True, timeout=15).strip()
        require(current == repo['sha'] and branch == repo['branch'], 'changed source pin')


def write_all(fd, data):
    view = memoryview(data)
    while view:
        count = os.write(fd, view)
        require(count > 0, 'short write')
        view = view[count:]


def slot(fd, number, record):
    data = json.dumps(record, sort_keys=True).encode()
    require(len(data) < SLOT, 'oversized settlement')
    os.lseek(fd, SLOT * number, os.SEEK_SET)
    write_all(fd, data.ljust(SLOT, b' '))
    os.fsync(fd)


@contextmanager
def new_directory(parent, name):
    with_dir = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    anchor = identity(parent)
    parent_fd = os.open(parent, with_dir)
    try:
        stat_parent = os.fstat(parent_fd)
        require((stat_parent.st_dev, stat_parent.st_ino) == anchor, 'changed parent')
        os.mkdir(name, 0o700, dir_fd=parent_fd)
        os.fsync(parent_fd)
        fd = os.open(name, with_dir, dir_fd=parent_fd)
        try:
            yield fd
        finally:
            os.close(fd)
    finally:
        os.close(parent_fd)


def linked(fd, path):
    info = os.fstat(fd)
    require((info.st_dev, info.st_ino) == identity(path), 'directory replaced')


def file_identity(fd, directory, name):
    info = os.fstat(fd)
    other = os.stat(name, dir_fd=directory, follow_symlinks=False)
    require(stat.S_ISREG(other.st_mode) and info.st_nlink == 1 and
            (info.st_dev, info.st_ino) == (other.st_dev, other.st_ino), 'file replaced')
    return info.st_dev, info.st_ino, info.st_size, info.st_ctime_ns, info.st_mtime_ns


def verify_files(fd, job, saved):
    require(set(os.listdir(fd)) == set(rc.PHASES), 'unexpected capture files')
    for phase, (length, expected) in zip(rc.PHASES, job.streams, strict=True):
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        with os.fdopen(os.open(phase, flags, dir_fd=fd), 'rb') as f:
            require(file_identity(f.fileno(), fd, phase) == saved[phase], 'changed file')
            checksum = hashlib.sha256()
            left = length
            while left:
                block = f.read(min(CHUNK, left))
                require(block, 'truncated capture')
                checksum.update(block)
                left -= len(block)
            require(not f.read(1) and checksum.hexdigest() == expected and
                    file_identity(f.fileno(), fd, phase) == saved[phase], 'changed capture')


def account(snapshot, job, prior):
    current = snapshot.rows.copy()
    retained = current.pop(job.task, None)
    roster = hashlib.sha256(json.dumps(current, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    verified = (snapshot.device == job.device and current == prior.rows and
                roster == rc.ROSTER and snapshot.whole == sum(snapshot.rows.values()))
    return dict(verified=verified, roster=roster, device=snapshot.device, whole=snapshot.whole, free=snapshot.free,
                logs=snapshot.logs, retained=retained, heldBytes=sum(rc.HOLDS),
                chargedBytes=snapshot.whole + sum(rc.HOLDS),
                priorUnchanged=current == prior.rows, sameDevice=snapshot.device == job.device)


def capture(fd, phase, source, expected, barrier, partial):
    length, expected_hash = expected
    checksum = hashlib.sha256()
    written = 0
    output = os.open(phase, NEW, 0o600, dir_fd=fd)
    try:
        for block in source:
            require(type(block) is bytes and 0 < len(block) <= CHUNK, 'invalid chunk')
            require(written + len(block) <= length, 'capture limit')
            barrier()
            file_identity(output, fd, phase)
            write_all(output, block)
            checksum.update(block)
            written += len(block)
        os.fsync(output)
        info = os.fstat(output)
        require(info.st_nlink == 1 and info.st_size == length and written == length
                and checksum.hexdigest() == expected_hash,
                'incomplete or changed capture')
        saved = file_identity(output, fd, phase)
        os.fsync(fd)
    except BaseException:
        # Keep the triggering error even if synchronizing the partial also fails.
        partial.update(phase=phase, confirmedBytes=written, prefixSha256=checksum.hexdigest())
        for key, descriptor in [('fileSync', output), ('directorySync', fd)]:
            try:
                os.fsync(descriptor)
                partial[key] = 'synced'
            except OSError as error:
                partial[key] = dict(errno=error.errno)
                partial['syncUnverified'] = True
        try:
            partial['actualBytes'] = file_identity(output, fd, phase)[2]
        except (OSError, ValueError):
            partial['identityUnverified'] = True
        raise
    finally:
        try:
            os.close(output)
        except OSError as error:
            if not partial:
                raise
            partial['closeError'] = error.errno
            partial['syncUnverified'] = True
    return saved


def supervise(job, streams):
    """Consume a pinned, ordered set of byte streams. No direct child writes."""
    require(type(job) is Assignment, 'invalid assignment')
    binding = job.binding()
    require(RELEASE_SHA256 is not None and binding == RELEASE_SHA256, 'no matching release')
    require(type(streams) is dict and tuple(streams) == rc.PHASES, 'wrong stream order')
    pool = rc.VARIANT_POOL
    root = pool/job.task
    logs = COORD/('resource-capture-' + job.task)
    require(identity(pool)[0] == identity(COORD)[0] == job.device, 'wrong device')
    verify_owner(job)
    check = Projection(root, binding, job.device)
    first = measure(pool, binding)
    # Charge both directory metadata and allocation rounding before creating files.
    def begin(index, sample):
        length = job.streams[index][0]
        check.begin(rc.PHASES[index], sample, Bounds(length + MARGIN,
                    MARGIN if index == 0 else 0, 0, MARGIN, MARGIN))

    prior = 0
    for index, (length, _) in enumerate(job.streams):
        require(prior + max(rc.RESERVES[index] * rc.GIB, length + 2*MARGIN)
                <= rc.GROWTH, 'capture plan exceeds phase budget')
        prior += length + MARGIN
    begin(0, first)
    # Exclusive log directory is the durable spent marker, including on failure.
    with new_directory(COORD, logs.name) as log_fd:
        journal = os.open('receipt', NEW, 0o600, dir_fd=log_fd)
        phase = 'claim'
        completed = []
        saved = {}
        partial = {}
        try:
            base = dict(task=job.task, binding=binding, device=job.device, freeBefore=first.free,
                        executionAuthorized=False,
                        cleanupCreditBytes=0)
            slot(journal, 0, dict(base, status='incomplete'))
            slot(journal, 1, {})
            os.fsync(log_fd)
            with new_directory(pool, job.task) as out_fd:
                def sample():
                    verify_owner(job)
                    linked(log_fd, logs)
                    linked(out_fd, root)
                    require(os.listdir(log_fd) == ['receipt'], 'unexpected log files')
                    file_identity(journal, log_fd, 'receipt')
                    return measure(pool, binding, logs)

                for index, phase in enumerate(rc.PHASES):
                    if index:
                        begin(index, sample())
                    check.observe(sample())
                    saved[phase] = capture(out_fd, phase, streams[phase], job.streams[index],
                                           lambda: check.observe(sample()), partial)
                    check.observe(sample(), settled=True)
                    completed.append(phase)
                verify_files(out_fd, job, saved)
                final = sample()
                result = check.finish(final)
                receipt = dict(base, **result, status='captured', completed=completed,
                               settlement=account(final, job, first))
                slot(journal, 1, receipt)
                return receipt
        except BaseException as error:
            check.abort()
            try:
                measured = measure(pool, binding, logs)
                settlement = account(measured, job, first)
            except Exception as survey_error:
                settlement = dict(verified=False, unverified=type(survey_error).__name__[:128])
            failure = dict(base, status='failed', phase=phase, settlement=settlement,
                           completed=completed, failure=type(error).__name__[:128],
                           errno=getattr(error, 'errno', None), partial=partial)
            if type(error) is ValueError:
                failure['reason'] = str(error)[:256]
            try:
                slot(journal, 1, failure)
            except OSError as journal_error:
                raise error from journal_error
            raise
        finally:
            os.close(journal)
