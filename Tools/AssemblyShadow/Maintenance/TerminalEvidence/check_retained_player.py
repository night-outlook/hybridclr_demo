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
        state = dict(stage='M07R/R03', controlledExecution='SCOPED_OWNER_AUTHORIZED_DIAGNOSTICS',activeTasks={}, developmentEnabled=True, H2Passed=False, R03Accepted=False,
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
            with patch.object(r.sp,'run',return_value=type('Busy',(),dict(returncode=0,stderr=b'',stdout=b'open'))):
                deny(r.quiet)
            with patch.object(r.os, 'fsync', side_effect=OSError('disk full')):
                deny(lambda:r.terminal(dict(status='COMPLETE')))
            if (root/'terminal.json').exists() or r.record(root/'reserve.json')['status'] != 'UNRESOLVED':
                raise RuntimeError('corrupt settlement')
            (root/'pending.json').unlink()
            def wait_sample(*args):
                r.time.sleep(.4)
            capture = {}
            with patch.object(r.player,'witness',side_effect=wait_sample), patch.object(
                    r,'live_check',side_effect=ValueError('withdrawn')):
                start = r.time.monotonic()
                deny(lambda:r.checked_witness(None,{},capture))
                if capture.get('mappingFinished') or r.time.monotonic()-start > .3:
                    raise RuntimeError('mapping cancellation')
            item = dict(pid=123, mode=r.MODES[0], cleanupErrors=[], mappingFinished=True,
                        primary='witness failure')
            outcome = dict(pid=123, exitCode=0, remainingGroup=False, startNs=1, waitedNs=2)
            with patch.object(r.player,'settle_player'), patch.object(
                    r.player,'save',side_effect=OSError('no exit record')):
                r.close_process(None,item,outcome,root)
            if item['primary'] != 'witness failure' or not item['cleanupErrors']:
                raise RuntimeError('lost primary')
            deny(lambda:r.process_settled(item))
            item['cleanupErrors'].clear()
            with patch.object(r,'record',return_value=outcome), patch.object(
                    r.player,'group_exists',return_value=True):
                deny(lambda:r.process_settled(item))
            outcome['remainingGroup'] = True
            deny(lambda:r.process_settled(item))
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
            with r.ExitStack() as stack:
                held = {}
                for name in ('Methods.dll','ir-target.json','request.json'):
                    path = folder/name
                    path.touch()
                    held[str(path)] = stack.enter_context(path.open('rb'))
                deny(r.quiet)
                r.quiet(held)
                with path.open('rb'):
                    deny(lambda:r.quiet(held))
                with path.open('ab'):
                    deny(lambda:r.quiet(held))
                r.quiet(held)
            r.quiet()
            print('Three exact supervisor reads accepted, extra read and write rejected')
            (folder/'extra').touch()
            deny(r.live_check)
            put('RESULTS/LOCAL_VALIDATION.json',dict(result,reviewedScope='wrong'))
            deny(r.authority)
    print('Synthetic authority, monitor, reserve, journal and process checks passed')



def failed_execution(mapping_error):
    """Drive real execute/settlement with synthetic observation and no subprocess."""
    with tempfile.TemporaryDirectory() as tmp:
        pool = Path(tmp).resolve()
        run = pool/'trial'
        def synthetic(folder, mode, *unused):
            folder.mkdir()
            item = dict(pid=101, mode=mode, cleanupErrors=[])
            r.PROCESSES.append(item)
            output = dict(pid=101, startNs=1)
            def finish(proc, result):
                result.update(exitCode=0, remainingGroup=False, waitedNs=100)
                if not mapping_error:
                    result['cleanupWaitError'] = 'caught wait error'
            def sample(*args):
                if mapping_error:
                    raise ValueError('mapping unavailable')
                return dict(mappings={'a':{},'b':{},'c':{}})
            with patch.object(r.player,'witness',side_effect=sample), patch.object(
                    r.player,'settle_player',side_effect=finish):
                try:
                    output['observation'] = r.checked_witness(None,dict(a=1,b=2,c=3),item)
                    raise ValueError('original error')
                finally:
                    r.close_process(None,item,output,folder)
        with patch.multiple(r, POOL=pool, RUN=run, CURRENT=pool.stat().st_dev, PROCESSES=[],
                            STOP=r.threading.Event(), ERRORS=[], package=lambda:({},{}),
                            space=lambda entry:{}, quiet=lambda held=None:None, live_check=lambda:None,
                            observe=synthetic), patch.object(r.player,'target'), patch.object(
                                r.player,'group_exists',return_value=False):
            deny(r.execute)
            report = r.record(run/'terminal.json')
            primary = 'mapping unavailable' if mapping_error else 'original error'
            if (report['status'] != 'HELD' or primary not in report['firstFailure'] or
                    r.record(run/'first.json')['first'] != report['firstFailure'] or
                    not any(e[0]=='processes' for e in report['errors']) or len(r.PROCESSES)!=1):
                raise RuntimeError('incorrect failure disposition')
            print('Verified durable HELD:', primary)


if __name__ == '__main__':
    r.bootstrap()
    r.load()
    checks()
    failed_execution(True)
    failed_execution(False)
