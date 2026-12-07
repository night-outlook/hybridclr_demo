"""Independent static evidence reconciliation; does not execute project code."""
from pathlib import Path
import ast
from collections import Counter
import hashlib
import json
import re

WORK = Path('/workspace/scratch/309f681f471f')
ROOT = WORK / 'p01r05_review/repo'
BASE = WORK / 'p01r04_review/repo'
PACKET = Path('Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_RECONCILIATION_READER_R05_2026-12-07')
TOOL = Path('Tools/AssemblyShadow/R03IR/D5Local/P01ReconcileV1')
OUT = WORK / 'p01r05_review/r05_evidence_audit.json'

def read_json(name):
    return json.loads((ROOT / PACKET / name).read_bytes())

def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'gitBlob': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}

def pins(row):
    return {k: row[k] for k in ('bytes', 'sha256', 'gitBlob')}

def rows_by_path(rows):
    result = {r['path']: r for r in rows}
    assert len(result) == len(rows), 'Duplicate path in manifest'
    return result

def verify_rows(root, rows):
    for row in rows:
        assert pin((root / row['path']).read_bytes()) == pins(row), row['path']
    return len(rows)

def methods(root):
    result = {}
    for path in sorted((root / TOOL / 'tests').glob('test_*.py')):
        tree = ast.parse(path.read_bytes())
        for cls in tree.body:
            if isinstance(cls, ast.ClassDef):
                for node in cls.body:
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith('test_'):
                        name = f'{path.stem}.{cls.name}.{node.name}'
                        assert name not in result
                        result[name] = ast.dump(node, include_attributes=False)
    return result

def cases(raw):
    result = []
    for short, full, outcome in re.findall(rb'^(test_\S+) \((test_\S+)\) \.\.\. (.+)$', raw, re.M):
        assert short.decode() == full.decode().split('.')[-1]
        result.append({'method': full.decode(), 'outcome': outcome.decode()})
    assert len(result) == len(set(r['method'] for r in result)), 'Duplicate test execution'
    return result

receipt = read_json('SOURCE_PUBLICATION_RECEIPT.json')
static = read_json('SOURCE_HOST_STATIC.json')
verification = read_json('VERIFICATION.json')
inputs = read_json('SOURCE_INPUTS.json')
regression = read_json('REGRESSION_EVIDENCE.json')
regmap = read_json('REGRESSION_MAP.json')
P = 'a9e0901e4675157a6bb5e19668aff215a9b8f31b'
TREE = 'a02649b158112e78877a3b04849df0e6757ece5a'
INCOMING = '04da2f9aec00e122dc4f59a638b6d9a05bbf929e'
for item in (receipt, static, verification):
    assert item['sourceCommit'] == P and item['sourceTree'] == TREE
assert receipt['publicationParent'] == verification['publicationParent'] == inputs['incomingHandoffCommit'] == INCOMING
assert regression['incomingCommit'] == regmap['incomingCommit'] == INCOMING
assert regression['exactSourceCommit'] == P and regression['exactSourceTree'] == TREE

current_rows = receipt['files'] + receipt['unchangedInputs']
assert current_rows == static['authenticatedFilesBeforeAndAfter']
assert len(receipt['files']) == 15 and len(receipt['unchangedInputs']) == 38
current = rows_by_path(current_rows)
incoming = rows_by_path(inputs['files'])
assert len(current) == 53 and len(incoming) == 45
assert verify_rows(ROOT, current_rows) == 53
assert verify_rows(BASE, inputs['files']) == 45
assert {r['path'] for r in receipt['unchangedInputs']} == set(current) & set(incoming) - {r['path'] for r in receipt['files']}
for row in receipt['unchangedInputs']:
    assert pins(row) == pins(incoming[row['path']])
assert {r['path'] for r in receipt['files'] if r['status'] == 'modified'} == set(incoming) - {r['path'] for r in receipt['unchangedInputs']}
assert sorted(receipt['completeSourceDelta'], key=lambda r:r['path']) == sorted([{'path': r['path'], 'status': r['status']} for r in receipt['files']], key=lambda r:r['path'])
assert pins(receipt['standalone']) == pin((ROOT / TOOL / 'p01_reconcile_v1.py').read_bytes())
assert pins(receipt['launchSpecification']) == pin((ROOT / TOOL / 'LAUNCH_SPEC.json').read_bytes())

