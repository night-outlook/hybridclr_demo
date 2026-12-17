import sys
sys.path.insert(0,'Tools/AssemblyShadow/M08')
from m07_admission import *
def boundary(job, unity, args):
    project = job/'project'
    data = project/'HybridCLRData/AssemblyShadow'
    base = data/'Baselines/StandaloneOSX/M07-Baseline-Admission'
    patches = data/'Patches/StandaloneOSX'
    probe = project/'Library/H3Probe'
    target = probe/'Patches/StandaloneOSX'
    def clone(src, dst):
        require(not dst.exists() and not any(x.is_symlink() for x in src.rglob('*')), 'unsafe clone')
        subprocess.run(['cp', '-cR', src, dst], check=True)
    def digest(folder):
        return {str(f.relative_to(folder)): sha(f) for f in folder.rglob('*') if f.is_file()}
    for phase, count in [('Prepare', 10), ('Reopen', 13)]:
        if phase == 'Reopen':
            (target/'Candidates').mkdir()
            clone(patches/'Candidates/P05', target/'Candidates/P05')
        run(job, unity, 'negative-'+phase, EDITOR+'M07Admission.Reject'+phase, *args,
            '-shadowBaselineManifest', str(probe/'Baseline/baseline-manifest.json'))
        record = probe/(phase+'.tsv')
        require(len(record.read_text().splitlines()) == count and not list(target.rglob('development-ready.json'))
                and not (target/'Development/P05').exists(), 'publication after rejection')
        require(digest(base) == digest(probe/'Baseline') and digest(patches/'P05') == digest(target/'P05'),
                'probe restore')
        if phase == 'Reopen':
            require(digest(patches/'Candidates/P05') == digest(target/'Candidates/P05'), 'candidate restore')
        shutil.copyfile(record, job/('negative-'+phase+'.tsv'))



job=Path(os.environ['k']);unity=Path(os.environ['m'])/'MacOS/Unity'
assert os.getppid()==json.loads(guard.LOCK.read_bytes())['pid']
project=job/'project'
assert pins(project)==json.loads((project/'ProjectSettings/AssemblyShadowSourcePins.json').read_bytes())
state,=(project/'_temp/AssemblyShadow').glob('M02Validation-*')
args=['-shadowValidationRoot',str(state)]
verify(job,'P05')
boundary(job,unity,['-shadowPatchId','P05',*args])
settings=project/'ProjectSettings/ProjectSettings.asset'
before=(state/'p05-project-settings.original').read_bytes()
run(job,unity,'restore',EDITOR+'M07StructuralResources.Restore',*args)
require(sha(state/'p05-project-settings.original')==json.loads((state/'p05-define-state.json').read_bytes())['originalSettingsSha256'],'backup mismatch')
if settings.read_bytes()!=before:
 (state/'restored-serialization.bin').write_bytes(settings.read_bytes())
 settings.write_bytes(before)
require(settings.read_bytes()==before,'restoration')
