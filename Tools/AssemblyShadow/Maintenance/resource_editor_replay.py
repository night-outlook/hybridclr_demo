"""Replay one immutable, isolated Unity Editor fixture. No build or assembly execution."""
import hashlib
import json
from pathlib import Path
import shlex
import struct
from uuid import UUID

from resource_capacity import VARIANT_POOL, require

BASE = VARIANT_POOL.parent / '.assembly-shadow-coordination' / 'maintenance'
ROOT = BASE / 'editor-final-376125c1-9075-43d3-a114-fc8390e2344b'
PIN = '2e732964126cd5688c71db7d45a57bf3044ba1038033be936b0fd3880a638918'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    require(path.resolve(strict=True) == path and path.is_file()
            and path.stat().st_size <= 1024*1024, 'invalid evidence path')
    return path.read_bytes()


def module_id(dll):
    """Read the Module row of this pinned small CLR assembly, narrow heap indices only."""
    def num(at, fmt='I'):
        return struct.unpack_from('<'+fmt, dll, at)[0]

    pe = num(60)
    require(dll[pe:pe+4] == b'PE\0\0' and num(pe+24, 'H') == 0x10b, 'expected PE32')
    sections = pe+24+num(pe+20, 'H')

    def offset(rva):
        for i in range(num(pe+6, 'H')):
            section = sections+40*i
            delta = rva-num(section+12)
            if 0 <= delta < num(section+16):
                return num(section+20)+delta
        raise ValueError('no section')

    cli = offset(num(pe+24+96+14*8))
    meta = offset(num(cli+8))
    require(dll[meta:meta+4] == b'BSJB', 'metadata signature')
    flags = meta+16+num(meta+12)
    pos = flags+4
    streams = {}
    for _ in range(num(flags+2, 'H')):
        end = dll.index(b'\0', pos+8)
        streams[dll[pos+8:end]] = meta+num(pos)
        pos = (end+4) & ~3
    table = streams[b'#~']
    valid = num(table+8, 'Q')
    require(valid & 1 and num(table+24) == 1 and not (dll[table+6] & 3), 'module layout')
    index = num(table+24+4*valid.bit_count()+4, 'H')
    require(index > 0, 'empty MVID')
    start = streams[b'#GUID']+16*(index-1)
    return str(UUID(bytes_le=dll[start:start+16]))


def check_order(log, nodes):
    order = {}
    for i, event in enumerate(log):
        if event['msg'] not in ('runNodeAction', 'noderesult'):
            continue
        key = (event['msg'], event['index'])
        require(key not in order, 'duplicate event')
        order[key] = i
        if event['msg'] == 'noderesult':
            require(('runNodeAction', event['index']) in order, 'result before start')
            if event['index'] in (2, 3, 4, 102):
                require(event['outputfile'] == nodes[event['index']]['Outputs'][0], 'event output')
    for producer, consumer in ((2, 4), (3, 4), (4, 102)):
        require(order['noderesult', producer] < order['runNodeAction', consumer], 'producer order')


def audit():
    raw = read(ROOT/'record.jsonl')
    require(sha(raw) == PIN, 'record mismatch')
    rows = [json.loads(line) for line in raw.splitlines()]

    def get(key):
        value, = (r[key] for r in rows if key in r)
        return value

    require(get('editorExit') == 0 and get('stop') is None and get('compiled')
            and get('socketAbsent') and get('detached') and get('removed')
            and get('postProcesses') == '', 'incomplete fixture')
    require(get('compilerPins') == get('compilerAfter'), 'tool files changed')
    evidence = ROOT/'evidence'

    def generated(name):
        data = read((ROOT/'tundra.log.json') if name == 'Library/Bee/tundra.log.json'
                    else evidence/name)
        require([len(data), sha(data)] == get('generated')[name], 'generated evidence changed')
        return data

    source = 'Assets/Editor/Fixture.cs'
    after = {r['input']: r['after'] for r in rows if 'input' in r}
    for name in [source, 'Packages/manifest.json']:
        require(sha(read(evidence/name)) == get('inputs')[name] == after[name], 'input changed')
    version = 'ProjectSettings/ProjectVersion.txt'
    require(sha(read(evidence/version)) == after[version] and
            sha(b'm_EditorVersion: 2022.3.62f2\n') == get('inputs')[version], 'version drift')
    nodes = json.loads(generated('Library/Bee/200b0aE.dag.json'))['Nodes']
    log = [json.loads(line) for line in generated('Library/Bee/tundra.log.json').splitlines()]
    runs = [e for e in log if e['msg'] == 'runNodeAction']
    results = [e for e in log if e['msg'] == 'noderesult']
    require(len(runs) == len({e['index'] for e in runs}) == 103 and
            len(results) == len({e['index'] for e in results}) == 102, 'event count')
    require(all(e['annotation'] == nodes[e['index']]['Annotation'] for e in runs+results)
            and all(e['exitcode'] == 0 for e in results), 'event mismatch')
    check_order(log, nodes)
    done = {e['index']: e for e in results}
    require(set(done) | {6} == {e['index'] for e in runs} and
            nodes[6]['Annotation'] == 'ScriptAssemblies' and not nodes[6].get('Action')
            and not nodes[6]['Outputs'], 'unaccounted action')
    args = shlex.split(nodes[4]['Action'])
    require(source in nodes[4]['Inputs'] and set(get('compilerPins')).issubset(args), 'Csc inputs')
    for idx in (2, 3):
        rsp, = nodes[idx]['Outputs']
        payload = generated(rsp)
        require(idx in nodes[4]['ToBuildDependencies'] and '@'+rsp in args
                and len(payload) == nodes[idx]['PayloadLength'] and idx in done, 'response file')
        if idx == 2:
            require('"'+source+'"' in payload.decode().splitlines(), 'source missing')
    obj = nodes[4]['Outputs'][0]
    dest, = nodes[102]['Outputs']
    require(nodes[102]['Inputs'] == [obj] and 4 in nodes[102]['ToBuildDependencies']
            and done[4]['outputfile'] == obj and done[102]['outputfile'] == dest, 'copy edge')
    dll = generated(obj)
    require(dll == generated(dest), 'copy differs')
    observation = json.loads(read(evidence/'observation.json'))
    argv = get('argv')
    require(get('observation') == observation and observation['pid'] == get('editorPid')
            and observation['nonce'] == get('challenge') == read(evidence/'challenge.txt').decode()
            and observation['path'] == str(Path(argv[argv.index('-projectPath')+1])/dest)
            and observation['sha256'] == sha(dll) and observation['mvid'] == module_id(dll)
            and read(evidence/'compiled.txt') == b'fixture-ok', 'Editor observation mismatch')
    return dict(pid=get('editorPid'), mvid=module_id(dll), digest=sha(dll), results=len(done),
                executionAuthorized=False, runtimeAcceptance=False)


if __name__ == '__main__':
    print(json.dumps(audit(), sort_keys=True))
