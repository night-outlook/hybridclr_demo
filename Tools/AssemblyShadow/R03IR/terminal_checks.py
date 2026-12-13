"""Correlate Release ON calls with native phase markers and diagnostic records."""
from hashlib import sha256
import re

from build_capture import file, read, require, sha
from batch_contract import fields, integer, loads
from cumulative_player import _events
from retained_handles import exact
from run_terminal_local import IR_TARGET_MVID, IR_TARGET_SHA256, verify_engine, verify_ir

OWNER = 'baseline-owner'
TYPE = 'type-resolution'
ENGINE = 'engine-unhandled'
OLD = 'ShadowBaselineMethodExecution Assembly=Methods Type=R03.Node Method=Keep Site=R03Probe:Baseline'
RESOLUTION = 'R03IR synthetic type-resolution failure (test-only stimulus)'
REFLECTION = ('codegen.virtual', 'System.Reflection', 'RuntimeMethodInfo', 'Invoke')
SITES = {170:('R03IR:CaughtBaselineOwner','R03','Node','Keep'),
         185:('Runtime::Invoke','UnityEngine','Debug','IsLoggingEnabled'),
         190:REFLECTION, 200:('Generated.NativeToManaged','R03','Node','Keep'), 210:REFLECTION}


def records(lines, tag, pattern):
    rows = []
    for i, line in enumerate(lines):
        if '['+tag+']' in line:
            match = re.fullmatch(re.escape('['+tag+'] ')+pattern, line)
            require(match is not None, 'Malformed '+tag)
            rows.append((i, match.groups()))
    return rows


def phases(lines, stimulus, code, reason):
    expected = [(10,0,0),(20,0,0),(30,1,0),(40,2,0),(50,2,0),(60,3,0),(70,4,0)]
    engine = stimulus == ENGINE
    expected.extend([(75,6,1)] if engine else (
        [(i,6,1) for i in range(80,180,10)] + [(i,9,1) for i in (180,185,190,200,210,220,910)]))
    markers = records(lines, 'AssemblyShadowPhase', r'phase=(\d+) state=(\d+) generation=(\d+)')
    exact([tuple(map(int,v)) for _,v in markers], expected, 'Wrong Player phase history')
    at = {int(v[0]):i for i,v in markers}
    gc = records(lines, 'R03ReserveGcProbe', r'mask=31 collectionsBefore=(\d+) collectionsAfter=(\d+)')
    require(len(gc) == 1 and at[70] < gc[0][0] < at[75 if engine else 80] and
            int(gc[0][1][1]) > int(gc[0][1][0]), 'Missing GC control')
    fails = [i for i,line in enumerate(lines) if '[AssemblyShadowFirstFailure]' in line]
    require(len(fails) == 1 and lines[fails[0]] ==
            f'[AssemblyShadowFirstFailure] code={code} detail={reason} truncated=0' and
            at[75 if engine else 170] < fails[0] < (len(lines) if engine else at[180]),
            'Wrong first failure or phase')
    reports = records(lines, 'AssemblyShadowTerminalReport',
                      r'sequence=(\d+) state=9 message=(.*) managedHandlerExecuted=false')
    return at, fails[0], reports


def entry_log(lines, at, failure, reports, owner):
    """Require an unambiguous denial within each synchronous call interval."""
    sites = [170,185,190,200,210] if owner else [185,190,200,210]
    entries = records(lines, 'R03TerminalDenied', r'ordinal=(\d+) site=(\S+) namespace=(\S*) '
                      r'type=(\S+) method=(\S+) ptr=(0x[1-9a-f][0-9a-f]*)')
    require(len(entries) == len(sites), 'Ambiguous post-failure entry count')
    routes = {}
    for ordinal, ((i,row),phase) in enumerate(zip(entries, sites, strict=True), 1):
        end = {170:180, 185:190, 190:200, 200:210, 210:220}[phase]
        require(at[phase] < i < at[end] and i > failure and row[0] == str(ordinal) and
                row[1:5] == SITES[phase], 'Wrong denial at phase '+str(phase))
        routes[phase] = dict(ordinal=ordinal, site=row[1], namespace=row[2], type=row[3],
                             method=row[4], pointer=row[5])
    require(routes[190]['pointer'] == routes[210]['pointer'] and
            len({r['pointer'] for r in routes.values()}) == len(sites)-1, 'Different physical denial identities')
    require(len(reports) == 1 and at[185] < reports[0][0] < entries[sites.index(185)][0] and
            reports[0][1] == ('1','null'), 'Expected one explicit native report')
    return {str(k):v for k,v in routes.items()}


