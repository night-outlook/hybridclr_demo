import hashlib
import json
import unittest

from . import test_check_trace, diagnostics as diag
from .check_trace import REASON
from .compare_records import compare


def encode(obj):
    return (json.dumps(obj) + '\n').encode()


class CompanionTests(unittest.TestCase):
    def setUp(self):
        case = test_check_trace.TraceTests()
        case.setUp()
        run = 'cafe'*8
        fixture = diag.FIXTURE
        general = dict(diag.fixed_general(run), ordinaryAssemblies=[
            dict(name='Methods', isInterpreter=False), dict(name='Methods', isInterpreter=True)],
            ordinaryClasses=[diag.ACTIVE.copy()])
        counters = dict.fromkeys(diag.COUNTERS, 1)
        counters.update(diag.FLAGS)
        execution = dict.fromkeys(diag.TOTALS, 1)
        execution.update(diag.HEADER, droppedClassObservations=0, rejectedBaselineMethods=0,
                         classes=[diag.CLASS.copy()], r02=counters)
        case.inputs.update(general=general, execution=execution)
        case.rows[-1].update(general=general, execution=execution)
        case.inputs['recovery']['retainedBytes'] = 2560
        for row in case.rows:
            row['recovery']['retainedBytes'] = 2560
        request = dict(schemaVersion=1, runId=run, caseId='IR-R03-02-captured-generic',
                       stimulus='captured-generic', dllSha256=fixture,
                       dllPath='/fixture/Methods.dll', baselineId=diag.BASELINE)
        digest = hashlib.sha256(encode(request)).hexdigest()
        for row in case.rows:
            row['request'] = digest
        common = dict(schemaVersion=1, processId=73, caseId=request['caseId'], runId=run,
                      fixtureSha256=fixture, runtimeAcceptance=False, R03Accepted=False, H2Passed=False)
        self.physical = dict(common, kind='R03IRCapturedGenericPhysicalNativeV1',
                             result='ObservedNotAccepted', ownerAssembly='Assembly-CSharp',
                             capturedArgumentAssembly='Methods', capturedType='R03.Node',
                             physicalTypeIndex=1, methodInflated=True, methodContextPhysical=True,
                             ownerIndependentAot=True, guardAllowed=0, beforeState=6, afterState=9,
                             beforeCount=1, afterCount=1, runtimeInvokeAttempted=True,
                             runtimeInvokeSucceeded=False, runtimeInvokeThrew=True,
                             nativeRecovery=case.inputs['recovery'].copy())
        self.b1 = dict(common, kind='R03NativeFirstErrorB1Player', transport='PreopenedNativeB1NotV2',
                       state=2, code=15, origin=1, expectedCode=15, expectedOrigin=1,
                       reason=REASON, reasonLength=len(REASON.encode()), matchExpected=True,
                       nativeV2TransportImplemented=False, firstRecoveryAuthenticatedV2=False,
                       wholeVmEpoch='NotProven')
        self.args = case.inputs.copy()
        del self.args['request']
        self.args.update(held_dll_path='/fixture/Methods.dll', request_bytes=encode(request), nonce=run, fixture_sha256=fixture,
                         data=case.encode(), exit_code=0,
                         stderr=b''.join(case.markers).replace(b'a'*64, digest.encode()))

    def sealed(self):
        args = dict(self.args, physical=encode(self.physical), b1=encode(self.b1))
        args['sealed_hashes'] = {k: hashlib.sha256(args[v]).hexdigest() for k, v in
                                 dict(physical='physical', b1='b1', stderr='stderr',
                                      request='request_bytes', calls='data').items()}
        return args

    def test_invalid_diagnostic_schemas(self):
        g, e = self.args['general'], self.args['execution']
        for row, key, bad in [(g, 'events', []), (g,'lastError',13), (g,'baselineUses',[{}]),
                              (g['assemblies'][0], 'mvid', 'wrong'), (g,'ordinaryClasses',[]),
                              (g,'patchId','wrong'), (e,'classes',[]), (e,'methodChecks',False),
                              (e['r02'],'counterSaturated',True), (e['r02'],'genericContextChecks',0),
                              (e['r02'],'absentCounterpartEntries',2)]:
            prev = row[key]
            row[key] = bad
            with self.subTest(key=key), self.assertRaises(ValueError):
                diag.validate(g, e, self.args['nonce'])
            row[key] = prev

    def test_no_promotion(self):
        self.assertEqual(compare(**self.sealed()),
                         dict(consistent=True, runtimeAcceptance=False, H2Passed=False))

    def test_incomplete(self):
        for key, value in [('physical', b''), ('b1', b''), ('exit_code', 1),
                           ('exit_code', False), ('exit_code', None), ('nonce', 'dead'*8),
                           ('fixture_sha256', 'b'*64), ('sealed_hashes', {}), ('pid', 74)]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                compare(**dict(self.sealed(), **{key: value}))

    def test_resealed_contradictions(self):
        for record, changes in [(self.physical, dict(runtimeInvokeAttempted=False,
                                  runtimeInvokeSucceeded=True, runtimeInvokeThrew=False,
                                  afterCount=2, runId='beef'*8, processId=74)),
                                (self.b1, dict(reasonLength=0, origin=2, code=19, state=0,
                                 reason=REASON[:-1]+'X', fixtureSha256='f'*64))]:
            for key, value in changes.items():
                old = record[key]
                record[key] = value
                with self.subTest(key=key), self.assertRaises(ValueError):
                    compare(**self.sealed())
                record[key] = old

    def test_physical_disagrees_with_rows(self):
        self.physical['nativeRecovery']['retainedBytes'] += 1
        with self.assertRaises(ValueError):
            compare(**self.sealed())
