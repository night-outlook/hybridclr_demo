"""Derive two isolated translation units from the pinned diagnostic generation."""
import hashlib
import json
import re
from pathlib import Path
from batch_contract import fields, require, sha

ROLE = 'candidate-boundary'
CASES = {'B00-positive': 0, 'B04-interrupt': 4, 'B05-interrupt': 5}


def once(text, anchor, replacement):
    require(text.count(anchor) == 1, 'Wrong injection site ' + anchor)
    return text.replace(anchor, replacement)


def instrument(text, node):
    if node == 276:
        project = Path(__file__).with_name('PlayerProject')
        fragment = (project/'R03BoundaryInventory.inc').read_text() + '\n' + (project/'R03Boundary.inc').read_text()
        text = '#include "vm/Class.h"\n#include "vm/Runtime.h"\n' + text
        site = '    // Idempotent cross-callback custody.'
        text = once(text, site, fragment + '\n' + site)
        site = '        publication.usageHeld = false;'
        text = once(text, site, '''        beforeUnlock = static_cast<int>(s_state.load());
        frozenAtUnlock = static_cast<int>(s_firstFailureV2.status());
''' + site)
        site = '            member.staged->published = true;'
        text = once(text, site, site + '\n        R03Boundary(4);')
        site = '    Event(transaction, "active-published");'
        text = once(text, site, site + '\n    R03Boundary(5);')
        site = '    assembly_shadow_d5::WindowProbe::Instance().AtP6();'
        site = site + '\n#endif\n    lock.unlock();'
        return once(text, site, site.replace('    lock.unlock();', '    ++enteredP6;\n    lock.unlock();'))
    require(node == 279, 'Unexpected injection node')
    site = 'namespace r03_terminal_tail\n{'
    text = once(text, site, '''extern "C" void R03MeasureCut(int, std::string&);
''' + site + '\nstatic int stimulus = -1;')
    site = '    if (!path || !prior || fd != -1) return 0;'
    for label, phase in CASES.items():
        text = once(text, site, site + '\n    if (std::strstr(prior, "\\"caseId\\":\\"' +
                    label + '\\"")) stimulus = ' + str(phase) + ';')
    site = '        if (guard == 1)'
    return once(text, site, '''        if (!guard && !code && stimulus >= 0)
        {
            std::string report;
            R03MeasureCut(stimulus, report);
            Put(",\\\"validateCode\\\":0" + report);
        }
        else if (guard == 1)''')


def derive(root, project, node, args, deps):
    name = {276:'AssemblyShadow.cpp', 279:'AssemblyShadowR03Probe.cpp'}[node]
    return derive_lump(root, project, name, args, deps, lambda text: instrument(text, node))


def derive_lump(root, project, name, args, deps, transform):
    source = project/'HybridCLRData/LocalIl2CppData-OSXEditor/il2cpp/libil2cpp/vm'/name
    lump = project/args[-1]
    require({source, lump} <= deps and lump.name.endswith('.lump.cpp') and
            lump.resolve() == lump and lump.is_relative_to(project/'Library/Bee'), 'Unexpected dependencies')
    new_source, new_lump = root/name, root/lump.name
    changed = transform(source.read_text())
    included = once(lump.read_text(), '#include "' + str(source) + '"', '#include "' + str(new_source) + '"')
    for path, body in [(new_source, changed), (new_lump, included)]:
        with path.open('x') as f:
            f.write(body)
    return (args[:-1] + ['-iquote', str(source.parent), str(new_lump)],
            (deps - {source, lump}) | {new_source, new_lump},
            {str(p): sha(p) for p in [source, lump, new_source, new_lump]})



def publication_facts(cut, owner='Methods'):
    active = cut != 4
    kinds = ['candidates-registered', 'transaction-begun', 'metadata-budget-reserved',
             'skeleton-created', 'metadata-begin', 'metadata-ready', 'transaction-validated']
    if active:
        kinds.append('active-published')
    if not cut:
        kinds.extend(['initializer-begin', 'initializer-complete', 'transaction-committed'])
    events = [dict(sequence=n, kind=kind, name=owner if n in (4,5,6,9,10) else '',
                   generation=int(n >= 8), stagedCount=int(n >= 4))
              for n, kind in enumerate(kinds, 1)]
    # The staged flag precedes active ownership. Even B04 has this flag set.
    assembly = dict(name=owner, mvid='2c609497-865f-93ff-1446-a9220d5740ae',
                    skeletonBuilt=True, runtimeMetadataInitialized=True, published=True,
                    moduleInitializerAttempted=not cut, moduleInitializerRan=not cut)
    return dict(assemblies=[assembly], events=events, commitOrder=[] if cut else [owner],
                stableAotNames=['mscorlib'], enumerationGeneration=int(active),
                classEnumerationGeneration=int(active), baselineUses=[])


FIRST_PACKAGE = '799ce8259a4b7e82e4b822e89df9e14841d4bd3640e6cda8b789db989253902b'
# Only these retained supervised packages predate the separate public iterator
# capture. Replay their original row visibility checks and semantic payload.
SECOND_PACKAGE = '558934d205f272c27fb78cc0c4371b3e57cc49452fbadfaa1796139cbe590143'


