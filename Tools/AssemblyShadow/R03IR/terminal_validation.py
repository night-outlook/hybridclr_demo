"""LV05. Exercise the original managed terminal entry in the LV03 Release ON package."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import caller_return as prior
from admission_inventory import DEMO, git
from build_capture import file, read, require, sha
from retained_handles import exact
import terminal_replay as replay

cv = prior.cv
lv = cv.lv


def managed(project):
    manifest = read(project/'source-inputs.json')
    prepared = read(project.parents[1]/'prepared.json')
    generation = lv.src.GENERATION
    demo = generation['hybridclr_demo']
    require(prepared['focused'] is True and prepared['variants'] is False and
            prepared['repositories'] == manifest['repositories'] == generation and
            manifest['demoCommit'] == demo, 'Wrong managed generation')
    roster = {}
    for name in ('R03TerminalPlayer.cs','R03EngineFrameDispatcher.cs'):
        rel = 'Assets/'+name
        row, = [r for r in manifest['files'] if r['path'] == rel]
        original = git(DEMO,'cat-file','blob',demo+':Tools/AssemblyShadow/R03IR/PlayerProject/'+name)
        require(sha256(original).hexdigest() == row['sha256'] == prepared['projectFiles'][rel] ==
                sha(file(project/rel)) == sha(file(lv.build.HERE/'PlayerProject'/name)) and
                row['origin']['kind'] == 'R03IRPrimarySupplement' and row['origin']['demoCommit'] == demo,
                'Changed terminal source '+rel)
        roster[rel] = row['sha256']
    return roster


def inspect(args):
    trial = lv.build.POOL/lv.src.TRIAL
    lv.mb.task(trial)
    runner = lv.mb.check_inputs(args.workspace, args.demo, trial, lv.methods.ROLE, lv.pins(args.demo), prior.RETURN)
    result, old, data = prior.read_archive()
    prior.reconcile(result, old, data)
    current, generation = cv.inspect_package(args, runner)
    expected = data['inspect']['inspection']
    exact(current, dict(expected, runner=runner, workspaceSha256=sha(file(args.workspace))),
          'Different package or installed metadata from LV04')
    # Use the native package with its historical binding. Do not route via the W or M matrices.
    binding = lv.GenericBinding(**vars(generation.binding))
    require(binding.fingerprint() == cv.BINDING and not getattr(binding,'caller',False), 'Wrong terminal package')
    signed = lv.build.fingerprint(old['verified']['package']['signedImages'])
    return dict(kind='R03TerminalInspectionV1', package=current, managed=managed(generation.project),
                fixture=replay.player.IR_TARGET_SHA256, fixtureReceipt=replay.player.FIXTURE_RECEIPT,
                signedImagesSha256=signed, previousReturn=prior.RETURN, previousResult=prior.RESULT_SHA,
                buildAccepted=False, runtimeAcceptance=False), binding


def execute(args):
    if args.phase == 'play':
        require(sys.platform == 'darwin', 'Mac required')
    summary, binding = inspect(args)
    fingerprint = lv.build.fingerprint(summary)
    common = dict(inspection=summary, inspectionSha256=fingerprint, historicalCompilerReadsProven=False,
                  buildAccepted=False, runtimeAcceptance=False)
    if args.phase == 'inspect':
        return common
    require(fingerprint == args.inspection, 'Inspection changed before terminal operation')
    control, run = Path(summary['package']['control']), args.run
    lv.mb.task(run, fresh=args.phase == 'play')
    require(len({run,control,Path(binding.trial)}) == 3, 'Terminal task aliases an input')
    if args.phase == 'play':
        with lv.space.monitor('player',run) as job:
            replay.capture(run,control,cv.PACKAGE,binding)
        output = dict(kind='R03TerminalCaptureV1',result='Captured',storage=job.report(),
                      matrix=sha(file(run/'matrix.json')))
    else:
        output = replay.replay(run,args.matrix,control,cv.PACKAGE,binding)
        rows = output['observations']
        exact([row['semantic']['firstFailure'] for row in rows], [21,13,13], 'Wrong terminal causes')
        exact([row['imagesSha256'] for row in rows], [summary['signedImagesSha256']]*3,
              'Mappings differ from retained signed identities')
    end, check = inspect(args)
    exact(end,summary,'Workspace or app changed during terminal operation')
    require(binding == check, 'Native binding drift')
    return dict(output, run=str(run), **common)


def parse(argv):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    phases = parser.add_subparsers(dest='phase',required=True)
    for phase in ('inspect','play','replay'):
        cmd = phases.add_parser(phase,allow_abbrev=False)
        cmd.add_argument('--workspace',type=Path,required=True)
        cmd.add_argument('--demo',required=True)
        if phase != 'inspect':
            cmd.add_argument('--inspection',required=True)
            cmd.add_argument('--run',type=Path,required=True)
        if phase == 'replay':
            cmd.add_argument('--matrix',required=True)
    return parser.parse_args(argv)


if __name__ == '__main__':
    print(json.dumps(execute(parse(sys.argv[1:])),sort_keys=True,indent=2))
