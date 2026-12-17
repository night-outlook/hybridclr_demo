"""Run only as a phase inside the guarded build, following successful P01 and P03."""
import subprocess,uuid
from phases import deliver,editor

def run(b):
    for stage in ['P01-Reopen']:
        if 'Exiting batchmode successfully' not in (b.job/(stage+'.log')).read_text(errors='replace'):
            raise RuntimeError(stage)
    # Keep the fault outside every serialization callback's assembly. Both files
    # are excluded in baseline and in all the other measured patches.
    demo=b.project/'Assets/AssemblyShadowDemo'
    internal=demo/'AssemblyA/Implementation/Internal/M03ModuleInitializer.cs'
    consumer=demo/'Consumers/ContractsConsumer/M03ModuleInitializer.cs'
    a,c=internal.read_bytes(),consumer.read_bytes()
    (b.job/'M03-original.cs').write_bytes(a)
    (b.job/'consumer-original.cs').write_bytes(c)
    ia=a.decode().replace('&& !ASSEMBLY_SHADOW_R01_INITIALIZER_THROW',
                         '&& !ASSEMBLY_SHADOW_R01_INITIALIZER_THROW && !ASSEMBLY_SHADOW_M03_INITIALIZER_THROW')
    cc=c.decode().replace('&& ASSEMBLY_SHADOW_M03_P03','&& ASSEMBLY_SHADOW_M03_INITIALIZER_THROW').replace(
        'Console.WriteLine("M03-INIT:AssemblyShadowDemo.ContractsConsumer");',
        'throw new InvalidOperationException("M09 consumer initializer");')
    assert ia.encode()!=a and 'throw new InvalidOperationException' in cc
    (b.job/'internal-off.cs').write_text(ia)
    (b.job/'consumer-throw.cs').write_text(cc)
    def run_init(label,*args):
        b.run('consumer-'+label,*args)
    try:
        internal.write_text(ia)
        consumer.write_text(cc)
        deliver(run_init,'InitFail')
    finally:
        internal.write_bytes(a)
        consumer.write_bytes(c)
        if internal.read_bytes()!=a or consumer.read_bytes()!=c:raise RuntimeError('initializer restore')
