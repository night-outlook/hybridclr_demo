"""Original M07, early and M06 supplement oracles over independently signed copies."""
from pathlib import Path
import subprocess as sp

import resource_integration as source
import legacy_runtime as legacy
import resource_player_command as observer
from resource_capacity import require
from resource_native_actions import LAUNCHER,NATIVE,SEAL,digest,inventory,tree,compare
from batch_evidence import write


PINS={'on':'0b56222e037b04658e21e1070372a0ebfe9181b41279390d1dcaed472a685768',
      'off':'526ad40cbf608498f0b205c92cbe043ab529ed4c9df8daa37f6d61a86c04a6ee'}
MODULES={'on':source.signed,'off':source.derived}


def execution_player(original,app,key):
    # Derive only the four package-dependent fields. The snapshot is never rewritten.
    p=original['player']
    base=original['output']
    require(p['variant']=={'on':'NativeOn','off':'NativeOff'}[key] and
            p['playerOutput']==str(base) and p['nativeLibraryPath']==str(base/NATIVE)
            and p['nativeLibrarySha256']==digest(base/NATIVE) and app!=base,'original package')
    metadata=Path(p['nativeMetadataPath'])
    moved=app/metadata.relative_to(base)
    require(list(app.rglob('global-metadata.dat'))==[moved] and
            digest(moved)==digest(metadata)==p['nativeMetadataSha256'],'metadata binding')
    return dict(p,playerOutput=str(app),nativeLibraryPath=str(app/NATIVE),
                nativeLibrarySha256=digest(app/NATIVE),nativeMetadataPath=str(moved))


def contract(player,app,manifest,path,key,data=None):
    data=app/'Contents' if data is None else Path(data)
    require(data.is_dir() and data.resolve(strict=True)==data and data!=app and data.is_relative_to(app)
            and player['playerOutput']==str(app) and player['nativeLibraryPath']==str(app/NATIVE)
            and digest(app/NATIVE)==player['nativeLibrarySha256'],'executed app')
    metadata=Path(player['nativeMetadataPath'])
    require(list(data.rglob('global-metadata.dat'))==[metadata] and
            digest(metadata)==player['nativeMetadataSha256'],'executed metadata')
    require(player['variant']=={'on':'NativeOn','off':'NativeOff'}[key] and
            legacy.loads(path.read_text())==player and
            (key=='off' or (manifest['playerBuildReceiptPath']==str(path) and
             manifest['playerBuildReceiptSha256']==digest(path))),'execution receipt')


def bind(original_batch):
    from copy import copy
    batch=copy(original_batch)
    original_context=original_batch.resource_context['context']
    context=dict(original_context)
    batch.resource_context=dict(original_batch.resource_context,context=context)
    folder=batch.root/'execution-inputs'
    folder.mkdir()
    verified={}
    for key,module in MODULES.items():
        original=original_context[key]
        app=module.DEST/original['output'].name
        current=inventory(app)
        require(tree(current)==PINS[key],'signed app drift')
        compare(inventory(original['output']),current,{NATIVE,LAUNCHER,SEAL})
        sp.run(['/usr/bin/codesign','--verify','--deep','--strict',str(app)],check=True,timeout=60)
        require(inventory(app)==current,'signature drift')
        receipt=folder/(key+'-execution.json')
        value=execution_player(original,app,key)
        write(receipt,value)
        verified[key]=dict(original=str(original['output']),derived=str(app),files=current,
                           originalReceipt=str(original['path']),buildGuid=value['buildGuid'],
                           originalSha256=digest(original['path']),tree=PINS[key],
                           executionReceipt=str(receipt),executionSha256=digest(receipt))
        context[key]=dict(original,output=app,player=value,path=receipt)
    source_manifest=original_batch.resource_manifest
    original=legacy.loads(source_manifest.read_text())
    fields=dict(playerBuildReceiptPath=str(context['on']['path']),
                playerBuildReceiptSha256=verified['on']['executionSha256'])
    batch.resource_manifest=folder/'execution-fixtures.json'
    batch.resource_on=context['on']['path']
    batch.resource_off=context['off']['path']
    write(batch.resource_manifest,dict(original,**fields))
    context['manifest']=dict(original_context['manifest'],_path=str(batch.resource_manifest),**fields)
    for key in MODULES:
        build=context[key]
        contract(build['player'],build['output'],context['manifest'],build['path'],key)
    write(folder/'lineage.json',dict(packages=verified,originalManifest=str(source_manifest),
          originalManifestSha256=digest(source_manifest),executionManifest=str(batch.resource_manifest),
          executionManifestSha256=digest(batch.resource_manifest),originalReplay=str(source.stage.RUN/'m07-editor-replay.json'),
          originalReplaySha256=digest(source.stage.RUN/'m07-editor-replay.json'),derivedBuildClaim=False))
    return batch,verified,inventory(folder)


