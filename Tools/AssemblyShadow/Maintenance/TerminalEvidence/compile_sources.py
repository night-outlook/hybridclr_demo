"""Local compiler checks only. Do not run a Player or start an Editor."""
import os
import subprocess
import tempfile
from captured import HERE, PLAYER, OWNER, PROBE, render, render_vm, read, sha256, Path

unity = Path('/Applications/Unity/Hub/Editor/2022.3.62f2/Unity.app/Contents')
workspace = HERE.parents[4]
vm = workspace / 'il2cpp_plus/libil2cpp'
package = workspace / 'hybridclr_unity/Runtime'
base = HERE.parents[1] / 'R03/PlayerProject/AssemblyShadowR03Probe.cpp'
modules = unity / 'Managed/UnityEngine'


def compile_sources(folder):
    files = render()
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
              ('CoreModule','JSONSerializeModule')], PLAYER, OWNER, *sources]
    env = dict(os.environ, HOME=str(folder), TMPDIR=str(folder), DOTNET_CLI_TELEMETRY_OPTOUT='1')
    subprocess.run(args, cwd=folder, env=env, check=True, timeout=60)
    source = read(base) + b'\n' + files[PROBE] + b'\n' + read(HERE.parents[1]/'R03IR/PlayerProject/R03FirstErrorB1Probe.cpp')
    compiler = ['/usr/bin/clang++','-x','c++','-std=c++11','-fsyntax-only','-pthread',
        '-DBASELIB_INLINE_NAMESPACE=il2cpp_baselib',
        '-DHYBRIDCLR_UNITY_VERSION=20220362','-DHYBRIDCLR_UNITY_2022=1',
        '-DHYBRIDCLR_UNITY_2021_OR_NEW=1','-DHYBRIDCLR_UNITY_2022_OR_NEW=1','-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW=1',
        '-DHYBRIDCLR_ASSEMBLY_SHADOW_DIAGNOSTICS_LEVEL=2','-DHYBRIDCLR_R03_RUNTIME_PROBE=1',
        '-I',vm,'-I',workspace/'hybridclr','-I',unity/'il2cpp/external','-I',unity/'il2cpp/external/baselib/Include','-I',unity/'il2cpp/external/baselib/Platforms/OSX/Include','-iquote',vm/'vm','-idirafter',unity/'il2cpp/external/google','-']
    for unit in (source, render_vm()):
        subprocess.run(compiler, input=unit, cwd=folder, env=env, check=True, timeout=120)
        print('Syntax checked', sha256(unit).hexdigest())
    print('Managed compilation and native syntax passed', sha256(source).hexdigest())


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as temp:
        compile_sources(Path(temp).resolve())
