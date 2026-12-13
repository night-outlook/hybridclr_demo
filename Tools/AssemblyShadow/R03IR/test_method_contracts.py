"""Exercise the M profile with synthetic observations only. No Player, receipts or SDK required."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import uuid

import focused_player as focused
import method_contracts as m
import method_replay
import supervised_build as build
import test_supervised_build as fixtures
from admission_inventory import DEMO, TREE, git
from audit_s_graph import read, BASE
from batch_contract import ContractError, loads, sha
from release_player import save


def sample(request, pid, digest):
    label = request['caseId']
    mode = m.CASES[label]
    raw = read(BASE/'players/C07-private-primitive-append/raw.json')
    prior = dict(raw, pid=pid, runId=request['runId'], caseId=label, requestSha256=digest,
                 phase='Validate', steps=raw['steps'][:4], published=False, nativeMethod='',
                 runtimeProbe='', diagnostics='', recovery='', endedUtc='', invocationResult=0,
                 delegateResult=0, finalState=0, managedBytesAfter=0, beforeWarm='', afterWarm='', warmAllocationCount=0)
    diag, recovery = loads(raw['diagnostics']), loads(raw['recovery'])
    diag.update(patchId='R03-'+request['runId'], ordinaryClasses=[r for r in diag['ordinaryClasses']
                                                               if r['assemblyName'] == 'R03Contract'])
    diag['assemblies'][0]['mvid'] = m.fixture(label)[1]['mvid']
    positive = mode in (1, 2, 15)
    first = m.failure(mode)
    log = b'synthetic\n'
    if first:
        reason = first['reason']
        diag.update(state='FailedAfterCommit', stateCode=9, lastError=13, detail=reason)
        recovery.update(state='FailedAfterCommit', stateCode=9, terminalFailureCode=13, reason=reason,
                        dispositionCode=0, disposition='RestartRequired', baselineEligibilityRequiresStartupValidation=True)
        log += f'[AssemblyShadowFirstFailure] code=13 detail={reason} truncated=0\n'.encode()
    final = dict(stateCode=diag['stateCode'], diagnosticsCode=0, diagnostics=json.dumps(diag),
                 recoveryCode=0, recovery=json.dumps(recovery))
    value = 41 if positive else -1
    ptr = '0x31' if positive else None
    h = dict(mode=mode, old=m.definition(0,'0x21','0x20'),
             active=None if mode == 13 else m.definition(mode,'0x31','0x30'),
             activeClass='0x30', receiver='0x40', mapped=ptr, mappedAgain=ptr, result=value, repeat=value,
             caught=int(bool(first)), baselineCctor=0, generation=1, before=None, first=first,
             after=deepcopy(first), recoveryBefore=final['recovery'])
    return dict(kind='R03FocusedNativeTailV1', pid=pid, prior=prior, validateCode=0, handle=h, final=final), log


class MethodTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        fixtures = root/'player-fixtures'
        for item in ('inventory.json', 'baseline/R03Contract.dll', 'interface/R03Contract.dll'):
            dst = fixtures/item
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(git(DEMO,'cat-file','blob',TREE+':batch/host/player-fixtures/'+item))
        cls.requests = {}
        for case in focused.cases(m.ROLE):
            m.target(root/'inputs', case['id'], create=True)
            request = focused.request_for(case, fixtures, layout_folder=root/'inputs')
            cls.requests[m.CASES[case['id']]] = request
            if focused.tail_mode(case) != 'reject':
                raise AssertionError('Missing preopened native reporter')

    def args(self, mode):
        req = deepcopy(self.requests[mode])
        raw, log = sample(req, 777, 'digest')
        return req, raw, 'digest', 777, log

    def test_real_dll_pairs(self):
        results = [m.verify(*self.args(mode)) for mode in self.requests]
        self.assertEqual(len({r['mvid'] for r in results}), 20)
        self.assertEqual(sum(r['scope'] == 'PhysicalRemap' for r in results), 8)
        self.assertEqual(sum(r['results'] == [41, 41] for r in results), 3)
        self.assertEqual([r['mode'] for r in results if r['state'] == 9], [3,4,5,12,13])
        rows = [dict(case=r['case'], semantic=r) for r in results]
        m.compare(rows)
        with self.assertRaises(ContractError):
            m.compare(rows[:-1])
        rows[-1]['semantic']['mvid'] = rows[-2]['semantic']['mvid']
        with self.assertRaises(ContractError):
            m.compare(rows)
        with self.assertRaises(ContractError):
            focused.cases(m.ROLE, True)

    def test_signature_boundaries(self):
        self.assertEqual(m.definition(0, '', '')['shape']['key'],
                         'LogicalMethodKeyV1:35:type(11:r03contract/3:R03/4:Node@0)4:Keep:managed-default:0:0:0'
                         '47:t8:v1:r0:35:type(8:mscorlib/6:System/5:Int32@0)')
        for n in (6, 7, 8, 9, 10, 11):
            left = m.verify(*self.args(n+100))['active']
            right = m.verify(*self.args(n+200))['active']
            self.assertEqual(left['shape']['key'] == right['shape']['key'], n not in (6,7))
            self.assertEqual(left['shape']['generic'] == right['shape']['generic'], n != 8)
            self.assertEqual(left['slot'] == right['slot'], n != 11)
        byref = m.verify(*self.args(206))['active']['shape']
        self.assertEqual(byref['parameters'][0]['valuetype'], 0)
        self.assertIn('t8:v0:r1:', byref['key'])
        self.assertEqual(m.verify(*self.args(207))['active']['shape']['reason'],
                         'ShadowMethodSignatureUnsupported CustomModifierOrPinned')

    def test_wrong_signature_rejected(self):
        for mode, changes in [(1,dict(token=0x06000002)), (2,dict(iflags=0)), (15,dict(iflags=8)),
                              (3,dict(flags=0x1c6)), (4,dict(slot=4)), (5,dict(flags=0x86)),
                              (12,dict(returnType=8)), (206,dict(params=0)), (208,dict(isGeneric=0))]:
            args = self.args(mode)
            args[1]['handle']['active'].update(changes)
            with self.assertRaises(ContractError):
                m.verify(*args)
        for n in (6, 7, 8, 10, 11):
            args = self.args(200+n)
            shape = args[1]['handle']['active']['shape']
            if n == 11:
                shape['key'] = shape['key'].replace('!!0','!!1')
            else:
                shape.update(m.definition(100+n, None, None)['shape'])
            with self.assertRaises(ContractError):
                m.verify(*args)

    def test_only_exact_collapsed_shape_is_recordable(self):
        args = self.args(207)
        active = args[1]['handle']['active']
        active['shape'] = m.definition(107, None, None)['shape']
        with self.assertRaises(ContractError):
            m.verify(*args)
        self.assertEqual(m.observe(*args)['finding'], 'M07RequiredModifierLost')
        active['shape']['key'] = ''
        with self.assertRaises(ContractError):
            m.observe(*args)

    def test_wrong_path_or_state(self):
        for mode, delta in [(1,dict(mappedAgain='0x21')), (3,dict(result=41)), (4,dict(caught=True)),
                            (5,dict(first=None)), (12,dict(after=None)), (13,dict(active={})),
                            (207,dict(mapped='0x31')), (109,dict(receiver='0x20')), (211,dict(baselineCctor=1))]:
            args = self.args(mode)
            args[1]['handle'].update(delta)
            with self.assertRaises(ContractError):
                m.verify(*args)
        args = self.args(3)
        with self.assertRaises(ContractError):
            m.verify(*args[:-1], args[-1]*2)
        args[1]['prior']['steps'][-1]['phase'] = 'Stage:Methods'
        with self.assertRaises(ContractError):
            m.verify(*args)

    def test_wrong_target_and_diagnostics(self):
        args = self.args(3)
        args[0]['dlls'] = self.requests[4]['dlls']
        with self.assertRaises(ContractError):
            m.verify(*args)
        for change in (dict(lastError=True),dict(events=[]),dict(baselineUses=[{}]),dict(generation=False),
                       dict(ordinaryClasses=[]),dict(commitOrder=['Methods']),dict(closureLoadOrder=[])):
            args = self.args(1)
            final = args[1]['final']
            final['diagnostics'] = json.dumps(dict(loads(final['diagnostics']), **change))
            with self.assertRaises(ContractError):
                m.verify(*args)

    def test_derived_input_and_retired_objects(self):
        f = fixtures.ObservationTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        record, index = f.build_receipt(m.ROLE)
        f.seal(record, index)
        build.verify_index(f.root, record, fresh=True)
        import role_sources
        args = build.compiler.split(f.nodes[279]['Action'])
        _, inputs, derived = role_sources.derive(f.root, f.project, m.ROLE, 279, args,
                                              build.dependencies(f.project, f.project/f.bee/'main.d'))
        self.assertEqual(derived, build.read(f.root/'derivation.json')['279'])
        self.assertEqual(sorted(map(str, inputs)), build.read(f.root/'279.inputs.json')['paths'])
        self.assertIn(str(m.header(f.project)), build.read(f.root/'279.inputs.json')['paths'])
        probe = (f.root/m.SOURCE).read_text()
        self.assertEqual(probe.count('r03_retained::mode = '), 20)
        self.assertIn('GetAotAssemblyByNamePhysical("R03Contract")',probe)
        self.assertLess(probe.index('old = Retain();'), probe.index('AssemblyShadow::CommitTransaction()',
                                                                     probe.index('old = Retain();')))
        for path in (f.root/f.bee).iterdir():
            path.unlink()
        build.verify_index(f.root, record)
        m.header(f.project).write_text('changed')
        with self.assertRaisesRegex(ContractError, 'Logical method implementation'):
            build.verify_index(f.root, record)


class ReplayTests(unittest.TestCase):
    def test_external_pin_and_shared_inputs(self):
        with TemporaryDirectory() as tmp:
            pool = Path(tmp).resolve()
            run, control = [pool/str(uuid.uuid4()) for _ in range(2)]
            save(run/'matrix.json',dict(cases=[dict(pid=i+1) for i in range(20)]))
            save(control/'action-index.json',dict(packageSha256='sealed'))
            save(control/'supervised.json',dict(role=m.ROLE, records={
                'action-index.json':sha(control/'action-index.json')}))
            args = (run, sha(run/'matrix.json'), control, sha(control/'supervised.json'))
            original = SimpleNamespace(journal=method_replay.JOURNAL)
            data = dict(compilation=dict(compilers=285, derived={'279':'hash'},
                                         sharedInputsSha256=method_replay.SHARED),
                        observations=[dict(runId=i,rawSha256=i,exitSha256=i) for i in range(20)])
            with patch.object(build, 'POOL', pool), patch.object(method_replay.src,'generation',return_value=original), \
                    patch.object(method_replay.roles,'verify_package',return_value=data), \
                    patch.object(m,'compare',return_value='Reconciled'):
                result = method_replay.replay(*args)
                self.assertIs(result['runtimeAcceptance'],False)
                self.assertEqual(result['sampledMappings'],60)
                with self.assertRaises(ContractError):
                    method_replay.replay(*args[:-1], 'wrong')
                data['compilation']['sharedInputsSha256']='other'
                with self.assertRaises(ContractError):
                    method_replay.replay(*args)
