"""Serial independent source controls. No changes to any checkout."""
from replay import (tests, native, folder, demo, evidence, git, check, sha, inventory, clean,
                    M, P, B, N, Path, sys, json, subprocess, TemporaryDirectory)
sys.path.insert(0,str(tests))
import test_modifier_cache as driver
import method_contracts as mc

meta = 'hybridclr/metadata/'
names = ('Image.cpp','MetadataPool.cpp','MetadataUtil.h','InterpreterImage.cpp',
         'InterpreterImage.h','BlobReader.h')
host = tests/'NativeDiagnostics/ModifierCacheHost.cpp'
vm = driver.VM
output = {'controls':{}, 'probes':{}, 'sources':{}, 'signatures':{}}

def signatures(tmp):
    paths = []
    for side,expected in [('baseline','20010808'),('target','2001081f0908')]:
        item = driver.fixture('M07',side)
        data = item['data']
        tables = driver.ExecutionMetadata(data).tables
        row = tables.row(6,2)
        blob = tables.blob(row[4])
        check(tables.string(row[3])=='Keep' and blob.hex()==expected, side)
        if side=='target':
            ref = tables.row(1,2)
            check([tables.string(i) for i in ref[1:]]==['IsVolatile','System.Runtime.CompilerServices'],ref)
        offset = 1009 if side=='baseline' else 1057
        check(data[offset:offset+len(blob)+1]==bytes([len(blob)])+blob,offset)
        output['signatures'][side] = {'fileSha256':sha(data),'mvid':item['mvid'],
            'lengthOffset':offset,'blob':blob.hex()}
        path = tmp/(side+'.sig')
        path.write_bytes(blob)
        paths.append(path)
    return paths

def prepare(tmp, old):
    src = tmp/'source'
    src.mkdir()
    for name in names:
        commit = B if name in old else N
        data = git(native,'cat-file','blob',commit+':'+meta+name)
        (src/name).write_bytes(data)
        output['sources'][commit+':'+name] = sha(data)
    driver.META = src
    driver.prepare(tmp)

def adapt(tmp):
    # Only change stand-ins in the temporary test adapter. Add the original
    # ranked decoder, supply names to the resolver and label reader failures.
    source = host.read_text()
    for a,b in [
        ('static void RaiseBadImageException(const char* reason) { throw BadImage(reason); }',
         '#include "raise.inc"'),
        ('return i == 1 ? "IsVolatile" : "System.Runtime.CompilerServices";',
         'return i == 1 ? modifierName : modifierSpace;'),
        ('static void RaiseExecutionEngineException(const char*) { Unexpected(); }',
         'struct CompressedReadFailure {}; static void RaiseExecutionEngineException(const char* s) { '
         'Check(std::string(s)=="bad metadata data. BlobReader compressed read out of bounds" || std::string(s)=="bad metadata data. BlobReader read out of bounds",s); '
         'throw CompressedReadFailure(); }'),
        ('ReadArrayType(BlobReader&, Container, Container) { Unexpected(); }',
         'ReadArrayType(BlobReader&, Container, Container);')]:
        check(source.count(a)==1,a)
        source = source.replace(a,b)
    (tmp/'adapter.inc').write_text(source)
    (tmp/'raise.inc').write_text(driver.section('MetadataUtil.h','    inline void RaiseBadImageException(',
                                               '#pragma endregion'))
    body = driver.section('Image.cpp','    const Il2CppType* Image::ReadArrayType(BlobReader&',
                          '    const Il2CppGenericClass* Image::ReadGenericClass(')
    (tmp/'array.inc').write_text('namespace hybridclr { namespace metadata {\n'+body+'\n}}\n')

def execute(label, old, on, expected=None):
    control = expected is not None
    print(label,file=sys.stderr,flush=True)
    with TemporaryDirectory() as directory:
        tmp = Path(directory)
        paths = signatures(tmp)
        prepare(tmp,old)
        args = ['g++','-std=c++11','-O2','-DHYBRIDCLR_UNITY_2021_OR_NEW=1',
                '-DHYBRIDCLR_ENABLE_ASSEMBLY_SHADOW='+str(int(on)),
                '-I',tmp,'-I',native,'-isystem',vm]
        if control:
            args += [host]
        else:
            adapt(tmp)
            args += ['-DREVIEW_NEW='+str(int(not old)),folder/'probe.cpp']
            if on and not old:
                # The hash file imports the unused name. Avoid pulling in the Unity SDK.
                (tmp/'utils').mkdir()
                (tmp/'utils/StringUtils.h').write_text('namespace il2cpp { namespace utils { class StringUtils; }}')
                args += [vm/'metadata'/('Il2Cpp'+shape+op+'.cpp')
                         for shape in ['Type','GenericInst'] for op in ['Hash','Compare']]
        subprocess.run(args+['-o',tmp/'host'],check=True,timeout=90)
        result = subprocess.run([tmp/'host',*paths],capture_output=True,text=True,timeout=15)
        row = dict(old=list(old),enabled=on,exit=result.returncode,
                   stdout=result.stdout.splitlines(),stderr=result.stderr.splitlines())
        if control:
            check(result.returncode==1 and row['stderr']==[expected],row)
            output['controls'][label] = row
        else:
            check(result.returncode==0 and not row['stderr'],row)
            output['probes'][label] = row

def verify():
    oldM = json.loads(git(demo,'cat-file','blob',M+':'+evidence+'/method-matrix.json'))
    key = oldM['cases'][-2]['semantic']['active']['shape']['key']
    check(key and key==oldM['cases'][-1]['semantic']['active']['shape']['key'],'Mac keys')
    unsupported = mc.definition(207,None,None)['shape']
    check(unsupported['code']==13 and unsupported['reason']=='ShadowMethodSignatureUnsupported CustomModifierOrPinned'
          and unsupported['key']=='','oracle')
    for label,row in output['probes'].items():
        lines = row['stdout']
        new = label=='N-on'
        for i,name in enumerate(['baseline','target','reverse','optional']):
            modified = i!=0 and new
            pair = ('1','0') if i==2 else ('0',str(int(modified)))
            if i==2 and not new:
                pair = ('1','1')
            result = ['13','',unsupported['reason']] if modified or i==2 else ['0',key,'']
            if not row['enabled']:
                result = ['-1','','']
            check(lines[i].split('|')==[name,str(1+int(modified)),*pair,*result],(label,lines[i]))
        check('mixed31='+('31' if new else '1') in lines and
              'mixed32='+('Image::ReadType too many custom modifiers' if new else '0') in lines,label)
    check(output['probes']['N-off']['stdout']==output['probes']['B-off']['stdout'],'OFF drift')

if __name__=='__main__':
    inventory()
    execute('B-on-original',names[:3],True,'M07 count lost')
    execute('N-shallow-only',names[:2],True,'pool key')
    execute('N-caches-only',names[:1],True,'modifier counter wrapped')
    for label,old in [('N',()),('B',names[:3])]:
        for on in [True,False]:
            execute(label+('-on' if on else '-off'),old,on)
    verify()
    clean()
    print(json.dumps(output,indent=2,sort_keys=True))