old_methods, new_methods = methods(BASE), methods(ROOT)
added = sorted(set(new_methods) - set(old_methods))
removed = sorted(set(old_methods) - set(new_methods))
modified = sorted(name for name in old_methods.keys() & new_methods.keys() if old_methods[name] != new_methods[name])
assert (len(old_methods), len(new_methods), len(added), modified, removed) == (228, 234, 6, [], [])
assert static['testMethods'] == {'incoming': 228, 'current': 234, 'unchangedAst': 228, 'modified': [], 'added': added, 'removed': []}
assert sorted(name for f in regmap['findings'] for name in f['newTests']) == added
old_files = sorted((BASE / TOOL / 'tests').glob('*.py'))
preserved = []
for path in old_files:
    rel = str(path.relative_to(BASE))
    assert path.read_bytes() == (ROOT / rel).read_bytes()
    preserved.append({'path': rel, **pin(path.read_bytes())})
assert len(preserved) == 8 and preserved == static['allEightIncomingTestAndHelperFilesByteIdentical']
normalizations = {}
for rel in ('build_bundle.py', 'parts/entry.py'):
    normalized = (ROOT / TOOL / rel).read_bytes().replace(b'1.0.3', b'1.0.2').replace(b'RECONCILIATION-READER-R05', b'RECONCILIATION-READER-R04')
    assert normalized == (BASE / TOOL / rel).read_bytes()
    normalizations[rel] = True
grammar = sorted((ROOT / TOOL).rglob('*.py'))
for path in grammar:
    ast.parse(path.read_bytes(), filename=str(path), feature_version=(3,9))
assert len(grammar) == 17
assert static['python39GrammarFiles'] == [str(p.relative_to(ROOT)) for p in grammar]

run = verification['runs'][0]
for stream in ('stdout', 'stderr'):
    row = run[stream]
    assert pin((ROOT / PACKET / row['path']).read_bytes()) == pins(row)
stderr = (ROOT / PACKET / run['stderr']['path']).read_bytes()
full_cases = cases(stderr)
assert {r['method'] for r in full_cases} == set(new_methods)
assert len(full_cases) == 234 and all(r['outcome'] == 'ok' for r in full_cases)
assert re.search(rb'Ran 234 tests in 4\.745s\s+OK\s*$', stderr)
module_counts = dict(sorted(Counter(r['method'].split('.')[0] for r in full_cases).items()))
assert module_counts == run['tests']['modules']
assert run['exitCode'] == 0 and run['tests']['run'] == run['tests']['passed'] == 234
assert all(run['tests'][k] == 0 for k in ('failures','errors','skipped'))
assert (ROOT / PACKET / run['stdout']['path']).read_bytes() == b''

