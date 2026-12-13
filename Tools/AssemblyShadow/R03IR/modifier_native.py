"""M-only native comparison. Retain the exact historical managed generation and rebuild all native outputs."""
import argparse
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import shutil
import subprocess
import sys

import modifier_binding as mb
import modifier_sources as correction
import modifier_space as space
import modifier_validation as campaign
import method_contracts as methods
import method_replay as history
import role_sources as src
import supervised_build as build
from build_capture import GENERATED, INSTALL_FILE, NATIVE_RELATIVE, OVERLAY, file, read, require, sha, sources
from build_provenance import verify_inventory
from retained_handles import exact

BASE = {
    'hybridclr/metadata/Image.cpp': '6e6159831d358c9e730cb19243fa836297d5dad3a18080a374a4904b292a7dfe',
    'hybridclr/metadata/MetadataPool.cpp': 'c4ca4b5e2e54ae29e0d67595c6f863d38a5ca6d905fd9c59955f5881e2d39b85',
    'hybridclr/metadata/MetadataUtil.h': '4866c9e6d83d3a6198a2a11fcf05a5ee73428360a697152e6fd4d00048b56382',
}
SDK = Path(NATIVE_RELATIVE).parent
STAGE_LIMIT = 48 * space.MIB


@dataclass(frozen=True)
class NativeBinding(mb.Binding):
    candidate: dict
    generic = False

    @staticmethod
    def check_progress(root, reserve):
        check_progress(root, reserve)

    @staticmethod
    def expected(demo):
        return mb.pins(demo)

    def require_trial(self, trial, digest, role):
        require(role == self.role == methods.ROLE and trial == build.POOL/src.TRIAL and
                self.trial == str(trial) and digest == self.digest and
                (digest, self.payload) == build.PINS[role] and
                (self.prepared, self.overlay) == build.TAIL_INPUTS[role] and
                self.repositories == src.GENERATION and self.dag == src.DAG and
                self.journal == history.JOURNAL and self.shared == history.SHARED and
                self.candidate == self.expected(self.candidate['hybridclr_demo']) and
                self.candidate['hybridclr_demo'] not in (mb.FIRST, mb.LV01),
                'Wrong M native comparison or historical generation')

    def report(self):
        return dict(kind='R03NativeMethodsV1', binding=asdict(self), libraryList=build.TRACE_SHA,
                    originalSources=BASE, installedCandidate=False, ordinaryLoads=False,
                    buildAccepted=False, runtimeAcceptance=False)


def relocated(project, path):
    return (path.is_relative_to(project/SDK) or
            (path.is_relative_to(project/'Library/Bee') and path.name.endswith('.lump.cpp')))


def translate(root, project, args, paths, producer):
    """Move only SDK search paths, SDK files and Bee lumps. Keep cwd, toolchain and all flags."""
    target = root/'candidate-release'
    parsed = build.bee_events.pch.parse_action(args, project, producer)
    source = Path(parsed['source'])
    require(source in paths, 'Unbound original compiler source')

    def move(path):
        return target/path.relative_to(project) if relocated(project, path) else path

    mapped = {move(path) for path in paths}
    cmd = list(args)
    for i, arg in enumerate(args[1:], 1):
        joined = arg.startswith('-I') and arg != '-I'
        value = arg[2:] if joined else arg
        if value.startswith('-'):
            continue
        path = Path(build.compiler.resolve(project, value))
        if not relocated(project, path):
            continue
        require(joined or args[i-1] in ('-I', '-isystem', '-iquote', '-idirafter', '-isystem-after')
                or path == source, 'Unexpected SDK operand')
        cmd[i] = ('-I' if joined else '') + str(move(path))
    after = build.bee_events.pch.parse_action(cmd, project, producer)
    require(Path(after['source']) == move(source) and parsed['output'] == after['output'] and
            parsed['pch'] == after['pch'] and len(mapped) == len(paths), 'Unexpected native path translation')
    return cmd, mapped


def check_delta(before, current):
    require(before.keys() == current.keys() and BASE.keys() == correction.FILES.keys() and
            {p for p in current if before[p] != current[p]} == BASE.keys(), 'Unexpected native source delta')
    for name, old in BASE.items():
        require(before[name] == dict(source='hybridclr', sha256=old) and
                current[name] == dict(source='hybridclr', sha256=correction.FILES[name]),
                'Wrong native delta at ' + name)


