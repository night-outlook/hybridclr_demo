"""Reconcile the three indexed diagnostic packages and fourteen launches on the original Mac.

No build, launch, deletion or acceptance. The JSON summary is for cross-host review.
"""
from dataclasses import dataclass, asdict
import json
import re
import sys
import traceback

import role_sources as src
import role_package as package
import replay_focused
import supervised_build as build
from build_capture import file, read, require, sha
from batch_contract import integer, fields
from retained_handles import exact


@dataclass(frozen=True)
class Pin:
    build: str
    run: str
    index: str
    package: str
    supervised: str
    matrix: str
    pids: tuple


# External commitments in the two local returns at 0f2369c3 and 64dcc503.
PINS = {
    'candidate-handles': Pin(
        '8a05dfca-79a2-4385-8c04-ea3d625e3014',
        '9e9e3044-573c-4764-b132-45897896e0b2',
        '2ed7d143e665fedb54f88706be40481b2fe32afdc2ebde8f4852e0c50dd61a71',
        '773ffe8ef15356e9648e1ca5d1eab6cd20369b7efa27f71242d3fa56d446ebf5',
        'ebdfee8d1215c59c1f8b4e9a013436a18af9cf22d22a5221b59911ed5b10671b',
        '7d5760e65499dc661e09bd462df343fb447d33586c2ab0b36ac4dceb616c7a8c',
        (43706, 43802, 43818, 43831, 43856)),
    'candidate-boundary': Pin(
        'ff028d2e-cfc0-462b-b4a5-fa0438e206b0',
        'a1d1708a-2ee1-4151-a50e-04c6a82d9fe3',
        '53b584d45ffe7162b031dd693f7510e661283d2b4db816feced90247f2e9c5a9',
        'e00b55daaf7b7eabb8b6498104709f13018ddcd0b74459d63616d48ea44e9de5',
        '28e267988f0d7053f8570fbc90d375dc708647e05d9946fae6b8929b2a555e1b',
        '792487897f434d39938d3ac0150684b78eff5d537e40e1c782ac83089c99a1e0',
        (44648, 44738, 44751)),
    'candidate-dispatch': Pin(
        '3a3e5ede-cb57-45ae-bcae-9f67362b2a38',
        '1b7dab1e-4f2d-40cf-a6f7-dc0a53fd87a4',
        'f2f5cbe537f02e9eb4b5afed11b8d4f55d01201c13ba006b51b5c16b28b4798e',
        '1287c4699941983a90ba5583c9c47f7ff83939fb2b5f5adca2acb19ee0a45825',
        '03f1257808e00b17e0ff729162226237e98d8f4ce0ebef47320a67be36b93028',
        '0739db0fd7952ce23fdb5c75ad646967fd145116a4e5111b8175dbb86e3d5b59',
        (46424, 46518, 46531, 46549, 46562, 46575)),
}


def images(app, signed, held, end):
    """Bind the live mapping sample to the exact signed output, including the inode."""
    obs = end['observation']
    require(set(signed) == set(package.IMAGES) and
            set(obs['mappings']) == {str(app/k) for k in signed}, 'Incomplete signed images')
    for rel, identity in signed.items():
        path = str(app/rel)
        sample, row = obs['mappings'][path], held[path]
        fields(row, 'device inode size sha256', 'Held image')
        require(sample['f'] == 'txt' and sample['n'] == identity['resolved'] == path and
                integer(row['inode'], 1) and integer(row['device']) and integer(row['size'], 1) and
                int(sample['i']) == row['inode'] and int(sample['D'], 16) == row['device'],
                'Wrong image mapping')
        exact(identity, dict(resolved=path, device=row['device'], inode=row['inode'], sha256=row['sha256']),
              'Signer and process image differ')
    return build.fingerprint(signed)


def processes(root, run, role, signed, pin):
    rows = read(run/'matrix.json')['cases']
    exact([r['pid'] for r in rows], list(pin.pids), 'Published process roster')
    exact([r['case'] for r in rows], [c['id'] for c in replay_focused.cases(role)], 'Published cases')
    observations = []
    for row in rows:
        base = run/row['case']
        data = {}
        for name in ('inputs.json', 'exit.json', 'request.json'):
            data[name] = read(base/name)
            require(sha(base/name) == row['hashes'][name], 'Changed process evidence')
        held, end, req = (data[name] for name in ('inputs.json', 'exit.json', 'request.json'))
        require(row['pid'] == end['pid'] and req['runId'] == row['runId'] and
                re.fullmatch('[0-9a-f]{32}', row['runId']) and row['receipt'] == pin.supervised and
                held[str(root/'supervised.json')]['sha256'] == pin.supervised and
                held[str(base/'request.json')]['sha256'] == row['hashes']['request.json'] and
                all(held[d['path']]['sha256'] == d['sha256'] for d in req['dlls']), 'Held input mismatch')
        token = images(root/'R03Isolated.app', signed, held, end)
        observations.append(dict(case=row['case'], pid=row['pid'], birth=end['observation']['before']['birth'],
                                 runId=row['runId'], imagesSha256=token, rawSha256=row['hashes']['raw.json'],
                                 exitSha256=row['hashes']['exit.json'], semantic=row['semantic']))
    return observations


