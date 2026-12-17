"""Development-only overlay. Keep signing keys outside the exported Unity project."""
import subprocess,base64,shutil,json,os,hashlib
from pathlib import Path

here=Path(__file__).resolve().parent
editor='AssemblyShadowDemo.Editor.'
api='HybridCLR.Editor.AssemblyShadow.'
build='M07-Baseline-M09'

def overlay(job,project,key):
    if not key.exists():
        key.parent.mkdir(mode=0o700,exist_ok=False)
        subprocess.run(['openssl','genrsa','-out',key,'2048'],check=True)
    key.chmod(0o600)
    mod=subprocess.check_output(['openssl','rsa','-in',key,'-noout','-modulus'])
    public=base64.b64encode(bytes.fromhex(mod.decode().split('=')[1])).decode()
    root=project/'Assets/AssemblyShadowDemo'
    start=root/'Startup'
    (start/'OnKey.cs').write_text('internal static class OnKey { internal const string Modulus="'+public+'"; }\n')
    shutil.copy(here/'OnProbe.cs',start)
    shutil.copy(here/'OnEditor.cs',root/'Editor')
    # Keep the probe and native boundary internal in a single AOT assembly.
    shutil.move(root/'FixedEntry/DemoEntry.cs',start/'DemoEntry.cs')
    shutil.move(root/'FixedEntry/DemoEntry.cs.meta',start/'DemoEntry.cs.meta')
    source=root/'Editor/M07Admission.cs'
    source.write_text(source.read_text().replace('case "P01": defines', 'case "InitFail": defines = new[] { M07Build.P01Define, "ASSEMBLY_SHADOW_M03_INITIALIZERS", "ASSEMBLY_SHADOW_M03_INITIALIZER_THROW" }; break;\n                case "P01": defines'))
    paths=[p for p in root.rglob('*.cs') if p.parent==start or p.name in ('OnEditor.cs','M07Admission.cs')]
    (job/'overlay.json').write_text(json.dumps({str(p.relative_to(project)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},indent=2))

def deliver(run,patch,*extra):
    args=['-shadowPatchId',patch,*extra]
    run(patch+'-Analyze',editor+'M07Admission.Analyze',*args)
    for phase in ['Prepare','Reopen']:
        run(patch+'-'+phase,api+'ShadowDelivery.'+phase,*args)

def complete(job,project,run):
    overlay(job,project,job/'.private/test.pem')
    from bind import bind
    bind(project)
    run('on-bound',editor+'OnEditor.Build')
    for patch in ['P01','P03','InitFail']:
        deliver(run,patch)
