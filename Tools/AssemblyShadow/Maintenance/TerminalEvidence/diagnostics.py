"""Captured-15 diagnostics for a single Methods transaction, no execution credit."""
from .check_trace import canonical, require, REASON

FIXTURE = 'c7e4ddd3da14207ad680e9c0f60458f967661202a9cbf6a383ba06289ec11aab'
BASELINE = 'R03CapturedGeneric-candidate-release'
MVID = 'd8f7bafb-421a-2979-4e5a-1b290117a32a'
COUNTERS = ('definitionSearches definitionRowsScanned admissionCacheHits admissionCacheMisses '
            'admissionProofAttempts admissionProofRejections admissionEntries admissionRetainedBytes '
            'admissionUnready baselineStateChecks fieldWorkspaceBuilds interfaceWorkspaceBuilds layoutCheckCalls '
            'counterpartCacheHits counterpartCacheMisses counterpartEntries absentCounterpartEntries '
            'cacheFixedBytes counterpartRetainedBytes genericContextChecks observationLockContentions '
            'observationMemoHits observationMemoTlsBytesPerThread counterStorageBytes counterThreadCapacity').split()
TOTALS = ('methodChecks shadowMethodChecks interpreterTransformations shadowInterpreterTransformations '
          'baselineClassCctorStarted shadowClassCctorStarted').split()
FLAGS = dict(schemaVersion=1, diagnosticsLevel=2, droppedCounterThreads=0, counterSaturated=False,
             counterCoverage='BoundedComplete', classesCoverage='BoundedComplete',
             memoryAccountingAvailable=True, memoryAccountingScope='R02StructuresExcludingAllocatorOverhead')
ACTIVE = dict(assemblyName='Methods', typeName='R03.Node', isInterpreter=True,
              isConstructedGeneric=False, usesStagedMetadata=True)
CLASS = dict(logicalAssembly='Methods', typeKey='type(7:methods/3:R03/4:Node@0)',
             executionModeCode=1, executionMode='InterpreterShadow', physicalImageKind='Interpreter',
             isActive=True, cctorStarted=False, cctorFinished=True, hasInitializationException=False,
             staticStoragePointer='', pointerDetailsAvailable=False, staticStorageAvailable=False)
HEADER = dict(schemaVersion=1, enabled=True, stateCode=9, state='FailedAfterCommit', generation=1)


def fixed_general(run):
    kinds = ('candidates-registered transaction-begun metadata-budget-reserved skeleton-created '
             'metadata-begin metadata-ready transaction-validated active-published '
             'initializer-begin initializer-complete transaction-committed').split()
    events = [dict(sequence=i, kind=kind, name='Methods' if i in (4,5,6,9,10) else '',
                   generation=int(i >= 8), stagedCount=int(i >= 4))
              for i, kind in enumerate(kinds, 1)]
    return dict(HEADER, runtimeAbiVersion=2, metadataBudgetCapabilityVersion=2,
                recoveryCapabilityVersion=1, startupCandidateSchemaVersion=1,
                startupObservationMode='ConfigureOnly', startupCandidateNames=[],
                lastError=15, detail=REASON, enumerationGeneration=1, classEnumerationGeneration=1,
                baselineBuildId=BASELINE, patchId='R03IRG-'+run, expected=1, staged=1,
                retainedBytes=2560, closureLoadOrder=['Methods'], stableAotNames=['mscorlib'],
                commitOrder=['Methods'], events=events,
                assemblies=[dict(name='Methods', mvid=MVID, skeletonBuilt=True,
                                 runtimeMetadataInitialized=True, published=True,
                                 moduleInitializerAttempted=True, moduleInitializerRan=True)])


def numbers(row, names, fixed):
    require(type(row) is dict and set(row) == set(names) | set(fixed), 'counter schema')
    require(canonical({k:row[k] for k in fixed}) == canonical(fixed), 'counter coverage')
    require(all(type(row[k]) is int and 0 <= row[k] < 2**64 for k in names), 'counter values')


