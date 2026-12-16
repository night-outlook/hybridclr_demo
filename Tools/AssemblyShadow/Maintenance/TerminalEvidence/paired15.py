"""Matched diagnostic only. Leave historical fixture, VM and observer contracts intact."""
from .captured import HERE, read, require


def paired(project, native):
    def change(text, old, new):
        require(text.count(old)==1,'paired anchor '+old[:40])
        return text.replace(old,new)
    player = project/'Assets/R03InitializerObservationPlayer.cs'
    cs = read(player).decode()
    key = '        private static bool s_started;'
    cs = change(cs,key,read(HERE/'PairCapture.cs.inc').decode()+key)
    cs = change(cs,'lastPhase = 120;', 'Need(R03_RegisterPair(capture) == 1, "Register callback");\n                lastPhase = 120;')
    start = cs.index('                if (failure)\n')
    end = cs.index('            }\n            catch (Exception)',start)
    cs = change(cs,cs[start:end],read(HERE/'PairCalls.cs.inc').decode())
    player.write_text(cs)
    probe = native/'vm/AssemblyShadowR03Probe.cpp'
    source = read(probe).decode()
    key = 'extern "C" IL2CPP_EXPORT int32_t R03_IRW_OnPrepared()\n{'
    source = change(source,key,'''using PairCapture = int32_t (*)();
static PairCapture matchedCapture;
extern "C" IL2CPP_EXPORT int32_t R03_RegisterPair(PairCapture fn)
{
    if (!fn || matchedCapture) return 0;
    matchedCapture = fn;
    return 1;
}
'''+key)
    source = change(source,'prepared.state.store(1, std::memory_order_release);',
                    '''if (!matchedCapture || matchedCapture() != 1) return Failed(-10);
    prepared.state.store(1, std::memory_order_release);''')
    for old,new in [
        ('field != 3 || preField','field != (control ? 7 : 5) || preField'),
        ('canaryAfter != 1 || succeeded != 0','canaryAfter != (control ? 2 : 1) || succeeded != (control ? 1 : 0)'),
        ('finalState != 6 || attempted != 0','finalState != 6 || attempted != 1'),
        ('R03IRInitializerCommitObservationV1','R03IRPairedInitializerObservationV1'),
        ('postAotSucceeded\\":false','postAotSucceeded\\":%s'),
        ('attempted ? "true" : "false");','attempted ? "true" : "false", succeeded ? "true" : "false");')]:
        source = change(source,old,new)
    probe.write_text(source)


def verify_pair(folder, request, pid, check):
    from ...R03IR import verify_initializer_observation as init, verify_initializer_trace as trace
    raw = init.strict_load(read(folder/'raw.json'))
    failed = request['stimulus']=='initializer-failure'
    code,state,last,after,ok = (19,9,5,1,0) if failed else (0,6,7,2,1)
    expect = dict(kind='R03IRPairedInitializerObservationV1',runId=request['runId'],caseId=request['caseId'],
                  stimulus=request['stimulus'],fixtureSha256=check,processId=pid,commitReturn=code,
                  finalState=state,preparedField=3,finalField=last,positiveMask=15,initializerCallbackCalls=1,
                  postAotAttempted=True,postAotSucceeded=not failed,runtimeAcceptance=False,R03Accepted=False,
                  H2Passed=False,nativeObserverBoundBeforeFailure=True)
    require(all(type(raw[k]) is type(v) and raw[k]==v for k,v in expect.items()), 'pair result')
    events = [init.strict_load(line) for line in read(folder/'raw.json.native-trace.jsonl').splitlines()]
    phases = [100,101,102,102,103,111,120,121,131,141,151,161,190,299,303,300,191,201,230,231,
              205,210,212,213,211,220,901,600,601,400,401,602,603,620]
    require([e['phase'] for e in events]==phases, 'pair sequence')
    for i,e in enumerate(events,1):
        require(set(e)==trace.KEYS and e['kind']==trace.KIND and e['seq']==i and e['pid']==pid and
                all(e[k]==expect[k] for k in ('runId','caseId','stimulus','fixtureSha256',
                                               'runtimeAcceptance','R03Accepted','H2Passed')),'trace binding')
    values = {e['phase']:tuple(e[k] for k in 'abcd') for e in events}
    value = -1 if failed else 42
    for phase,v in {299:(1,0,0,0),303:(42,4,42,5),300:(1,3,15,1),191:(code,0,0,0),
                    201:(0,state,code,0),231:(1,code,state,0),210:(1,1,0,0),
                    212:(value,int(failed),1,0),213:(value,3*failed,1,0),211:(ok,after,7*failed,0),
                    220:(1,after,1,ok),400:(1,state,last,1),602:(1,last,3,1),620:(1,code,state,1)}.items():
        require(values[phase]==v, 'pair phase '+str(phase))
