"""Non-authorizing offline comparison of one completed diagnostic run.

Import from the demo root as Tools.AssemblyShadow.Maintenance.TerminalEvidence.
The caller owns authenticated launch, stream, binding and final custody evidence.
"""
import hashlib
import re
from . import diagnostics
import json

from ...R03IR import verify_captured_generic_native as native
from ...R03IR import verify_first_error_b1 as first
from .check_trace import REASON, canonical, check_trace, invalid, require, unique


def compare(*, request_bytes, held_dll_path, nonce, fixture_sha256, pid, tid, exit_code, physical, b1,
            data, stderr, bindings, recovery, general, execution, sealed_hashes):
    require(type(exit_code) is int and exit_code == 0, 'process exit')
    require(type(pid) is int and pid > 1, 'process identity')
    streams = dict(request=request_bytes, physical=physical, b1=b1, calls=data, stderr=stderr)
    require(all(type(v) is bytes and v for v in streams.values()), 'missing companion')
    digests = {k: hashlib.sha256(v).hexdigest() for k, v in streams.items()}
    require(type(sealed_hashes) is dict and sealed_hashes == digests, 'final hashes')
    request = json.loads(request_bytes.decode(), object_pairs_hook=unique, parse_constant=invalid)
    require(type(request) is dict and request.get('runId') == nonce
            and type(request.get('schemaVersion')) is int and request['schemaVersion'] == 1,
            'request identity')
    require(type(nonce) is str and re.fullmatch('[a-f0-9]{32}', nonce)
            and fixture_sha256 == diagnostics.FIXTURE
            and set(request) == {'schemaVersion','runId','caseId','stimulus','baselineId','dllPath','dllSha256'}
            and request['baselineId'] == diagnostics.BASELINE
            and request['dllPath'] == held_dll_path and type(held_dll_path) is str
            and held_dll_path.startswith('/') and held_dll_path.endswith('/Methods.dll'), 'fixture identity')
    diagnostics.validate(general, execution, nonce)
    require(type(recovery) is dict and recovery.get('retainedBytes') == 2560, 'fixture size')
    native.verify(physical, request, expected_pid=pid, expected_owner='Assembly-CSharp',
                  expected_fixture_sha256=fixture_sha256)
    require(native.strict_load(physical)['physicalTypeIndex'] == 1, 'physical type')
    require(canonical(native.strict_load(physical)['nativeRecovery']) == canonical(recovery),
            'physical recovery')
    require(b1.endswith(b'\n') and b1.count(b'\n') == 1 and b'\r' not in b1, 'B1 framing')
    first.verify_record(first.decode(b1), request, 'captured-generic', pid, REASON)
    check_trace(data, stderr, pid=pid, tid=tid, request=digests['request'], recovery=recovery,
                bindings=bindings, general=general, execution=execution)
    return dict(consistent=True, runtimeAcceptance=False, H2Passed=False)
