"""Replay only the explicitly authorized new pure synthetic unittest suite.

This collector uses source-host copies of three Git-authenticated P files.
It does not execute the R05 reader, selfcheck, provider or any Mac operation.
"""
import hashlib
import json
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
config = json.loads((ROOT / 'config.json').read_text())
identity = json.loads((ROOT / 'repo' / config['packet'] / 'SOURCE_IDENTITY.json').read_text())
exact = ROOT / 'exact_source' / 'hybridclr_demo'
exact.mkdir(parents=True, exist_ok=False)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'gitBlob': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}


before = []
for row in identity['files']:
    raw = (ROOT / 'repo' / row['path']).read_bytes()
    assert pin(raw) == {k: row[k] for k in ('bytes', 'sha256', 'gitBlob')}
    target = exact / row['path']
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(raw)
    before.append({'path': row['path'], **pin(target.read_bytes())})

argv = [sys.executable, '-I', '-B', '-m', 'unittest', 'discover', '-s',
        config['implementation'], '-p', 'test_runtime_plan_v1.py', '-v']
started = time.monotonic()
completed = subprocess.run(argv, cwd=exact, stdin=subprocess.DEVNULL,
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                           timeout=60, check=False)
elapsed = time.monotonic() - started
(ROOT / 'independent_unittest.stdout.txt').write_bytes(completed.stdout)
(ROOT / 'independent_unittest.stderr.txt').write_bytes(completed.stderr)
after = [{'path': row['path'], **pin((exact / row['path']).read_bytes())} for row in identity['files']]
assert before == after
text = completed.stderr.decode('utf-8')
methods = re.findall(r'^(test_\S+) \(([^)]+)\) \.\.\. (.+)$', text, re.MULTILINE)
reported = re.search(r'^Ran (\d+) tests in ([0-9.]+)s$', text, re.MULTILINE)
evidence = {
    'schemaVersion': 1, 'kind': 'IndependentExactSourcePureSuiteReplay',
    'requestId': 'D5B-P01-RUNTIME-PLAN-VALIDATOR-R01',
    'sourceCommit': config['P'], 'sourceTree': config['Ptree'], 'soleParent': config['B'],
    'evidencePublicationReviewed': config['H'],
    'host': {'kind': 'SourceHost_NotMacAdmission', 'pythonVersion': sys.version,
             'executable': sys.executable, 'platform': platform.system(), 'machine': platform.machine()},
    'command': {'argv': argv, 'cwd': str(exact), 'stdin': 'DEVNULL',
                'environment': 'InheritedSourceHostEnvironment_NotR05Environment', 'timeoutSeconds': 60,
                'transport': 'PythonSubprocessRun_SeparateCompleteBytePipes'},
    'process': {'returnCode': completed.returncode,
                'normalExit': completed.returncode if completed.returncode >= 0 else None,
                'signal': -completed.returncode if completed.returncode < 0 else None,
                'timedOut': False, 'directChildReaped': True, 'completeCapture': True,
                'truncated': False, 'elapsedSeconds': elapsed},
    'streams': {'stdout': {'path': 'independent_unittest.stdout.txt', **pin(completed.stdout)},
                'stderr': {'path': 'independent_unittest.stderr.txt', **pin(completed.stderr)},
                'interpretation': 'unittest progress stream; not reader stderr or caller qualification'},
    'methods': [{'method': m, 'qualified': q, 'status': s} for m, q, s in methods],
    'tests': {'reported': int(reported.group(1)) if reported else None, 'listedMethods': len(methods),
              'failures': sum(s == 'FAIL' for _, _, s in methods),
              'errors': sum(s == 'ERROR' for _, _, s in methods),
              'skips': sum(s.startswith('skipped') for _, _, s in methods),
              'allListedMethodsOk': all(s == 'ok' for _, _, s in methods),
              'finalSummaryOk': text.endswith('\nOK\n')},
    'sourceBefore': before, 'sourceAfter': after, 'sourceUnchanged': before == after,
    'actualRuntimeCallerQualificationRowsClosed': 0,
    'providerFixtureExecuted': False, 'readerOrSelfcheckExecuted': False,
    'macOperationPerformed': False, 'privateAnchorRead': False,
    'production': 'CLOSED_NO_LOCAL_EXECUTION'
}
(ROOT / 'independent_execution.json').write_text(json.dumps(evidence, indent=2) + '\n')
print(json.dumps({'host': evidence['host'], 'process': evidence['process'], 'streams': evidence['streams'],
                  'tests': evidence['tests'], 'sourceUnchanged': evidence['sourceUnchanged']}, indent=2))
assert completed.returncode == 0 and reported and int(reported.group(1)) == 101
assert len(methods) == 101 and all(s == 'ok' for _, _, s in methods) and text.endswith('\nOK\n')
