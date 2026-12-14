"""Compare live phase close with the offline settlement validator on synthetic data."""
from contextlib import redirect_stderr
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
import generic_space as gs
import modifier_space as ms
import variant_capacity as vc
from Maintenance import space_policy as p

M, G = p.MIB, p.GIB
base = 16614498304
old = {f'protected-{i}': M for i in range(70)}
old[vc.TRIAL] = base - sum(old.values())
results = []
for phase, name, limit in [('build','control',640), ('player','run',512)]:
    with TemporaryDirectory() as folder:
        pool = Path(folder).resolve()
        root = pool / vc.ROOTS[name]
        starting = {vc.ROOTS['audit']: 4*M}
        if phase == 'player':
            starting[vc.ROOTS['control']] = 384*M
        initial = base + sum(starting.values())
        state = dict(retained=initial, used=0)
        with patch.object(p,'VARIANT_POOL',pool), patch.object(ms,'POOL',pool), \
             patch.object(ms,'allocated',side_effect=lambda path: state['retained'] if path == pool else state['used']), \
             patch.object(ms.shutil,'disk_usage',return_value=SimpleNamespace(free=80*G,total=500*G)), \
             patch.object(gs.subprocess,'run'), redirect_stderr(StringIO()):
            try:
                with gs.monitor(phase, root, variant=True):
                    root.mkdir()
                    if phase == 'build':
                        gs.check_progress(root,256)
                        gs.check_progress(root,192)
                    else:
                        for _ in range(3):
                            gs.before_case(root)
                    state['used'] = limit*M+1024
                    state['retained'] += state['used']
            except ValueError as exc:
                if str(exc) != 'LV03 storage pressure':
                    raise
                live = 'Refused'
            else:
                live = 'Accepted'
        report = dict(rootAllocatedBytes={**old, **starting, vc.ROOTS[name]:state['used']},
                      capBytes=16*G, cleanupCreditBytes=0, retainedBytes=state['retained'],freeBytes=80*G)
        try:
            vc.verify_snapshot(report, {'rootAllocatedBytes':old})
            settled = 'Accepted'
        except ValueError:
            settled = 'Refused'
        results.append(dict(phase=phase, liveClose=live, boundary=settled,
                            limitBytes=limit*M, observedBytes=state['used']))
print(json.dumps(results,sort_keys=True,indent=2))
