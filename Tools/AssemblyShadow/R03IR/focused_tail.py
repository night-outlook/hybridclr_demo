"""Pre-open native output for case-specific test operations that close managed entry."""
from pathlib import Path
import json

from build_capture import read, file, require, sha

HERE = Path(__file__).resolve().parent
ARM = """
        [DllImport("__Internal", CallingConvention = CallingConvention.Cdecl)]
        private static extern int R03_TailOpen(string path, string prior);
        [DllImport("__Internal", CallingConvention = CallingConvention.Cdecl)]
        private static extern void R03_TailFinish(int guard, int code);
        private static void ArmTail(string path)
        {
            result.steps = Steps.ToArray();
            if (R03_TailOpen(path, JsonUtility.ToJson(result)) != 1)
                throw new IOException("Native diagnostic preopen failed");
        }
"""
REJECT = """
                if (Argument("-r03NativeTail") == "reject")
                {
                    result.phase = "Validate";
                    ArmTail(outputPath);
                    int validation = (int)AssemblyShadowRuntime.ValidateTransaction();
                    R03_TailFinish(0, validation);
                    throw new InvalidOperationException("Native tail returned");
                }
"""
GUARD = """
                    if (request.oldExecutionGuard && request.invokeAssembly == "Methods" &&
                        Argument("-r03NativeTail") == "guard")
                    {
                        ArmTail(outputPath);
                        R03_TailFinish(1, 0);
                        throw new InvalidOperationException("Native guard tail returned");
                    }
"""


def instrument_tail(project, config, root):
    path = project/'Assets/R03Player.cs'
    cs = file(path).read_text()
    for key, insert in (('        private static bool started;', ARM),
                        ('                if (!Call("Validate",', REJECT),
                        ('                    byte[] buffer = new byte[16384];', GUARD)):
        require(cs.count(key) == 1, 'Unexpected focused source')
        cs = cs.replace(key, insert + key)
    path.write_text(cs)
    manifest = project/'source-inputs.json'
    record = read(manifest)
    row, = [r for r in record['files'] if r['path'] == 'Assets/R03Player.cs']
    row.update(sha256=sha(path), origin=dict(kind='IsolatedNativeTail', sourceSha256=row['sha256'],
                                          instrumentSha256=sha(Path(__file__))))
    manifest.write_text(json.dumps(record, indent=2, sort_keys=True)+'\n')
    data = read(config)
    overlay = file(data['overlayPath'])
    require(sha(overlay) == data['overlaySha256'], 'Overlay changed')
    out = root/'focused.cpp'
    with out.open('xb') as stream:
        stream.write(overlay.read_bytes() + b'\n' + file(HERE/'PlayerProject/R03FocusedTail.cpp').read_bytes())
    data.update(overlayPath=str(out), overlaySha256=sha(out), sourceManifestSha256=sha(manifest))
    config.write_text(json.dumps(data, indent=2, sort_keys=True)+'\n')


def project_tail(data, case, pid):
    """Preserve the original envelope and derive the existing verifier's input."""
    require(data['kind'] == 'R03FocusedNativeTailV1' and data['pid'] == pid and
            data['prior']['pid'] == pid, 'Wrong native tail')
    from batch_contract import fields, RAW_FIELDS
    common = 'kind pid prior firstReturn first final '
    extra = ('validateCode before afterSmall afterFirst afterSecond smallCapacity smallReturn secondReturn second'
             if case['outcome'] == 'admission-reject' else 'method phase')
    fields(data, common + extra, 'Focused native envelope')
    fields(data['final'], 'stateCode diagnosticsCode diagnostics recoveryCode recovery', 'Final native state')
    prior = data['prior']
    fields(prior, RAW_FIELDS, 'Pre-operation observation')
    require(all(prior[k] == '' for k in ('nativeMethod','runtimeProbe','rejectionProbe','diagnostics',
                                         'recovery','endedUtc','exception','exceptionType','exceptionStack'))
            and all(type(prior[k]) is int and prior[k] == 0 for k in
                    ('diagnosticsCode','recoveryCode','finalState','managedBytesAfter')),
            'Unexpected pre-operation result')
    final = data['final']
    result = dict(prior, finalState=final['stateCode'], runtimeProbe=data['first'])
    for key in ('diagnostics', 'diagnosticsCode', 'recovery', 'recoveryCode'):
        result[key] = final[key]
    require(data['firstReturn'] == len(data['first'].encode()) and final['diagnosticsCode'] == 0 and
            final['recoveryCode'] == 0, 'Incomplete native read')
    if case['outcome'] == 'admission-reject':
        require(type(data['validateCode']) is int and data['validateCode'] == 16 and
                prior['phase'] == 'Validate' and not prior['published'], 'Not at validation')
        result['steps'] = prior['steps'] + [dict(phase=prior['phase'], code=data['validateCode'],
                                                 state=data['before']['stateCode'])]
        observation = {k: data[k] for k in ('before','afterSmall','afterFirst','afterSecond','smallCapacity',
                                             'smallReturn','firstReturn','secondReturn')}
        observation.update(schemaVersion=1, policy='R03RejectedProbeNonMutationV1', repeatedProbe=data['second'])
        result['rejectionProbe'] = json.dumps(observation)
    else:
        require(case.get('oldExecutionGuard') and prior['phase'] == 'NativeMethod' and prior['published']
                and data['phase'] == 'Completed' and data['method'] and final['stateCode'] == 9, 'Not an old method guard')
        result.update(nativeMethod=data['method'], phase=data['phase'])
    return result
