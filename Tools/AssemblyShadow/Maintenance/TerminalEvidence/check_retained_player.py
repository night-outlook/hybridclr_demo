"""Isolated checks only. Never launch a Player."""
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retained_player as r


def deny(fn):
    try:
        fn()
    except (ValueError, OSError, KeyError):
        return
    raise RuntimeError('unexpected acceptance')


def checks():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp).resolve()
        root = base/'pool'/r.TASK
        root.mkdir(parents=True)
        coord = base/'coord'

        def put(name, data):
            path = coord/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(data))
            return path

        owner = dict(pid=os.getppid(), role='PRIMARY_IMPLEMENTATION', sessionIdentifier=r.PI)
        registration = dict(owner, status='READY')
        workspace = dict(repositories={'test':dict(sha='pin')})
        put('WORKSPACE.json', workspace)
        put('SESSION/PRIMARY_IMPLEMENTATION.json', registration)
        ownerpath = put('owner', owner)
        refs = {}
        for role in ('INDEPENDENT_REVIEW','LOCAL_VALIDATION'):
            result = dict(taskId=role, role=role, status='COMPLETED', actualSHA={'test':'pin'},
                          readyForScopedPlayer=True, reviewedProposalTaskId=r.TASK,
                          reviewedScope=r.SCOPE, reviewedBudgetMiB=r.BUDGET,
                          reviewedRunnerSHA256=r.filehash(r.__file__))
            path = put('RESULTS/'+role+'.json', result)
            refs[role] = dict(id=role, sha=r.filehash(path))
        state = dict(activeTasks={}, developmentEnabled=True, H2Passed=False, R03Accepted=False,
                     ReadyForHumanReviewGate=False, processedTasks=list(refs))
        put('STATE.json', state)
        permit = dict(scope=r.SCOPE, task=r.TASK, workspace=workspace, operator=r.PI,
                      runner=r.filehash(r.__file__), budgetMiB=r.BUDGET, approved=True,
                      owner=owner, registration=registration, reviews=refs)
        token = put('permit', permit)
        with patch.multiple(r, COORD=coord, APPROVAL=token, OWNER=ownerpath, POOL=root.parent,
                            RUN=root, CURRENT=root.stat().st_dev, ROOTS={root:root.stat().st_ino}):
            r.RELEASE = r.authority()
            for key in ('task','runner','budgetMiB','operator','scope','approved'):
                put('permit', dict(permit, **{key:None}))
                deny(r.authority)
            put('permit', permit)
            put('owner', dict(owner, pid=1))
            deny(r.authority)
            put('owner', owner)
            put('STATE.json', dict(state, activeTasks={'conflict':'active'}))
            deny(r.authority)
            put('STATE.json', state)
            r.reserve()
            r.quiet()
            r.live_check()
            with patch.object(r.shutil,'disk_usage',return_value=type('Usage',(),dict(free=0))):
                deny(r.live_check)
            with patch.object(r.STOP,'wait',return_value=False), patch.object(
                    r,'live_check',side_effect=ValueError('latched')):
                r.monitor()
            deny(r.live_check)
            r.ERRORS.clear()
            r.journal('spent')
            deny(lambda:r.journal('spent'))
            deny(lambda:r.journal('overflow',body='x'*(2*r.MIB)))
            with patch.object(r.sp,'run',return_value=type('Busy',(),dict(returncode=0))):
                deny(r.quiet)
            r.terminal(dict(status='HELD', firstFailure='pressure', errors=['busy']))
            if r.record(root/'terminal.json')['firstFailure'] != 'pressure':
                raise RuntimeError('settlement')
            folder = root/r.MODES[0]
            folder.mkdir()
            r.journal('wrapper', mode=folder.name, prefix=r.wrapper(folder, folder.name), command=['test'])
            start = r.time.monotonic_ns()
            r.journal('started', mode=folder.name, pid=101)
            end = dict(command=['test'], startNs=start, waitedNs=r.time.monotonic_ns(),pid=101)
            r.joined(folder, folder.name, end)
            deny(lambda:r.joined(folder, folder.name, dict(end,pid=102)))
            deny(lambda:r.joined(folder, folder.name, dict(end,command=['other'])))
            (folder/'extra').touch()
            deny(r.live_check)
            put('RESULTS/LOCAL_VALIDATION.json',dict(result,reviewedScope='wrong'))
            deny(r.authority)
    print('Synthetic authority, monitor, reserve, journal and process checks passed')


if __name__ == '__main__':
    r.bootstrap()
    r.load()
    checks()
