"""Build diagnostic evidence from an isolated copy of a settled install."""
import json
from pathlib import Path
import re
import subprocess as sp
import sys
from uuid import uuid4, UUID
import os
from ..storage_guard import POOL, LOCK, prepare, supervise
from .captured import read, HERE, require
from .install_live15 import publish
from .install_budget15 import seed
from .import_checkpoint15 import readback, ARGS, NATIVE, members
from .stage15 import digest, write_tree, stage
from .preflight15 import UNITY, encode


def off_load(project):
    sys.path[:0]=[str(HERE.parents[1]/'R03'),str(HERE.parents[1]/'R03IR')]
    import modifier_ordinary as m
    original,_,body=m._player(False)
    path=project/'Assets/R03Player.cs'
    require(read(path)==original,'ordinary source')
    cs=body.decode()
    marker='        private static bool started;'
    cs=cs.replace(marker,'''        private static int canaryCount;
        [UnityEngine.Scripting.Preserve]
        private static void OffCanary() { ++canaryCount; }
'''+marker)
    marker='                if (request.noPatch)'
    require(cs.count(marker)==1,'OFF branch')
    path.write_text(cs.replace(marker,'''                AssemblyShadowState disabled;
                if (AssemblyShadowRuntime.GetState(out disabled) != AssemblyShadowErrorCode.FeatureDisabled ||
                    disabled != AssemblyShadowState.Disabled || canaryCount != 0)
                    throw new InvalidOperationException("Expected disabled state");
                var off = typeof(R03Player).GetMethod("OffCanary", BindingFlags.NonPublic | BindingFlags.Static);
                off.Invoke(null, null);
                int before = canaryCount;
                off.Invoke(null, null);
                if (before != 1 || canaryCount != 2) throw new InvalidOperationException("OFF canary");
                UnityEngine.Debug.Log("[OffCanary] " + request.runId + " disabled " + before + " " + canaryCount);
'''+marker))


def control(project, capsule, role):
    from .captured import BASE
    assets = project/'Assets'
    keep = {'R03Player.cs'}
    if role in ('terminal-debug','boundary-base'):
        keep.update(('R03TerminalPlayer.cs','R03EngineFrameDispatcher.cs'))
    for p in assets.glob('*.cs'):
        if p.name not in keep:
            require(read(p)==read(capsule/'Assets'/p.name), 'unexpected source')
            p.unlink()
            p.with_suffix('.cs.meta').unlink()
    probe = read(BASE/'AssemblyShadowR03Probe.cpp')
    on = role not in ('candidate-off','off-load')
    if role=='off-load':
        off_load(project)
    cpp = 'Debug' if role in ('candidate-debug','terminal-debug') else 'Release'
    args = ARGS if on else ARGS.replace('SHADOW=1','SHADOW=0').replace('PROBE=1','PROBE=0')
    ordinary = role == 'ordinary-release'
    if ordinary:
        args = args.replace('PROBE=1','PROBE=0')
    if role == 'reference-release':
        from .reference15 import stage_reference
        probe = stage_reference(project,project/NATIVE)
    elif on and role!='terminal-debug':
        sys.path.insert(0,str(BASE.parents[1]/'R03IR'))
        from focused_tail import ARM, REJECT, GUARD
        p = assets/'R03Player.cs'
        cs = read(p).decode()
        for key, insert in [('        private static bool started;', ARM),
                            ('                if (!Call("Validate",', REJECT),
                            ('                    byte[] buffer = new byte[16384];', GUARD)]:
            require(cs.count(key)==1, 'tail source')
            cs = cs.replace(key, insert+key)
        p.write_text(cs)
        tail = read(BASE.parents[1]/'R03IR/PlayerProject/R03FocusedTail.cpp')
        if ordinary:
            tail = (b'#include <unistd.h>\n#include <fcntl.h>\n#include <cerrno>\n' +
                    tail.replace(b'#if HYBRIDCLR_R03_RUNTIME_PROBE && ',b'#if '))
        probe += b'\n' + tail
    native = project/NATIVE
    (native/'vm/AssemblyShadowR03Probe.cpp').write_bytes(probe)
    vm = read(native/'vm/AssemblyShadow.cpp')
    driver = read(HERE/'ControlBuild.cs.inc').decode().replace('@CPP@',cpp)
    for k,v in [('@PROJECT@',str(project)),('@VM@',digest(vm)),('@PROBE@',digest(probe)),('@ARGS@',args)]:
        driver = driver.replace(k,json.dumps(v))
    publish(assets/'Editor/DiagnosticBuild.cs', driver.encode())
    publish(project.parent/'build.json',encode(dict(role=role,feature=on,cpp=cpp,flags=args,
                                                   overlay=digest(probe),vm=digest(vm))))
    return vm


