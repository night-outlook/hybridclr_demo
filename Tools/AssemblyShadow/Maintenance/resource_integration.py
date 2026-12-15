"""Local production entry verification against bound ON and OFF inputs. No app launch."""
import json
import os
import shutil
import subprocess as sp
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import resource_native_on as on
import resource_off_replay as derived
import resource_native_replay as signed
import resource_structural as stage
import resource_native_off as off
from resource_native_on import base_identity, history, validate, volume
import resource_fixture_admission as base
from resource_fixture_admission import (
    MOUNT, LV, PI, ROLE, LOCK, OWNER, UNITY, PROFILE, BOOT, COORD, VARIANT_POOL, RECEIPT,
    GIB, LOGS, MIB, require, measure, plan, git, DEMO, PACKAGE, inputs, BUILTIN_PIN,
    verify_owner, digest, read, parse, identity, sha, PINS, hdi, fixture, migration,
    relevant, processes, census, quiet, settle_handles, npm_manifest, npm_check, seed_delta)

TASK = '42f4014e-5495-4c7a-8eb4-41c6c5967a06'
ROOT = VARIANT_POOL/TASK
LOG = COORD/'maintenance'/('native-'+TASK)
PRIOR_OUTER = Path('/private/tmp/piaa64399c3d')
PRIOR_IMAGE = VARIANT_POOL/'aa64399c-3d8e-420d-86bd-f3fdc87f111e'/'overlay.sparseimage'
PRIOR_LOG = COORD/'maintenance/native-aa64399c-3d8e-420d-86bd-f3fdc87f111e'/'receipt.jsonl'
OUTER = Path('/private/tmp/pi42f4014e54')
IMAGE = ROOT/'overlay.sparseimage'
SHADOW = OUTER/'generation.shadow'
SIZE = 1024*MIB
LIMIT = 1152*MIB
RAW = 39404302336
ROSTER = '098c6f8cb84a2858b2d6de829b5cd1e0c6a5432dde84aa95bd0999bb47c42558'
SOURCE = '535d3229b2057bbd91119d2e57fab8a0587e54ac'
ORIGINAL = '86dc0da0c9f4765c8cd7e7261625dc223be70274587dc4c9d395d21a9de7b64e'
JOURNAL = '37efafea0b967e630fabbbec1ed6cba85926f4e6b4b18e546c52a010d4c0e8e0'


def capacity(s, entry, starting=True):
    prior = s.rows.copy()
    require((TASK not in prior) == entry, 'root presence')
    used = prior.pop(TASK, 0)
    require(len(prior) == 105 and sum(prior.values()) == RAW and
            sha(json.dumps(prior, sort_keys=True, separators=(',', ':')).encode()) == ROSTER,
            'protected allocation drift')
    require(s.whole == RAW+used and 0 <= used <= LIMIT and s.logs <= LOGS, 'allocation drift')
    charged = RAW+signed.cold.HELD
    require(charged+LIMIT <= 38*GIB and
            charged+used+(256 if starting else 0)*MIB <= 38*GIB,
            'reserve')
    floor = (61 if entry else 60)*GIB+LOGS if starting else 51*GIB+LOGS+LIMIT-used
    require(s.free >= floor, 'free space')
    return dict(used=used, free=s.free, charged=charged+used, reserved=charged+LIMIT, logs=s.logs,
                ordinary=plan(s.free, 10*GIB, RAW, LIMIT)[1])


GC_LIB=UNITY.parents[1]/'Frameworks/MonoBleedingEdge/MonoEmbedRuntime/osx/libmonobdwgc-2.0.dylib'
GC_PIN='bd3a8dc74603ed392056d6ca79a0c6699d38573580712f20bd1764cba5511038'


def collection_options():
    require(GC_LIB.resolve(strict=True)==GC_LIB and digest(GC_LIB)==GC_PIN,'collector drift')
    return dict(GC_FREE_SPACE_DIVISOR='12',GC_FORCE_UNMAP_ON_GCOLLECT='1',GC_PRINT_STATS='1')


