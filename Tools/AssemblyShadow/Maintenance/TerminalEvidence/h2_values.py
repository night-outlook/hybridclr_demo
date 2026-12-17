"""Run the R03 native tail with the H2 physical value and calling convention fixtures."""
import json
import sys
from pathlib import Path
from .h2_native import HERE, POOL, require, digest

CASES = {name:i for i,name in enumerate((
    'H2-active','H2-value','H2-nullable','H2-closed',
    'H2-warm-value','H2-warm-nullable','H2-warm-closed','H2-vararg','H2-size'))}


def instrument(text):
    import retained_handles
    base=(HERE.parents[1]/'R03IR/PlayerProject/R03RetainedHandles.inc').read_text()
    helpers=base.split('static std::string Measure()')[0]+'}\n'
    helpers=helpers.replace('if (!ok) std::_Exit(code);',
        'if (!ok) { std::fprintf(stderr,"H2 checkpoint %d\\n",code); std::_Exit(code); }')
    return retained_handles.render(text,'candidate-dispatch',CASES,
                                   helpers+(HERE/'H2Values.inc').read_text())


def fixture(origin,case):
    variant={'H2-vararg':'vararg','H2-size':'size'}.get(case,'plain')
    path=origin/variant/'Methods.dll'
    return dict(name='Methods',path=str(path),sha256=digest(path))


def verify(request,data,sha,pid):
    from publication_boundary import verify_prior
    verify_prior(request,data,sha,pid)
    mode=CASES[request['caseId']]
    final=data['final']
    diag=json.loads(final['diagnostics'])
    recovery=json.loads(final['recovery'])
    require(data['pid']==pid and final['stateCode']==diag['stateCode']==recovery['stateCode'],'state')
    if mode==8:
        require(data['validateCode']==16 and final['stateCode']==8 and diag['generation']==0 and
                not recovery['published'] and 'OpenGenericExplicitSize' in diag['detail'],'size')
    else:
        info=data['handle']
        require(data['validateCode']==0 and info['mode']==mode and info['generation']==diag['generation']==1
                and recovery['published'],'generation')
        if mode==0:
            require(info['produced']==1 and info['caught']==0 and info['allocations']==6 and
                    info['failure'] is None and final['stateCode']==6,'active allocation')
        else:
            if 4<=mode<=6:
                before=info['before']['r02']['admissionCacheHits']
                warmed=info['prepared']['r02']['admissionCacheHits']
                require(warmed>=before+2 and info['after']['r02']['admissionCacheHits']==warmed,'cache proof')
            first=info['failure']
            require(info['caught']==1 and info['produced']==0 and final['stateCode']==9 and
                    first['code']==(13 if mode==7 else 15) and
                    ('CallingConvention' if mode==7 else 'Object::Box.value') in first['reason'],'guard')
    return dict(mode=mode,state=final['stateCode'],disposition=recovery['disposition'])
