"""Synthetic contract mutations only. Never launch a Player or emit an evidence file."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import focused_player as focused
import retained_handles as handles
from audit_s_graph import BASE
from batch_contract import ContractError, loads


class HandleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = focused.cases(handles.ROLE)
        cls.old = focused.read(BASE/'players/C04-old-AOT-guard/raw.json')
        cls.overlay = ((focused.HERE.parent/'R03/PlayerProject/AssemblyShadowR03Probe.cpp').read_text()
                       + '\n' + (focused.HERE/'PlayerProject/R03FocusedTail.cpp').read_text())

    def sample(self, mode):
        request = focused.request_for(self.rows[mode], BASE/'host/player-fixtures')
        pid = self.old['pid']
        prior = dict(self.old, runId=request['runId'], caseId=request['caseId'], requestSha256='digest',
                     phase='Validate', steps=self.old['steps'][:4], published=False, nativeMethod='',
                     runtimeProbe='', diagnostics='', recovery='', endedUtc='', invocationResult=0,
                     delegateResult=0, finalState=0, managedBytesAfter=0, beforeWarm='', afterWarm='', warmAllocationCount=0)
        # Keep the historical diagnostic's actual class rows, token/slot and event order.
        diag = loads(self.old['diagnostics'])
        recovery = loads(self.old['recovery'])
        diag['patchId'] = 'R03-' + request['runId']
        diag['assemblies'][0]['mvid'] = handles.IR_TARGET_MVID
        denial = mode in (3, 4)
        state = 9 if denial else 6
        first = deepcopy(handles.FAILURES.get(mode))
        reason = first['reason'] if first else ''
        log = ''
        if denial:
            kind, site = ('VTable', 'Object::GetVirtualMethod.owner') if mode == 3 else (
                         'MethodExecution', 'Runtime::InvokeWithThrow')
            diag['baselineUses'][0].update(kind=kind, detail=site + ' FirstUseSequence=1')
            log = f"[AssemblyShadowFirstFailure] code={first['code']} detail={reason} truncated=0\n"
            for n, ptr in enumerate(['0x123', '0x456'] if mode == 4 else ['0x456'], 1):
                log += (f'[R03TerminalDenied] ordinal={n} site=Runtime::InvokeWithThrow '
                        f'namespace=R03 type=Node method=Keep ptr={ptr}\n')
        else:
            diag.update(state='Committed', stateCode=6, baselineUses=[])
            recovery.update(state='Committed', stateCode=6, dispositionCode=4, disposition='ActiveShadow',
                            baselineEligibilityRequiresStartupValidation=False)
        diag.update(detail=reason, lastError=first['code'] if denial else 0)
        recovery.update(reason=reason, terminalFailureCode=diag['lastError'])
        method = loads(self.old['nativeMethod'])
        handle = dict(mode=mode, old='0x123', active='0x456', oldSlot=method['baselineSlot'],
                      oldToken=method['baselineToken'], activeSlot=method['activeSlot'],
                      activeToken=method['activeToken'], baselineCctor=0, mapped=int(mode in (1, 2)),
                      virtual=int(mode == 2), pre=0, mid=1, post=2 if mode == 1 else 1,
                      last=2 if mode == 1 else 1, caught=int(denial), denied=int(denial),
                      result=42, repeat=42 if mode == 1 else -1, first=first, after=deepcopy(first),
                      recoveryBefore=json.dumps(recovery))
        final = dict(stateCode=state, diagnosticsCode=0, recoveryCode=0,
                     diagnostics=json.dumps(diag), recovery=json.dumps(recovery))
        return request, dict(kind='R03FocusedNativeTailV1', prior=prior, validateCode=0, pid=pid,
                             handle=handle, final=final), 'digest', pid, log.encode()

    def test_matrix(self):
        self.assertEqual(list(handles.CASES), [c['id'] for c in self.rows])
        for mode, row in enumerate(self.rows):
            self.assertEqual(focused.tail_mode(row), 'reject')
            args = self.sample(mode)
            result = handles.verify(*args)
            self.assertEqual(result['state'], [6, 6, 6, 9, 9][mode])
            self.assertEqual(result['increments'], [1, 2, 1, 1, 1][mode])
        with self.assertRaises(ContractError):
            focused.cases(handles.ROLE, True)
        self.assertNotEqual(self.sample(0)[0]['dlls'], focused.request_for(
            focused.cases('candidate-release')[2], BASE/'host/player-fixtures')['dlls'])

    def test_wrong_body_or_call_path(self):
        for mode, changes in [(0, dict(result=41)), (1, dict(repeat=9)), (1, dict(post=1)),
                              (1, dict(activeSlot=4)), (2, dict(virtual=0)), (2, dict(mapped=True)),
                              (2, dict(activeToken=0x06000002)), (2, dict(active='0x123')),
                              (3, dict(post=2)), (3, dict(caught=False)), (4, dict(last=2)),
                              (4, dict(denied=0)), (4, dict(baselineCctor=1)), (4, dict(mid=0))]:
            args = self.sample(mode)
            args[1]['handle'].update(changes)
            with self.subTest(mode=mode, changes=changes), self.assertRaises(ContractError):
                handles.verify(*args)

    def test_wrong_first_failure_or_process(self):
        for mode in (3, 4):
            args = self.sample(mode)
            for key, invalid in [('first', None), ('after', handles.FAILURES[7-mode]), ('recoveryBefore', '{}')]:
                bad = deepcopy(args)
                bad[1]['handle'][key] = invalid
                with self.assertRaises(ContractError):
                    handles.verify(*bad)
            log = args[-1]
            for invalid in (b'', log+log, log.replace(b'0x456', b'0x123'), log.replace(b'truncated=0', b'truncated=1'),
                            log.replace(b'InvokeWithThrow', b'Invoke')):
                with self.assertRaises(ContractError):
                    handles.verify(*args[:-1], invalid)
            for k, v in [('pid', -1), ('published', True), ('requestSha256', ''), ('steps', [])]:
                bad = deepcopy(args)
                bad[1]['prior'][k] = v
                with self.assertRaises(ContractError):
                    handles.verify(*bad)

    def test_joined_contradictions(self):
        for key, value in [('detail', 'different'), ('baselineUses', []), ('generation', True),
                           ('runtimeAbiVersion', 1), ('events', []), ('retainedBytes', 2049),
                           ('patchId', 'R03-xxxx'), ('lastError', 21), ('assemblies', [])]:
            args = self.sample(3)
            final = args[1]['final']
            diag = loads(final['diagnostics'])
            diag[key] = value
            final['diagnostics'] = json.dumps(diag)
            with self.subTest(key=key), self.assertRaises(ContractError):
                handles.verify(*args)
        args = self.sample(3)
        final = args[1]['final']
        final['recovery'] = args[1]['handle']['recoveryBefore'] = json.dumps(
            dict(loads(final['recovery']), terminalFailureCode=21))
        with self.assertRaises(ContractError):
            handles.verify(*args)

    def test_active_node_required_exactly_once(self):
        for copies in (0, 2):
            args = self.sample(1)
            final = args[1]['final']
            diag = loads(final['diagnostics'])
            rows = diag['ordinaryClasses']
            node, = [c for c in rows if c['assemblyName'] == 'Methods']
            rows.remove(node)
            rows.extend([node]*copies)
            final['diagnostics'] = json.dumps(diag)
            with self.assertRaises(ContractError):
                handles.verify(*args)

    def test_derive_one_lump_from_real_overlay(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            project = root/'project'
            source = project/'HybridCLRData/LocalIl2CppData-OSXEditor/il2cpp/libil2cpp/vm/AssemblyShadowR03Probe.cpp'
            lump = project/'Library/Bee/probe.lump.cpp'
            for path in (source, lump):
                path.parent.mkdir(parents=True)
            source.write_text(self.overlay)
            lump.write_text(f'#include "{source}"\n')
            deps = {source, lump}
            call = (root, project, 279, ['cc', str(lump)], deps)
            argv, changed, files = handles.derive(*call)
            self.assertEqual(set(files), set(map(str, deps | changed)))
            self.assertEqual(argv[-1], str(root/lump.name))
            self.assertEqual(source.read_text(), self.overlay)
            text = (root/source.name).read_text()
            self.assertIn('Runtime::Invoke(old, obj', text)
            self.assertIn('Object::GetVirtualMethod(obj, old)', text)
            self.assertIn('Runtime::InvokeWithThrow(old, obj', text)
            self.assertLess(text.index('old = Retain();'), text.index('AssemblyShadow::CommitTransaction()', text.index('old = Retain();')))
            for label in handles.CASES:
                self.assertEqual(text.count(label), 1)
            for node in (276, 278):
                with self.assertRaises(ContractError):
                    handles.derive(root, project, node, *call[3:])
            with self.assertRaises(ContractError):
                handles.instrument(self.overlay + ' ')

    def test_five_case_process_replay(self):
        self.replay_cases(handles.ROLE, handles.CASES, lambda mode, control: self.sample(mode))

    def replay_cases(self, role, cases, sample):
        """Synthetic OS observations exercise both live and replay paths in a temporary tree."""
        from unittest.mock import patch, Mock
        import replay_focused as replay
        from release_player import save, sha
        with TemporaryDirectory() as tmp:
            pool = Path(tmp).resolve()
            control, trial, run = pool/'app', pool/'trial', pool/'results'
            save(control/'supervised.json', dict(trial=str(trial)))
            save(trial/'trial.json', {})
            (trial/'host').mkdir()
            # Request generation still hashes every input against the real archived inventory.
            import shutil
            for item in ['inventory.json', 'virtual-slot/Methods.dll']:
                dst = trial/'host/player-fixtures'/item
                dst.parent.mkdir(exist_ok=True)
                shutil.copyfile(BASE/'host/player-fixtures'/item, dst)
            if role == focused.dispatch.ROLE:
                import dispatch_stack
                dispatch_stack.target(control, create=True)
            app = control/'R03Isolated.app'
            files = {}
            for rel in ['Contents/MacOS/R03Isolated', 'Contents/Frameworks/UnityPlayer.dylib',
                        'Contents/Frameworks/GameAssembly.dylib']:
                path = app/rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(rel)
                files[rel] = sha(path)
            package = dict(trial=sha(trial/'trial.json'), files=files)
            digest = sha(control/'supervised.json')

            def execute(root, argv, images):
                mode = cases[root.name]
                request = focused.read(root/'request.json')
                _, raw, _, _, log = sample(mode, control)
                pid = 100 + mode
                raw['pid'] = pid
                raw['prior'].update(pid=pid, runId=request['runId'], requestSha256=sha(root/'request.json'))
                diag = loads(raw['final']['diagnostics'])
                diag['patchId'] = 'R03-' + request['runId']
                raw['final']['diagnostics'] = json.dumps(diag)
                save(root/'raw.json', raw)
                (root/'Player.log').write_bytes(b'synthetic\n'+log)
                for name in ('stdout.log', 'stderr.log'):
                    (root/name).touch()
                start = 1000*pid
                launch = dict(command=argv, env={}, cwd=str(root), parent=7, startNs=start,
                              deadlineNs=start+180_000_000_000, runtimeAcceptance=False)
                save(root/'launch.json', launch)
                live = dict(source='DarwinProcBsdInfo', birth=[pid, 0], pid=pid, group=pid, parent=7,
                            uid=1, exiting=False, zombie=False)
                mappings = {k: dict(n=k, f='txt', D=hex(v['device']), i=str(v['inode'])) for k,v in images.items()}
                observation = dict(mappings=mappings, before=live, after=live, observedNs=start+1)
                end = dict(launch, pid=pid, observation=observation, waitedNs=start+2, exitCode=0,
                           expired=False, remainingGroup=False)
                save(root/'exit.json', end)
                return end

            with patch.object(focused, 'POOL', pool), patch.object(replay, 'POOL', pool), \
                    patch.object(focused, 'supervised', return_value=package), \
                    patch.object(replay, 'supervised', return_value=package), \
                    patch.object(focused.sys, 'platform', 'darwin'), patch.object(focused, 'launch', execute), \
                    patch.object(focused.subprocess, 'run', return_value=Mock(returncode=1, stdout=b'', stderr=b'')):
                focused.run(run, control, digest, role)
                check = lambda: replay.replay(run, sha(run/'matrix.json'), control, digest, role)
                self.assertEqual(check(), len(cases))
                matrix = focused.read(run/'matrix.json')
                row = matrix['cases'][-1]
                root = run/row['case']
                end = focused.read(root/'exit.json')
                for update in (dict(expired=0), dict(runtimeAcceptance=True), dict(waitedNs=end['startNs']),
                               dict(observation=dict(end['observation'], mappings={}))):
                    (root/'exit.json').write_text(json.dumps(dict(end, **update)))
                    row['hashes']['exit.json'] = sha(root/'exit.json')
                    (root/'diagnostic.json').write_text(json.dumps(row))
                    (run/'matrix.json').write_text(json.dumps(matrix))
                    with self.assertRaises(ContractError):
                        check()
