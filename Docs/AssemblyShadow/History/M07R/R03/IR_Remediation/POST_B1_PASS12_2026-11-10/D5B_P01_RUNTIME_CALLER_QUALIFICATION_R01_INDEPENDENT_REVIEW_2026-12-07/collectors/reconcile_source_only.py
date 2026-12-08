#!/usr/bin/env python3
"""Inert analysis of GitHub-Connector originals for qualification-design review.

Reads only this review's source-host copies. Does not import/execute fetched
project code, dispatch a process/fixture, or access any recorded Mac path.
"""
import ast
import base64
import hashlib
import json
from pathlib import Path
import sys
import zlib

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent


def pairs(rows):
    result = {}
    for key, value in rows:
        if key in result:
            raise ValueError('Duplicate JSON key: ' + key)
        result[key] = value
    return result


def read_json(path):
    return json.loads(path.read_bytes(), object_pairs_hook=pairs)


def pin(raw):
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
            'gitBlob': hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()}


config = read_json(ROOT / 'config.json')
packet = Path(config['packet'])
repo = ROOT / 'repo'
inputs = ROOT / 'inputs'
provenance = read_json(ROOT / 'live_provenance.json')
git = read_json(ROOT / 'git_tree_originals_complete.json')
retained = read_json(ROOT / 'retained_commits.json')
profile = read_json(repo / packet / 'QUALIFICATION_PROFILE.json')
checks = []


def check(name, condition):
    if not condition:
        raise AssertionError(name)
    checks.append({'check': name, 'result': 'Matched'})


H = json.loads(provenance['commit_H']['content'])
B = json.loads(provenance['commit_B']['content'])
check('H commit/tree/sole-parent', (H['sha'], H['tree']['sha'], [p['sha'] for p in H['parents']]) ==
      (config['H'], config['tree'], [config['B']]))
contract = read_json(repo / packet / 'PUBLICATION_CONTRACT.json')
check('B tree and publication contract parent', B['tree']['sha'] == contract['parentTree'] and B['sha'] == contract['soleParent'])
expected_heads = {'hybridclr_demo': config['H'], 'hybridclr': 'c3c232023724cbad565b85e9b2c3beea8ce2789a',
                  'hybridclr_unity': '948c0e3b4f8891481301770115e8ba4945eea6de', 'il2cpp_plus': '1268dd417ffe9090fcd9ea2d49542c97ed3cccb3'}
for name, sha in expected_heads.items():
    value = json.loads(provenance['ref_' + name]['content'])
    check('initial remote ' + name, value['object']['sha'] == sha and value['object']['type'] == 'commit' and value['ref'] == 'refs/heads/' + config['branch'])

for sha, tree in git['trees'].items():
    check('complete tree ' + sha, tree['sha'] == sha and not tree.get('truncated'))
    rows = sorted(tree['tree'], key=lambda item: item['path'].encode() + (b'/' if item['type'] == 'tree' else b''))
    raw = b''.join(item['mode'].lstrip('0').encode() + b' ' + item['path'].encode() + b'\0' + bytes.fromhex(item['sha']) for item in rows)
    check('recomputed tree ' + sha, hashlib.sha1(b'tree ' + str(len(raw)).encode() + b'\0' + raw).hexdigest() == sha)


def entry(root, path):
    current = root
    parts = path.split('/')
    for i, part in enumerate(parts):
        row = next(v for v in git['trees'][current]['tree'] if v['path'] == part)
        if i == len(parts) - 1:
            return row
        assert row['type'] == 'tree'
        current = row['sha']


def delta(old, new, prefix=''):
    left = {v['path']: v for v in git['trees'][old]['tree']} if old else {}
    right = {v['path']: v for v in git['trees'][new]['tree']} if new else {}
    result = []
    for name in sorted(set(left) | set(right)):
        x, y = left.get(name), right.get(name)
        if x and y and all(x[k] == y[k] for k in ('mode', 'type', 'sha')):
            continue
        path = prefix + name
        if (not x or x['type'] == 'tree') and (not y or y['type'] == 'tree'):
            result.extend(delta(x['sha'] if x else None, y['sha'] if y else None, path + '/'))
        else:
            result.append({'path': path, 'status': 'added' if not x else 'removed' if not y else 'modified',
                           'before': x, 'after': y})
    return result


