"""LV07: fresh current-source Release ON generation, then read-only inspection.

No supervised rebuild or Player dispatch in this increment. Do not use the
historical modifier binding, which belongs to the earlier N/V source pins.
"""
import argparse
import json
from pathlib import Path
import sys

# release_trial imports the existing preparer, which establishes its parent
# import path. Keep this order for standalone entry points too.
import release_trial
import fresh_on_capacity as capacity
from admission_inventory import DEMO, git
from build_capture import NATIVE_RELATIVE, OVERLAY, file, read, sha, require
from prepare_build_only import sources
import generic_sources as native
import modifier_sources as compiler
import modifier_ordinary
from ir_original_fixtures import S_PUBLICATION
import role_sources
import supervised_build as build
from retained_handles import exact


def workspace(args, root):
    expected = dict(capacity.PINS, hybridclr_demo=args.demo)
    pins = sources.local_pins(args.workspace, root/'projects'/capacity.ROLE)
    actual = {name:pins[key]['revision'] for key,name in sources.LOCAL_REPOS.items()}
    exact(actual,expected,'Wrong LV07 current source tuple')
    git(DEMO,'merge-base','--is-ancestor',S_PUBLICATION,args.demo)
    return expected


def mapping(generation, journal, repositories, *, enabled=True):
    """Check installed current bytes and actual consumers, not old graph node IDs."""
    require(type(enabled) is bool,"Wrong feature flag")
    events = ('beforeInstall','installed','generated','beeDependencies')
    rows = [r for r in journal if r['event'] in (*events,'beeAction')]
    actions = generation.actions
    require(tuple(r['event'] for r in rows)==events[:3]+('beeAction',)*len(actions)+events[3:],
            'Missing fresh generation snapshots')
    before,installed,generated,*observed,deps = rows
    exact(before['repositories'],repositories,'Different installed source tuple')
    require(deps['timing']=='post-build' and deps['files']==generation.deps and
            {r['index']:r for r in observed}==actions and len(observed)==len(actions),
            'Different fresh generation action journal')
    project = generation.project
    paths = {}
    for name,digest in native.FILES.items():
        path = file(project/NATIVE_RELATIVE/name)
        require(before['sourceFiles'].get(name)==native._entry(name,digest) and
                installed['files'].get(name)==generated['files'].get(name)==sha(path)==digest and
                ((not enabled and name==native.LOGICAL and str(path) not in generation.deps) or
                 generation.deps.get(str(path))==dict(resolved=str(path),sha256=digest)),
                'Fresh N3/V3 source differs: '+name)
        paths[path]=name
    result = {name:dict(sha256=digest,compile=[],pch=[]) for name,digest in native.FILES.items()}
    probe = file(project/NATIVE_RELATIVE/OVERLAY)
    probe_nodes = []
    for index,kind,inputs in compiler._dependencies(project,actions,enabled):
        for path in paths.keys() & inputs:
            result[paths[path]][kind].append(index)
        if probe in inputs:
            require(kind=='compile','Variant probe in unexpected prefix')
            probe_nodes.append(index)
    require(len(probe_nodes)==1,'Expected one current focused probe consumer')
    if not enabled:
        header=result.pop(native.LOGICAL)
        require(not header['compile'] and not header['pch'] and
                str(project/NATIVE_RELATIVE/native.LOGICAL) not in generation.deps,
                'OFF consumed ON logical header')
    require(all(r['compile'] or (name.endswith('.h') and r['pch']) for name,r in result.items()) and
            (not enabled or set(result[native.RESOLVER]['compile'])<=set(result[native.LOGICAL]['compile'])),
            'Missing current native consumer')
    return dict(sourceActions=result,probeActions=probe_nodes,probeSha256=sha(probe),
                derivedProbe=False)


def inspect(root,repositories):
    receipt = file(root/'trial.json')
    digest = sha(receipt)
    # Existing recheck validates the real trial, installation inventory,
    # signed package and complete Bee journal. This remains a build-only
    # observation; old role counts are compatibility prerequisites, not
    # inferred successes if the new graph differs.
    generation, graph, payload, journal = role_sources.read_generation(
        root,digest,'candidate-methods',repositories)
    prepared = read(root/'prepared.json')
    exact(prepared['repositories'],repositories,'Wrong fresh preparation pins')
    require(prepared['role']==dict(id=capacity.ROLE,cpp='Release',feature=True,candidate=True) and
            prepared['focused'] is True and prepared['variants'] is False,
            'Wrong fresh ON preparation')
    config = root/'builds'/capacity.ROLE/'config.json'
    modifier_ordinary.check(generation.project,config,True)
    cfg = read(config)
    require(sha(file(root/'focused.cpp'))==cfg['overlaySha256']==
            sha(file(generation.project/NATIVE_RELATIVE/OVERLAY)),
            'Wrong current focused probe')
    current = mapping(generation,journal,repositories)
    report = release_trial.recheck(root)
    require(report['trialSha256']==digest and report['repositories']==repositories,
            'Fresh trial changed during inspection')
    return dict(kind='R03FreshOnGenerationInspectionV1', trial=str(root),trialSha256=digest,
                repositories=repositories,preparedSha256=sha(file(root/'prepared.json')),
                dagSha256=sha(file(graph)),payloadSha256=payload,journalTail=generation.journal,
                dependencies=len(generation.deps),counts=report['counts'],appFiles=report['appFiles'],
                inputsSha256=build.fingerprint(generation.inputs),sourceCoverage=current,
                ordinaryHostPrepared=True,ordinaryLoadsObserved=False,supervisedBuildObserved=False,
                buildAccepted=False,runtimeAcceptance=False)