def verify_role(role, generation):
    return verify_package(role, generation, PINS[role])


def audit(root, role, generation, record, package_sha):
    """Join the signed images and complete compiler plan before launch and at replay."""
    binding = generation.binding
    trial = str(build.POOL/src.TRIAL) if binding is None else binding.trial
    digest = build.PINS[role][0] if binding is None else binding.digest
    require(record['role'] == role and record['trial'] == trial, 'Trial or package role mismatch')
    exact(read(root/'generation.json'), dict(inputs=generation.inputs, trial=trial,
          trialSha256=digest, role=role), 'Different generation inputs')
    index = read(root/'action-index.json')
    sources = read(root/'native-inputs.json')
    require(index['packageSha256'] == package_sha, 'Wrong signed package')
    plan = src.compile_plan(root, role, generation, index, sources)
    result = package.verify(root, generation.project, generation.graph, record, index, sources)
    require(result['appFiles'] == 22 and result['objects'] == 283 and result['retained'] == [package.PREFS],
            'Different package size, objects or resource fallback')
    if binding is not None:
        require(build.fingerprint(read(root/'link-inputs.json')['libraries']) == binding.libraries,
                'Different link materials')
    return index, plan, result


def verify_package(role, generation, pin, *, capture_finding=False):
    """Check a receipt and matrix. Only verify_role uses prior published commitments."""
    root, run = build.POOL/pin.build, build.POOL/pin.run
    require(root.resolve(strict=True) == root and run.resolve(strict=True) == run, 'Original task paths required')
    paths = {root/'supervised.json': pin.supervised, root/'action-index.json': pin.index,
             run/'matrix.json': pin.matrix}
    require(all(sha(file(p)) == value for p, value in paths.items()), 'Published digest changed')
    record = read(root/'supervised.json')
    require(record['records']['action-index.json'] == pin.index, 'Action index mismatch')
    # This also verifies the signature, full record roster, per-action snapshots,
    # held files, process lifetimes, raw semantics and output hashes.
    require(replay_focused.replay(run, pin.matrix, root, pin.supervised, role,
                                  capture_finding=capture_finding, binding=generation.binding) == len(pin.pids),
            'Missing process coverage')
    profile = role if generation.binding is None else generation.binding.role
    index, plan, result = audit(root, profile, generation, record, pin.package)
    signed = result.pop('signedImages')
    observed = processes(root, run, role, signed, pin)
    require(all(sha(p) == value for p, value in paths.items()) and
            all(sha(file(root/p)) == value for p, value in record['records'].items()),
            'Receipt drift during comparison')
    return dict(pins=asdict(pin), counts=index['counts'], compilation=plan, package=result,
                signedSha256={k: v['sha256'] for k, v in signed.items()}, observations=observed)


def compare(reports):
    require(set(reports) == set(PINS), 'Incomplete profile set')
    require(len({r['compilation']['sharedInputsSha256'] for r in reports.values()}) == 1,
            'Different original sources or tools')
    for key in ('unsignedSha256', 'packageSha256'):
        require(len({r['package'][key] for r in reports.values()}) == 3, 'Indistinguishable profiles')
    require(len({r['signedSha256'][package.GAME] for r in reports.values()}) == 3, 'Reused GameAssembly')
    rows = [p for r in reports.values() for p in r['observations']]
    for field in ('case', 'pid', 'runId', 'rawSha256', 'exitSha256'):
        require(len({p[field] for p in rows}) == len(rows) == 14, 'Reused observation '+field)
    return dict(profiles=len(reports), processes=len(rows), mappings=len(rows)*len(package.IMAGES),
                supervisedActions=sum(sum(r['counts'].values()) for r in reports.values()))


def main():
    original = src.generation()
    results, errors = {}, []
    for role in PINS:
        try:
            results[role] = verify_role(role, original)
        except Exception:
            errors.append(role)
            print('Incomplete profile', role, file=sys.stderr)
            traceback.print_exc(file=sys.stderr)
    if errors:
        print(json.dumps(dict(result='Incomplete', completed=results, incomplete=errors,
                              buildAccepted=False, runtimeAcceptance=False), sort_keys=True))
        return 2
    totals = compare(results)
    require(original == src.generation(), 'Generation changed during reconciliation')
    print(json.dumps(dict(kind='R03IndexedProfileReplayV1', result='Reconciled', totals=totals,
                          trial=src.TRIAL, trialSha256=build.PINS[src.PROFILE][0], dagSha256=src.DAG,
                          repositories=src.GENERATION, journal=original.journal, profiles=results,
                          historicalCompilerReadsProven=False, continuousMappingProven=False,
                          buildAccepted=False, runtimeAcceptance=False), indent=2, sort_keys=True))
    return 0


if __name__ == '__main__':
    sys.exit(main())
