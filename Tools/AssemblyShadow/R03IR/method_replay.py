"""Reconcile a new M matrix to caller-recorded digests. Never launch or rebuild."""
import argparse
import json
from pathlib import Path
import uuid

from build_capture import file, read, require, sha
from batch_contract import integer
import method_contracts as methods
import role_replay as roles
import role_sources as src

# Original Release ON material and journal also used for the H/B/J comparison at df94d2dd.
SHARED = 'b0fe11ad56635d33bbcc38a23904699b69d16bcb6896ed1f8abaa7448acf476f'
JOURNAL = 'ed8c7c30589750ab5bea2524956ff903e76a1a336ca2df02bbfbce6e3011074b'


def replay(run, matrix, control, package):
    for path in (run, control):
        require(path.parent == roles.build.POOL and str(uuid.UUID(path.name)) == path.name and
                path.resolve(strict=True) == path, 'Original pool UUID required')
    require(run != control and sha(file(run/'matrix.json')) == matrix and
            sha(file(control/'supervised.json')) == package, 'External digest mismatch')
    record = read(control/'supervised.json')
    index = file(control/'action-index.json')
    require(record['role'] == methods.ROLE and sha(index) == record['records'][index.name], 'Wrong method package')
    rows = read(run/'matrix.json')['cases']
    require(sha(file(run/'matrix.json')) == matrix, 'Changed matrix')
    pids = [row['pid'] for row in rows]
    require(len(set(pids)) == len(rows) == len(methods.CASES) == 20 and
            all(integer(p, 1) for p in pids), 'Invalid process roster')
    pin = roles.Pin(control.name, run.name, record['records'][index.name], read(index)['packageSha256'],
                    package, matrix, tuple(pids))
    generation = src.generation()
    require(generation.journal == JOURNAL, 'Different generation journal')
    report = roles.verify_package(methods.ROLE, generation, pin, capture_finding=True)
    require(report['compilation']['sharedInputsSha256'] == SHARED and
            set(report['compilation']['derived']) == {'279'} and report['compilation']['compilers'] == 285,
            'Original inputs differ from indexed Release')
    for field in ('runId', 'rawSha256', 'exitSha256'):
        require(len({r[field] for r in report['observations']}) == 20, 'Repeated observation')
    require(generation == src.generation(), 'Generation drift')
    result = methods.compare(report['observations'])
    return dict(kind='R03MethodReplayV1', result=result, trial=src.TRIAL,
                trialSha256=src.build.PINS[methods.ROLE][0], journal=JOURNAL, profile=report,
                physicalRemapCases=len(methods.PAIRED), separateDefinitionPairs=len(methods.SHAPES),
                processes=20, sampledMappings=60, historicalCompilerReadsProven=False,
                continuousMappingProven=False, buildAccepted=False, runtimeAcceptance=False)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('run', 'matrix', 'control', 'package'):
        parser.add_argument(arg, type=Path if arg in ('run', 'control') else str)
    report = replay(**vars(parser.parse_args()))
    print(json.dumps(report, sort_keys=True, indent=2))
    if report['result'] == 'ReturnRequired':
        raise SystemExit(2)
