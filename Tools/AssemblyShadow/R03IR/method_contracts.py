"""Test-only native MethodInfo diagnostics using the archived S R03Contract pairs."""
from functools import lru_cache
import hashlib
from pathlib import Path
import re

from build_capture import HERE, NATIVE_RELATIVE, file, read, require, sha
from batch_contract import fields, integer, loads
import dispatch_matrix
import layout_controls as layout
from publication_boundary import derive_lump, once, publication_facts, verify_prior, verify_visibility
from retained_handles import exact, render

ROLE = 'candidate-methods'
PAIRED = (1, 2, 15, 3, 4, 5, 12, 13)
COMPATIBLE = (1, 2, 15)
SHAPES = (6, 8, 9, 10, 11, 7)
CASES = {f'M{i:02d}-map': i for i in PAIRED}
CASES.update({f'M{i:02d}-{side}': n + i for i in SHAPES for side, n in [('baseline', 100), ('target', 200)]})
HEADER = 'c1681487f51db527ecb82fb3179de82df5f7558400fb059fcb63b338348ba3c1'
SOURCE = 'AssemblyShadowR03Probe.cpp'


@lru_cache(maxsize=len(CASES))
def fixture(label):
    from admission_inventory import DEMO, TREE, fixture as fetch, git
    mode = CASES[label]
    side = 'baseline' if 100 < mode < 200 else 'target'
    host = fetch(label[:3], 'baseline')
    player = git(DEMO, 'cat-file', 'blob', TREE + ':batch/host/player-fixtures/baseline/R03Contract.dll')
    if mode in PAIRED:
        layout.verify_baseline(host['data'], player)
    else:
        require(mode % 100 in SHAPES and sha_bytes(player) == layout.PLAYER_SHA and
                (host['data'][140:976], host['data'][992:]) != (player[140:976], player[992:]), 'Expected a different signature baseline')
    return host, host if side == 'baseline' else fetch(label[:3])


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def target(folder, label, create=False):
    _, selected = fixture(label)
    return layout.stage(folder, label, selected, create)


def fragment():
    project = HERE/'PlayerProject'
    base = file(project/'R03RetainedHandles.inc')
    require(sha(base) == dispatch_matrix.BASE_PROBE_SHA, 'Changed physical lookup')
    helpers, _ = base.read_text().split('static std::string Measure()\n')
    helpers = once(helpers, '"Methods"', '"R03Contract"')
    helpers = once(helpers, '    if (!ok) std::_Exit(code);', '''    if (!ok)
    {
        std::fprintf(stderr, "[R03Methods] mode=%d checkpoint=%d\\n", mode, code);
        std::fflush(stderr);
        std::_Exit(code);
    }''')
    return '#include "vm/AssemblyShadowLogicalMethod.h"\n' + helpers + file(project/'R03MethodContracts.inc').read_text()


def instrument(text):
    return render(text, ROLE, CASES, fragment())


def header(project):
    path = file(project/NATIVE_RELATIVE/'vm/AssemblyShadowLogicalMethod.h')
    require(sha(path) == HEADER, 'Logical method implementation changed')
    return path


def derive(root, project, node, args, deps):
    require(node == 279, 'Unexpected method probe node')
    # Add the installed production definition as a real, recorded compiler input.
    return derive_lump(root, project, SOURCE, args, deps | {header(project)}, instrument)


def recipe(binding):
    if getattr(binding, 'generic', False):
        import generic_methods
        return generic_methods
    import method_contracts
    return method_contracts


def verify_build(root, trial, records, derived, *, binding=None):
    project = (root/'candidate-release' if 'native-rebuild.json' in records
               else trial/'projects/candidate-release')
    original = file(project/NATIVE_RELATIVE/'vm'/SOURCE)
    unit, = [Path(p) for p in derived if p.endswith('.lump.cpp') and Path(p).parent != root]
    require(unit.is_relative_to(project/'Library/Bee') and '..' not in unit.parts and
            derived == {str(p): sha(file(p)) for p in (original, unit, root/SOURCE, root/unit.name)},
            'Method probe source roster')
    require(str(recipe(binding).header(project)) in read(root/'279.inputs.json')['paths'], 'Production method header missing')
    expected = recipe(binding).instrument(original.read_text())
    if getattr(binding, 'generic', False):
        require(sha_bytes(expected.encode()) == binding.instrumented, 'Unbound generic diagnostic')
    included = once(file(unit).read_text(), f'#include "{original}"', f'#include "{root/SOURCE}"')
    for name, body in ((SOURCE, expected), (unit.name, included)):
        require(records[name] == derived[str(root/name)] == sha_bytes(body.encode()),
                'Derived method probe differs from source')


def part(value):
    return str(len(value)) + ':' + value


