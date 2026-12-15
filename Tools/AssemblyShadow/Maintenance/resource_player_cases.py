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


def bind(batch):
    context=batch.resource_context['context']
    verified={}
    for key,module in MODULES.items():
        original=context[key]
        app=module.DEST/original['output'].name
        current=inventory(app)
        require(tree(current)==PINS[key],'signed app drift')
        compare(inventory(original['output']),current,{NATIVE,LAUNCHER,SEAL})
        sp.run(['/usr/bin/codesign','--verify','--deep','--strict',str(app)],check=True,timeout=60)
        require(inventory(app)==current,'signature drift')
        verified[key]=dict(original=str(original['output']),derived=str(app),files=current,
                           originalReceipt=str(original['path']),buildGuid=original['player']['buildGuid'],
                           originalSha256=digest(original['path']),tree=PINS[key])
        # Preserve the original snapshot and player receipt. Only the executed
        # data path and executable are selected from the signed package.
        context[key]=dict(original,output=app)
    write(batch.root/'executed-packages.json',verified)
    return verified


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


def campaign(state,batch,guard,check,operator):
    verified=bind(batch)
    baseline=source.graph_snapshot(batch)
    require(baseline==source.json.loads((source.OUTER/'graph-files.json').read_bytes()),'graph custody')
    def inputs(b):
        check()
        require(b is batch,'foreign case')
        captured=source.graph_snapshot(b)
        require(captured==baseline,'graph drift')
        for key,v in verified.items():
            require(inventory(Path(v['derived']))==v['files'],'package changed')
        check()
        return captured
    batch.command_count=0
    pids=set()
    summaries=[]
    for family,name,key,status in schedule():
        check()
        serial=len(summaries)+1
        app=Path(verified[key]['derived'])
        def command(args,timeout):
            require(batch.command_count==serial-1,'unexpected command')
            observer.run(state,batch,args,timeout,guard,check,operator,app,PINS[key],status)
        batch.command=command
        state.log('case',serial=serial,family=family,name=name,key=key,expected=status)
        if family=='m07':
            row=legacy._m07_case(batch,name,inputs)
            if serial==14:verify_suite(batch)
        elif family=='early':
            spec,=[item for item in legacy.EARLY_CASES if item[0]==name]
            row=legacy._early_case(batch,*spec,inputs)
        else:
            row=legacy._r00_case(batch,name,0,inputs)
            raw=legacy.loads(Path(row['rawPath']).read_text())
            path=Path(raw['playerDataPath'])
            require(path.resolve(strict=True)==path and path.is_relative_to(app),'executed data root')
        check()
        pid=row['launchPid']
        require(batch.command_count==serial and row['result']=='Passed' and pid not in pids,'case identity')
        pids.add(pid)
        summary=dict(serial=serial,name=name,family=family,variant=key,exit=status,pid=pid,
                     command=row['commandSha256'],package=PINS[key])
        state.log('verified',**summary)
        summaries.append(summary)
    require(len(pids)==28 and sum(v['exit'] for v in summaries)==6,'campaign census')
    write(batch.root/'campaign.json',dict(cases=summaries,performanceAcceptance=False,
                                         R03Accepted=False,H2Passed=False))
