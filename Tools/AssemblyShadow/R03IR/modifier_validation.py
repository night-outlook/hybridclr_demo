"""One explicit Mac phase at a time. Never select or repin a historical M package."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import focused_player as player
from batch_contract import integer
from build_capture import file, read, require, sha
import method_contracts as methods
import modifier_binding as mb
import modifier_space as space
import release_trial
import role_replay as roles
import role_sources as src
import supervised_build as build

PROFILES = {'on': methods.ROLE, 'off': mb.OFF}
MATRICES = {'methods': methods.ROLE, 'loads': player.LOADS, 'disabled': player.DISABLED}


def load(args, repositories):
    mb.task(args.trial)
    role = PROFILES[args.profile]
    require(args.trial.name != src.TRIAL and args.digest not in {p[0] for p in build.PINS.values()},
            'Retained generation is ineligible')
    generation = src.load(args.trial, args.digest, role, repositories)
    generation.binding.require_trial(args.trial, args.digest, role)
    if args.phase != 'inspect':
        require(generation.binding.fingerprint() == args.binding, 'Different external binding')
    return generation


def audit(control, package, generation):
    binding = generation.binding
    mb.task(control)
    require(str(control) != binding.trial, 'Generation reused as control')
    player.supervised(control, package, binding.role, binding=binding)
    record = read(control/'supervised.json')
    index = file(control/'action-index.json')
    result, plan, bundle = roles.audit(control, binding.role, generation, record, read(index)['packageSha256'])
    require(sha(index) == record['records'][index.name] and sha(file(control/'supervised.json')) == package,
            'Receipt changed during audit')
    return dict(control=control.name, supervised=package, index=sha(index), binding=binding.fingerprint(),
                counts=result['counts'], compilation=plan, package=bundle, runtimeAcceptance=False,
                buildAccepted=False)


def reconcile(run, matrix, control, package, generation, role):
    for root in (run, control):
        mb.task(root)
    binding = generation.binding
    require(player.CORRECTED.get(role) == binding.role and len({str(run), str(control), binding.trial}) == 3,
            'Wrong profile or repeated output root')
    require(sha(file(run/'matrix.json')) == matrix and sha(file(control/'supervised.json')) == package,
            'External package or matrix mismatch')
    record = read(control/'supervised.json')
    index = file(control/'action-index.json')
    require(sha(index) == record['records'][index.name], 'Changed action index')
    rows = read(run/'matrix.json')['cases']
    count = {methods.ROLE: 20, player.GENERIC: 40, player.CALLER: 10,
             player.LOADS: 2, player.DISABLED: 3}[role]
    pids = tuple(row['pid'] for row in rows)
    require(len(set(pids)) == len(rows) == count and all(integer(p, 1) for p in pids) and
            [row['case'] for row in rows] == [case['id'] for case in player.cases(role)],
            'Incomplete or duplicate process roster')
    pin = roles.Pin(control.name, run.name, sha(index), read(index)['packageSha256'], package, matrix, pids)
    report = roles.verify_package(role, generation, pin, capture_finding=True)
    require(report['compilation']['compilers'] == 285 and
            set(report['compilation']['derived']) == ({'279'} if binding.role == methods.ROLE else set()) and
            report['compilation']['sharedInputsSha256'] == binding.shared, 'Unexpected compiler coverage')
    observed = report['observations']
    for field in ('runId', 'rawSha256', 'exitSha256', 'birth'):
        require(len({json.dumps(r[field]) for r in observed}) == count, 'Repeated process observation')
    result = (methods.recipe(binding).compare(observed)
              if role in (methods.ROLE, player.GENERIC) else 'Reconciled')
    require(sha(file(run/'matrix.json')) == matrix and sha(file(control/'supervised.json')) == package,
            'External inputs changed during replay')
    return dict(kind='R03ModifierReplayV1', result=result, matrixRole=role, processes=count, profile=report,
                binding=binding.fingerprint(), generation=binding.report(), sampledMappings=3*count,
                historicalCompilerReadsProven=False, continuousMappingProven=False, buildAccepted=False,
                runtimeAcceptance=False)


def execute(args):
    role = PROFILES[args.profile]
    phase = args.phase
    if phase in ('generate', 'preflight'):
        mb.task(args.trial, fresh=True)
    repositories = mb.check_workspace(args.workspace, args.demo, args.trial, role)
    if phase == 'preflight':
        return dict(repositories=repositories, inventory=player.INVENTORY, libraryList=build.TRACE_SHA,
                    editor=str(release_trial.UNITY), runtimeAcceptance=False, buildAccepted=False)
    if phase in ('generate', 'build', 'play'):
        require(sys.platform == 'darwin', 'Mac execution required')
    if phase == 'generate':
        require(not args.methods_only or args.profile == 'on', 'Methods require ON')
        space.budget('methods' if args.methods_only else args.profile)
        release_trial.trial(args.workspace, args.trial, mb.EDITOR[role], focused=role == methods.ROLE, modifier=True)
        return dict(trial=str(args.trial), digest=sha(file(args.trial/'trial.json')))
    generation = load(args, repositories)
    binding = generation.binding
    if phase == 'inspect':
        return dict(bindingSha256=binding.fingerprint(), evidence=binding.report())
    if phase == 'build':
        mb.task(args.control, fresh=True)
        space.budget('build' if role == methods.ROLE else 'off-build')
        subprocess.run([sys.executable, '-B', str(build.HERE.parent/'Maintenance/space_policy.py'),
            'plan', str(build.POOL), '--peak-mib', '6144', '--growth-mib',
            '1024' if role == methods.ROLE else '2048'], check=True, stdout=sys.stderr)
        build.build(args.control, args.trial, args.digest, role, binding=binding)
        report = audit(args.control, sha(file(args.control/'supervised.json')), generation)
    else:
        matrix_role = MATRICES[args.matrix_role]
        require(player.CORRECTED[matrix_role] == role, 'Wrong campaign for matrix')
        if phase == 'play':
            mb.task(args.run, fresh=True)
            audit(args.control, args.package, generation)
            space.budget('player')
            try:
                player.run(args.run, args.control, args.package, matrix_role, binding=binding)
            except SystemExit:
                require(generation == load(args, repositories), 'Generation drift during finding')
                raise
            report = dict(run=str(args.run), matrix=sha(file(args.run/'matrix.json')))
        else:
            require(phase == 'replay', 'Unknown operation')
            report = reconcile(args.run, args.matrix, args.control, args.package, generation, matrix_role)
    require(generation == load(args, repositories), 'Generation drift during ' + phase)
    return report


def parse(argv):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    phases = parser.add_subparsers(dest='phase', required=True)
    for phase in ('preflight', 'generate', 'inspect', 'build', 'play', 'replay'):
        sub = phases.add_parser(phase, allow_abbrev=False)
        sub.add_argument('--profile', choices=PROFILES, required=True)
        sub.add_argument('--workspace', type=Path, required=True)
        sub.add_argument('--demo', required=True)
        sub.add_argument('--trial', type=Path, required=True)
        if phase == 'generate':
            sub.add_argument('--methods-only', action='store_true',
                             help='Plan ON through the M matrix only. Replan ordinary loads separately.')
        if phase in ('preflight', 'generate'):
            continue
        sub.add_argument('--digest', required=True)
        if phase == 'inspect':
            continue
        sub.add_argument('--binding', required=True)
        sub.add_argument('--control', type=Path, required=True)
        if phase == 'build':
            continue
        sub.add_argument('--package', required=True)
        sub.add_argument('--matrix-role', choices=MATRICES, required=True)
        sub.add_argument('--run', type=Path, required=True)
        if phase == 'replay':
            sub.add_argument('--matrix', required=True)
    return parser.parse_args(argv)


if __name__ == '__main__':
    report = execute(parse(sys.argv[1:]))
    print(json.dumps(report, sort_keys=True, indent=2))
    if report.get('result') == 'ReturnRequired':
        raise SystemExit(2)
