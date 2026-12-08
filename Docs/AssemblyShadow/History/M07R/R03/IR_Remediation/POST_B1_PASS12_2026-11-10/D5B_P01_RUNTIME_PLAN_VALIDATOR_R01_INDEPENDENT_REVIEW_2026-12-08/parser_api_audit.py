"""Inert parser/API audit. Parses original source as data; never imports it."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT / 'repo'
IMPL = 'Tools/AssemblyShadow/R03IR/D5Local/P01RuntimePlanV1/'
PACKET = 'Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_RUNTIME_PLAN_VALIDATOR_R01_2026-12-08/'
identity = json.loads((REPO / PACKET / 'SOURCE_IDENTITY.json').read_text())
pins = []
for expected in identity['files']:
    raw = (REPO / expected['path']).read_bytes()
    actual = {'path': expected['path'], 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
              'gitBlob': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}
    assert actual == expected
    pins.append(actual)

source = (REPO / IMPL / 'runtime_plan_v1.py').read_bytes()
tests = (REPO / IMPL / 'test_runtime_plan_v1.py').read_bytes()
tree = ast.parse(source)
test_tree = ast.parse(tests)
imports = sorted(a.name for n in tree.body if isinstance(n, ast.Import) for a in n.names)
assert imports == ['hashlib', 'json', 're']
assert not any(isinstance(n, ast.ImportFrom) for n in tree.body)
values = {}
for n in tree.body:
    if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name):
        try:
            values[n.targets[0].id] = ast.literal_eval(n.value)
        except (ValueError, TypeError):
            pass
assert values['__all__'] == ('validate_candidate_plan', 'provider_adapter_status')
limits = {k: values[k] for k in ('_INPUT_BYTES_MAXIMUM', '_JSON_DEPTH_MAXIMUM', '_JSON_NODES_MAXIMUM', '_STRING_BYTES_MAXIMUM', '_RESULT_BYTES_MAXIMUM')}
assert limits == {'_INPUT_BYTES_MAXIMUM': 131072, '_JSON_DEPTH_MAXIMUM': 24, '_JSON_NODES_MAXIMUM': 16384, '_STRING_BYTES_MAXIMUM': 2048, '_RESULT_BYTES_MAXIMUM': 2048}
functions = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
assert [a.arg for a in functions['validate_candidate_plan'].args.args] == ['profile_bytes', 'plan_bytes', 'expected_profile_sha256']
adapter = functions['provider_adapter_status']
assert not adapter.args.args and not adapter.args.vararg and not adapter.args.kwarg
assert len(adapter.body) == 2 and isinstance(adapter.body[1], ast.Return)
assert ast.dump(adapter.body[1].value, include_attributes=False) == "Call(func=Name(id='_result', ctx=Load()), args=[Constant(value='Unavailable')], keywords=[])"
result_assignment = next(n for n in functions['_result'].body if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id == 'result')
result_keys = [n.value for n in result_assignment.value.keys]
fixed = {k.value: v.value for k, v in zip(result_assignment.value.keys, result_assignment.value.values) if isinstance(v, ast.Constant)}
assert all(fixed[k] is False for k in ('candidateBound', 'runtimeAdmitted', 'callerQualified', 'readerInvocationAuthorized'))
assert fixed['providerAdapter'] == 'Unavailable' and fixed['claim'] == 'SuppliedDeclarationsOnly' and fixed['production'] == 'CLOSED_NO_LOCAL_EXECUTION'
classes = {n.name: [f.name for f in n.body if isinstance(f, ast.FunctionDef) and f.name.startswith('test_')] for n in test_tree.body if isinstance(n, ast.ClassDef)}
symbol_names = ['_result', '_check_nesting', '_decoded_pairs', '_parse_integer', '_parse_float', '_check_parsed_tree', '_parse_json', '_reader_binding', '_validate_plan', 'validate_candidate_plan', 'provider_adapter_status']
symbols = {name: {'startLine': functions[name].lineno, 'endLine': functions[name].end_lineno,
                  'astSha256': hashlib.sha256(ast.dump(functions[name], include_attributes=False).encode()).hexdigest()} for name in symbol_names}
output = {
    'kind': 'IndependentInertParserApiAudit',
    'reviewedSourceCommit': identity['sourceCommit'], 'reviewedSourceTree': identity['sourceTree'],
    'reviewedEvidenceCommit': '041c8d38be2714fbe9273f8e37a02827730dedc7',
    'matchedSourcePins': pins,
    'imports': imports, 'publicApi': list(values['__all__']), 'formatLimits': limits,
    'fixedResultKeys': result_keys, 'fixedResultValues': fixed, 'adapterArguments': [],
    'adapterReturn': 'Unconditional _result(Unavailable)', 'symbols': symbols,
    'publicContractTestMethods': classes['PublicContractTests'], 'parserTestMethods': classes['ParsingTests'],
    'newProjectSuiteExecutedByThisAudit': False, 'fetchedSourceImportedOrExecuted': False,
    'newCounterexamplesExecuted': False, 'macOrProviderOperations': False,
    'materialParserApiFindings': [], 'recommendationWithinAssignedScope': 'PassRuntimePlanValidatorSourceOnly',
    'candidateBound': False, 'runtimeAdmitted': False, 'callerQualified': False,
    'readerInvocationAuthorized': False, 'production': 'CLOSED_NO_LOCAL_EXECUTION'
}
(ROOT / 'parser_api_audit.json').write_text(json.dumps(output, indent=2) + '\n')
print(json.dumps({'sourcePinsMatched': len(pins), 'imports': imports, 'publicTestsInspected': len(classes['PublicContractTests']), 'parserTestsInspected': len(classes['ParsingTests']), 'materialFindings': 0, 'projectExecution': False}, indent=2))
