"""Replay real S record shapes with synthetic caller projections. No runtime claims."""
from copy import deepcopy
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from audit_s_graph import BASE
from batch_contract import ContractError, loads
from build_capture import read, sha
import caller_validation as cv
import caller_player as calls
import focused_player as player
import modifier_validation as campaign
import role_replay as roles
import test_cumulative_player as cumulative
import test_modifier_validation as history

lv = cv.lv


def sample(case, request, pid, digest):
    order = case['order']
    if case['invoke']:
        raw = cumulative.sample(case, dict(request, roots=order), pid, digest)
        diag = loads(raw['diagnostics'])
        if case['version'] == 'a-only':
            diag['baselineUses'] = [dict(name='B', type='R03.Node', detail='Class::Init FirstUseSequence=1')]
        if case['version'] in ('a-only','instance','static','static-next'):
            diag['ordinaryClasses'].append(dict(assemblyName='B', typeName='R03.Node',
                usesStagedMetadata='B' in order, isInterpreter='B' in order, isConstructedGeneric=False))
    else:
        raw = read(BASE/'players/C06-actual-target-cycle/raw.json')
        raw.update(pid=pid, caseId=case['id'], runId=request['runId'], requestSha256=digest)
        diag = loads(raw['diagnostics'])
        diag['patchId'] = 'R03-'+request['runId']
        if order == ['B']:
            reason = ('ShadowClosureViolation Requester=A Provider=B ReferenceIndex=1 '
                      'Path=A -> B Site=Validate.PhysicalAotAssemblyRef')
            raw['steps'].pop(3)
            raw['steps'][-1]['code'] = 14
            diag['assemblies'].pop(0)
            diag['events'].pop()
            diag['events'][-1]['name'] = 'B'
            diag.update(detail=reason, lastError=14, staged=1, expected=1, retainedBytes=2048,
                        closureLoadOrder=order)
            raw['recovery'] = json.dumps(dict(loads(raw['recovery']), reason=reason, retainedBytes=2048))
        for entry, item in zip(diag['assemblies'], request['dlls'], strict=True):
            entry['mvid'] = calls.read_identity_bytes(Path(item['path']).read_bytes())['mvid']
    raw['diagnostics'] = json.dumps(diag)
    return raw


def plans():
    from hashlib import sha256
    from caller_graph import PAIRS, VERSIONS
    images = {k:sha256(data).hexdigest() for k,data in calls.caller_fixtures.images().items()}
    def hashes(version):
        return dict(zip('AB', VERSIONS[version]))
    def row(key):
        before, after = PAIRS[key]
        roots, order = ('B','BA') if key == 'relative-static' else calls.PLANS[key]
        return dict(before=hashes(before), after=hashes(after), closure=sorted(order),
                    roots=list(roots), order=list(order))
    return dict(images=images, versions={k:row(k) for k in VERSIONS},
                relativeStatic=row('relative-static'), runtimeAcceptance=False)