collectors = {}
verify_collector = verification['evidenceCollector']
assert pin((ROOT / PACKET / verify_collector['path']).read_bytes()) == pins(verify_collector)
collectors['publishedVerification'] = pins(verify_collector)
focus_collector_pin = pin((ROOT / PACKET / 'collectors/run_regressions.py').read_bytes())
collectors['focusedRegression'] = focus_collector_pin
expected_reader_paths = {str(p.relative_to(ROOT)) for p in (ROOT / TOOL).rglob('*') if p.is_file() and p.suffix in ('.py','.json')}
assert len(expected_reader_paths) == 19
focused = []
for phase in regression['phases']:
    meta_path = Path(phase['record'])
    meta = read_json(meta_path)
    assert meta['collector'] == focus_collector_pin
    assert len(meta['sourceFiles']) == 19 and set(meta['sourceFiles']) == expected_reader_paths
    assert meta['sourceFilesUnchanged'] is True
    for path, row in meta['sourceFiles'].items():
        ref_root = BASE if phase['phase'] == 'incoming_red' and path in incoming else ROOT
        assert pin((ref_root / path).read_bytes()) == row, path
    for stream in ('stdout', 'stderr'):
        row = meta[stream]
        assert pin((ROOT / PACKET / meta_path.parent / row['path']).read_bytes()) == pins(row)
    raw = (ROOT / PACKET / meta_path.parent / meta['stderr']['path']).read_bytes()
    phase_cases = cases(raw)
    assert phase_cases == phase['cases']
    assert sorted(row['method'] for row in phase_cases) == added
    assert meta['exitCode'] == phase['exitCode']
    counts = dict(Counter(row['outcome'] for row in phase_cases))
    if phase['phase'] == 'incoming_red':
        assert counts == {'ok': 2, 'FAIL': 4}
        assert raw.count(b'AssertionError: ReconcileError not raised') == 4
        assert re.search(rb'Ran 6 tests in 0\.284s\s+FAILED \(failures=4\)\s*$',raw)
        assert all('failed_remains_verified_partial' in row['method'] for row in phase_cases if row['outcome'] == 'ok')
    else:
        assert counts == {'ok':6}
        assert re.search(rb'Ran 6 tests in 0\.256s\s+OK\s*$',raw)
    assert (ROOT / PACKET / meta_path.parent / meta['stdout']['path']).read_bytes() == b''
    focused.append({'phase': phase['phase'], 'inputCount': len(meta['sourceFiles']), 'outcomes': counts,
                    'cases': phase_cases, 'sourceIdentity': '17 exact incoming reader files plus 2 exact new test overlays' if phase['phase']=='incoming_red' else '19 exact P reader files',
                    'rawStreamPinsMatched': True, 'collectorPinMatched': True})

summary = {
    'kind': 'IndependentR05StaticEvidenceReconciliation',
    'sourceCommit': P, 'sourceTree': TREE, 'publicationParent': INCOMING,
    'scope': 'Static reading, byte hashing, AST comparison and log accounting only; project code and test suites not executed by this subreview',
    'allChecksPassed': True,
    'currentInputFilesMatched': 53,
    'incomingInputFilesMatchedAgainstPriorReviewOriginals': 45,
    'currentSplit': {'sourceDelta':15,'retainedInputs':38},
    'currentInputPinsEqualReceiptAndStaticReport': True,
    'incomingSplit': {'retainedInputs':38,'modifiedReaderFiles':7},
    'testMethods': {'incoming':228,'current':234,'unchangedAst':228,'modified':modified,'removed':removed,'added':added},
    'preservedTestAndHelperFiles':preserved,
    'python39GrammarCount':17,
    'metadataNormalizationMatches':normalizations,
    'fullPublishedEvidence': {'methodCount':234,'outcomes':{'ok':234},'methodSetExactlyEqualsDefinitions':True,'allSixAddedMethodsPresent':True,'modules':module_counts,'stdoutBytes':0,'stderr':pins(run['stderr'])},
    'focusedEvidence':focused,
    'collectors':collectors,
    'collectorLimits':[
        'Fresh-fetch operations and immutable Git object identity are outside collector code; root review independently verifies repository trees, parentage and fetched objects.',
        'verify_published_source.py accepts a temporary _verification_manifest.json and compares BASE test bytes without separately authenticating BASE inside that collector. Independent current 53-file and incoming 45-file recomputation closes the static identity comparison within this review.',
        'Archived focused candidate GREEN is prepublication evidence; its 19 reader pins equal immutable P. The separately archived published-source run is the full 234-method evidence.',
        'Python 3.9 AST feature_version establishes grammar parsing only, not runtime matrix coverage.',
        'Logs and collector hashes establish internal consistency; fresh execution is reserved to the root reviewer and is distinct evidence.'
    ],
    'excludedScope':['Actual Mac/P01 archive','Local invocation or publication','Capture/selfcheck execution','Unity/native/Player execution','CI','Remote mutations']
}
OUT.write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k not in ('preservedTestAndHelperFiles','collectors','focusedEvidence','collectorLimits','excludedScope')},indent=2))