full_delta = delta(B['tree']['sha'], H['tree']['sha'])
declared = sorted(contract['completeDelta'], key=lambda v: v['path'])
actual = sorted([{'path': v['path'], 'status': v['status']} for v in full_delta], key=lambda v: v['path'])
compare = provenance['delta']
check('tree-derived complete delta equals publication contract', actual == declared)
check('compare corroborates complete tree-derived delta', actual == sorted([{'path': v['filename'], 'status': v['status']} for v in compare['files']], key=lambda v: v['path']))
check('delta exactly 16 additions and 2 modifications', len(full_delta) == 18 and sum(v['status'] == 'added' for v in full_delta) == 16 and sum(v['status'] == 'modified' for v in full_delta) == 2)
check('delta stays under Docs/AssemblyShadow', all(v['path'].startswith('Docs/AssemblyShadow/') for v in full_delta))
check('added files only new qualification packet', all(v['path'].startswith(config['packet'] + '/') for v in full_delta if v['status'] == 'added'))
check('modified files only canonical prefixes', {v['path'] for v in full_delta if v['status'] == 'modified'} == {'Docs/AssemblyShadow/README.md', 'Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md'})

retrieved = read_json(ROOT / 'retrieved_files.json')
for path, expected in retrieved.items():
    actual_pin = pin((repo / path).read_bytes())
    check('H original bytes and tree ' + path, actual_pin == {k: expected[k] for k in ('bytes', 'sha256', 'gitBlob')} and entry(config['tree'], path)['sha'] == actual_pin['gitBlob'])

source_inputs = read_json(repo / packet / 'SOURCE_INPUTS.json')
check('21 declared exact-base inputs', len(source_inputs['files']) == 21 and source_inputs['ref'] == config['B'])
input_results = []
for row in source_inputs['files']:
    path = row['path']
    actual_pin = pin((inputs / path).read_bytes())
    check('input bytes and base tree ' + path, actual_pin == {k: row[k] for k in ('bytes', 'sha256', 'gitBlob')} and entry(B['tree']['sha'], path)['sha'] == actual_pin['gitBlob'])
    same = entry(config['tree'], path)['sha'] == actual_pin['gitBlob']
    check('input retention or declared prefix ' + path, same or path in {'Docs/AssemblyShadow/README.md', 'Docs/AssemblyShadow/Handoff/WEB_TO_LOCAL.md'})
    input_results.append({'path': path, 'basePin': actual_pin, 'unchangedAtH': same})

preservation = read_json(repo / packet / 'CANONICAL_PRESERVATION.json')
prefix_results = []
for row in preservation['primaryOwnedPrefixes']:
    old = (inputs / row['path']).read_bytes()
    new = (repo / row['path']).read_bytes()
    check('complete canonical suffix ' + row['path'], new.endswith(old))
    prefix = new[:len(new) - len(old)]
    check('canonical old/new/prefix pins ' + row['path'], pin(old) == row['oldPin'] and pin(new) == row['newPin'] and pin(prefix) == row['prefixPin'])
    prefix_results.append({'path': row['path'], 'entireOldFileIsExactSuffix': True, 'oldPin': pin(old), 'prefixPin': pin(prefix), 'newPin': pin(new)})
for row in preservation['localOwnedRecords']:
    check('Local-owned full original and identical H blob ' + row['path'], pin((inputs / row['path']).read_bytes()) == row['pin'] and entry(config['tree'], row['path']) == entry(B['tree']['sha'], row['path']))

reader_info = profile['reviewedReader']
source_path = reader_info['sourcePath']
launch_path = reader_info['launchPath']
source = (repo / source_path).read_bytes()
launch_raw = (repo / launch_path).read_bytes()
launch = json.loads(launch_raw, object_pairs_hook=pairs)
argv = launch['argv']
literal = argv[5].encode('ascii')
canonical_argv = (json.dumps(argv, ensure_ascii=True, sort_keys=True, separators=(',', ':')) + '\n').encode('ascii')
for field, raw in [('sourcePin', source), ('launchPin', launch_raw), ('literalArgumentPin', literal), ('canonicalArgvPin', canonical_argv)]:
    check('exact R05 ' + field, pin(raw) == reader_info[field])
source_root = retained[reader_info['sourceCommit']]['tree']['sha']
check('R05 original source tree', source_root == reader_info['sourceTree'])
for path in (source_path, launch_path):
    check('R05 original/P/base/H blob continuity ' + path, entry(source_root, path)['sha'] == entry(B['tree']['sha'], path)['sha'] == entry(config['tree'], path)['sha'])
check('exact seven-element launch', len(argv) == 7 and argv[:5] == ['/usr/bin/python3', '-I', '-S', '-B', '-c'] and argv[6] == '--anchors-stdin')
check('exact cwd and replacement environment', launch['cwd'] == reader_info['cwd'] == '/' and launch['environment'] == reader_info['environment'] == {'LANG': 'C', 'LC_ALL': 'C', 'PATH': '/usr/bin:/bin:/usr/sbin:/sbin'})