def authorize():
    require(sys.flags.no_site and sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.optimize
            and os.environ.get('CODEX_THREAD_ID') == LV, 'wrong operator or Python mode')
    q = parse(COORD/'QUEUE'/(TASK+'.json'))
    workspace = parse(COORD/'WORKSPACE.json')
    collection_options()
    require(inputs() == BUILTIN_PIN, 'built-in or compiler drift')
    require(q['taskId'] == TASK and q['recipientSession'] == LV and q['senderSession'] == PI
            and q['to'] == ROLE and q['workspace'] == workspace
            and parse(COORD/'STATE.json')['activeTasks'] == {ROLE:TASK}
            and parse(COORD/'LOCKS'/TASK/'status.json')['status'] == 'RUNNING', 'assignment')
    require(workspace['repositories']['hybridclr_demo']['path'] == str(DEMO)
            and workspace['repositories']['hybridclr_unity']['path'] == str(PACKAGE)
            and DEMO == VARIANT_POOL.parent/'assembly_shadow_h1r/hybridclr_demo', 'workspace')
    require(q['nativeRelease'] == dict(task=TASK, operator=LV, capGiB=38, imageMiB=1024,
            peakMiB=10240, growthMiB=1152, logsMiB=8, scope='gc-production-integration',
            source=workspace['repositories']['hybridclr_demo']['sha'], runner=digest(Path(__file__))),
            'release mismatch')
    review = COORD/'RESULTS'/(q['reviewId']+'.json')
    r = parse(review)
    require(sha(read(review)) == q['reviewDigest'] and r['role'] == 'INDEPENDENT_REVIEW'
            and r['proposedTask']==TASK and r['operator']==LV and r['runnerSha256']==digest(Path(__file__))
            and r['status'] == 'COMPLETED' and r['actualSHA'] ==
            {k:v['sha'] for k,v in workspace['repositories'].items()} and r['nativeReleaseReady'] is True,
            'review')
    for name in ('resource_integration.py','resource_structural.py','resource_native_off.py','resource_native_on.py','resource_fixture_admission.py','resource_fixture_inputs.py','resource_editor_admission.py','resource_editor_inventory.py','resource_capacity.py',
                 'resource_supervisor.py','resource_editor_evidence.py','resource_bee_probe.py','space_policy.py'):
        path = Path(__file__).with_name(name)
        require(read(path) == git(DEMO,'show','HEAD:'+str(path.relative_to(DEMO))), 'source drift')
    require(sha(read(RECEIPT)) == '2b3518ba3b8e8e72b00c129536cb74a8adb6d35840a132f26bac19e1a98dd25d',
            'registry receipt')
    require(all(digest(Path(p)) == v for p,v in PINS.items()) and digest(UNITY) ==
            '35721b35221875b2d170160f7fdd661afff7458b3386f029124f30e1ba2b862c', 'tool drift')
    require(sha(read(COORD/'WORKSPACE.json')) == q['workspaceSha256'], 'workspace pin')
    require(not os.path.lexists(COORD/'RESULTS'/(TASK+'.json')), 'already returned')
    for module in list(sys.modules.values()):
        file = getattr(module,'__file__',None)
        if file and Path(file).is_absolute() and Path(file).resolve().is_relative_to(DEMO):
            f=Path(file).resolve()
            require('R03IR' not in f.parts and read(f)==git(DEMO,'show','HEAD:'+str(f.relative_to(DEMO))),
                    'import drift')
    return sha(read(COORD/'QUEUE'/(TASK+'.json')))


RUN=stage.RUN
MANIFEST=stage.MANIFEST


def originals():
    require(not prior_devices() and PRIOR_IMAGE.resolve(strict=True)==PRIOR_IMAGE and
            PRIOR_IMAGE.stat().st_nlink==1 and
            digest(PRIOR_IMAGE)=='5b2c23a4c55a1d5baf669b0e49d1637bf9ff47bdb407140ec7fc942336131ed2' and
            digest(PRIOR_LOG)=='aa3bd04e45049a3a3f0e08a2da7eefaa349daf112a18d44b7196910035a71471',
            'paired input custody')
    stage.originals()
    require(not stage.devices() and not stage.run_devices() and not off.devices()
            and stage.IMAGE.resolve(strict=True)==stage.IMAGE and stage.IMAGE.stat().st_nlink==1 and
            digest(stage.IMAGE)=='90b07734b432605f4659fe232472ee1d64382d5803e519cd678ea3640cbcc265' and
            digest(stage.LOG/'receipt.jsonl')=='562b33a8bf63422a185cb904e9c95bf1c6c300277b17eb59b926760ba7428671',
            'structural custody')


def graph(batch,project,receipt_folder):
    cfg=batch.resource_config
    a=fixture.authority
    installed=a._verify_installation(batch,cfg,project,fixture.fixture.source_pins(batch,project))
    check=SimpleNamespace(**vars(batch))
    check.root=receipt_folder
    on_header=Path(cfg['receiptRoot'])/'player-on.json'
    require(digest(on_header)=='2e05bef95ba7b7ddb66b986f4e91a475084b9f407333385ce5a797a6ea036cdd','ON header')
    on_path=Path(parse(on_header)['playerReceipt'])
    off_path=OFF_SNAPSHOT/'m07-player-build.json'
    require(digest(on_path)=='8007ebe0869bba3a3873b56270002ed38965e959280096dea92a2fe0d320b59c'
            and digest(off_path)=='814cfea9bf3954bd72e366a7ab232e2de538d49ec813c86cc99a55a4f981815f','snapshots')
    check.resource_manifest=RUN/'m07-fixtures.json'
    check.resource_on=on_path
    check.resource_off=off_path
    check.resource_context=a._verify_graph(check,cfg,check.resource_manifest,on_path,off_path,
                                          RUN/'m07-editor-replay.json',installed)
    return check


