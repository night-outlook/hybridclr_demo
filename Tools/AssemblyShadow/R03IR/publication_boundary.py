"""Derive two isolated translation units from the pinned diagnostic generation."""
from pathlib import Path
from batch_contract import require, sha

ROLE = 'candidate-boundary'
CASES = {'B00-positive': 0, 'B04-interrupt': 4, 'B05-interrupt': 5}


def once(text, anchor, replacement):
    require(text.count(anchor) == 1, 'Wrong injection site ' + anchor)
    return text.replace(anchor, replacement)


def instrument(text, node):
    if node == 276:
        fragment = Path(__file__).with_name('PlayerProject')/'R03Boundary.inc'
        text = '#include "vm/Class.h"\n#include "vm/Runtime.h"\n' + text
        site = '    // Idempotent cross-callback custody.'
        text = once(text, site, fragment.read_text() + '\n' + site)
        site = '        publication.usageHeld = false;'
        text = once(text, site, '''        beforeUnlock = static_cast<int>(s_state.load());
        frozenAtUnlock = static_cast<int>(s_firstFailureV2.status());
''' + site)
        site = '            member.staged->published = true;'
        text = once(text, site, site + '\n        R03Boundary(4);')
        site = '    Event(transaction, "active-published");'
        text = once(text, site, site + '\n    R03Boundary(5);')
        site = '    // P6 is recorded immediately before'
        return once(text, site, '    ++enteredP6;\n' + site)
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
    source = project/'HybridCLRData/LocalIl2CppData-OSXEditor/il2cpp/libil2cpp/vm'/name
    lump = project/args[-1]
    require({source, lump} <= deps and lump.name.endswith('.lump.cpp') and
            lump.resolve() == lump and lump.is_relative_to(project/'Library/Bee'), 'Unexpected dependencies')
    new_source, new_lump = root/name, root/lump.name
    changed = instrument(source.read_text(), node)
    included = once(lump.read_text(), '#include "' + str(source) + '"', '#include "' + str(new_source) + '"')
    for path, body in [(new_source, changed), (new_lump, included)]:
        with path.open('x') as f:
            f.write(body)
    return (args[:-1] + ['-iquote', str(source.parent), str(new_lump)],
            (deps - {source, lump}) | {new_source, new_lump},
            {str(p): sha(p) for p in [source, lump, new_source, new_lump]})

def verify(request, data, digest, pid):
    from batch_contract import fields, loads, RAW_FIELDS, RECOVERY_FIELDS
    cut = CASES[request['caseId']]
    state = {0:6, 4:8, 5:9}[cut]
    expected = dict(pid=pid, validateCode=0, cut=cut, returned=-1 if cut else 0, caught=int(bool(cut)),
                    readerState=5 if cut else 0, readerActive=int(cut == 5),
                    beforeUnlock=8 if cut == 4 else 5, frozenAtUnlock=2 if cut == 4 else 0,
                    enteredP6=int(not cut), state=state, active=int(cut != 4), stableOwner=1,
                    pre=1, post=1 if cut else 2, denied=int(bool(cut)))
    fields(data, 'kind prior first after final ' + ' '.join(expected), 'Boundary report')
    require(data['kind'] == 'R03FocusedNativeTailV1' and
            all(type(data[k]) is int and data[k] == v for k,v in expected.items()), 'Boundary facts')
    prior = data['prior']
    fields(prior, RAW_FIELDS, 'Before commit')
    require(prior['kind'] == 'R03PlayerObservation' and prior['schemaVersion'] == 3 and
            prior['runId'] == request['runId'] and prior['caseId'] == request['caseId'] and
            prior['requestSha256'] == digest and prior['pid'] == pid and prior['phase'] == 'Validate' and
            prior['unityVersion'] == '2022.3.62f2' and prior['platform'] == 'OSXPlayer' and
            prior['il2cpp'] is True and prior['published'] is False and prior['acceptance'] is False and
            not any(prior[k] for k in ('exception','exceptionType','exceptionStack','endedUtc',
                                        'diagnostics','recovery','finalState','managedBytesAfter')) and
            prior['steps'] == [dict(phase=p, code=0, state=s) for p,s in
                [('Configure',1), ('Begin',2), ('Reserve',2), ('Stage:Methods',3)]], 'Boundary identity')
    first = None
    if cut:
        reason = ('Unexpected native publication exit before UsageLock release; restart required.'
                  if cut == 4 else 'Unexpected post-active publication exit; restart required.')
        first = dict(code=20, origin=5, reason=reason)
    require(data['first'] == data['after'] == first, 'First failure drift')
    final = data['final']
    fields(final, 'stateCode diagnosticsCode diagnostics recoveryCode recovery', 'After canary')
    recovery, diag = loads(final['recovery']), loads(final['diagnostics'])
    fields(recovery, RECOVERY_FIELDS, 'Recovery')
    name = {6:'Committed', 8:'Failed', 9:'FailedAfterCommit'}[state]
    require(all(type(row[key]) is int for row, keys in (
                (final, ('diagnosticsCode', 'recoveryCode', 'stateCode')),
                (diag, ('stateCode','schemaVersion')),
                (recovery, ('stateCode','schemaVersion','capabilityVersion','terminalFailureCode','dispositionCode')))
                for key in keys) and diag['schemaVersion'] == recovery['schemaVersion'] == recovery['capabilityVersion'] == 1 and
            diag['enabled'] is recovery['enabled'] is True and diag['state'] == recovery['state'] == name and
            diag['baselineBuildId'] == request['baselineId'] and diag['patchId'] == 'R03-' + request['runId'],
            'Diagnostic identity')
    require(final['diagnosticsCode'] == final['recoveryCode'] == 0 and
            final['stateCode'] == diag['stateCode'] == recovery['stateCode'] == state and
            recovery['published'] is (cut != 4) and recovery['abortAllowed'] is False and
            recovery['terminalFailureCode'] == (20 if cut else 0) and
            recovery['dispositionCode'] == (0 if cut else 4) and
            recovery['disposition'] == ('RestartRequired' if cut else 'ActiveShadow') and
            (not cut or recovery['reason'] == 'Unexpected native mutation failure requires restart.'),
            'Recovery mismatch')
    return dict(cut=cut, state=state, first=first, disposition=recovery['disposition'])