def engine_log(lines, failure, reports, raw):
    # Only the first 32 reports are printed. Completions come from the native atexit record.
    count = raw['completedReports']
    exact([n for _,(n,_) in reports], list(map(str,range(1,min(count,32)+1))), 'Engine report sequence')
    sentinel = '"R03_ENGINE_UNHANDLED_'+raw['runId']+'"'
    require([v for _,(_,v) in reports].count(sentinel) == 1 and reports[0][1][1] == sentinel,
            'Wrong first engine report')
    expected = ['[R03EngineOwnerQuit] source=UnityNativeIcall once=1 sentinelMatched=true',
                '[R03EngineOwnerDecision] method=Internal_ApplicationWantsToQuit response=true managedBodyExecuted=false',
                '[R03EngineOwnerDecision] method=Internal_ApplicationQuit response=void managedBodyExecuted=false',
                '[R03EngineOwnerExit] nativeAtexit=true rawFlushed=true']
    owner = [(i,s) for i,s in enumerate(lines) if '[R03EngineOwner' in s]
    exact([s for _,s in owner], expected, 'Unexpected owner lifecycle')
    require(failure < reports[0][0] < owner[0][0] and reports[-1][0] < owner[-1][0],
            'Engine exit order mismatch')
    return dict(completed=count, printed=len(reports), elapsedMs=raw['observationElapsedMilliseconds'],
                ownerQuitReturned=raw['ownerQuitReturned'], loggerCalls=raw['finalManagedLoggerCalls'],
                exitMode=raw['witnessExitMode'], fullShutdownProven=False)


def general(raw, path, proof, request, code, reason):
    data = (file(path.with_name(path.name+'.general.json')).read_bytes()
            if proof['path'] else raw['finalDiagnostics'].encode())
    require(sha256(data).hexdigest() == proof['sha256'], 'General snapshot changed')
    diag = loads(data)
    facts = dict(runtimeAbiVersion=2, lastError=code, detail=reason, generation=1,
                 enumerationGeneration=1, classEnumerationGeneration=1,
                 baselineBuildId=request['baselineId'], patchId='R03IR-'+request['runId'],
                 expected=1, staged=1, retainedBytes=2048, closureLoadOrder=['Methods'],
                 stableAotNames=['mscorlib'], commitOrder=['Methods'], events=_events(['Methods']),
                 assemblies=[dict(name='Methods',mvid=IR_TARGET_MVID,skeletonBuilt=True,
                                  runtimeMetadataInitialized=True,published=True,
                                  moduleInitializerAttempted=True,moduleInitializerRan=True)])
    exact({k:diag.get(k) for k in facts}, facts, 'General snapshot differs from transaction or recovery')
    exact([r['isInterpreter'] for r in diag['ordinaryAssemblies'] if r['name']=='Methods'],
          [False,True], 'Wrong Methods images')
    exact([r for r in diag['ordinaryClasses'] if r['assemblyName']=='Methods' and r['typeName']=='R03.Node'],
          [dict(assemblyName='Methods',typeName='R03.Node',isInterpreter=True,isConstructedGeneric=False,
                usesStagedMetadata=True)], 'Wrong ordinary Node')
    uses = diag['baselineUses']
    require(type(uses) is list and len(uses) == int(code == 21), 'Wrong baseline use count')
    if uses:
        use = uses[0]
        exact([use[k] for k in ('name','type','kind','detail')],
              ['Methods','R03.Node','MethodExecution','R03Probe:Baseline FirstUseSequence=1'],
              'Unexpected physical baseline use')