literal_ast = ast.parse(literal)
source_ast = ast.parse(source)
constants = {}
for node in literal_ast.body:
    if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and isinstance(node.value, ast.Constant):
        constants[node.targets[0].id] = node.value.value
check('bounded packed literal metadata', len(constants['_packed']) <= 65536 and constants['_expected_bytes'] == 156028 and constants['_expected_bytes'] <= 262144)
decoder = zlib.decompressobj()
decoded = decoder.decompress(base64.b85decode(constants['_packed'].encode('ascii')), constants['_expected_bytes'] + 1)
check('literal inert decode exact standalone bytes', decoded == source and hashlib.sha256(decoded).hexdigest() == constants['_expected_sha256'])
check('single complete compressed stream', decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail)
imports = sorted({a.name for t in (source_ast, literal_ast) for node in ast.walk(t) if isinstance(node, ast.Import) for a in node.names})
check('direct import seeds match profile, not full closure claim', imports == profile['runtimeMethod']['directSourceImports'] and not profile['runtimeMethod']['directImportListIsCompleteClosure'])
optional = [n for n in ast.walk(source_ast) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == 'getattr' and len(n.args) == 3 and isinstance(n.args[0], ast.Name) and n.args[0].id == 'os' and isinstance(n.args[1], ast.Constant) and n.args[1].value == 'O_CLOEXEC' and isinstance(n.args[2], ast.Constant) and n.args[2].value == 0]
check('O_CLOEXEC optional source uses found', len(optional) == 2)

symbols = {}
for node in source_ast.body:
    if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in {'FileSetReader', 'fs_fingerprint', 'strict_json', 'pin_bytes', 'canonical_json', 'id_runtime', 'id_admission', 'id_project_identity', 'rc_runtime_preflight', 'rc_read_anchor_stdin', 'rc_reconcile_records', 'main'}:
        symbols[node.name] = {'startLine': node.lineno, 'endLine': node.end_lineno, 'astSha256': hashlib.sha256(ast.dump(node, include_attributes=False).encode()).hexdigest()}

r04_path = 'Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/resume/p01_resume_r04.py'
r04_commands_path = 'Tools/AssemblyShadow/R03IR/D5Local/P01CaptureV1/resume/COMMANDS_R04.json'
r04_root = retained['91e580cdc0d2d7fa561c4f194f2e926980542026']['tree']['sha']
for path in (r04_path, r04_commands_path):
    check('R04 original/base/H blob continuity ' + path, entry(r04_root, path)['sha'] == entry(B['tree']['sha'], path)['sha'] == entry(config['tree'], path)['sha'] == pin((repo / path).read_bytes())['gitBlob'])
old_review = 'Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10/D5B_P01_RECONCILIATION_READER_R05_INDEPENDENT_REVIEW_2026-12-07/INDEPENDENT_REVIEW.md'
check('independent R05 review original/base/H continuity', entry(retained['b03c3bad8f87c864298b6593f036578da3ed36e7']['tree']['sha'], old_review)['sha'] == entry(B['tree']['sha'], old_review)['sha'] == entry(config['tree'], old_review)['sha'])

packet_json = sorted((repo / packet).glob('*.json'))
for path in packet_json:
    read_json(path)
check('all nine packet JSON parsed without duplicate keys', len(packet_json) == 9)
cases = read_json(repo / packet / 'REVIEW_CASES.json')
rows = cases['cases']
check('25 unique planned cases, 9 runtime/16 caller', len(rows) == len({v['id'] for v in rows}) == 25 and sum(v['id'].startswith('RA-') for v in rows) == 9 and sum(v['id'].startswith('CQ-') for v in rows) == 16)
check('case outcomes are planned, never executed or admission', all(v['status'] == 'PlannedReviewCase_NotExecuted' and not v['conformingConditionAloneAuthenticatesRealEvidence'] and not v['syntheticMacExecutionRequiredByThisRecord'] for v in rows))
check('paired conditions and refusal reasons for every case', all(v['conformingCondition'] and v['counterexample'] and v['expectedCounterexampleDisposition'] == 'RequirementNotEstablished_Stop' and v['proposedReason'] for v in rows))
check('exact source/host/API/Mac evidence classes', set(profile['qualificationEvidenceLevels']) == {'S', 'H', 'A', 'M'})
check('case levels retain actual applicability', all(v['requiredEvidenceLevels'] == (['S', 'M'] if v['id'].startswith('RA-') else ['S', 'H', 'A', 'M']) for v in rows))
binding = read_json(repo / packet / 'FACILITY_BINDING.template.json')
check('actual subjects remain unbound', binding['runtimeObserver']['state'] == binding['outerCaller']['state'] == 'Unbound' and profile['unresolved']['runtimeAdmission'] == profile['unresolved']['callerQualification'] == 'NotEstablished')
check('carried anchor null references are explicit redactions', binding['carriedEstablishedEvidence']['theseNullReferencesArePublicRedactionsNotMissingAnchorValues'] is True and binding['carriedEstablishedEvidence']['indexSeparatePriorLengthMayBeNull'] is True and binding['carriedEstablishedEvidence']['admissionOrApprovalLengthReportedMissing'] is False)
check('five carried anchors privately established', len(profile['carryForward']['mandatoryPriorAnchors']) == 5 and all(v == 'EstablishedByLocalPrivateEvidenceReport' for v in profile['carryForward']['mandatoryPriorAnchors'].values()))
expected_lengths = {'index': 'Unavailable_NullPermitted', 'admission': 'EstablishedByLocalPrivateEvidenceReport', 'approval': 'EstablishedByLocalPrivateEvidenceReport'}
check('index-only unavailable separate prior length', profile['carryForward']['separatePriorByteLengths'] == expected_lengths)
for name, value in [('profile', profile), ('facility template', binding), ('planned cases', cases)]:
    check('retained closed gates ' + name, value['gates'] == profile['gates'] and value['gates']['production'] == 'CLOSED_NO_LOCAL_EXECUTION' and value['gates']['D5BLocalExecution'] == 'NotAuthorized' and value['gates']['approvedEnvelopeGitBlob'] is None and value['gates']['realPlayerCellsNoCoverage'] == 18)