def check_integration(batch,project):
    from resource_pipeline import policy_domains,regular,loads,sha,verify_sources
    path = Path(batch.resource_config['receiptRoot']) / 'integration.json'
    value = loads(regular(path).read_text())
    require(value['kind'] == 'R03ProductionEntryIntegration' and value['schemaVersion'] == 1 and
            all(value[k] is False for k in ('runtimeProofExecuted', 'expansionAuthorized', 'R03Accepted', 'H2Passed')), 'Qualification/generation evidence is not runtime authorization')
    require([row['patchId'] for row in value['patches']] == ['P01', 'P02', 'P03', 'P04', 'P05'], 'All original complete-target fixtures')
    require(value['returnChangedRoots'] == [] and value['returnClosure'] == [], 'Complete restored target compared with installation baseline')
    domains = regular(value['policyDomainsPath'])
    require(sha(domains) == value['policyDomainsSha256'], 'Live policy-domain report binding')
    policy_check = policy_domains.verify_live(domains, project, batch.resource_config['receiptRoot'],
        batch.resource_context['context']['on']['snapshot']['snapshotHash'])
    manifest=loads(regular(RUN/'m07-fixtures.json').read_text())
    require(value['baselineManifest']==manifest['baselineManifestPath'] and
            sha(regular(value['baselineManifest']))==value['baselineManifestSha256']==MANIFEST,'integration source')
    for row in value['patches']:
        expected,=[f for f in manifest['fixtures'] if f['patchId']==row['patchId']]
        require(all(row[k]==expected[k] for k in ('patchManifest','patchManifestSha256','compileSnapshot')),
                'integration graph mismatch')
        require(Path(row['eligibilityPath'])==path.parent/'integration'/row['patchId']/'eligibility.json',
                'eligibility path')
        require(row['expansionAuthorized'] is False, 'No eligibility permission')
        for field, hash_field in (('patchManifest', 'patchManifestSha256'), ('eligibilityPath', 'eligibilitySha256')):
            source = regular(row[field]); require(source.is_relative_to(project) and sha(source) == row[hash_field], 'Production entry evidence binding')
        report = loads(Path(row['eligibilityPath']).read_text())
        require(report['kind'] == 'R03PureInterpreterEligibilityV1' and
                all(report[k] is False for k in ('expansionAuthorized', 'runtimeProofExecuted', 'qualificationApproved')),
                'Static qualification must remain explicitly non-authorizing')
        require(report['closure'] == row['closure'] and report['targetLoadOrder'] == row['loadOrder'], 'Qualification and production graph agreement')
    return {'path': str(path), 'sha256': sha(path), 'patches': 5,
            'returnToBaselineRoots': 0, 'policyDomains': policy_check, 'qualificationGate': 'PendingIndependentReviewAndOwnerApproval',
            'sourceVerification': verify_sources(project, batch.resource_config, configured=True)}


def guarded_write(state,action,*args):
    with state.gate:
        barrier(state)
        verify_owner(state.job)
        barrier(state)
        return action(*args)


def players(on_path):
    require(on_path.parent.parent==RUN.parent and on_path.parent.name.startswith('M07PlayerInputs-')
            and on_path.name=='m07-player-build.json','ON capture path')
    return {str(root):signed.actions.inventory(root) for root in
            (on_path.parent,OFF_SNAPSHOT,OFF_APP,OFF_APP.with_name(OFF_APP.name.replace('-NativeOff.app','.app')))}


def match_players(on_path,before):
    require(players(on_path)==before,'staged Player input changed')


def graph_snapshot(check):
    ctx=check.resource_context
    inputs=ctx['runner'].collect_inputs(check.resource_manifest,RUN/'m07-editor-replay.json',
                                        (check.resource_on,check.resource_off))
    inputs.update({PROJECT/'.r03-completion-project',PROJECT/fixture.authority.original.PINS})
    require(inputs==ctx['inventory'],'graph path drift')
    for mode,path in (('on',check.resource_on),('off',check.resource_off)):
        build=ctx['context'][mode]
        require(build['path']==path and build['root']==path.parent and
                build['player']['inputSnapshot']==str(path.parent),'snapshot root drift')
        ctx['runner'].collect_tree(inputs,path.parent)
    return {str(f):digest(fixture.fixture.regular(f)) for f in sorted(inputs)}