def verify_suite(batch):
    p=batch.resource_context
    c=p['context']
    with legacy.current_m07_schema() as bridge:
        value=legacy.m07.verify_results(batch.root/'m07-results',c['manifest'],c['baseline'],
            c['fixtures'],p['baselineResources'],c['on'],c['off'],False,p['codecContext'])
    require(bridge['verifiedTypeInfoObjects']>0 and value['resultPassed'] is True and
            len(value['modes'])==14,'M07 incomplete')
    write(batch.root/'resource-contracts.json',dict(original=value,extension=bridge,H2Passed=False))


def schedule():
    for mode in sorted(legacy.m07.MODES):
        yield ('m07',mode,'off' if not legacy.m07.MODE_PATCH[mode] else 'on',0)
    for case,mode,patch in legacy.EARLY_CASES:
        yield ('early',case,'on',0 if mode in legacy.early.POSITIVE_MODES else 1)
    for mode in legacy.r00.MODES:
        yield ('supplement',mode,'off' if mode==legacy.r00.OFF_MODE else 'on',0)


def remaining():
    rows=list(schedule())[17:]
    require([r[1] for r in rows]==['OrdinaryAfterReserve','Oversize','Mismatch','Type','Object',
            'Cctor','NativeScript','R00-ON-NoPatch','R00-ON-P01','R00-ON-P03','R00-OFF-NoPatch'],
            'tail selection')
    return rows


def campaign(state,batch,guard,check,operator):
    graph=batch
    batch,verified,descriptors=bind(graph)
    baseline=source.graph_snapshot(graph)
    require(baseline==source.json.loads((source.OUTER/'graph-files.json').read_bytes()),'graph custody')
    def inputs(b):
        check()
        require(b is batch,'foreign case')
        captured=source.graph_snapshot(graph)
        require(inventory(batch.root/'execution-inputs')==descriptors,'execution descriptor drift')
        require(captured==baseline,'graph drift')
        for key,v in verified.items():
            require(inventory(Path(v['derived']))==v['files'],'package changed')
        check()
        return {**captured,**{str(batch.root/'execution-inputs'/k):v[1]
                              for k,v in descriptors.items() if v[1]!='directory'}}
    batch.command_count=0
    pids=set()
    summaries=[]
    for family,name,key,status in remaining():
        check()
        serial=len(summaries)+1
        app=Path(verified[key]['derived'])
        def command(args,timeout):
            require(batch.command_count==serial-1,'unexpected command')
            raw=list(map(str,args))
            if status==0:
                build=batch.resource_context['context'][key]
                require(raw[raw.index('-shadowM07PlayerReceipt')+1]==str(build['path']) and
                        raw[raw.index('-shadowM07Fixtures')+1]==str(batch.resource_manifest),'execution argv')
                contract(build['player'],app,batch.resource_context['context']['manifest'],build['path'],key)
            observer.run(state,batch,args,timeout,guard,check,operator,app,PINS[key],status)
        batch.command=command
        state.log('case',serial=serial,family=family,name=name,key=key,expected=status)
        if family=='early':
            spec,=[item for item in legacy.EARLY_CASES if item[0]==name]
            row=legacy._early_case(batch,*spec,inputs)
        else:
            row=legacy._r00_case(batch,name,0,inputs)
            raw=legacy.loads(Path(row['rawPath']).read_text())
            path=Path(raw['playerDataPath'])
            require(path.resolve(strict=True)==path and path.is_relative_to(app),'executed data root')
        if status==0:
            result=Path(row['rawPath']) if family!='early' else next(
                f for f in (batch.root/'early'/name).glob('m07-*.json') if not f.name.endswith('-diagnostics.json'))
            actual=legacy.loads(result.read_text())
            build=batch.resource_context['context'][key]
            contract(build['player'],app,batch.resource_context['context']['manifest'],build['path'],key,
                     actual['playerDataPath'])
        check()
        pid=row['launchPid']
        require(batch.command_count==serial and row['result']=='Passed' and pid not in pids,'case identity')
        pids.add(pid)
        summary=dict(serial=serial,name=name,family=family,variant=key,exit=status,pid=pid,
                     command=row['commandSha256'],package=PINS[key])
        state.log('verified',**summary)
        summaries.append(summary)
    require(len(pids)==11 and sum(v['exit'] for v in summaries)==6,'campaign census')
    write(batch.root/'campaign.json',dict(cases=summaries,performanceAcceptance=False,
                                         R03Accepted=False,H2Passed=False))
