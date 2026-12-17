"""Run only as a phase inside the guarded build, following successful P01 and P03."""
import subprocess,uuid
from phases import deliver,editor

def run(b):
    for stage in ['P01-Reopen','P03-Reopen']:
        if 'Exiting batchmode successfully' not in (b.job/(stage+'.log')).read_text(errors='replace'):
            raise RuntimeError(stage)
    root=b.project/'_temp/AssemblyShadow'/('M02Validation-'+uuid.uuid4().hex)
    root.mkdir(parents=True)
    args=['-shadowValidationRoot',str(root)]
    settings=b.project/'ProjectSettings/ProjectSettings.asset'
    before=settings.read_bytes()
    (root/'p05-project-settings.original').write_bytes(before)
    method=editor+'M07StructuralResources.'
    try:
        b.run('stage',method+'Prepare',*args)
        deliver(b.run,'P05',*args)
    finally:
        b.run('restore',method+'Restore',*args)
        if (root/'p05-project-settings.original').read_bytes()!=before:raise RuntimeError('settings backup')
        if settings.read_bytes()!=before:
            (root/'restored-serialization.bin').write_bytes(settings.read_bytes())
            settings.write_bytes(before)
        if settings.read_bytes()!=before:raise RuntimeError('restore settings')
