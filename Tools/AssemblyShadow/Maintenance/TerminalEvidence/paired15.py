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
