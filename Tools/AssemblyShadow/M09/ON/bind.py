import json
from pathlib import Path

def bind(project):
    folder=project/'ProjectSettings'
    bindings=folder/'AssemblyShadowReflectionBindings.json'
    dependencies=folder/'AssemblyShadowDependencies.json'
    policy=json.loads(bindings.read_bytes())
    declarations=json.loads(dependencies.read_bytes())
    owner='AssemblyShadowDemo.Startup'
    site=dict(next(s for s in policy['sites'] if s['id']=='m00-normal-hot-update-image'))
    site.update(id='m09-exact-ordinary',assembly=owner,typeName='AssemblyShadow.Startup.Native',
        methodSignature='HybridCLR.AssemblyShadowErrorCode AssemblyShadow.Startup.Native::Ordinary(System.String,System.Byte[])',
        originalMethodHash='a7732d1ff6d348fd944a18b531e6dccdb8fb9ba836d6c742552b98823be3f389',operationIndex=2,
        additionalMethodVariants=[dict(originalMethodHash='4cc3da4b68d4412a7b6616cf6919e833c863779e6578ecba99d770c6c17dd9a6',operationIndex=1)],
        reason='M09 post-commit only. Verify the fixed M00 ordinary image again at this exact byte load.')
    if not any(s['id']==site['id'] for s in policy['sites']):
        policy['sites'].append(site)
        entries=declarations['bootstrapEntrypoints']
        entries.append(dict(consumer=owner,provider='AssemblyA.Implementation.Internal',
            typeName='AssemblyA.Implementation.Internal.VersionedPrefabComponent',
            method='AssemblyShadowDemo.FixedEntry.DemoEntry::Warmup',
            reason='M09 resolves this literal component only after the selected world is frozen.'))
        entries.append(dict(consumer=owner,provider='AssemblyShadowBaseline.HotUpdate',
            typeName='AssemblyShadowBaseline.HotUpdate.Entry',target=site['imageSha256'],
            method='AssemblyShadow.Startup.Native::Ordinary',reason='M09 fixed M00 ordinary provider after Commit only.'))
        bindings.write_text(json.dumps(policy,indent=2)+'\n')
        dependencies.write_text(json.dumps(declarations,indent=2)+'\n')
    settings=folder/'AssemblyShadowSettings.asset'
    s=settings.read_text()
    if '  - '+owner+'\n' not in s:
        s=s.replace('  bootstrapAssemblyNames:\n','  bootstrapAssemblyNames:\n  - '+owner+'\n')
        settings.write_text(s)

    import re
    for field,value in zip(('Assembly','Namespace','Type','Method'),(owner,'AssemblyShadow.Startup','OnProbe','Early')):
        s,n=re.subn('(?m)^  startupBootstrap'+field+': .*$', '  startupBootstrap'+field+': '+value,s)
        if n!=1:raise RuntimeError('gateway '+field)
    settings.write_text(s)
