"""LV06. Compare historical records separately from any new supervised variant package."""
import argparse
import json
from pathlib import Path
import sys

import release_player as player
import variant_native as native
import variant_capacity as capacity
import variant_replay
from build_capture import file, read, require, sha
from retained_handles import exact

lv, mb, build = native.lv, native.mb, native.build


def history(args):
    """Never launch the historical package. Use only the retained three process directories."""
    runner = native.workspace(args)
    control, run = build.POOL/native.CONTROL, build.POOL/native.RUN
    for task in (control, run):
        mb.task(task)
    old = native.original()
    receipt = file(control/'supervised.json')
    require(sha(receipt) == native.PACKAGE and read(receipt)['trial'] == old['trial'] and
            read(receipt)['trialSha256'] == old['trialSha256'] and
            sha(file(Path(old['trial'])/'trial.json')) == old['trialSha256'], 'Wrong historical variant')
    report = variant_replay.replay(run, control, native.PACKAGE)
    exact(runner, native.workspace(args), 'Workspace changed during historical replay')
    return dict(kind='R03HistoricalVariantReplayV1', runner=runner, control=str(control), run=str(run),
                supervised=native.PACKAGE, originalGeneration=old['repositories'], replay=report,
                currentNative=False, buildAccepted=False, runtimeAcceptance=False)


def receipts(run, binding, package):
    # Preserve the existing three-directory format. Commit to the ordered
    # diagnostics, each of which in turn hashes the closed case files.
    require({p.name for p in run.iterdir()} == set(player.VARIANTS), 'Wrong variant case roster')
    cases = []
    for stimulus in player.VARIANTS:
        path = file(run/stimulus/'diagnostic.json')
        row = read(path)
        require(row['result'] == 'Observed' and row['stimulus'] == stimulus and
                row['runtimeAcceptance'] is row['buildAccepted'] is False, 'Wrong variant verdict')
        cases.append(dict(stimulus=stimulus, pid=row['pid'], runId=row['runId'], diagnosticSha256=sha(path)))
    require(all(len({r[k] for r in cases}) == 3 for k in ('pid', 'runId', 'diagnosticSha256')),
            'Repeated variant process')
    return dict(binding=binding.fingerprint(), supervised=package, cases=cases)


def capture(run, root, package, binding):
    run.mkdir(mode=0o700)
    player.sync(run.parent)
    for stimulus in player.VARIANTS:
        lv.space.before_case(run)
        player.run_case(run/stimulus, stimulus, (root, package, native.ROLE), terminal_binding=binding)
        player.sync(run)
    return receipts(run, binding, package)


def observe(args, generation, *, variant=False):
    phase, root, run = args.phase, args.control, args.run
    binding = generation.binding
    mb.task(run, fresh=phase == 'play')
    require(len({root, run, Path(binding.trial)}) == 3, 'Overlapping variant tasks')
    audit = lv.campaign.audit(root, args.package, generation)
    if phase == 'play':
        with lv.space.monitor('player', run, variant=variant) as job:
            records = capture(run, root, args.package, binding)
        output = dict(result='Captured', storage=job.report())
    else:
        require(phase == 'replay', 'Unexpected variants phase')
        records = receipts(run, binding, args.package)
        require(build.fingerprint(records) == args.matrix, 'Changed variant receipts')
        result = variant_replay.replay(run, root, args.package, binding=binding)
        exact([r['firstFailure'] for r in result['observations']], [0,19,15], 'Wrong variant codes')
        exact(receipts(run, binding, args.package), records, 'Variant receipt drift during replay')
        output = dict(result='Reconciled', replay=result)
    exact(lv.campaign.audit(root, args.package, generation), audit, 'Variant package changed')
    return dict(output, run=str(run), matrix=build.fingerprint(records), receipts=records, audit=audit)


def execute(args):
    phase = args.phase
    variant = getattr(args, 'capacity_release', False)
    require(variant or getattr(args, 'previous_sha256', None) is None,
            'Predecessor is only valid for scoped LV06')
    if phase == 'history':
        require(not variant, 'Historical replay cannot select LV06 capacity release')
        return history(args)
    if phase in ('build', 'play'):
        require(sys.platform == 'darwin', 'Mac required')
    released = capacity.release(args, build.POOL) if variant else None
    before = capacity.storage(build.POOL) if variant else None
    if variant:
        capacity.check_phase_roster(phase, before)
        workspace_sha = sha(file(args.workspace))
        previous = capacity.previous_result(args, build.POOL, released, workspace_sha)
    root = args.control
    mb.task(root, fresh=phase in ('inspect', 'build'))
    generation = native.load(args)
    binding = generation.binding
    require(str(root) != binding.trial, 'Control reuses generation')
    if phase != 'inspect':
        require(args.binding == binding.fingerprint(), 'Variant binding changed')
    if phase == 'inspect':
        result = lv.native.inspect(generation, root)
    elif phase == 'build':
        inspection = lv.native.inspect(generation, root)
        require(args.inventory == inspection['inventorySha256'], 'Variant stage or path changed')
        with lv.space.monitor('build', root, variant=variant) as job:
            build.build(root, Path(binding.trial), binding.digest, native.ROLE, binding=binding)
            result = lv.campaign.audit(root, sha(file(root/'supervised.json')), generation)
        result.update(storage=job.report(), stageSha256=sha(file(root/'native-rebuild.json')))
    elif phase == 'audit':
        result = lv.campaign.audit(root, args.package, generation)
    else:
        result = observe(args, generation, variant=variant)
    require(native.load(args) == generation, 'Workspace or generation changed during '+phase)
    if variant:
        exact(capacity.release(args, build.POOL), released, 'Capacity release changed')
        exact(sha(file(args.workspace)), workspace_sha, 'LV06 workspace record changed')
        exact(capacity.previous_result(args, build.POOL, released, workspace_sha), previous,
              'LV06 predecessor changed')
        after = capacity.storage(build.POOL)
        capacity.check_phase_roster(phase, after, completed=True)
        result.update(capacityReleaseSha256=released['releaseSha256'], capacityBefore=before,
                      capacityAfter=after, phaseCompleted=True, previousPhaseSha256=previous)
    return dict(result, kind='R03VariantValidationV1', phase=phase, workspaceSha256=sha(file(args.workspace)),
                historicalCompilerReadsProven=False, buildAccepted=False, runtimeAcceptance=False)


def parse(argv):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    phases = parser.add_subparsers(dest='phase', required=True)
    for phase in ('history', 'inspect', 'build', 'audit', 'play', 'replay'):
        cmd = phases.add_parser(phase, allow_abbrev=False)
        cmd.add_argument('--workspace', type=Path, required=True)
        cmd.add_argument('--demo', required=True)
        if phase != 'history':
            cmd.add_argument('--control', type=Path, required=True)
            cmd.add_argument('--capacity-release', action='store_true',
                             help='Use only the published, independently reviewed LV06 successor')
            cmd.add_argument('--previous-sha256',
                             help='Digest of successful preceding scoped phase JSON')
        if phase in ('history', 'inspect'):
            continue
        cmd.add_argument('--binding', required=True)
        cmd.add_argument('--inventory' if phase == 'build' else '--package', required=True)
        if phase in ('play', 'replay'):
            cmd.add_argument('--run', type=Path, required=True)
        if phase == 'replay':
            cmd.add_argument('--matrix', required=True)
    return parser.parse_args(argv)


if __name__ == '__main__':
    print(json.dumps(execute(parse(sys.argv[1:])), sort_keys=True, indent=2))