def predecessor(args,pool,released,workspace_sha,repositories):
    digest = getattr(args,'preflight_sha256',None)
    if args.phase=='preflight':
        require(digest is None,'Preflight cannot have a predecessor')
        return None
    require(type(digest) is str and len(digest)==64 and
            all(c in '0123456789abcdef' for c in digest),'Successful LV07 preflight digest required')
    path = file(pool/capacity.ROOTS['audit']/'preflight.json')
    require(path.stat().st_size<=capacity.PHASES['audit'][1]*capacity.M and sha(path)==digest,
            'Changed LV07 preflight record')
    value = capacity.loads(path.read_bytes())
    require(value.get('kind')=='R03FreshOnGenerationV1' and value.get('phase')=='preflight' and
            value.get('phaseCompleted') is True and value.get('projection',{}).get('fits') is True and
            value.get('releaseSha256')==released['releaseSha256'] and value.get('workspaceSha256')==workspace_sha and
            value.get('repositories')==repositories and value.get('buildAccepted') is False and
            value.get('runtimeAcceptance') is False,'Wrong LV07 successful preflight')
    for key in ('capacityBefore','capacityAfter'):
        row=value[key]
        require(row.get('scope')==capacity.SCOPE and row.get('capBytes')==capacity.CAP and
                row.get('protectedRoots')==74 and row.get('newRootBytes')=={} and
                row.get('cleanupCreditBytes')==0 and row.get('executionAuthorized') is False,
                'Wrong LV07 preflight storage scope')
    if getattr(args,'accounting_release',False):
        import lv07_accounting as accounting
        require(released.get('kind')==accounting.KIND,'Wrong reconciled release kind')
        for key in ('capacityBefore','capacityAfter'):
            accounting.validate_summary(value[key])
        require(value['projection']==capacity.project(value['capacityBefore']) and
                capacity.project(value['capacityAfter'])['fits'],'Wrong reconciled preflight projection')
    return digest


def execute(args):
    require(args.phase in ('preflight','generate'),'Wrong LV07 phase')
    pool = release_trial.POOL
    root = pool/capacity.ROOTS['trial']
    require(args.trial==root,'Wrong LV07 trial')
    context = None
    verify = capacity.verify_release
    if getattr(args,'accounting_release',False):
        import lv07_accounting as accounting
        context = accounting.Context(args.demo,DEMO,git)
        verify = accounting.verify_release
        released,prior = context.release,context.prior
    else:
        released = verify(args.demo,DEMO,git)
        prior = capacity.prior_inventory(DEMO,git)
    def measure(present):
        if context is None:
            return capacity.physical_sample(pool,prior,present)
        return capacity.physical_sample(pool,prior,present,accounting=context)
    workspace_sha = sha(file(args.workspace))
    repositories = workspace(args,root)
    before = measure(() if args.phase=='preflight' else ('audit',))
    previous = predecessor(args,pool,released,workspace_sha,repositories)
    if args.phase=='preflight':
        projection = capacity.project(before)
        require(projection['fits'],'LV07 sequential generation projection blocked')
        result = dict(projection=projection)
    else:
        require(sys.platform=='darwin','Mac generation required')
        # The external owner holds the workspace lock, records a successful
        # preflight exit and creates only the named audit before this call.
        scope = (capacity.GenerationScope(pool,prior) if context is None else
                 capacity.GenerationScope(pool,prior,accounting=context))
        release_trial.trial(args.workspace,root,capacity.ROLE,focused=True,modifier=True,
                            fresh_on=scope)
        result = dict(inspection=inspect(root,repositories))
    exact(workspace(args,root),repositories,'Workspace pins changed')
    require(sha(file(args.workspace))==workspace_sha,'Workspace record changed')
    exact(verify(args.demo,DEMO,git),released,'LV07 release changed')
    exact(predecessor(args,pool,released,workspace_sha,repositories),previous,'LV07 preflight changed')
    if args.phase=='preflight':
        after = measure(())
        require(capacity.project(after)['fits'],'LV07 closing preflight projection blocked')
    else:
        after = scope.finish(root)
        result['storage'] = scope.report()
    return dict(result,kind='R03FreshOnGenerationV1',phase=args.phase,phaseCompleted=True,
                previousPhaseSha256=previous,
                releaseSha256=released['releaseSha256'],workspaceSha256=workspace_sha,
                repositories=repositories,capacityBefore=before,capacityAfter=after,
                buildAccepted=False,runtimeAcceptance=False)


def parse(argv):
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('phase',choices=('preflight','generate'))
    parser.add_argument('--demo',required=True)
    parser.add_argument('--workspace',type=Path,required=True)
    parser.add_argument('--trial',type=Path,required=True)
    parser.add_argument('--preflight-sha256')
    parser.add_argument('--accounting-release',action='store_true',
                        help='Use the separately reviewed fixed LV07-R02 release only')
    return parser.parse_args(argv)


if __name__=='__main__':
    print(json.dumps(execute(parse(sys.argv[1:])),sort_keys=True,indent=2))