def transaction(state,project,batch,events):
    cfg=batch.resource_config
    receipts=Path(cfg['receiptRoot'])
    require(cfg['runPath']==str(RUN) and cfg['projectPath']==str(project)
            and cfg['owningDemoCommit']==SOURCE and cfg['files']==fixture.fixture.source_catalog(DEMO)
            and receipts==RUN.parent/'R03CompletionArtifacts' and
            batch.pins=={k:SOURCE if k=='hybridclr_demo' else v['sha']
                         for k,v in parse(COORD/'WORKSPACE.json')['repositories'].items()},'lineage')
    require(all(k.startswith((b'Docs/AssemblyShadow/Plan/',b'Tools/AssemblyShadow/Maintenance/'))
            for k in git(DEMO,'diff','--name-only','-z',SOURCE,'HEAD').split(b'\\0')[:-1]),'source delta')
    require(not os.path.lexists(receipts/'integration.json'),'occupied integration')
    for phase in stage.PHASES:
        fixture.after(batch,project,phase)
        stage.verify_receipt(cfg,phase)
    header=parse(receipts/'player-on.json')
    require(digest(receipts/'player-on.json')=='2e05bef95ba7b7ddb66b986f4e91a475084b9f407333385ce5a797a6ea036cdd' and
            header['baselineManifestSha256']==MANIFEST and
            digest(project/header['baselineManifest'])==MANIFEST and
            digest(Path(header['playerReceipt']))==header['playerReceiptSha256']==
            '8007ebe0869bba3a3873b56270002ed38965e959280096dea92a2fe0d320b59c','ON receipts')
    proof=parse(RECEIPT)
    names=fixture.profile(proof)[0]['dependencies']
    rows={k:v for k,v in npm_manifest(proof).items() if k.split('/')[1] in names}
    require(len(rows)==18,'seed')
    npm_before=npm_check(MOUNT/'upm/npm',rows)
    frozen,=[r for r in events if r['event']=='bundles']
    def verify():
        barrier(state)
        fixture.local_inputs(batch,project,True,origin=SOURCE)
        record=fixture.verify_resolution(project,proof)
        require([r['record'] for r in events if r['event']=='resolution']==[record]*6,'package census')
        fixture.authority._verify_installation(batch,cfg,project,fixture.fixture.source_pins(batch,project))
        require(fixture.verify_bundles(batch,project)=={k:v for k,v in frozen.items()
                if k not in ('event','timestamp')},'resource drift')
        seed_delta(npm_before,npm_check(MOUNT/'upm/npm',rows))
        barrier(state)
    verify()
    settings=fixture.fixture.regular(project/'ProjectSettings/ProjectSettings.asset')
    original=digest(settings)
    require(original==digest(RUN/'p05-project-settings.original')==
            '2ff53cd79e303df0aadaf95aeb436938d55281246b63ade13464775b66504c26','settings drift')
    barrier(state)
    verify_owner(state.job)
    barrier(state)
    on_path=Path(header['playerReceipt'])
    packages=players(on_path)
    pin_file=OUTER/'staged-inputs.json'
    with guarded_write(state,pin_file.open,'x') as stream:
        json.dump(packages,stream,sort_keys=True)
    pin=digest(pin_file)
    state.log('staged-inputs',sha256=pin,counts=[len(tree) for tree in packages.values()])
    barrier(state)
    check=graph(batch,project,OUTER)
    barrier(state)
    before=graph_snapshot(check)
    inventory=OUTER/'graph-files.json'
    with guarded_write(state,inventory.open,'x') as stream:
        json.dump(before,stream,sort_keys=True)
    inventory_pin=digest(inventory)
    require(inventory_pin=='f646208c1b2de7c0b54a664123c524b523d198923e0a37cc33af07a9021be949' and
            pin=='ab363c46dada5d29cc743ac65fee993aca8dff9d51282a9e414964cf84e2acee','prior pairing')
    state.log('graph',inputs=len(before),pin=inventory_pin,
              codec=digest(OUTER/'native-codec-source-verification.json'))
    match_players(on_path,packages)
    launch(project,state,state.log,batch,'integration')
    barrier(state)
    result=check_integration(check,project)
    require(digest(settings)==original and graph_snapshot(check)==before and digest(inventory)==inventory_pin,'integration input drift')
    verify()
    match_players(on_path,packages)
    require(digest(pin_file)==pin and signed.actions.inventory(PRIOR_OUTER/'snapshot')==
            packages[str(OFF_SNAPSHOT)],'inventory changed')
    state.log('verified',phase='integration',receipt=result['sha256'],policy=result['policyDomains'],
              patches=result['patches'],returnRoots=result['returnToBaselineRoots'])


def live_floor(allocated,initial=None):
    require(0 <= allocated <= SIZE+8*MIB, 'unbounded backing')
    if initial is None:
        return 60*GIB+LOGS
    require(initial>=61*GIB+LOGS,'missing admission')
    # Once the sole Editor is running, the observed host decline includes
    # transient VM use. Keep the entire unspent image, journal and 1 GiB
    # for settlement above the 50 GiB floor, and limit all decline to 10 GiB.
    return max(initial-10*GIB,51*GIB+LOGS+LIMIT-allocated)


def devices():
    return [d for d in base.plistlib.loads(hdi('info','-plist'))['images'] if d.get('image-path')==str(IMAGE)]


def charge():
    st = IMAGE.lstat()
    require(IMAGE.is_file() and not IMAGE.is_symlink() and st.st_nlink == 1
            and st.st_size <= SIZE+8*MIB and st.st_blocks*512 <= SIZE+8*MIB, 'image limit')
    return st.st_dev, st.st_ino