def cache_accounting(r):
    # arm64, C++11, level 2. See the compiler layout check. An initialized
    # cache can remain empty. Each published certificate owns vector capacity.
    entries = r['admissionEntries']
    pairs = r['counterpartEntries']
    used = int(bool(entries or r['admissionCacheHits'] or r['admissionCacheMisses']))
    used += int(bool(pairs or r['counterpartCacheHits'] or r['counterpartCacheMisses']))
    require(r['cacheFixedBytes'] in (0, 8192, 16384)
            and r['cacheFixedBytes'] >= used * 8192, 'cache bucket storage')
    require(r['counterpartRetainedBytes'] == pairs * 48, 'counterpart nodes')
    extra = r['admissionRetainedBytes'] - entries * 80
    require(extra >= 0 and extra % 24 == 0 and (entries or extra == 0),
            'certificate nodes and dependency capacity')
    require(entries + r['admissionProofRejections'] + r['admissionUnready']
            <= r['admissionProofAttempts'] <= r['admissionCacheMisses']
            and pairs <= r['counterpartCacheMisses']
            and (entries or not r['admissionCacheHits'])
            and (pairs or not r['counterpartCacheHits']), 'cache activity')


def validate(general, execution, run):
    require(type(general) is dict and type(execution) is dict, 'diagnostic objects')
    assemblies = general.get('ordinaryAssemblies')
    classes = general.get('ordinaryClasses')
    require(type(assemblies) is list and type(classes) is list, 'census')
    uses = general.get('baselineUses')
    require(type(uses) is list and len(uses) == 1 and type(uses[0]) is dict, 'one first use')
    use = uses[0]
    require(all(type(use.get(k)) is int and 0 < use[k] < 2**64 for k in ('thread','timestamp')),
            'first-use identity')
    fixed = fixed_general(run)
    fixed['baselineUses'] = [dict(name='Methods', type='', kind='MethodExecution',
        detail='R03IR:PhysicalCapturedAotOwner Context=method_inst Path=/arg[0] FirstUseSequence=1',
        thread=use['thread'], timestamp=use['timestamp'])]

    require(canonical(general) == canonical(dict(fixed, ordinaryAssemblies=assemblies,
                                                ordinaryClasses=classes)), 'transaction')
    for rows, strings, flags in [(assemblies, ['name'], ['isInterpreter']),
                                 (classes, ['assemblyName','typeName'],
                                  ['isInterpreter','isConstructedGeneric','usesStagedMetadata'])]:
        for row in rows:
            require(type(row) is dict and set(row) == set(strings+flags)
                    and all(type(row[k]) is str and row[k] for k in strings)
                    and all(type(row[k]) is bool for k in flags), 'census row')
    require([a['isInterpreter'] for a in assemblies if a['name']=='Methods'] == [False,True],
            'Methods images')
    require([c for c in classes if c['assemblyName']=='Methods' and c['typeName']=='R03.Node']
            == [ACTIVE], 'active Node')
    r = execution.get('r02')
    numbers(r, COUNTERS, FLAGS)
    cache_accounting(r)
    require(r['counterThreadCapacity'] == 128 and r['counterStorageBytes'] == 41024
            and r['observationMemoTlsBytesPerThread'] == 512, 'arm64 level 2 counter storage')
    numbers(execution, TOTALS, dict(HEADER, droppedClassObservations=0, rejectedBaselineMethods=0,
                                    classes=[CLASS], r02=r))
    require(0 < execution['shadowMethodChecks'] <= execution['methodChecks'] - 5
            and 0 < execution['shadowInterpreterTransformations'] <= execution['interpreterTransformations']
            and r['genericContextChecks'] > 0
            and r['admissionProofRejections'] <= r['admissionProofAttempts']
            and r['absentCounterpartEntries'] <= r['counterpartEntries'], 'counter relationships')
