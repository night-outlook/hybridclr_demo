"""Local compiler checks only. Do not run a Player or start an Editor."""
import os
import subprocess
import tempfile
from captured import HERE, composite, read, sha256, Path

unity = Path('/Applications/Unity/Hub/Editor/2022.3.62f2/Unity.app/Contents')
workspace = HERE.parents[4]
vm = workspace / 'il2cpp_plus/libil2cpp'
package = workspace / 'hybridclr_unity/Runtime'
modules = unity / 'Managed/UnityEngine'


def check_layout(folder, env):
    # Host compiler observation only. Recheck the actual Player build separately.
    import re
    source = read(HERE/'Layout.cpp.inc')
    result = subprocess.run(['/usr/bin/clang++', '-arch', 'arm64', '-std=c++11',
        '-DHYBRIDCLR_ASSEMBLY_SHADOW_DIAGNOSTICS_LEVEL=2', '-DHYBRIDCLR_R03_RUNTIME_PROBE=1',
        '-iquote', vm/'vm', '-O2', '-x', 'c++', '-S', '-emit-llvm', '-o', '-', '-'],
        cwd=folder, env=env, input=source, stdout=subprocess.PIPE, check=True, timeout=60)
    constants = dict(fixedAdmission=8192, fixedCounterpart=8192, certificate=80,
                     dependency=24, counterpart=48, storage=41024, memo=512, capacity=128)
    for name, size in constants.items():
        pattern = rf'^define [^\n]*@{name}\(\)[^\n]*\n\s*ret i64 {size}\n'
        if len(re.findall(pattern, result.stdout.decode(), re.MULTILINE)) != 1:
            raise ValueError('arm64 diagnostic size mismatch: ' + name)
    print('arm64 layout', sha256(source).hexdigest(), constants)


def compile_sources(folder):
    files = composite()
    for name, data in files.items():
        with (folder/name).open('xb') as stream:
            stream.write(data)
        print(name, sha256(data).hexdigest(), flush=True)
    sources = sorted(package.glob('*.cs')) + sorted((package/'AssemblyShadow').glob('*.cs'))
    args = [unity/'NetCoreRuntime/dotnet', unity/'DotNetSdkRoslyn/csc.dll', '-nologo',
            '-noconfig', '-nostdlib', '-unsafe', '-langversion:9', '-target:library',
            '-define:UNITY_2022_3_OR_NEWER', '-out:Managed.dll',
            '-r:'+str(unity/'NetStandard/ref/2.1.0/netstandard.dll'),
            *['-r:'+str(modules/('UnityEngine.'+m+'.dll')) for m in
              ('CoreModule','JSONSerializeModule')], *[name for name in files if name.endswith('.cs')], *sources]
    env = dict(os.environ, HOME=str(folder), TMPDIR=str(folder), DOTNET_CLI_TELEMETRY_OPTOUT='1')
    check_layout(folder, env)
    subprocess.run(args, cwd=folder, env=env, check=True, timeout=60)
    source = files['AssemblyShadowR03Probe.cpp']
    compiler = ['/usr/bin/clang++','-x','c++','-std=c++11','-fsyntax-only','-pthread',
        '-DBASELIB_INLINE_NAMESPACE=il2cpp_baselib',
        '-DHYBRIDCLR_UNITY_VERSION=20220362','-DHYBRIDCLR_UNITY_2022=1',
        '-DHYBRIDCLR_UNITY_2021_OR_NEW=1','-DHYBRIDCLR_UNITY_2022_OR_NEW=1','-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW=1',
        '-DHYBRIDCLR_ASSEMBLY_SHADOW_DIAGNOSTICS_LEVEL=2','-DHYBRIDCLR_R03_RUNTIME_PROBE=1',
        '-I',vm,'-I',workspace/'hybridclr','-I',unity/'il2cpp/external','-I',unity/'il2cpp/external/baselib/Include','-I',unity/'il2cpp/external/baselib/Platforms/OSX/Include','-iquote',vm/'vm','-idirafter',unity/'il2cpp/external/google','-']
    for unit in (source, files['AssemblyShadow.cpp']):
        subprocess.run(compiler, input=unit, cwd=folder, env=env, check=True, timeout=120)
        print('Syntax checked', sha256(unit).hexdigest())
    print('Managed compilation and native syntax passed', sha256(source).hexdigest())


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as temp:
        compile_sources(Path(temp).resolve())