def build(task, seal, role='diagnostic'):
    require(role in ('diagnostic','candidate-off','candidate-release','candidate-debug','ordinary-release','paired','reference-release','off-load','terminal-debug','captured-base','boundary-base'), 'role')
    require(str(UUID(task)) == task and json.loads(read(LOCK))['pid'] == os.getppid(), 'ownership')
    src = POOL/task
    original = src/'install15.project'
    launch = json.loads(read(src/'launch.json'))
    require(json.loads(read(src/'exit.json'))['code'] == 0, 'install exit')
    binding = json.loads(read(src/'inputs.json'))
    prior = json.loads(read(src/'import-records/checkpoint'))
    settled = readback(src/'captured15.sources', src/'captured15.inputs', binding, prior,
                       read(src/'proof'), read(src/'capture'))
    require(digest(encode(settled)) == seal and read(src/'install-records/settlement') == encode(settled),
            'unapproved install record')
    prepare(20)
    job = POOL/str(uuid4())
    job.mkdir(mode=0o700)
    print(job, flush=True)
    project = job/'diagnostic.project'
    project.mkdir()
    capsule = stage(job)
    for name in ('Assets','Packages','ProjectSettings','HybridCLRData','stimuli'):
        sp.run(['/bin/cp','-cR', str(original/name), str(project/name)], check=True)
        require(members(original/name) == members(project/name), 'clone '+name)
    editor = project/'Assets/Editor'
    (editor/'InstallOnly15.cs').rename(job/'install-source.cs')
    (editor/'InstallOnly15.cs.meta').rename(job/'install-source.meta')
    native = project/NATIVE
    vm = native/'vm/AssemblyShadow.cpp'
    require(read(vm) == read(capsule/'reference/vm/AssemblyShadow.cpp'), 'VM origin')
    if role not in ('diagnostic','paired','captured-base'):
        derived = control(project, capsule, role)
    else:
        derived = read(capsule/'diagnostic/vm/AssemblyShadow.cpp')
        if role=='captured-base':
            derived=read(vm)
        else:
            vm.write_bytes(derived)
        require(read(original/NATIVE/'vm/AssemblyShadow.cpp') == read(capsule/'reference/vm/AssemblyShadow.cpp'),
                'original changed')
        source = read(capsule/'Assets/Editor/R03Build.cs').decode()
        config_code = source[:source.index('    [Serializable] public sealed class BuildReceipt')] + '}\n'
        publish(editor/'Config.cs', config_code.encode())
        publish(editor/'R03InitializerBridge.cs', read(capsule/'Assets/Editor/R03InitializerBridge.cs'))
        driver = read(HERE/'DiagnosticBuild.cs.inc').decode()
        for k,v in [('@PROJECT@',str(project)),('@ARGS@', ARGS),('@VM@', digest(derived))]:
            driver = driver.replace(k, json.dumps(v))
        publish(editor/'DiagnosticBuild.cs', driver.encode())
        config = dict(schemaVersion=1, projectPath=str(project), outputPath=str(job/'Diagnostic.app'),
                      overlaySha256=digest(read(capsule/'diagnostic/vm/AssemblyShadowR03Probe.cpp')),
                      featureEnabled=True, diagnosticsLevel=2, cppConfiguration='Release',
                      initializerBridgeContract='R03IR.Managed2Native.Cdecl.Int32NoArgs.V1')
        for kind in ('Control', 'Failure'):
            path = project/'stimuli'/('initializer-'+kind.lower())/'Methods.dll'
            raw = sp.check_output([UNITY/'MonoBleedingEdge/bin/monodis', '--module', path], text=True)
            match = re.search(r'Methods[.]dll\s+1\s+[{]([0-9A-Fa-f-]{36})[}]', raw)
            require(match is not None, 'Methods MVID')
            for key,value in [('Path',str(path)),('Sha256',digest(read(path))),('Mvid',match[1].lower())]:
                config['initializerBridge'+kind+key] = value
        if role == 'captured-base':
            config.update(role=role)
        if role == 'paired':
            from .paired15 import paired
            paired(project,native)
            config.update(overlaySha256=digest(read(native/'vm/AssemblyShadowR03Probe.cpp')),role=role)
        publish(job/'build.json', encode(config))
    (job/'upm').mkdir()
    write_tree(job/'upm/npm', seed())
    metadata = 'upm/npm/packages.unity.com/com.unity.package-manager.metadata-2022.3'
    if (src/metadata).is_dir() and not (job/metadata).exists():
        sp.run(['/bin/cp','-cR',src/metadata,job/metadata],check=True)
        require(members(src/metadata)==members(job/metadata),'metadata')
    env = launch['env'].copy()
    for k in ('UPM_CACHE_ROOT','UPM_NPM_CACHE_PATH','UPM_CACHE_PATH'):
        env[k] = env[k].replace(str(src), str(job))
    args = [str(UNITY/'MacOS/Unity'), '-batchmode', '-nographics', '-quit', '-buildTarget', 'osx',
            '-projectPath', str(project), '-executeMethod', 'AssemblyShadow.R03.Editor.DiagnosticBuild.Run',
            '-logFile', str(job/'editor.log')]
    publish(job/'plan.json', encode(dict(args=args,env=env,source=task,install=seal,vm=digest(derived),
            inputs=members(project/'Assets'), revision=sp.check_output(['git','rev-parse','HEAD'],text=True).strip())))
    with (job/'console.log').open('xb') as out:
        code = supervise(args, 20, cwd=project, env=env, stdin=sp.DEVNULL,stdout=out,stderr=sp.STDOUT)
    publish(job/'exit.json',encode(dict(code=code)))
    require(code == 0 and read(job/'result.txt').startswith(b'Succeeded 0 '), 'build failure')
    require(read(vm) == derived and read(original/NATIVE/'vm/AssemblyShadow.cpp') ==
            read(capsule/'reference/vm/AssemblyShadow.cpp'), 'postbuild VM')
    print(read(job/'result.txt').decode())


if __name__ == '__main__':
    build(*sys.argv[1:])