def material(project, binding, target):
    """Reproduce the exact private tree from checked inputs. No installer receipt is transplanted."""
    trial = project.parents[1]
    journal = [read(p) for p in sorted((trial/'capture').glob('*.json'))]
    before, = (row['sourceFiles'] for row in journal if row['event'] == 'beforeInstall')
    generated, = (row['files'] for row in journal if row['event'] == 'generated')
    deps, = (row['files'] for row in journal if row['event'] == 'beeDependencies')
    paths = {key: mb.DEMO.parent/name for key, name in sources.LOCAL_REPOS.items()}
    pins = {key: dict(revision=binding.candidate[name]) for key, name in sources.LOCAL_REPOS.items()}
    current = sources.source_inventory(pins, paths)
    if getattr(binding, 'generic', False):
        import generic_sources
        generic_sources.check_delta(before, current)
    else:
        check_delta(before, current)
    require(set(generated) == set(current) | GENERATED | {OVERLAY, INSTALL_FILE}, 'Original SDK roster')
    for name in sorted(set(generated) - {INSTALL_FILE}):
        if name in GENERATED or name == OVERLAY:
            source, digest = project/NATIVE_RELATIVE/name, generated[name]
        else:
            row = current[name]
            source = (paths['hybridclr']/name if row['source'] == 'hybridclr'
                      else paths['il2cppPlus']/'libil2cpp'/name)
            digest = row['sha256']
            require(generated[name] == before[name]['sha256'], 'Historical SDK drift')
        data = file(source).read_bytes()
        require(build.bee_events.digest(data) == digest, 'Changed source ' + name)
        yield Path(NATIVE_RELATIVE)/name, data
    original = str(project/SDK) + '/'
    replacement = str(target/SDK) + '/'
    for path, row in sorted(deps.items()):
        unit = Path(path)
        # SDK headers reach sibling external/ through relative quoted includes.
        # Include only material authenticated by the original Bee dependency map.
        if unit.is_relative_to(project/SDK) and not unit.is_relative_to(project/NATIVE_RELATIVE):
            data = file(unit).read_bytes()
            require(row == dict(sha256=build.bee_events.digest(data), resolved=path), 'SDK dependency drift')
            yield unit.relative_to(project), data
        elif unit.is_relative_to(project/'Library/Bee') and unit.name.endswith('.lump.cpp'):
            data = file(unit).read_bytes()
            require(build.bee_events.digest(data) == row['sha256'], 'Changed original lump')
            yield unit.relative_to(project), data.replace(original.encode(), replacement.encode())


def stage(root, project, binding, *, create):
    target = root/'candidate-release'
    if create:
        target.mkdir(mode=0o700)
    entries, size = [], 0
    for relative, data in material(project, binding, target):
        size += (len(data) + 4095) // 4096 * 4096
        require(size <= STAGE_LIMIT and not relative.is_absolute() and '..' not in relative.parts,
                'Native stage size or path')
        dest = target/relative
        if create:
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open('xb') as stream:
                stream.write(data)
        require(file(dest).stat().st_nlink == 1, 'Shared staged source')
        entries.append(dict(path=str(relative), size=len(data), sha256=build.bee_events.digest(data)))
    verify_inventory(target, entries)
    require(space.allocated(target) <= STAGE_LIMIT, 'Native stage allocation')
    record = dict(bindingSha256=binding.fingerprint(), evidence=binding.report(), files=entries)
    if create:
        build.write(root/'native-rebuild.json', record)
    exact(read(root/'native-rebuild.json'), record, 'Native stage or recipe differs')


def load(workspace, demo):
    trial = build.POOL/src.TRIAL
    mb.task(trial)
    candidate = mb.check_workspace(workspace, demo, trial, methods.ROLE)
    generation = src.generation()
    require(generation.journal == history.JOURNAL, 'Changed original M journal')
    journal = [read(p) for p in sorted((trial/'capture').glob('*.json'))]
    mapping = correction._validate(generation.project, journal, generation.deps, generation.actions,
                                   methods.ROLE, src.GENERATION['hybridclr'], BASE)
    for name, row in mapping.items():
        row['sha256'] = correction.FILES[name]
    shared, libraries = mb.compiler_inputs(generation, methods.ROLE)
    digest, payload = build.PINS[methods.ROLE]
    binding = NativeBinding(methods.ROLE, str(trial), digest, src.GENERATION, *build.TAIL_INPUTS[methods.ROLE],
                            src.DAG, payload, generation.journal, build.fingerprint(generation.inputs),
                            shared, libraries, mapping, candidate)
    binding.require_trial(trial, digest, methods.ROLE)
    generation.binding = binding
    return generation


