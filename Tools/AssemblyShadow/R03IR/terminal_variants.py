"""Separate terminal fixture inputs for fresh isolated projects."""
from pathlib import Path
from prepare_initializer_sources import PINNED_BRIDGE_TARGETS, prepare
from prepare_captured_generic_sources import extend
from build_capture import file, sha, require, read

ROOT = (Path(__file__).resolve().parents[3] / 'Docs/AssemblyShadow/History/M07R/R03/'
        'local-validation-captured-generic-20261109-oneuse-09/batch/host')
GENERIC = 'captured-generic'
VARIANTS = ('initializer-control', 'initializer-failure', GENERIC)


def target(mode):
    require(mode in VARIANTS, 'Unsupported terminal variant')
    if mode == GENERIC:
        path = ROOT/'captured-targets/captured-generic/Methods.dll'
        expected = 'c7e4ddd3da14207ad680e9c0f60458f967661202a9cbf6a383ba06289ec11aab'
    else:
        path = ROOT/'initializer-native-targets/native'/mode/'Methods.dll'
        expected = PINNED_BRIDGE_TARGETS[mode][0]
    require(sha(file(path)) == expected, 'Unexpected variant input')
    return path


def stage_variants(project, config, root):
    targets = {mode: target(mode) for mode in PINNED_BRIDGE_TARGETS}
    target(GENERIC)
    prepare(project, config, root/'initializer-source', targets)
    result = extend(project, config, root/'captured-source')
    require(result['combinedOverlayAfterSha256'] == read(config)['overlaySha256'] and
            result['sourceManifestSha256'] == sha(project/'source-inputs.json'), 'Variant overlay mismatch')


def verify_variant(folder, request, observed):
    from verify_captured_generic_native import inspect as captured
    from verify_first_error_b1 import inspect as first_error
    from run_initializer_local import trace_report
    from verify_initializer_observation import strict_load, verify

    mode = request['stimulus']
    pid = observed['pid']
    path = file(folder/'raw.json')
    digest = sha(target(mode))
    require(digest == request['dllSha256'], 'Wrong variant fixture')
    if mode == GENERIC:
        result = captured(path, request, expected_pid=pid, expected_owner='Assembly-CSharp',
                          expected_fixture_sha256=digest)
        require(result['capturedNativeError15Field'] == 15 and result['nativeVMProofIndependent'] is False,
                'Missing physical generic observation')
        recovery = read(path)['nativeRecovery']
        trace = None
    else:
        result = verify(strict_load(path.read_bytes()), request, observed, digest)
        trace = trace_report(folder, request, pid, complete=True)
        require(trace['result'] == 'CompletePhaseTrace_NotRuntimeAuthenticated', 'Incomplete initializer trace')
        recovery = read(folder/'raw.json.vm-recovery.json')['nativeRecovery']
    require(result['result'] == 'SchemaConsistentNotRuntimeAuthenticated', 'Incomplete variant evidence')
    origin = first_error(file(folder/'raw.json.first-error-b1.json'), request, mode, pid, recovery['reason'])
    require(origin['result'] == 'PassedExactB1OriginVsV1_NotV2OrRuntimeAcceptance', 'First failure mismatch')
    return dict(result='Passed', observation=result, trace=trace, origin=origin, runtimeAcceptance=False)
