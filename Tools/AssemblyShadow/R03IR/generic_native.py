"""LV03. Recompile N3/V3 on generation B and launch the expanded method matrix only."""
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import sys

import generic_fixtures as fixtures
import generic_methods as probe
import generic_sources as sources
import generic_space as space
import method_contracts as methods
import modifier_binding as mb
import modifier_native as native
import modifier_validation as campaign
import role_sources as src
import supervised_build as build
from build_capture import NATIVE_RELATIVE, OVERLAY, file, read, require, sha

REVIEW = '4c41c29515cfd1ea08e768365fd27de93fd489c9'
IMAGES = '14ae73579dbbb2b88369a317efda011e19300ebb1c462c70c2379cb2b0398e02'


def pins(demo):
    require(demo != REVIEW, 'Expected LV03 publication')
    return dict(mb.pins(demo), hybridclr=sources.HYBRID, il2cpp_plus=sources.IL2CPP)


@dataclass(frozen=True)
class GenericBinding(native.NativeBinding):
    generic = True
    images: dict
    instrumented: str

    @staticmethod
    def expected(demo):
        return pins(demo)

    @staticmethod
    def check_progress(root, reserve):
        space.check_progress(root, reserve)

    def report(self):
        return dict(kind='R03GenericMethodsV1', binding=asdict(self), libraryList=build.TRACE_SHA,
                    originalSources=sources.BASE, nestedImagesSha256=IMAGES, installedCandidate=False,
                    ordinaryLoads=False, buildAccepted=False, runtimeAcceptance=False)


def images():
    data = {label: fixtures.fixture(label) for label in fixtures.CASES}
    require(len(data) == len({r['mvid'] for r in data.values()}) == 20 and
            methods.sha_bytes(b''.join(r['data'] for r in data.values())) == IMAGES, 'LV03 DLL drift')
    return {label: dict(sha256=r['sha256'], mvid=r['mvid']) for label, r in data.items()}


def load(workspace, demo):
    trial = build.POOL/src.TRIAL
    mb.task(trial)
    candidate = mb.check_workspace(workspace, demo, trial, methods.ROLE, generic=True)
    return reconstruct(candidate)


def reconstruct(candidate):
    """Recompute the native recipe with the original build identity after checking the workspace."""
    trial = build.POOL/src.TRIAL
    generation = src.generation()
    journal = [read(p) for p in sorted((trial/'capture').glob('*.json'))]
    mapping = sources.validate(generation.project, journal, generation.deps, generation.actions, methods.ROLE)
    shared, libraries = mb.compiler_inputs(generation, methods.ROLE)
    digest, payload = build.PINS[methods.ROLE]
    overlay = file(generation.project/NATIVE_RELATIVE/OVERLAY).read_text()
    binding = GenericBinding(methods.ROLE, str(trial), digest, src.GENERATION, *build.TAIL_INPUTS[methods.ROLE],
                             src.DAG, payload, generation.journal, build.fingerprint(generation.inputs),
                             shared, libraries, mapping, candidate, images(),
                             methods.sha_bytes(probe.instrument(overlay).encode()))
    binding.require_trial(trial, digest, methods.ROLE)
    generation.binding = binding
    return generation


def execute(args):
    phase, root = args.phase, args.control
    mb.task(root, fresh=phase in ('inspect', 'build'))
    generation = load(args.workspace, args.demo)
    binding = generation.binding
    require(str(root) != binding.trial, 'Control reuses generation')
    if phase == 'inspect':
        return native.inspect(generation, root)
    require(args.binding == binding.fingerprint(), 'LV03 binding changed')
    if phase in ('build', 'play'):
        require(sys.platform == 'darwin', 'Mac execution required')
    if phase == 'build':
        request = native.inspect(generation, root)
        require(request['inventorySha256'] == args.inventory, 'Different stage or control')
        with space.monitor('build', root) as job:
            build.build(root, Path(binding.trial), binding.digest, methods.ROLE, binding=binding)
            result = campaign.audit(root, sha(file(root/'supervised.json')), generation)
        result.update(storage=job.report(), stageSha256=sha(file(root/'native-rebuild.json')))
    elif phase == 'audit':
        result = campaign.audit(root, args.package, generation)
    elif phase == 'play':
        mb.task(args.run, fresh=True)
        campaign.audit(root, args.package, generation)
        with space.monitor('player', args.run) as job:
            verdict = campaign.player.run(args.run, root, args.package, campaign.player.GENERIC, binding=binding)
            require(verdict in ('Reconciled', 'ReturnRequired'), 'Incomplete LV03 matrix')
        result = dict(run=str(args.run), matrix=sha(file(args.run/'matrix.json')),
                      result=verdict, storage=job.report())
    else:
        require(phase == 'replay', 'Unexpected LV03 phase')
        result = campaign.reconcile(args.run, args.matrix, root, args.package, generation, campaign.player.GENERIC)
        result['kind'] = 'R03GenericMethodsReplayV1'
    require(load(args.workspace, args.demo) == generation, 'Changed LV03 inputs during ' + phase)
    return result


if __name__ == '__main__':
    report = execute(native.parse(sys.argv[1:]))
    print(json.dumps(report, sort_keys=True, indent=2))
    if report.get('result') == 'ReturnRequired':
        raise SystemExit(2)