def compare_inventory(inventory, generation, classes):
    """Compare the v1 projection, preserving collisions between constructed or nested types."""
    fields(inventory, 'generation rows', 'Class inventory')
    rows = inventory['rows']
    require(type(inventory['generation']) is int and inventory['generation'] == generation and
            type(rows) is list and rows and len(rows) == len(classes), 'Class inventory generation or size')
    projected = []
    for row in rows:
        require(type(row) is list and len(row) == 6 and all(type(v) is str for v in row[:3]) and
                row[0] and row[2] and all(type(v) is bool for v in row[3:]), 'Invalid class inventory row')
        owner, namespace, name, interpreter, constructed, staged = row
        projected.append((owner, namespace + '.' + name if namespace else name, interpreter, constructed, staged))
    projected.sort()
    require(projected == sorted((c['assemblyName'], c['typeName'], c['isInterpreter'],
                                 c['isConstructedGeneric'], c['usesStagedMetadata']) for c in classes),
            'Class projection or multiplicity mismatch')
    canonical = json.dumps(projected, separators=(',', ':')).encode('ascii')
    return dict(rows=len(rows), distinctProjections=len(set(projected)), wholeVmCensus=False,
                projectionSha256=hashlib.sha256(canonical).hexdigest())


def check_denial(label, log):
    lines = [line for line in log.splitlines() if b'[R03TerminalDenied]' in line]
    if not CASES[label]:
        require(not lines, 'Unexpected positive denial')
        return
    pattern = (rb'\[R03TerminalDenied\] ordinal=1 site=Runtime::Invoke namespace=AssemblyShadow\.R03\.IR '
               rb'type=R03TerminalPlayer method=TerminalAotCanary ptr=0x[1-9a-fA-F][0-9a-fA-F]*')
    require(len(lines) == 1 and re.fullmatch(pattern, lines[0]), 'Missing or ambiguous denial site')


def verify_prior(request, data, digest, pid, owner='Methods'):
    from batch_contract import RAW_FIELDS
    prior = data['prior']
    fields(prior, RAW_FIELDS, 'Before commit')
    require(all(prior[k] == '' for k in ('nativeMethod','runtimeProbe','rejectionProbe','diagnostics',
            'recovery','endedUtc','exception','exceptionType','exceptionStack','beforeWarm','afterWarm')) and
            all(type(prior[k]) is int and prior[k] == 0 for k in ('diagnosticsCode','recoveryCode',
                'finalState','managedBytesAfter','invocationResult','delegateResult','warmAllocationCount')) and
            type(prior['managedBytesBefore']) is int and prior['managedBytesBefore'] >= 0 and
            type(prior['pid']) is type(prior['schemaVersion']) is int and
            isinstance(prior['startedUtc'], str) and prior['startedUtc'].endswith('Z') and
            isinstance(prior['steps'], list) and all(type(row) is dict and
                type(row.get('code')) is type(row.get('state')) is int for row in prior['steps']),
            'Unexpected pre-operation fields')
    require(prior['kind'] == 'R03PlayerObservation' and prior['schemaVersion'] == 3 and
            prior['runId'] == request['runId'] and prior['caseId'] == request['caseId'] and
            prior['requestSha256'] == digest and prior['pid'] == pid and prior['phase'] == 'Validate' and
            prior['unityVersion'] == '2022.3.62f2' and prior['platform'] == 'OSXPlayer' and
            prior['il2cpp'] is True and prior['published'] is False and prior['acceptance'] is False and
            prior['steps'] == [dict(phase=p, code=0, state=s) for p,s in
                [('Configure',1), ('Begin',2), ('Reserve',2), ('Stage:' + owner,3)]], 'Boundary identity')


def verify_visibility(diag, active, *, instantiated=False, owner='Methods'):
    ordinary = diag.get('ordinaryAssemblies')
    classes = diag.get('ordinaryClasses')
    require(type(ordinary) is list and ordinary and type(classes) is list and classes,
            'Missing ordinary visibility observations')
    owners = set()
    for item in ordinary:
        fields(item, 'name isInterpreter', 'Assembly visibility')
        name = item['name']
        require(type(name) is str and name and type(item['isInterpreter']) is bool and
                (name, item['isInterpreter']) not in owners and
                (not item['isInterpreter'] or name == owner), 'Unexpected assembly')
        owners.add((name, item['isInterpreter']))
    nodes = 0
    for item in classes:
        fields(item, 'assemblyName typeName isInterpreter isConstructedGeneric usesStagedMetadata',
               'Class visibility')
        if instantiated and item['assemblyName'] == owner:
            require(active and item['typeName'] == 'R03.Node' and item['isInterpreter'] is True and
                    item['isConstructedGeneric'] is False and item['usesStagedMetadata'] is True,
                    'Expected the active interpreter Node')
            nodes += 1
            continue
        require(type(item['typeName']) is str and item['typeName'] and type(item['assemblyName']) is str and
                (item['assemblyName'], False) in owners and item['assemblyName'] != owner and
                item['isInterpreter'] is False and item['usesStagedMetadata'] is False and
                type(item['isConstructedGeneric']) is bool, 'Unexpected class visibility')
    require(nodes == int(instantiated), 'Wrong Node multiplicity')
    methods = [row['isInterpreter'] for row in diag['ordinaryAssemblies'] if row['name'] == owner]
    require(json.dumps(methods) == json.dumps([False] if not active else [False, True]),
            'Owner enumeration mismatch')
    return classes