def execution(value, owner):
    diag = loads(value)
    header = dict(schemaVersion=1,enabled=True,stateCode=9,state='FailedAfterCommit',generation=1,
                  droppedClassObservations=0, rejectedBaselineMethods=int(owner))
    pairs = [('methodChecks','shadowMethodChecks'), ('interpreterTransformations','shadowInterpreterTransformations')]
    fields(diag, ' '.join([*header,'baselineClassCctorStarted','shadowClassCctorStarted','classes','r02',
                           *(k for pair in pairs for k in pair)]), 'Execution snapshot')
    exact({k:diag.get(k) for k in header}, header, 'Wrong execution state or baseline denial count')
    for total, active in pairs:
        require(integer(diag[total],1) and integer(diag[active],1) and diag[total] >= diag[active],
                'Impossible execution count')
    for k in ('baselineClassCctorStarted','shadowClassCctorStarted'):
        require(integer(diag[k],0), 'Invalid cctor count')
    rows = diag['classes']
    require(type(rows) is list, 'Missing execution observations')
    exact(sorted(r['physicalImageKind'] for r in rows),
          ['Aot','Interpreter'] if owner else ['Interpreter'], 'Execution image set mismatch')
    for row in rows:
        active = row['physicalImageKind'] == 'Interpreter'
        exact(row, dict(logicalAssembly='Methods',typeKey='type(7:methods/3:R03/4:Node@0)',
                        executionModeCode=1,executionMode='InterpreterShadow',physicalImageKind=row['physicalImageKind'],
                        isActive=active,cctorStarted=False,cctorFinished=True,hasInitializationException=False,
                        staticStoragePointer='',pointerDetailsAvailable=False,staticStorageAvailable=False),
              'Wrong physical execution class')
    r02 = diag['r02']
    flags = dict(schemaVersion=1,diagnosticsLevel=2,droppedCounterThreads=0,counterSaturated=False,
                 counterCoverage='BoundedComplete',classesCoverage='BoundedComplete',memoryAccountingAvailable=True,
                 memoryAccountingScope='R02StructuresExcludingAllocatorOverhead')
    exact({k:r02.get(k) for k in flags}, flags, 'Missing bounded counter coverage')
    counters = set(('definitionSearches definitionRowsScanned admissionCacheHits admissionCacheMisses '
                    'admissionProofAttempts admissionProofRejections admissionEntries admissionRetainedBytes '
                    'admissionUnready baselineStateChecks fieldWorkspaceBuilds interfaceWorkspaceBuilds layoutCheckCalls '
                    'counterpartCacheHits counterpartCacheMisses counterpartEntries absentCounterpartEntries '
                    'cacheFixedBytes counterpartRetainedBytes genericContextChecks observationLockContentions '
                    'observationMemoHits observationMemoTlsBytesPerThread counterStorageBytes counterThreadCapacity').split())
    require(set(r02) == counters | set(flags) and all(integer(r02[k]) for k in counters) and
            r02['admissionProofRejections'] <= r02['admissionProofAttempts'] and
            r02['absentCounterpartEntries'] <= r02['counterpartEntries'], 'Invalid R02 counters')
    return dict(sha256=sha256(value.encode()).hexdigest(), diagnostics=diag, coherentVmEpochProven=False)


def verify(raw, request, observed, digest, raw_path, log):
    """A caught exception alone does not establish a particular denial site."""
    stimulus = request['stimulus']
    require(stimulus in (OWNER, TYPE, ENGINE) and request['dllSha256'] == IR_TARGET_SHA256 and
            request['baselineId'] == 'R03IR-Isolated-candidate-release' and
            raw['requestSha256'] == sha(file(raw_path.with_name('request.json'))),
            'Wrong terminal request or input')
    exact(read(raw_path.with_name('request.json')), request, 'Request drift')
    exact(read(raw_path), raw, 'Raw record drift')
    owner = stimulus == OWNER
    code, reason = (21,OLD) if owner else (13,RESOLUTION)
    lines = log.splitlines()
    at, failure, reports = phases(lines, stimulus, code, reason)
    if stimulus == ENGINE:
        result = verify_engine(raw, request, observed, log)
        recovery = raw['recovery']
        result['engine'] = engine_log(lines, failure, reports, raw)
    else:
        result = verify_ir(raw, request, observed, digest, raw_path=raw_path)
        recovery = loads(raw['firstRecovery'])
        exact([raw[k] for k in ('nativePhase','failurePhase','activeReflectionException',
                                'activeDelegateException','aotReflectionException')],
              [910,0]+['ManagedExceptionCaught']*3, 'Wrong final phase or catch result')
        if owner:
            exact(loads(raw['nativeGuardJson']),dict(schemaVersion=1,available=True,mappingCode=0,
                  mappingDetail='',baselineToken=0x6000002,baselineSlot=4,activeToken=0x6000003,activeSlot=5,
                  differentPhysicalMethods=True,activeOwner=True,cacheIdentityStable=True,baselineCctorBefore=0,
                  baselineCctorAfter=0,activeGuard=1,baselineGuard=0,stateCode=9,activeGeneration=1,caughtOldGuard=1),
                  'Wrong old or active method')
        else:
            require(raw['nativeGuardJson'] is None, 'Unexpected old guard')
        result['denials'] = entry_log(lines, at, failure, reports, owner)
        general(raw, raw_path, result['completeGeneralDiagnostic'], request, code, reason)
        result['execution'] = execution(raw['finalExecutionDiagnostics'], owner)
        result['counters'] = {k:raw[k] for k in ('preShadowField','finalShadowField','preCanaryCount','finalCanaryCount')}
    exact(recovery, dict(schemaVersion=1,enabled=True,capabilityVersion=1,stateCode=9,
          state='FailedAfterCommit',published=True,abortAllowed=False,dispositionCode=0,
          disposition='RestartRequired',terminalFailureCode=code,reason=reason,retainedBytes=2048,
          baselineEligibilityRequiresStartupValidation=True), 'Wrong recovery')
    result.update(stimulus=stimulus,firstFailure=code,reason=reason,disposition='RestartRequired',
                  phases=list(at),buildReceiptSha256=digest,runtimeAcceptance=False)
    return result