def pressure(state):
    require(identity(VARIANT_POOL) == state.anchor and identity(ROOT) == state.root
            and ROOT.stat().st_dev == state.anchor[0], 'host identity')
    session=parse(COORD/'SESSION'/(ROLE+'.json'))
    require(session['sessionIdentifier']==LV and session['currentTaskId']==TASK
            and session['status']=='RUNNING' and digest(OWNER)==state.job.lock_sha256
            and digest(COORD/'QUEUE'/(TASK+'.json'))==state.binding
            and digest(COORD/'WORKSPACE.json')==state.job.workspace_sha256
            and parse(COORD/'LOCKS'/TASK/'status.json')['status']=='RUNNING'
            and parse(COORD/'STATE.json')['activeTasks']=={ROLE:TASK},'withdrawn')
    free = shutil.disk_usage(ROOT).free
    state.low = min(state.low,free)
    # Only an admitted Editor lifetime may use the peak allowance.
    allocated = 0
    if state.backing:
        require(charge()==state.backing,'backing changed')
        allocated = IMAGE.lstat().st_blocks*512
    floor=live_floor(allocated,state.initial if state.launched else None)
    if free<floor:
        state.pressure_samples.append([time.time(),free,allocated,floor])
        raise ValueError('host pressure')
    if state.launched and len(state.pressure_samples)<128 and (
            not state.pressure_samples or abs(free-state.pressure_samples[-1][1])>=256*MIB):
        state.pressure_samples.append([time.time(),free,allocated,floor])
    if state.backing:
        require(charge() == state.backing and list(ROOT.iterdir()) == [IMAGE], 'backing drift')
    require(base_identity()==state.origin,'origin')
    for layer in state.layers:
        require(identity(layer.path)==layer.key and layer.path.is_mount(),'layer identity')
        space=shutil.disk_usage(layer.path).free
        state.minima[str(layer.path)]=min(state.minima.get(str(layer.path),space),space)
        require(space>=64*MIB,'layer pressure')


def watch(state):
    while not state.stop.wait(.4):
        with state.gate:
            try:
                pressure(state)
            except BaseException as exc:
                state.problem = str(exc)[:512] or type(exc).__name__
                return


def barrier(state):
    with state.gate:
        require(not state.problem, state.problem)
        pressure(state)


def spawn(state,cmd,project,env,out):
    require(not any(map(relevant,processes().values())), 'conflicting writer')
    barrier(state)
    state.sockets = set(Path('/private/tmp').glob('ilpp.sock-*'))
    state.seen = {}
    require(not state.launched,'spent Editor')
    sample(state,False,True)
    with state.gate:
        verify_owner(state.job)
        require([x.path for x in state.layers]==STACK,'stack')
        for layer in state.layers:
            check_layer(layer)
        require(min(shutil.disk_usage(p).free for p in (OUTER,stage.OUTER,on.OUTER,ARTIFACTS))>=state.reserve and
                min(shutil.disk_usage(p).free for p in (MOUNT,RUN,BUILDS))>=128*MIB and
                IMAGE.lstat().st_blocks*512 <= LIMIT-state.reserve and
                shutil.disk_usage(ROOT).free >= 60*GIB+LOGS, 'launch budget')
        barrier(state)
        require(not any(map(relevant,processes().values())),'new worker')
        verify_owner(state.job)
        barrier(state)
        require(not state.launched,'spent Editor')
        state.child = sp.Popen(cmd, cwd=project, env=env, stdin=sp.DEVNULL, stdout=out,
                               stderr=sp.STDOUT,start_new_session=True)
        state.launched=True
        state.pid = state.child.pid
        return state.child


def launch(project, state, log, batch, phase):
    tmp = MOUNT/('tmp-'+phase)
    state.tmp=tmp
    with state.gate:
        barrier(state)
        tmp.mkdir()
        home = MOUNT/'home'
        home.mkdir(exist_ok=True)
    cmd = [sys.executable,'-I','-B','-S','-c',BOOT,'/usr/bin/sandbox-exec','-D','ROOT='+str(MOUNT),
           '-p',PROFILE,*map(str,guarded_write(state,fixture.command,batch,phase))]
    env = dict(GIT_OPTIONAL_LOCKS='0', GIT_NO_LAZY_FETCH='1', GIT_CONFIG_NOSYSTEM='1',
               GIT_CONFIG_GLOBAL='/dev/null', PATH='/usr/bin:/bin:/usr/sbin:/sbin', HOME=str(home), TMPDIR=str(tmp),
               UPM_CACHE_ROOT=str(MOUNT/'upm'), UPM_NPM_CACHE_PATH=str(MOUNT/'upm/npm'),
               UPM_CACHE_PATH=str(MOUNT/'upm/packages'), LC_ALL='C', USER=os.environ['USER'])
    env['CFFIXED_USER_HOME']=str(home)
    env.update(collection_options())
    log('command', argv=cmd, env=env,collector=GC_PIN)
    start = time.monotonic()
    with guarded_write(state,(MOUNT/(phase+'.console.log')).open,'xb') as out:
        p = spawn(state,cmd,project,env,out)
        log('launched',pid=p.pid)
        while p.poll() is None:
            barrier(state)
            census(state)
            barrier(state)
            require(time.monotonic()-start < 5400, 'Editor timeout')
            time.sleep(.5)
    quiet(state,log)
    log('returned',status=p.returncode,elapsed=time.monotonic()-start)
    require(p.returncode == 0, 'Editor failed')


