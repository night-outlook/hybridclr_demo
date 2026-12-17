"""Emit fixed C# from a separately reviewed local profile, never a downloaded manifest."""
from pathlib import Path
import base64
import hashlib
import json
import re
import sys


def require(ok):
    if not ok:
        raise ValueError('Invalid fixed application policy')


def name(value):
    require(isinstance(value,str) and re.fullmatch('[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}',value)
            and '..' not in value)
    return json.dumps(value)


def digest(value):
    require(isinstance(value,str) and re.fullmatch('[0-9a-f]{64}',value))
    return name(value)


def array(items):
    require(isinstance(items,list) and 0 < len(items) <= 128 and
            len({s.casefold() for s in items}) == len(items))
    return 'new string[] {'+','.join(map(name,items))+'}'


def table(entries):
    require(isinstance(entries,dict) and 0 < len(entries) <= 256)
    return 'new Dictionary<string,string> {'+','.join(
        '{'+name(k)+','+digest(v)+'}' for k,v in sorted(entries.items()))+'}'


def generate(profile,expected,destination):
    raw = profile.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == expected)
    d = json.loads(raw)
    require(set(d) == set('purpose build engine contract candidates stable ordinary metadata resources floor keyId modulus admissions baseline'.split()))
    require(d['purpose'] in ('CompileOnly','IsolatedDevelopment'))
    fixture = d['purpose'] == 'CompileOnly'
    if not fixture:
        require(d['build'] != 'CompileOnly' and d['keyId'] != 'compile')
        require('0'*64 not in [d['contract'],*d['baseline'].values(),*d['admissions'].values()])
    require(len(d['ordinary']) == 1 and not set(d['stable']).intersection(d['candidates']))
    require(len(d['baseline']) == 8 and 'catalog' in d['baseline'] and 'versioned-prefab.bundle' in d['baseline'])
    require(set(d['resources']) == set(d['baseline']) | {'deployment'})
    require(type(d['floor']) == int and 1 <= d['floor'] <= 2**63-1)
    public = base64.b64decode(d['modulus'],validate=True)
    require(len(public) == 256 and public[0] >= 128 and public[-1] % 2 == 1)
    fields = [k.capitalize()+' = '+array(d[k]) for k in ('candidates','stable','ordinary','metadata','resources')]
    with destination.open('x') as f:
        if fixture:
            f.write('#if UNITY_5_3_OR_NEWER\n#error AS09 compile-only policy is forbidden in Unity\n#endif\n')
        f.write('''using System;
using System.Collections.Generic;
using AssemblyShadow.Startup;
namespace AssemblyShadowDemo.FixedEntry
{
    internal static class EmbeddedPolicy
    {
        internal static bool IsDevelopment => '''+str(not fixture).lower()+''';
        internal const string Engine = '''+name(d['engine'])+''';
        internal static Dictionary<string,string> Bundles() => '''+table(d['baseline'])+''';
        internal static Anchor Create() => new Anchor {
            Build = '''+name(d['build'])+''', Target = '''+digest(d['contract'])+''',
            Floor = '''+str(d['floor'])+'''L, Admissions = '''+table(d['admissions'])+''',
            PublicModuli = new Dictionary<string,byte[]> { {'''+name(d['keyId'])+''', Convert.FromBase64String('''+json.dumps(d['modulus'])+''')} },
            '''+',\n            '.join(fields)+'''
        };
    }
}
''')


if __name__ == '__main__':
    generate(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]))
