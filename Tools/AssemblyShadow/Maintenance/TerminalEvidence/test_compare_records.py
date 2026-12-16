import hashlib
import json
import unittest

from . import test_check_trace
from .check_trace import REASON
from .compare_records import compare


def encode(obj):
    return (json.dumps(obj) + '\n').encode()


class CompanionTests(unittest.TestCase):
    def setUp(self):
        case = test_check_trace.TraceTests()
        case.setUp()
        run = 'cafe'*8
        # Synthetic producer-shaped data, independent of the verifier's tables.
        fixture = 'c7e4ddd3da14207ad680e9c0f60458f967661202a9cbf6a383ba06289ec11aab'
        baseline = 'R03CapturedGeneric-candidate-release'
        timeline = [
            ('candidates-registered','',0,0), ('transaction-begun','',0,0),
            ('metadata-budget-reserved','',0,0), ('skeleton-created','Methods',0,1),
            ('metadata-begin','Methods',0,1), ('metadata-ready','Methods',0,1),
            ('transaction-validated','',0,1), ('active-published','',1,1),
            ('initializer-begin','Methods',1,1), ('initializer-complete','Methods',1,1),
            ('transaction-committed','',1,1)]
        events = [dict(sequence=i, kind=k, name=n, generation=g, stagedCount=s)
                  for i,(k,n,g,s) in enumerate(timeline,1)]
        use = dict(name='Methods', type='', kind='MethodExecution', thread=101, timestamp=5001,
                   detail='R03IR:PhysicalCapturedAotOwner Context=method_inst Path=/arg[0] FirstUseSequence=1')
        assembly = dict(name='Methods', mvid='d8f7bafb-421a-2979-4e5a-1b290117a32a', published=True,
                        skeletonBuilt=True, runtimeMetadataInitialized=True,
                        moduleInitializerAttempted=True, moduleInitializerRan=True)
        node = dict(assemblyName='Methods', typeName='R03.Node', isInterpreter=True,
                    isConstructedGeneric=False, usesStagedMetadata=True)
        general = dict(schemaVersion=1, enabled=True, state='FailedAfterCommit', stateCode=9,
                       generation=1, runtimeAbiVersion=2, metadataBudgetCapabilityVersion=2,
                       recoveryCapabilityVersion=1, startupCandidateSchemaVersion=1,
                       startupObservationMode='ConfigureOnly', startupCandidateNames=[],
                       lastError=15, detail=REASON, baselineBuildId=baseline, patchId='R03IRG-'+run,
                       expected=1, staged=1, retainedBytes=2560, closureLoadOrder=['Methods'],
                       commitOrder=['Methods'], stableAotNames=['mscorlib'], assemblies=[assembly],
                       events=events, baselineUses=[use], enumerationGeneration=1,
                       ordinaryAssemblies=[dict(name='Methods', isInterpreter=x) for x in (False,True)],
                       classEnumerationGeneration=1, ordinaryClasses=[node])
        counters = dict(schemaVersion=1, diagnosticsLevel=2, definitionSearches=5, definitionRowsScanned=18,
                        admissionCacheHits=4, admissionCacheMisses=2, admissionProofAttempts=2,
                        admissionProofRejections=0, admissionEntries=2, admissionRetainedBytes=208,
                        admissionUnready=0, baselineStateChecks=6, fieldWorkspaceBuilds=2,
                        interfaceWorkspaceBuilds=2, layoutCheckCalls=2, counterpartCacheHits=2,
                        counterpartCacheMisses=1, counterpartEntries=1, absentCounterpartEntries=0,
                        cacheFixedBytes=16384, counterpartRetainedBytes=48, genericContextChecks=3,
                        observationLockContentions=0, observationMemoHits=12, counterThreadCapacity=128,
                        counterStorageBytes=41024, observationMemoTlsBytesPerThread=512,
                        droppedCounterThreads=0, counterSaturated=False, counterCoverage='BoundedComplete',
                        classesCoverage='BoundedComplete', memoryAccountingAvailable=True,
                        memoryAccountingScope='R02StructuresExcludingAllocatorOverhead')
        klass = dict(logicalAssembly='Methods', typeKey='type(7:methods/3:R03/4:Node@0)',
                     executionModeCode=1, executionMode='InterpreterShadow', physicalImageKind='Interpreter',
                     isActive=True, cctorStarted=False, cctorFinished=True, hasInitializationException=False,
                     staticStoragePointer='', pointerDetailsAvailable=False, staticStorageAvailable=False)
        execution = dict(schemaVersion=1, enabled=True, stateCode=9, state='FailedAfterCommit',
                         generation=1, droppedClassObservations=0, rejectedBaselineMethods=0,
                         methodChecks=340, shadowMethodChecks=14, baselineClassCctorStarted=0,
                         shadowClassCctorStarted=0, interpreterTransformations=6,
                         shadowInterpreterTransformations=4, classes=[klass], r02=counters)
        case.inputs.update(general=general, execution=execution)
        case.rows[-1].update(general=general, execution=execution)
        case.inputs['recovery']['retainedBytes'] = 2560
        for row in case.rows:
            row['recovery']['retainedBytes'] = 2560
        request = dict(schemaVersion=1, runId=run, caseId='IR-R03-02-captured-generic',
                       stimulus='captured-generic', dllSha256=fixture,
                       dllPath='/fixture/Methods.dll', baselineId=baseline)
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
        original = self.args["data"]
        for row, key, bad in [(g, 'events', []), (g,'lastError',13), (g,'baselineUses',[{}]),
                              (g,'baselineUses',[]), (g,'baselineUses',g['baselineUses']*2),
                              (g['baselineUses'][0],'name','Other'), (g['baselineUses'][0],'kind','Other'),
                              (g['baselineUses'][0],'thread',2**64), (e,'methodChecks',18), (g['baselineUses'][0],'type','R03.Node'),
                              (g['baselineUses'][0],'thread',True), (g['baselineUses'][0],'timestamp',0),
                              (g['baselineUses'][0],'detail','other'), (e['r02'],'counterThreadCapacity',1),
                              (e['r02'],'counterStorageBytes',0), (e['r02'],'observationMemoTlsBytesPerThread',1),
                              (g['assemblies'][0], 'mvid', 'wrong'), (g,'ordinaryClasses',[]),
                              (g,'patchId','wrong'), (e,'classes',[]), (e,'methodChecks',False),
                              (e['r02'],'cacheFixedBytes',8192), (e['r02'],'cacheFixedBytes',512),
                              (e['r02'],'counterpartRetainedBytes',64), (e['r02'],'admissionRetainedBytes',159),
                              (e['r02'],'admissionRetainedBytes',209), (e['r02'],'admissionProofAttempts',1),
                              (e['r02'],'counterpartCacheMisses',0), (e['r02'],'counterSaturated',True), (e['r02'],'genericContextChecks',0),
                              (e['r02'],'absentCounterpartEntries',2)]:
            prev = row[key]
            row[key] = bad
            with self.subTest(key=key), self.assertRaises(ValueError):
                rows = self.args['data'].splitlines(keepends=True)
                final = json.loads(rows[-1])
                final.update(general=g, execution=e)
                self.args['data'] = b''.join(rows[:-1]) + encode(final)
                compare(**self.sealed())
            row[key] = prev
            self.args['data'] = original

    def test_initialized_without_insertions(self):
        from .diagnostics import cache_accounting
        r = self.args['execution']['r02']
        r.update(admissionEntries=0, admissionCacheHits=0, admissionRetainedBytes=0,
                 admissionUnready=2, counterpartEntries=0, counterpartCacheHits=0,
                 counterpartRetainedBytes=0)
        cache_accounting(r)
        r['admissionRetainedBytes'] = 24
        with self.assertRaises(ValueError):
            cache_accounting(r)

    def test_method_check_lower_bound(self):
        execution = self.args['execution']
        execution['methodChecks'] = execution['shadowMethodChecks'] + 5
        rows = self.args['data'].splitlines(keepends=True)
        final = json.loads(rows[-1])
        final['execution'] = execution
        self.args['data'] = b''.join(rows[:-1]) + encode(final)
        self.assertTrue(compare(**self.sealed())['consistent'])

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
