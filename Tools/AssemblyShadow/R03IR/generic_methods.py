"""LV03 method probe and independent contract for each paired physical definition."""
import generic_fixtures as fixtures
import generic_sources as sources
import method_contracts as methods
from build_capture import HERE, NATIVE_RELATIVE, file, require, sha
from publication_boundary import derive_lump, once
from retained_handles import exact, render

CASES = {**methods.CASES, **{label: c.mode for label, c in fixtures.CASES.items()}}


def fixture(label):
    return fixtures.fixture(label) if label in fixtures.CASES else methods.fixture(label)[1]


def target(folder, label, create=False):
    return methods.layout.stage(folder, label, fixture(label), create)


def instrument(text):
    helper = file(HERE/'PlayerProject/R03GenericMethods.inc').read_text()
    start = 'static std::string Measure()\n'
    body = once(methods.fragment(), start, helper + '\n' + start)
    body = once(body, 'AssemblyShadowDiagnostics::Quote(recovery) << "}";',
                r'''AssemblyShadowDiagnostics::Quote(recovery);
    if (mode >= 300) out << ",\"nested\":" << Nested(owner, active);
    out << "}";''')
    return render(text, methods.ROLE, CASES, body)


def header(project):
    path = file(project/NATIVE_RELATIVE/sources.LOGICAL)
    require(sha(path) == sources.HEADER, 'Different V3 logical method header')
    return path


def derive(root, project, node, args, deps):
    require(node == 279, 'Unexpected generic probe node')
    return derive_lump(root, project, methods.SOURCE, args, deps | {header(project)}, instrument)


def _key(shape):
    part = methods.part
    size, bound = shape
    base = 't18:v0:r0:' + part('type(8:mscorlib/26:System.Collections.Generic/6:List' + chr(96) + '1@1)')
    array = ('t20:v0:r0:' + part(methods.primitive(8)) + ':rank=1:sizes=' +
             ('0' if size is None else '1:' + str(size)) + ':bounds=' +
             ('0' if bound is None else '1:' + str(bound)))
    param = 't21:v0:r0:' + part(base) + ':1' + part(array)
    return ('LogicalMethodKeyV1:' + part(methods.layout.NODE) + part('Keep') +
            ':managed-default:0:0:1' + part(methods.primitive(8)) + part(param))


def definition(case, ptr, owner, *, seed):
    method = methods.definition(107, ptr, owner)
    method['token'] = 0x06000002 + int(seed != case.seed_first)
    reason = ''
    if seed:
        method.update(name='Seed', flags=0x91, slot=65535)
        reason = 'CustomModifierOrPinned'
    elif case.seed_first and case.keep != case.seed:
        reason = 'UnprovenTypeShape'
    shape = method['shape']
    shape['parameters'][0].update(type=21, valuetype=0)
    shape.update(code=13 if reason else 0, key='' if reason else _key(case.keep),
                 reason='ShadowMethodSignatureUnsupported ' + reason if reason else '')
    return method


def expected(label, ptr, owner, raw):
    # Use the fixture contract, not the reported shape, to predict the first
    # retained descriptor. A pre-existing unrelated instantiation is a stop.
    case = fixtures.CASES[label]
    size, lower = case.seed if case.seed_first else case.keep
    keep = definition(case, ptr, owner, seed=False)
    seed = definition(case, raw['seed']['ptr'], owner, seed=True)
    return keep, dict(seed=seed, genericClass=raw['genericClass'], tuple=raw['tuple'], rank=1,
                      sizes=[] if size is None else [size], bounds=[] if lower is None else [lower],
                      element=8, mods=int(case.seed_first), byref=0, pinned=0, valuetype=1, attrs=0)


def compare(rows):
    exact([row['case'] for row in rows], list(CASES), 'LV03 method roster')
    verdict = methods.compare(rows[:len(methods.CASES)])
    require(all(len({row['semantic'][k] for row in rows}) == 40 for k in ('sha256', 'mvid')),
            'Repeated LV03 stimulus')
    refused = 0
    for row in rows[len(methods.CASES):]:
        label, r = row['case'], row['semantic']
        item = fixture(label)
        keep = r['active']
        exact([keep, r['nested']], list(expected(label, keep['ptr'], keep['owner'], r['nested'])),
              'Wrong nested definition pair')
        exact([r[k] for k in ('case', 'mode', 'sha256', 'mvid', 'state', 'first', 'recovery',
                              'finding', 'scope', 'mapped', 'results', 'runtimeAcceptance')],
              [label, CASES[label], item['sha256'], item['mvid'], 6, None, 'ActiveShadow',
               None, 'ActiveDefinitionOnly', None, [], False], 'Nested outcome drift')
        refused += int(keep['shape']['code'] == 13)
    require(refused == 8, 'Wrong number of unproven Keep definitions')
    return verdict