class CallerTests(unittest.TestCase):
    def setUp(self):
        matrix = history.MatrixTests()
        matrix.setUp()
        self.addCleanup(matrix.doCleanups)
        f = self.f = matrix.f
        f.roster = list(calls.CASES)
        f.caller_sample = sample
        self.b = cv.CallerBinding(**vars(history.bound(matrix.trial, digest=f.package['trial'])),
                                  candidate=lv.pins('a'*40), images=lv.images(), instrumented='derived')

    def capture(self):
        f = self.f
        with patch.object(lv.space, 'before_case') as before:
            player.run(f.run, f.control, f.pin, player.CALLER, binding=self.b, graph=plans())
        self.assertEqual((before.call_count, f.launch.call_count), (10,10))
        return read(f.run/'matrix.json')['cases']

    def test_capture_and_two_replays(self):
        f = self.f
        cases = self.capture()
        self.assertEqual(calls.compare(cases), 'Reconciled')
        signed = {s:lv.build.identity(f.control/'R03Isolated.app'/s) for s in roles.package.IMAGES}
        plan = dict(sharedInputsSha256='shared', compilers=285, derived={'279':'test'})
        generation = lv.src.Generation(f.trial, {}, {}, {}, {}, 'journal', self.b)
        def replay():
            with patch.object(roles, 'audit', return_value=({'counts':lv.src.COUNTS}, plan, dict(signedImages=signed))):
                return campaign.reconcile(f.run, sha(f.run/'matrix.json'), f.control, f.pin, generation, calls.ROLE)
        first = replay()
        self.assertEqual(first, replay())
        self.assertEqual((first['result'], first['processes'], first['sampledMappings'],
                          first['runtimeAcceptance']), ('Reconciled', 10, 30, False))
        self.assertEqual(calls.compare(first['profile']['observations']), 'Reconciled')
        modified = f.run/f.roster[5]/'raw.json'
        modified.write_bytes(modified.read_bytes()+b' ')
        with self.assertRaises(ContractError):
            replay()

    def test_cross_check_joins(self):
        rows = self.capture()
        joined = calls.join(plans(), rows)
        self.assertEqual([x['reflection'] for x in joined], [41,41,41,47,53,59,41,47,0,0])
        self.assertEqual([x['code'] for x in joined[-2:]], [13,14])
        self.assertEqual(joined[6]['planned'], ['B','A'])
        self.assertEqual(joined[6]['roots'], ['B'])
        for key in ('roots','order','closure'):
            report = plans()
            report['versions']['b-only'][key] = ['A']
            with self.assertRaises(ContractError):
                calls.join(report, rows)
        report = plans()
        report['relativeStatic']['roots'] = ['A','B']
        with self.assertRaises(ContractError):
            calls.join(report, rows)
        report = plans()
        report['images']['staticA'] = report['images']['instanceA']
        with self.assertRaises(ContractError):
            calls.join(report, rows)

    def test_wrong_matrix(self):
        historical = lv.GenericBinding(**vars(self.b))
        self.assertEqual(historical.fingerprint(), self.b.fingerprint())
        for role, binding in [(player.GENERIC,self.b), (player.METHODS,self.b), (player.CALLER,historical),
                              (player.CALLER,None), (player.CUMULATIVE,self.b)]:
            with self.assertRaises(ContractError):
                player.check_matrix(role, binding)

    def test_inconsistent_results(self):
        rows = self.capture()
        for index, key, wrong in [(2,'reflection',47),(4,'invoke','B'),(5,'delegate',53),
                                  (6,'semanticRoots',['A','B']), (7,'delivered',['B']),
                                  (8,'code',14),(9,'code',13)]:
            changed = deepcopy(rows)
            changed[index]['semantic'][key] = wrong
            with self.subTest(index=index), self.assertRaises(ContractError):
                calls.compare(changed)

    def test_observation_drift(self):
        self.capture()
        for index, field, value in [(2,'provider',True), (2,'baselineUses',[]), (4,'provider',False), (5,'invocationResult',53),
                                   (6,'roots',['B','A']), (7,'invokeAssembly','A'), (8,'published',True),
                                   (8,'detail','other'), (9,'detail','ReferenceIndex=0'), (9,'generation',1)]:
            case = calls.cases()[index]
            folder = self.f.run/case['id']
            req, raw = read(folder/'request.json'), read(folder/'raw.json')
            if field in ('roots','invokeAssembly'):
                req[field] = value
            elif field in ('provider','detail','generation','baselineUses'):
                diag = loads(raw['diagnostics'])
                if field == 'provider':
                    diag['ordinaryClasses'][-1]['isInterpreter'] = value
                else:
                    diag[field] = value
                raw['diagnostics'] = json.dumps(diag)
            else:
                raw[field] = value
            with self.subTest(index=index, field=field), self.assertRaises(ContractError):
                calls.verify(req, raw, case, sha(folder/'request.json'), 200+index)

    def test_replaced_dll(self):
        self.capture()
        folder = self.f.run/self.f.roster[5]
        req, raw = read(folder/'request.json'), read(folder/'raw.json')
        dll = Path(req['dlls'][0]['path'])
        dll.chmod(0o600)
        dll.write_bytes(calls.caller_fixtures.images()['staticB'])
        req['dlls'][0]['sha256'] = sha(dll)
        with self.assertRaises(ContractError):
            calls.verify(req, raw, calls.cases()[5], sha(folder/'request.json'), 205)