def sample(state, entry, starting):
    s = measure(VARIANT_POOL,state.binding,LOG,gc_integration=True)
    state.log('inventory', entry=entry, starting=starting, **vars(s))
    require(s.device == state.anchor[0], 'device changed')
    state.log('capacity',**capacity(s,entry,starting))
    if entry and starting:
        state.initial=s.free
    elif state.launched:
        require(s.free>=state.initial-10*GIB,'peak exceeded')
    verify_owner(state.job)
    require(authorize() == state.binding, 'release drift')


def setup_hdi(state,*args):
    # Serialize launch with published stops. Continue monitoring while hdiutil runs.
    with state.gate:
        barrier(state)
        proc=sp.Popen(['/usr/bin/hdiutil',*args],stdin=sp.DEVNULL,stdout=sp.PIPE)
    with proc:
        try:
            proc.communicate(timeout=90)
        except BaseException:
            proc.kill()
            proc.communicate()
            raise
        require(proc.returncode==0,'disk setup failed')


def inspect_layer(layer):
    records=layer.records()
    require(len(records)==1 and (records[0].get('shadow-path') or None)==
            (str(layer.shadow) if layer.shadow else None),'overlay binding')
    if layer.shadow:
        p=layer.shadow
        require(p.resolve(strict=True)==p and p.is_file() and p.stat().st_nlink==1 and
                p.stat().st_dev==p.parent.stat().st_dev,'shadow backing')
    require(bool(os.statvfs(layer.path).f_flag & os.ST_RDONLY)==layer.readonly,'volume mode')
    return volume(layer.path,records,layer.size)


def check_layer(layer):
    require(layer.key==identity(layer.path) and inspect_layer(layer)==layer.dev,'layer drift')


def attach(state,image,path,records,size,shadow=None,readonly=False):
    require(not records() and not path.is_mount() and path.resolve(strict=True)==path
            and not any(path.iterdir()),'occupied mount')
    args=(['-readonly'] if readonly else [])+(['-shadow',str(shadow)] if shadow else [])
    setup_hdi(state,'attach','-nobrowse','-noautoopen','-mountpoint',str(path),*args,'-plist',str(image))
    layer=SimpleNamespace(path=path,records=records,size=size,shadow=shadow,readonly=readonly,key=identity(path))
    layer.dev=inspect_layer(layer)
    with state.gate:
        require(all(x.key[0]!=layer.key[0] for x in state.layers),'duplicate volume')
        state.layers.append(layer)
        state.log('mount',path=str(path),device=layer.dev,volume=layer.key,readonly=readonly)
        barrier(state)


PROJECT=MOUNT/'projects/resource-complete'
BUILDS=PROJECT/'Builds'
ARTIFACTS=RUN.parent/'R03CompletionArtifacts'
OFF_SNAPSHOT=RUN.parent/'M07PlayerInputs-4369d49eb2724d528273464666b4ade6'
OFF_APP=BUILDS/'AssemblyShadow/M07/M07-Baseline-R03Completion-535d3229b205-NativeOff.app'
BUILD_IMAGE=PRIOR_OUTER/'builds.sparseimage'
REPORT_IMAGE=OUTER/'reports.sparseimage'
STACK=[OUTER,PRIOR_OUTER,stage.OUTER,on.OUTER,MOUNT,on.BASELINES,RUN,BUILDS,ARTIFACTS]


def records_for(image):
    return [d for d in base.plistlib.loads(hdi('info','-plist'))['images'] if d.get('image-path')==str(image)]


def prior_devices():
    return records_for(PRIOR_IMAGE)


def builds():
    return records_for(BUILD_IMAGE)


def reports():
    return records_for(REPORT_IMAGE)


def copy_exact(state,src,dst):
    require(not os.path.lexists(dst) and dst.parent.resolve(strict=True)==dst.parent,'copy destination')
    before=signed.actions.inventory(src)
    def entry(source,target,mode):
        if source.is_dir():
            target.mkdir(mode=0o700)
        else:
            with source.open('rb') as inp,target.open('xb') as out:
                shutil.copyfileobj(inp,out)
            target.chmod(mode)
    for name,row in before.items():
        with state.gate:
            barrier(state)
            entry(src/name,dst/name,row[2])
    for name,row in reversed(list(before.items())):
        if row[1]=='directory':
            with state.gate:
                barrier(state)
                (dst/name).chmod(row[2])
    require(before==signed.actions.inventory(dst)==signed.actions.inventory(src),'copy mismatch')
    pin=signed.actions.tree(before)
    state.log('copy',source=str(src),target=str(dst),count=len(before),pin=pin)
    return pin


