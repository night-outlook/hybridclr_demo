"""LV06. Rebuild the isolated variants on the original Editor output and current native sources."""
from dataclasses import asdict, dataclass
from pathlib import Path

import generic_native as lv
import generic_sources as delta
import variant_inventory as inventory
import variant_capacity as capacity
from build_capture import OVERLAY, file, require, sha
from generic_native_return import read_record
from retained_handles import exact

build, mb, src = lv.build, lv.mb, lv.src
PREVIOUS = 'd3c4e9c0797276ff4c6247b0c29c7f1baf04e5b6'
ARCHIVE = 'Docs/AssemblyShadow/History/M07R/R03/terminal-entry-650ba2c9e646/variant-inventory.json'
INVENTORY_SHA = '1ea7731cd3b33135e48b2a2250a98f8d0ff0bd429ee8dbf5ea130195b374fb1a'
ROLE = 'candidate-variants'
CONTROL = '794f1eea-980b-4a6c-a47b-b1056030cbe1'
RUN = '31cd07f1-5053-4126-b051-5b81292ee7c9'
PACKAGE = '1439174ba6bcd50a2f521e424b7cc16ff765b0f39e05a4c15e1ea64196f59900'


def original():
    return read_record(PREVIOUS, ARCHIVE, INVENTORY_SHA)


def compare(live, runner):
    # Only the demo runner has advanced since the read-only survey. Keep the
    # managed, original native and generated file identities unchanged.
    expected = original()
    expected['native']['sourceDelta']['repositories']['hybridclr_demo'] = runner['hybridclr_demo']
    exact(expected['native']['sourceDelta']['repositories'], runner, 'Unexpected native candidate')
    exact(live, expected, 'Variant inventory differs from LV05')


def mapping():
    # Unlike the M probe, this translation unit does not include the key header.
    observed = original()
    actions = observed['native']['sourceActions']
    require(actions.keys() == {*delta.FILES, OVERLAY, inventory.BRIDGE} and
            actions[OVERLAY] == dict(compile=[279], pch=[], sha256=inventory.PROBE_SHA) and
            actions[inventory.BRIDGE] == dict(compile=[193], pch=[], sha256=observed['bridge']['sha256'])
            and actions[delta.LOGICAL]['compile'] == actions[delta.RESOLVER]['compile'] == [276],
            'Unexpected variant consumers')
    for path, digest in delta.FILES.items():
        require(actions[path]['sha256'] == delta.BASE[path], 'Different historical input at '+path)
        actions[path]['sha256'] = digest
    return actions


def verify_supervised(project, root, actions):
    require(project == root/'candidate-release', 'Wrong variants stage')
    exact(actions, mapping(), 'Variant compiler coverage changed')
    return delta.verify_consumers(project, root, actions, {k:v['sha256'] for k,v in actions.items()})


@dataclass(frozen=True)
class VariantBinding(mb.Binding):
    candidate: dict
    # Reuse the eight-file comparison and the strict retained depfile check.
    generic = True
    variants = True

    @staticmethod
    def check_progress(root, reserve):
        lv.space.check_progress(root, reserve)

    def require_trial(self, trial, digest, role):
        data = original()
        demo = self.candidate['hybridclr_demo']
        require(role == self.role == ROLE and trial == Path(data['trial']) == build.POOL/trial.name and
                self.trial == str(trial) and self.digest == digest == data['trialSha256'] and
                (digest, self.payload) == build.PINS[ROLE] and self.journal == data['journalTail'] and
                self.dag == data['native']['dagSha256'] and self.prepared == data['preparedSha256'] and
                self.overlay == inventory.PROBE_SHA and self.repositories == data['repositories'] and
                self.candidate == lv.pins(demo) and demo not in (PREVIOUS, inventory.ORIGINAL,
                    data['native']['sourceDelta']['repositories']['hybridclr_demo']),
                'Wrong variant generation or candidate')
        exact(self.sourceActions, mapping(), 'Variant compiler coverage changed')

    def report(self):
        return dict(kind='R03VariantNativeV1', binding=asdict(self), libraryList=build.TRACE_SHA,
                    originalSources=delta.BASE, inventorySha256=INVENTORY_SHA,
                    installedCandidate=False, ordinaryLoads=False, buildAccepted=False, runtimeAcceptance=False)


def workspace(args):
    trial = Path(original()['trial'])
    mb.task(trial)
    if getattr(args, 'capacity_release', False):
        released = capacity.release(args, build.POOL)
        return mb.check_inputs(args.workspace, args.demo, trial, ROLE, lv.pins(args.demo), PREVIOUS,
                               variant_release=released)
    return mb.check_inputs(args.workspace, args.demo, trial, ROLE, lv.pins(args.demo), PREVIOUS)


def load(args):
    candidate = workspace(args)
    data = inventory.inspect()
    compare(data, candidate)
    trial, digest = Path(data['trial']), data['trialSha256']
    gen, dag, payload, _ = src.read_generation(trial, digest, ROLE, data['repositories'])
    shared, libraries = mb.compiler_inputs(gen, ROLE)
    binding = VariantBinding(ROLE, str(trial), digest, data['repositories'], data['preparedSha256'],
                             inventory.PROBE_SHA, sha(file(dag)), payload, gen.journal,
                             build.fingerprint(gen.inputs), shared, libraries, mapping(), candidate)
    binding.require_trial(trial, digest, ROLE)
    gen.binding = binding
    return gen
