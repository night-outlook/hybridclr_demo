"""Offline synthetic accounting checks for R03-M07-VARIANT-CAPACITY-R01.
No real pool, release, build, or Player operation. Uses exact pinned modules.
"""
import json
from Maintenance import space_policy as p
import variant_capacity as vc
import generic_space as gs

M, G = p.MIB, p.GIB
# A synthetic 71-root historical roster with the exact archived aggregate.
base = 16614498304
free = 84165980160
old = {f'protected-{i}': M for i in range(70)}
old[vc.TRIAL] = base - sum(old.values())
prior = {'rootAllocatedBytes': old}
results = []
for role, name, limit in [('audit', 'audit', 16), ('build', 'control', 640), ('player', 'run', 512)]:
    for delta in (-1024, 0, 1024):
        new = {vc.ROOTS['audit']: 4*M}
        if name == 'run':
            new[vc.ROOTS['control']] = 384*M
        new[vc.ROOTS[name]] = limit*M + delta
        total = base + sum(new.values())
        report = dict(rootAllocatedBytes={**old, **new}, capBytes=16*G,
                      cleanupCreditBytes=0, retainedBytes=total,
                      freeBytes=free-sum(new.values()))
        try:
            summary = vc.verify_snapshot(report, prior)
            actual = 'Accepted'
            if summary['retainedBytes'] != total:
                raise RuntimeError('sample changed')
        except ValueError:
            actual = 'Refused'
        expected = 'Refused' if delta > 0 else 'Accepted'
        results.append(dict(role=role, bytes=limit*M+delta, limitBytes=limit*M,
                            deltaBytes=delta, wholePoolBytes=total, expected=expected,
                            actual=actual, plannerNextPlayerFits=gs.estimate(report['freeBytes'], total, 'player', variant=True)['fits']))
# The policy and generic estimate agree at the exact 17 GiB / free-space boundaries.
for phase in ('build','player'):
    peak, growth = p.VARIANT_PHASES[phase]
    for f in (64*G-1,64*G,64*G+1):
        for r in (17*G-growth*M-1,17*G-growth*M,17*G-growth*M+1):
            required, fits = p.plan(f, peak*M, r, growth*M, variant_phase=phase)
            q = gs.estimate(f,r,phase,variant=True)
            if (required,fits) != (q['requiredFreeBytes'], q['fits']):
                raise RuntimeError('Planner disagreement')
print(json.dumps(dict(scope='SyntheticAccountingOnly', boundaryCases=results,
    mismatches=[r for r in results if r['expected'] != r['actual']], plannerAgreementCases=18), indent=2, sort_keys=True))
