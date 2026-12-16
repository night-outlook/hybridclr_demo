"""Continue a locked V2 local resource run. Each phase uses a fresh output."""
import json
import os
import shutil
import subprocess as sp
import sys
from pathlib import Path
from types import SimpleNamespace
from uuid import UUID, uuid4

from .resource15 import (phase, fixture, HERE, UNITY, LOCK, POOL, RECEIPT, publish,
                         require, prepare, supervise, encode, read, digest)
from resource_pipeline import restore_bytes



def execute(task,stage,on=None,off=None):
    derived = {}
    if on is not None or off is not None:
        require(stage == 'players' and on and off and on != off, 'measured pair')
        derived = {'on': on, 'off': off}
        for build_id in derived.values():
            require(str(UUID(build_id)) == build_id and (POOL/build_id).resolve() == POOL/build_id, 'build id')
    require(str(UUID(task))==task,'task id')
    job=POOL/task
    cfg=json.loads(read(job/'resource-project.json'))
    project=Path(cfg['projectPath'])
    batch=SimpleNamespace(root=job,workspace=HERE.parents[4],pins=cfg['repositories'],unity=str(UNITY/'MacOS/Unity'),resource_config=cfg)
    receipts=Path(cfg['receiptRoot'])
    run=Path(cfg['runPath'])
    require(job.resolve()==job and project==job/'projects/resource-complete' and json.loads(read(LOCK))['pid']==os.getppid(),'owner')
    proof=json.loads(read(RECEIPT))
    def validate():
        fixture.local_inputs(SimpleNamespace(**dict(vars(batch),root=job)),project,True, **({'origin': cfg['owningDemoCommit']} if derived else {}))
        fixture.verify_resolution(project,proof)
        require(fixture.verify_bundles(batch,project)==json.loads(read(job/'bundles.json')),'bundle drift')
        return fixture.authority._verify_installation(batch,cfg,project,fixture.fixture.source_pins(batch,project))
    def invoke(name):
        args=list(map(str,fixture.command(batch,name)))
        publish(job/(name+'.argv'),encode(args))
        print(name,flush=True)
        with (job/(name+'.console')).open('xb') as out:
            code=supervise(args,24,cwd=project,env=json.loads(read(job/'environment.json')),stdin=sp.DEVNULL,stdout=out,stderr=sp.STDOUT)
        publish(job/(name+'.exit'),encode(dict(code=code)))
        require(code==0,'resource phase failed '+name)
        return json.loads(read(receipts/(name+'.json')))
    def graph(output):
        installed=validate()
        batch.root=output
        batch.resource_manifest=run/'m07-fixtures.json'
        batch.resource_replay=run/'m07-editor-replay.json'
        def player(key):
            h=json.loads(read(receipts/('player-'+key+'.json')))
            path=Path(h['playerReceipt'])
            require(digest(read(path))==h['playerReceiptSha256'],'player binding')
            return path
        batch.resource_on=player('on')
        batch.resource_off=player('off')
        batch.resource_context=fixture.authority._verify_graph(batch,cfg,batch.resource_manifest,
                         batch.resource_on,batch.resource_off,batch.resource_replay,installed)
    if stage=='build':
        validate()
        for key in ('player-on','player-off'):
            phase(batch,key)
            h=json.loads(read(receipts/(key+'.json')))
            path=Path(h['playerReceipt'])
            require(path.is_relative_to(project) and digest(read(path))==h['playerReceiptSha256'],'player path')
            data=json.loads(read(path))
            print(path,data['variant'],data['playerOutput'],flush=True)
            validate()
            graphs=[]
            for f in sorted((project/'Library/Bee').glob('Player*.dag.json')):
                content=read(f)
                if any(n['Annotation'].startswith('Link_Mac_arm64 ') for n in json.loads(content)['Nodes']):
                    graphs.append(content)
            graph_bytes,=graphs
            publish(job/(key+'.dag.json'),graph_bytes)
        return
    if stage=='fixtures':
        validate()
        for key in ('player-on','player-off'):
            require((job/(key+'.checked')).is_file(),'player build')
        settings=project/'ProjectSettings/ProjectSettings.asset'
        before=read(settings)
        require(run.parent==project/'_temp/AssemblyShadow' and run.name.startswith('M02Validation-'),'P05 ownership')
        run.mkdir()
        publish(run/'p05-project-settings.original',before)
        try:
            for name in ('prepare','compile'):
                invoke(name)
                fixture.after(batch,project,name)
        finally:
            if (run/'p05-define-state.json').is_file():
                state=json.loads(read(run/'p05-define-state.json'))
                require(state['projectDirectory']==str(project) and state['runDirectory']==str(run)
                    and digest(before)==state['originalSettingsSha256'],'restore ownership')
                invoke('restore')
                restore_bytes(project,run)
            require(read(settings)==before,'restore')
        invoke('finalize')
        fixture.after(batch,project,'finalize')
        output=job/'integration'
        output.mkdir()
        graph(output)
        invoke('integration')
        import resource_integration as checks
        checks.RUN=run
        manifest=json.loads(read(batch.resource_manifest))
        checks.MANIFEST=manifest['baselineManifestSha256']
        value=checks.check_integration(batch,project)
        publish(job/'integration.checked',encode(value))
        validate()
        print('patches',value['patches'])
        return
    if stage=='players':
        import time
        import resource_player_cases as cases
        from resource_player_cases import legacy,inventory,tree,compare,NATIVE,LAUNCHER,SEAL
        from batch_evidence import write
        output=job/('suite-'+str(uuid4()))
        output.mkdir(mode=0o700)
        print(output,flush=True)
        graph(output)
        import resource_integration as checks
        checks.RUN=run
        checks.MANIFEST=json.loads(read(batch.resource_manifest))['baselineManifestSha256']
        require(checks.check_integration(batch,project)==json.loads(read(job/'integration.checked')),'integration')
        print('integration verified',flush=True)
        context=batch.resource_context['context']
        for snap in (batch.resource_on,batch.resource_off):
            batch.resource_context['runner'].collect_tree(batch.resource_context['inventory'],snap.parent)
        folder=output/'execution-inputs'
        folder.mkdir()
        apps={}
        lineage={}
        for key in ('on','off'):
            build=context[key]
            orig=build['output']
            before=inventory(orig)
            if derived:
                measured=POOL/derived[key]
                require(json.loads(read(measured/'job.json'))['source']==job.name and
                        json.loads(read(measured/'job.json'))['flavor']=='resource-'+key,'wrong role')
                sealed=json.loads(read(measured/'measured.json'))
                app=measured/orig.name
                apps[key]=inventory(app)
                require(sealed['application']==apps[key] and digest(read(measured/'GameAssembly.dylib'))==sealed['binary'],'seal')
                sp.run(['/usr/bin/codesign','--verify','--strict','--deep',app],check=True)
                compare(before,apps[key],{NATIVE,LAUNCHER,SEAL})
            else:
                app=output/key/orig.name
                app.parent.mkdir()
                sp.run(['/bin/cp','-cR',orig,app],check=True)
                require(inventory(app)==before,'copy')
                strict=['/usr/bin/codesign','--verify','--deep','--strict']
                check=sp.run(strict+['--verbose=3',str(orig)],capture_output=True)
                publish(output/(key+'.original-signature'),encode(dict(code=check.returncode,stderr=check.stderr.decode(),stdout=check.stdout.decode())))
                if check.returncode:
                    changed=[line for line in (check.stdout+check.stderr).decode().splitlines() if line.startswith('file ')]
                    require(changed==['file modified: '+str(orig/'Contents/Resources/Data/ScriptingAssemblies.json')],'resource signature mismatch')
                    sign=['/usr/bin/codesign','--force','--sign','-','--timestamp=none']
                    sp.run(['/usr/bin/codesign','--verify','--strict',app/NATIVE],check=True)
                    sp.run(sign+[app],check=True)
                sp.run(strict+[app],check=True)
                apps[key]=inventory(app)
                if check.returncode:
                    compare(before,apps[key],{LAUNCHER,SEAL})
            require(inventory(orig)==before,'original app')
            value=cases.execution_player(build,app,key)
            path=folder/(key+'-execution.json')
            write(path,value)
            context[key]=dict(build,output=app,path=path,player=value)
            lineage[key]=dict(original=str(orig),originalHash=tree(before),receipt=str(build['path']),
                              originalReceipt=digest(read(build['path'])),execution=str(app),executionHash=tree(apps[key]),
                              executionReceipt=digest(read(path)),files=apps[key])
        write(folder/'lineage.json',lineage)
        batch.resource_on=context['on']['path']
        batch.resource_off=context['off']['path']
        fields=dict(playerBuildReceiptPath=str(batch.resource_on),playerBuildReceiptSha256=digest(read(batch.resource_on)))
        manifest=json.loads(read(batch.resource_manifest))
        batch.resource_manifest=folder/'execution-fixtures.json'
        write(batch.resource_manifest,dict(manifest,**fields))
        context['manifest']=dict(context['manifest'],_path=str(batch.resource_manifest),**fields)
        for key in ('on','off'):
            x=context[key]
            cases.contract(x['player'],x['output'],context['manifest'],x['path'],key)
        batch.command_count=0
        import threading, resource_player_command as observer
        def record(name,**payload):
            with (output/'events.jsonl').open('a') as stream:
                stream.write(json.dumps(dict(action=name,ns=time.time_ns(),**payload))+'\n')
        state=SimpleNamespace(gate=threading.Lock(),log=record,child=None)
        def check():
            require(shutil.disk_usage(job).free>=20*1024**3,'disk floor')
        def command(args,timeout):
            prepare(2)
            main=Path(args[0])
            app=main.parents[2]
            key, = [k for k in ('on','off') if context[k]['output']==app]
            require(app==context[key]['output'] and main==app/LAUNCHER and inventory(app)==apps[key],'package')
            def owner():
                require(json.loads(read(LOCK))['pid']==os.getppid(),'ownership')
            observer.run(state,batch,args,timeout,owner,check,owner,app,tree(apps[key]),expected)
        batch.command=command
        def inputs(b):
            require(b is batch,'batch')
            return {str(p):digest(read(p)) for p in sorted(set(batch.resource_context['inventory'])|set(folder.iterdir()))}
        initial=inputs(batch)
        def finish():
            require(inputs(batch)==initial and all(inventory(context[k]['output'])==apps[k] for k in apps),'suite drift')
            validate()
        expected=0
        for mode in sorted(legacy.m07.MODES):
            print(mode,flush=True)
            legacy._m07_case(batch,mode,inputs)
        cases.verify_suite(batch)
        for row in legacy.EARLY_CASES:
            print(row[0],flush=True)
            expected=0 if row[1] in legacy.early.POSITIVE_MODES else 1
            legacy._early_case(batch,*row,inputs)
        expected=0
        for mode in legacy.r00.MODES:
            for rep in range(3):
                print(mode,rep,flush=True)
                legacy._r00_case(batch,mode,rep,inputs)
        legacy.measurements(batch)
        finish()
        print('completed',batch.command_count)
        return
    if stage=='editor':
        validate()
        import xml.etree.ElementTree as ET
        from editor_contract import source_scope,verify
        sys.path.insert(0,str(HERE.parents[1]/'R03IR'))
        import admission_inventory
        ids=[r['id'] for r in admission_inventory.report()['cases']]
        scope=source_scope(HERE.parents[3],HERE.parents[4]/'hybridclr_unity',batch.pins['hybridclr_unity'],ids,resource_complete=True)
        folder=job/'edit-tests'
        folder.mkdir()
        publish(folder/'scope.json',encode(scope))
        xml=folder/'results.xml'
        args=[batch.unity,'-batchmode','-nographics','-projectPath',str(project),'-runTests','-testPlatform','EditMode',
              '-testFilter',scope['testFilter'],'-testResults',str(xml),'-logFile',str(folder/'Editor.log')]
        publish(folder/'argv.json',encode(args))
        with (folder/'stdout').open('xb') as stream:
         code=supervise(args,5,cwd=project,env=json.loads(read(job/'environment.json')),stdin=sp.DEVNULL,stdout=stream,stderr=sp.STDOUT)
        require(code==0,'editor tests')
        result=verify(ET.parse(xml).getroot(),scope)
        publish(folder/'verified.json',encode(result))
        print(scope['expectedCount'],result.get('result'))
        validate()
        return
    raise ValueError('stage must be build, fixtures, players or editor')


if __name__=='__main__':
    execute(*sys.argv[1:])