def verify(request, data, digest, pid, package):
    from batch_contract import loads, RECOVERY_FIELDS
    cut = CASES[request['caseId']]
    state = {0:6, 4:8, 5:9}[cut]
    expected = dict(pid=pid, validateCode=0, cut=cut, returned=-1 if cut else 0, caught=int(bool(cut)),
                    readerState=5 if cut else 0, readerActive=int(cut == 5),
                    beforeUnlock=8 if cut == 4 else 5, frozenAtUnlock=2 if cut == 4 else 0,
                    enteredP6=int(not cut), state=state, active=int(cut != 4), stableOwner=1,
                    pre=1, post=1 if cut else 2, denied=int(bool(cut)))
    if package != FIRST_PACKAGE:
        require('recoveryBefore' in data and data['recoveryBefore'] == data.get('final', {}).get('recovery'),
                'Recovery drift across invocation')
    extra = '' if package == FIRST_PACKAGE else 'recoveryBefore '
    has_inventory = package not in (FIRST_PACKAGE, SECOND_PACKAGE)
    if has_inventory:
        extra += 'classInventory '
    fields(data, extra + 'kind prior first after final ' + ' '.join(expected), 'Boundary report')
    require(data['kind'] == 'R03FocusedNativeTailV1' and
            all(type(data[k]) is int and data[k] == v for k,v in expected.items()), 'Boundary facts')
    verify_prior(request, data, digest, pid)
    first = None
    if cut:
        reason = ('Unexpected native publication exit before UsageLock release; restart required.'
                  if cut == 4 else 'Unexpected post-active publication exit; restart required.')
        first = dict(code=20, origin=5, reason=reason)
    require(data['first'] == data['after'] == first, 'First failure drift')
    final = data['final']
    fields(final, 'stateCode diagnosticsCode diagnostics recoveryCode recovery', 'After canary')
    recovery, diag = loads(final['recovery']), loads(final['diagnostics'])
    expected_facts = publication_facts(cut)
    actual = {key:diag.get(key) for key in expected_facts}
    require(json.dumps(actual, sort_keys=True) == json.dumps(expected_facts, sort_keys=True),
            'Publication sequence or assembly mismatch')
    require(type(diag.get('runtimeAbiVersion')) is int and diag['runtimeAbiVersion'] == 2,
            'Runtime ABI mismatch')
    classes = verify_visibility(diag, cut != 4)
    fields(recovery, RECOVERY_FIELDS, 'Recovery')
    name = {6:'Committed', 8:'Failed', 9:'FailedAfterCommit'}[state]
    require(all(type(row[key]) is int for row, keys in (
                (final, ('diagnosticsCode', 'recoveryCode', 'stateCode')),
                (diag, ('stateCode','schemaVersion','lastError','generation','expected','staged','retainedBytes')),
                (recovery, ('stateCode','schemaVersion','capabilityVersion','terminalFailureCode','dispositionCode','retainedBytes')))
                for key in keys) and diag['schemaVersion'] == recovery['schemaVersion'] == recovery['capabilityVersion'] == 1 and
            diag['enabled'] is recovery['enabled'] is True and diag['state'] == recovery['state'] == name and
            diag['baselineBuildId'] == request['baselineId'] and diag['patchId'] == 'R03-' + request['runId'],
            'Diagnostic identity')
    require(final['diagnosticsCode'] == final['recoveryCode'] == 0 and
            final['stateCode'] == diag['stateCode'] == recovery['stateCode'] == state and
            recovery['published'] is (cut != 4) and recovery['abortAllowed'] is False and
            recovery['baselineEligibilityRequiresStartupValidation'] is bool(cut) and
            diag['generation'] == int(cut != 4) and diag['expected'] == diag['staged'] == 1 and
            diag['closureLoadOrder'] == ['Methods'] and diag['retainedBytes'] == recovery['retainedBytes'] > 0 and
            diag['detail'] == ('Unexpected native failure sealed the transaction; restart required.' if cut else '') and
            diag['lastError'] == recovery['terminalFailureCode'] == (20 if cut else 0) and
            recovery['dispositionCode'] == (0 if cut else 4) and
            recovery['disposition'] == ('RestartRequired' if cut else 'ActiveShadow') and
            recovery['reason'] == ('Unexpected native mutation failure requires restart.' if cut else ''),
            'Recovery mismatch')
    result = dict(cut=cut, state=state, first=first, disposition=recovery['disposition'])
    if has_inventory:
        result['classInventory'] = compare_inventory(data['classInventory'], diag['classEnumerationGeneration'], classes)
    return result