def inspect(generation, root):
    project = generation.project
    target = root/'candidate-release'
    entries, size = {}, 0
    for path, data in material(project, generation.binding, target):
        require(path not in entries, 'Duplicate staged path')
        entries[path] = build.bee_events.digest(data)
        size += (len(data) + 4095) // 4096 * 4096
    require(size <= STAGE_LIMIT, 'Native stage estimate exceeds allowance')
    for i, row in generation.actions.items():
        if row['action'] == 'link':
            continue
        args = build.compiler.split(row['command'])
        deps = build.dependencies(project, Path(row['depfile']))
        cmd, mapped = translate(root, project, args, deps, row['action'] == 'pch')
        require(all(p.relative_to(target) in entries for p in mapped if p.is_relative_to(target)),
                'Missing staged compiler input')
        if i == 279:
            require(target/NATIVE_RELATIVE/OVERLAY in mapped and target/cmd[-1] in mapped,
                    'Missing staged probe or lump')
    return dict(control=str(root), bindingSha256=generation.binding.fingerprint(),
                evidence=generation.binding.report(), files=len(entries), estimatedFileBytes=size,
                inventorySha256=build.fingerprint({str(k): v for k, v in entries.items()}))


def check_progress(root, reserve_mib):
    # The full pool is sampled at admission and close. Bound this sole writer
    # between batches too, before starting the linker or copying the app.
    limit = (space.PHASES['native-m'][1] - reserve_mib) * space.MIB
    used, free = space.allocated(root), shutil.disk_usage(root).free
    print(f'native control bytes={used} free={free} reserveMiB={reserve_mib}', file=sys.stderr)
    require(used <= limit and free >= 50 * space.GIB + reserve_mib * space.MIB,
            'Native phase storage pressure')


def budget(phase):
    report = space.budget(phase)
    peak, growth = space.PHASES[phase]
    subprocess.run([sys.executable, '-B', str(build.HERE.parent/'Maintenance/space_policy.py'), 'plan',
                    str(build.POOL), '--peak-mib', str(peak), '--growth-mib', str(growth)],
                   check=True, stdout=sys.stderr)
    return report


def execute(args):
    phase, root = args.phase, args.control
    mb.task(root, fresh=phase in ('inspect', 'build'))
    generation = load(args.workspace, args.demo)
    binding = generation.binding
    require(str(root) != binding.trial, 'Control reuses generation')
    if phase == 'inspect':
        return inspect(generation, root)
    require(args.binding == binding.fingerprint(), 'Changed native binding')
    if phase in ('build', 'play'):
        require(sys.platform == 'darwin', 'Mac execution required')
    if phase == 'build':
        request = inspect(generation, root)
        require(request['inventorySha256'] == args.inventory, 'Different stage or control')
        before = budget('native-m')
        build.build(root, Path(binding.trial), binding.digest, methods.ROLE, binding=binding)
        result = campaign.audit(root, sha(file(root/'supervised.json')), generation)
        after = space.sample('native-m')
        require(after['retainedBytes'] <= min(space.CAP, before['plans']['native-m']['retainedAfterBytes'])
                and after['freeBytes'] >= 50 * space.GIB, 'Unexpected native build growth')
        result.update(before=before, after=after, stageSha256=sha(file(root/'native-rebuild.json')))
    elif phase == 'audit':
        result = campaign.audit(root, args.package, generation)
    elif phase == 'play':
        mb.task(args.run, fresh=True)
        campaign.audit(root, args.package, generation)
        budget('player')
        try:
            campaign.player.run(args.run, root, args.package, methods.ROLE, binding=binding)
        except SystemExit:
            require(load(args.workspace, args.demo) == generation, 'Generation drift during finding')
            raise
        result = dict(run=str(args.run), matrix=sha(file(args.run/'matrix.json')))
    else:
        require(phase == 'replay', 'Unexpected native phase')
        result = campaign.reconcile(args.run, args.matrix, root, args.package, generation, methods.ROLE)
        result['kind'] = 'R03NativeMethodsReplayV1'
    require(load(args.workspace, args.demo) == generation, 'Changed M inputs during ' + phase)
    return result


def parse(argv):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    phases = parser.add_subparsers(dest='phase', required=True)
    for phase in ('inspect', 'build', 'audit', 'play', 'replay'):
        sub = phases.add_parser(phase, allow_abbrev=False)
        for arg in ('workspace', 'control'):
            sub.add_argument('--' + arg, type=Path, required=True)
        sub.add_argument('--demo', required=True)
        if phase != 'inspect':
            sub.add_argument('--binding', required=True)
        if phase == 'build':
            sub.add_argument('--inventory', required=True)
        if phase in ('audit', 'play', 'replay'):
            sub.add_argument('--package', required=True)
        if phase in ('play', 'replay'):
            sub.add_argument('--run', type=Path, required=True)
        if phase == 'replay':
            sub.add_argument('--matrix', required=True)
    return parser.parse_args(argv)


if __name__ == '__main__':
    report = execute(parse(sys.argv[1:]))
    print(json.dumps(report, sort_keys=True, indent=2))
    if report.get('result') == 'ReturnRequired':
        raise SystemExit(2)