def primitive(tag, byref=0):
    name = {8:'Int32', 10:'Int64'}[tag]
    key = 'type(8:mscorlib/6:System/' + part(name) + '@0)'
    if byref:
        key = 'qualified(0,0,1,0,' + key + ')'
    # Image::ReadType clears valuetype for a byref, including a pooled Int32&.
    return f't{tag}:v{1-byref}:r{byref}:' + part(key)


def parameter_key(number, target_side):
    if number == 11:
        # List<!!0[]> under a method-local generic parameter.
        base = 't18:v0:r0:' + part('type(8:mscorlib/26:System.Collections.Generic/6:List' + chr(96) + '1@1)')
        array = 't29:v0:r0:' + part('t30:v0:r0:!!0')
        return 't21:v0:r0:' + part(base) + ':1' + part(array)
    return primitive(8, int(number == 6 and target_side))


def definition(mode, pointer, owner):
    """Expected facts from R03EvolutionContractCases, independent of the emitted native keys."""
    n, target_side = mode % 100, mode < 100 or mode > 200
    generic, count = int(n in (8, 11)), int(n in (6, 7, 9, 10, 11))
    ret = 10 if n == 12 else 8
    moved = n in (1, 11) and target_side
    params = []
    if count:
        params = [dict(type=21 if n == 11 else 8, byref=int(n == 6 and target_side),
                       attrs=int(n == 10 and target_side), mods=int(n == 7 and target_side),
                       pinned=0, valuetype=int(n != 11 and mode != 206))]
    constraint = ('1:4:0' if n == 8 and target_side else '1:0:0') if generic else '0'
    key = ('LogicalMethodKeyV1:' + part(layout.NODE) + part('Keep') +
           f':managed-default:{int(n == 5)}:{generic}:{count}' + part(primitive(ret)))
    if count:
        key += part(parameter_key(n, target_side))
    unsupported = n == 7 and target_side
    shape = dict(parameters=params, generic=constraint, code=13 if unsupported else 0,
                 reason='ShadowMethodSignatureUnsupported CustomModifierOrPinned' if unsupported else '',
                 key='' if unsupported else key)
    return dict(ptr=pointer, owner=owner, ownerKey=layout.NODE, name='Keep',
                token=0x06000002 + int(moved), slot=65535 if n in (4, 5) else 4 + int(moved),
                flags={3:0x1c1, 4:0x86, 5:0x16}.get(n, 0x1c6), iflags={2:8, 15:0x340}.get(n, 0),
                returnType=ret, valuetype=1, attrs=0, mods=0, pinned=0, byref=0,
                params=count, isGeneric=generic, isInflated=0, shape=shape)


def failure(mode):
    if mode not in PAIRED or mode in COMPATIBLE:
        return None
    reason = 'ShadowMethodCompatibilityMismatch' if mode in (3, 4) else 'ShadowMethodNotFound'
    return dict(code=13, origin=1, reason=reason + ' ' + definition(0, None, None)['shape']['key'])


def verify(request, data, digest, pid, log):
    row = observe(request, data, digest, pid, log)
    require(row['finding'] is None, 'M07 required modifier lost')
    return row