check('design pass is not actual admission or authority', not profile['qualificationDesignPassAdmitsActualRuntimeOrCaller'] and not binding['assessment']['actualRuntimeAdmitted'] and not binding['assessment']['actualCallerQualified'] and not binding['assessment']['readerInvocationAuthorized'])
check('current Local effects zero', all(v in (0, False) for v in profile['currentLocalEffects'].values()))
check('normal result remains Partial/2 with historical gap', profile['callerMethod']['expectedNormalReaderResult'] == {'readerResult': 'VerifiedSelectedRecords', 'result': 'Partial', 'exitCode': 2, 'mandatoryGap': 'WholeR04WrapperDigestNotRecorded', 'completeExitZeroAccepted': False})
limits = profile['callerMethod']['limits']
check('caller bounds fixed at 300+5+5, 32768/4096/8192', (limits['totalProcessDeadlineSeconds'], limits['cleanupAdditionalSeconds'], limits['termGraceSeconds'], limits['killReapDrainSeconds'], limits['stdoutBytesMaximum'], limits['stderrPrivateBytesMaximum'], limits['privateCallerReceiptAsciiBytesMaximum']) == (300, 10, 5, 5, 32768, 4096, 8192))

result = {
    'schemaVersion': 1,
    'kind': 'IndependentInertSourceAndGitReconciliation',
    'requestId': profile['requestId'],
    'scope': 'SourceAndDesignOnly_NoFetchedCodeExecution',
    'reviewedH': config['H'], 'reviewedTree': config['tree'], 'soleParent': config['B'], 'parentTree': B['tree']['sha'],
    'gitTreeObjectsRecomputed': len(git['trees']), 'pathResolutions': len(git['resolutions']),
    'completeDelta': full_delta,
    'canonicalSuffixes': prefix_results,
    'localOwnedRecords': preservation['localOwnedRecords'],
    'authenticatedPrimaryInputPins': input_results,
    'sourcePin': pin(source), 'launchPin': pin(launch_raw), 'literalArgumentPin': pin(literal), 'canonicalArgvPin': pin(canonical_argv),
    'decodedLiteralEqualsSource': True, 'singleCompressedStreamComplete': True,
    'sourceAstSymbols': symbols, 'sourceAndLiteralDirectImports': imports,
    'directImportSeedsAreNotCompleteDependencyClosure': True,
    'plannedCases': {'runtime': 9, 'caller': 16, 'total': 25, 'executed': 0},
    'checks': checks, 'checkCount': len(checks), 'failedChecks': 0,
    'initialRemoteHeads': expected_heads,
    'projectCodeExecuted': False, 'fixturesExecuted': False, 'readerExecuted': False, 'actualRuntimeAdmitted': False,
    'actualCallerQualified': False, 'macReadOrProcessPerformed': False, 'localPublicationPerformed': False,
    'production': 'CLOSED_NO_LOCAL_EXECUTION'
}
(ROOT / 'independent_static_evidence.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n')
print(json.dumps({k: result[k] for k in ('reviewedH', 'reviewedTree', 'soleParent', 'gitTreeObjectsRecomputed', 'pathResolutions', 'checkCount', 'failedChecks', 'plannedCases', 'projectCodeExecuted', 'production')}, indent=2))