def release_top(state):
    layer=state.layers[-1]
    check_layer(layer)
    if layer.path==MOUNT and getattr(state,'tmp',None):
        settle_handles(state.log,state.tmp)
    with state.gate:
        state.layers.pop()
    hdi('detach',layer.dev)
    require(not layer.records() and not layer.path.is_mount(),'layer detach')
    state.log('unmount',path=str(layer.path),device=layer.dev)
    if layer.path in (MOUNT,PRIOR_OUTER,on.OUTER,stage.OUTER,OUTER):
        layer.path.rmdir()
    files={ARTIFACTS:REPORT_IMAGE,stage.OUTER:SHADOW}
    if layer.path in files:
        file=files[layer.path]
        state.log('nested',name=file.name,length=file.stat().st_size,sha256=digest(file))


def relocate(state,path,target,image,size,records):
    require(not os.path.lexists(target) and not os.path.lexists(image),'existing copy')
    setup_hdi(state,'create','-size',str(size//MIB)+'m','-layout','GPTSPUD','-fs','HFS+',
              '-volname','R03'+target.name,'-type','SPARSE',str(image))
    guarded_write(state,path.rename,target)
    guarded_write(state,path.mkdir,0o700)
    attach(state,image,path,records,size)
    for child in target.iterdir():
        if child.is_dir():
            copy_exact(state,child,path/child.name)
        else:
            source=fixture.fixture.regular(child)
            guarded_write(state,shutil.copy,source,path/child.name)
            require(digest(source)==digest(path/child.name),'receipt copy')


def attach_pair(state):
    attach(state,IMAGE,OUTER,devices,SIZE)
    attach(state,PRIOR_IMAGE,PRIOR_OUTER,prior_devices,2560*MIB,readonly=True)
    require(digest(BUILD_IMAGE)=='64b5edc21827936dab1a14690c380bb34f18e3558921307ec8a59db49c54e342' and
            signed.actions.tree(signed.actions.inventory(PRIOR_OUTER/'snapshot'))==
            'a612d92ae47a8846be53d7154605e38a70523051a51e49a28934cce31ec2962c','frozen inputs')
    require(not os.path.lexists(SHADOW),'occupied shadow')
    attach(state,stage.IMAGE,stage.OUTER,stage.devices,stage.SIZE,SHADOW)
    require(digest(stage.SHADOW)=='c923ab98bbc50ef1a897de360b36cc3e0853eda6df16fddcb4a9fcf1d427f9a7' and
            digest(stage.OUTPUT)=='7c829fdd46be7fae9844cb657d50fb2187313a139ea8d22c515e7d90b4e23318','stage inputs')
    attach(state,on.IMAGE,on.OUTER,on.devices,on.SIZE,stage.SHADOW)
    attach(state,base.IMAGE,MOUNT,base.devices,base.SIZE,on.SHADOW)
    attach(state,on.OUTPUT,on.BASELINES,on.output_devices,on.OUTPUT_SIZE,readonly=True)
    attach(state,stage.OUTPUT,RUN,stage.run_devices,stage.RUN_SIZE,readonly=True)
    require(shutil.disk_usage(MOUNT).free>=192*MIB,'project pressure')
    guarded_write(state,BUILDS.rename,MOUNT/'saved-builds')
    guarded_write(state,BUILDS.mkdir,0o700)
    attach(state,BUILD_IMAGE,BUILDS,builds,1024*MIB,readonly=True)
    relocate(state,ARTIFACTS,MOUNT/'saved-reports',REPORT_IMAGE,640*MIB,reports)
    copy_exact(state,PRIOR_OUTER/'snapshot',OFF_SNAPSHOT)
    require(signed.actions.tree(signed.actions.inventory(OFF_APP))==
            '5b4139bdb129e9c9e65a2d820cdb849fea6cc378151fb7edce339c0dce716db2','OFF inventory')
    require(signed.actions.tree(signed.actions.inventory(BUILDS/'AssemblyShadow/M07/M07-Baseline-R03Completion-535d3229b205.app'))
            =='cb532c41c3fac9a1ef6c4e9bd073703cf8b7562934e321c7b3c0943d96550fe0','ON inventory')


def execute(state):
    log = state.log
    require(not os.path.lexists(ROOT) and not os.path.lexists(MOUNT), 'occupied location')
    require(all(not os.path.lexists(p) for p in (PRIOR_OUTER,stage.OUTER,on.OUTER,OUTER)) and not base.devices() and not devices(),'occupied overlay')
    originals()
    state.origin=base_identity()
    events=history()
    sample(state,True,True)
    ROOT.mkdir(mode=0o700)
    state.root = identity(ROOT)
    barrier(state)
    monitor = threading.Thread(target=watch,args=(state,),daemon=True)
    monitor.start()
    state.monitor = monitor
    log('creation-start', free=state.low)
    setup_hdi(state,'create','-size','1024m','-layout','GPTSPUD','-fs','HFS+','-volname','R03I42f4',
        '-type','SPARSE',str(IMAGE))
    state.backing=charge()
    with state.gate:
        barrier(state)
        OUTER.mkdir(mode=0o700)
        barrier(state)
        PRIOR_OUTER.mkdir(mode=0o700)
        barrier(state)
        stage.OUTER.mkdir(mode=0o700)
        barrier(state)
        on.OUTER.mkdir(mode=0o700)
        barrier(state)
        MOUNT.mkdir(mode=0o700)
    time.sleep(2)
    attach_pair(state)
    project=MOUNT/'projects/resource-complete'
    cfg=parse(MOUNT/'resource-project.json')
    batch=SimpleNamespace(root=MOUNT,workspace=DEMO.parent,pins=cfg['repositories'],unity=str(UNITY),
                          resource_config=cfg)
    state.reserve=256*MIB
    log('verified-inputs',source=SOURCE,baseDigest=ORIGINAL)
    transaction(state,project,batch,events)
    barrier(state)


def detach(state):
    if state.child is not None:
        quiet(state,state.log)
    while state.layers:
        release_top(state)
    require(not any(f() for f in (devices,on.devices,base.devices,on.output_devices,stage.devices,
                                  stage.run_devices,prior_devices,builds,reports)),'unresolved mounts')
    require(base_identity()==state.origin and digest(base.IMAGE)==ORIGINAL,'base changed')
    originals()
    state.log('detached',original=ORIGINAL)


def final_image(state):
    st = IMAGE.lstat()
    state.log('image-stat', dev=st.st_dev, inode=st.st_ino, length=st.st_size,
              allocation=st.st_blocks*512, devices=devices())
    require(not devices() and not MOUNT.is_mount() and state.child is None
            and identity(ROOT) == state.root and charge() == state.backing
            and list(ROOT.iterdir()) == [IMAGE], 'final image unresolved')
    state.log('image', sha256=digest(IMAGE))


def settle(state):
    issues = []
    def check(name,fn):
        try:
            fn()
        except BaseException as exc:
            issues.append((name,type(exc).__name__,str(exc)[:512]))
            try:
                state.log('unknown', issue=issues[-1])
            except BaseException:
                pass
    if state.root:
        check('detach',lambda:detach(state))
    state.stop.set()
    if state.monitor:
        state.monitor.join()
    if state.root:
        check('image',lambda:final_image(state))
    check('accounting',lambda:sample(state,not state.root,False))
    check('monitor',lambda:require(not state.problem,state.problem))
    state.log('terminal', issues=issues, freeMinimum=state.low, layerMinima=state.minima,hostSamples=state.pressure_samples)
    require(not issues, 'hold workspace for reconciliation '+str(issues)[:1000])


def run(state):
    try:
        execute(state)
    except BaseException as exc:
        try:
            state.log('failure', kind=type(exc).__name__, message=str(exc)[:2048])
        finally:
            try:
                settle(state)
            except BaseException as secondary:
                print('Unresolved settlement',repr(secondary),file=sys.stderr)
        raise
    settle(state)


def main():
    binding = authorize()
    LOG.mkdir(mode=0o700)
    path = LOG/'receipt.jsonl'
    with path.open('xb') as stream:
        def log(event, **values):
            row = json.dumps(dict(event=event, timestamp=time.time(), **values)).encode()+b'\n'
            require(stream.tell()+len(row) <= (2*MIB if event in
                    ('failure','unknown','image-stat','image','inventory','terminal','closed') else MIB),
                    'log limit')
            stream.write(row)
            stream.flush()
            os.fsync(stream.fileno())
        try:
            stream.write(b' '* (2*MIB))
            stream.seek(0)
            log('spent',task=TASK,assignment=binding,executionScope='gc-production-integration')
            LOCK.mkdir()
            owner = dict(role=ROLE, sessionIdentifier=LV, task=TASK, pid=os.getpid(), time=time.time())
            with OWNER.open('x') as f:
                json.dump(owner,f)
            job = SimpleNamespace(task=TASK, operator=LV, lock_sha256=sha(read(OWNER)),
                                  workspace_sha256=sha(read(COORD/'WORKSPACE.json')))
            state = SimpleNamespace(binding=binding, job=job, log=log, root=None, backing=None,
                layers=[], minima={}, launched=False, initial=None, pressure_samples=[],
                child=None, monitor=None, stop=threading.Event(),
                anchor=identity(VARIANT_POOL), low=shutil.disk_usage(VARIANT_POOL).free,
                problem=None, gate=threading.RLock())
            run(state)
            verify_owner(job)
            log('closed',runtimeAcceptance=False,H2Passed=False)
            stream.truncate()
            os.fsync(stream.fileno())
        except BaseException as exc:
            try:
                log('failure',kind=type(exc).__name__,message=str(exc)[:2048],
                    disposition='no retry, retain any owned lock for PI reconciliation')
            except BaseException:
                pass
            raise
    verify_owner(job)
    LOCK.rename(LOG/'owner')


if __name__ == '__main__':
    main()