def observe(request, data, digest, pid, log, *, nested=False):
    """Keep the exact collapsed M07 counterexample available for an unsuccessful replay."""
    label = request['caseId']
    if nested:
        import generic_methods as probe
        import generic_fixtures as fixtures
        mode = fixtures.CASES[label].mode
        host, staged = fixture('M11-target')[0], fixtures.fixture(label)
        select = fixtures.target
    else:
        mode = CASES[label]
        host, staged = fixture(label)
        select = target
    dll, = request['dlls']
    require(dll == select(Path(dll['path']).parents[1], label) and
            request['roots'] == [layout.OWNER] and request['invokeAssembly'] == layout.OWNER and
            request['baselineId'] == 'R03-Isolated-candidate-release' and
            request['candidates'] == ['A','B','Layout','Methods',layout.OWNER] and request['stable'] == ['mscorlib'] and
            all(request[k] is False for k in ('observeMethod','oldExecutionGuard','noPatch','producerControl')) and
            re.fullmatch('[0-9a-f]{32}', request['runId']) and integer(pid, 1), 'Wrong method stimulus')
    fields(data, 'kind pid prior validateCode handle final', 'Method envelope')
    exact([data['kind'], data['pid'], data['validateCode']], ['R03FocusedNativeTailV1', pid, 0],
          'Wrong method envelope')
    verify_prior(request, data, digest, pid, owner=layout.OWNER)
    h, final = data['handle'], data['final']
    fields(final, 'stateCode diagnosticsCode diagnostics recoveryCode recovery', 'Method final state')
    old, active = h['old'], h['active']
    owner = h['activeClass']
    pointers = [old['ptr'], old['owner'], owner, h['receiver']]
    if mode != 13:
        require(type(active) is dict, 'Missing active Keep')
        pointers.append(active['ptr'])
    if nested:
        item = h['nested']
        pointers.extend([item['seed']['ptr'], item['genericClass'], item['tuple']])
    require(all(type(p) is str and re.fullmatch('0x[1-9a-f][0-9a-f]{0,15}', p) for p in pointers)
            and len(set(pointers)) == len(pointers), 'Aliased or missing physical method identity')
    positive = mode in COMPATIBLE
    first = failure(mode)
    mapped = active['ptr'] if positive else None
    value = 41 if positive else -1
    # Only this exact variant is recordable as a finding. Compare all
    # other fields including the projected key, terminal state and raw flags.
    extra = {}
    if nested:
        expected, extra['nested'] = probe.expected(label, active['ptr'], owner, item)
    else:
        expected = None if mode == 13 else definition(mode, active['ptr'], owner)
    finding = None
    if mode == 207 and active['shape']['parameters'][0]['mods'] == 0:
        finding = 'M07RequiredModifierLost'
        expected = definition(107, active['ptr'], owner)
    exact(h, dict(mode=mode, old=definition(0, old['ptr'], old['owner']),
          active=expected,
          activeClass=owner, receiver=h['receiver'], mapped=mapped, mappedAgain=mapped, result=value, repeat=value,
          caught=int(bool(first)), baselineCctor=0, generation=1, before=None, first=first, after=first,
          recoveryBefore=final['recovery'], **extra), 'Method shape, identity or invocation drift')
    state, name = (9, 'FailedAfterCommit') if first else (6, 'Committed')
    disposition = 'RestartRequired' if first else 'ActiveShadow'
    code, reason = (13, first['reason']) if first else (0, '')
    markers = [line for line in log.splitlines() if b'[AssemblyShadowFirstFailure]' in line]
    require(markers == ([f'[AssemblyShadowFirstFailure] code=13 detail={reason} truncated=0'.encode()]
                        if first else []) and b'[R03TerminalDenied]' not in log and b'[R03Methods]' not in log,
            'Wrong or multiple method failures')
    exact([final[k] for k in ('stateCode','diagnosticsCode','recoveryCode')], [state, 0, 0], 'Wrong state')
    exact(loads(final['recovery']), dict(schemaVersion=1, capabilityVersion=1, enabled=True,
          state=name, stateCode=state, published=True, abortAllowed=False,
          baselineEligibilityRequiresStartupValidation=bool(first), retainedBytes=2048,
          disposition=disposition, dispositionCode=0 if first else 4, terminalFailureCode=code,
          reason=reason), 'Method recovery drift')
    diag = loads(final['diagnostics'])
    facts = publication_facts(0, owner=layout.OWNER)
    facts['assemblies'][0]['mvid'] = staged['mvid']
    facts.update(schemaVersion=1, enabled=True, runtimeAbiVersion=2, state=name, stateCode=state,
                 generation=1, baselineBuildId=request['baselineId'], patchId='R03-' + request['runId'],
                 closureLoadOrder=[layout.OWNER], staged=1, expected=1, retainedBytes=2048, lastError=code, detail=reason)
    exact({key: diag.get(key) for key in facts}, facts, 'Method publication drift')
    verify_visibility(diag, True, instantiated=True, owner=layout.OWNER)
    return dict(case=label, mode=mode, source=staged['path'].split('/')[-2], sha256=staged['sha256'],
                mvid=staged['mvid'], hostBaselineSha256=host['sha256'], playerBaselineSha256=layout.PLAYER_SHA,
                scope='PhysicalRemap' if mode in PAIRED else 'ActiveDefinitionOnly',
                state=state, recovery=disposition, first=first, old=old, active=active,
                finding=finding, mapped=mapped, results=[value, value] if positive else [], runtimeAcceptance=False, **extra)


def compare(rows):
    """Cross-process comparison uses only stable metadata, never pointer equality across launches."""
    exact([row['case'] for row in rows], list(CASES), 'Method roster')
    findings = [(r['case'], r['semantic']['finding']) for r in rows if r['semantic']['finding'] is not None]
    require(not findings or findings == [('M07-target', 'M07RequiredModifierLost')], 'Unexpected method finding')
    for n in SHAPES:
        a, b = [r['semantic'] for r in rows if r['case'].startswith(f'M{n:02d}-')]
        require(a['hostBaselineSha256'] == b['hostBaselineSha256'] == a['sha256'] != b['sha256'] and
                a['mvid'] != b['mvid'], 'Mismatched method pair')
        left, right = a['active'], b['active']
        x, y = left['shape'], right['shape']
        if n == 7 and findings:
            exact(x, y, 'Different M07 counterexample')
            continue
        require((x['key'] == y['key']) == (n not in (6, 7)) and (x['generic'] == y['generic']) == (n != 8) and
                (left['token'] != right['token']) == (n == 11) and (y['code'] == 13) == (n == 7),
                'Method pair disagrees with scope')
    return 'ReturnRequired' if findings else 'Reconciled'
