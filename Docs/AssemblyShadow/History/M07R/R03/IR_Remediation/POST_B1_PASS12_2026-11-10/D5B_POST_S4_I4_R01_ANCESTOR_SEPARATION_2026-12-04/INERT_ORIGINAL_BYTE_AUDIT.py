"""Inert recursive original-byte audit. Never imports or evaluates project code."""
from pathlib import Path
import base64, collections, hashlib, json

ROOT = Path('/workspace/scratch/1c2fb5a01e20')
ci = ROOT / 'i4r01_ci'
host = ROOT / 'i4r01_host'
MAX_ORIGINAL = 32 * 1024 * 1024
rows = {}
checks = collections.Counter()
errors = []
parsed = set()
references = []

def identity(raw, kind='blob'):
    return hashlib.sha1(kind.encode() + b' %d\0' % len(raw) + raw).hexdigest()

def walk(value, where, depth=0):
    if depth > 128:
        raise ValueError('Inert recursion limit: ' + where)
    if isinstance(value, dict):
        encoded = []
        if isinstance(value.get('base64'), str):
            encoded.append(base64.b64decode(value['base64'], validate=True))
        if isinstance(value.get('utf8'), str):
            encoded.append(value['utf8'].encode('utf-8'))
        if encoded:
            raw = encoded[0]
            assert len(raw) <= MAX_ORIGINAL, where
            assert all(x == raw for x in encoded), where
            digest = hashlib.sha256(raw).hexdigest()
            declared = []
            for key in ('bytes', 'byteLength'):
                if key in value:
                    assert type(value[key]) is int and len(raw) == value[key], (where, key)
                    checks[key] += 1
                    declared.append(key)
            if 'sha256' in value:
                assert digest == value['sha256'], (where, 'sha256')
                checks['sha256'] += 1
                declared.append('sha256')
            if 'gitBlob' in value:
                assert identity(raw) == value['gitBlob'], (where, 'gitBlob')
                checks['gitBlob'] += 1
                declared.append('gitBlob')
            if 'commit' in value and isinstance(value['commit'], str):
                assert identity(raw, 'commit') == value['commit'], (where, 'commit')
                checks['commit'] += 1
                declared.append('commit')
            entry = rows.setdefault(digest, {'bytes': len(raw), 'sha256': digest,
                                            'gitBlob': identity(raw), 'firstReference': where,
                                            'occurrences': 0})
            entry['occurrences'] += 1
            references.append({'at': where, 'sha256': digest, 'checks': declared,
                               'digestScope': value.get('digestScope')})
            if digest not in parsed and raw.lstrip().startswith((b'{', b'[')):
                parsed.add(digest)
                try:
                    nested = json.loads(raw)
                except (ValueError, UnicodeDecodeError):
                    pass
                else:
                    walk(nested, where + '/decodedJSON', depth + 1)
        for key, child in value.items():
            walk(child, where + '/' + key.replace('~', '~0').replace('/', '~1'), depth + 1)
    elif isinstance(value, list):
        for i, child in enumerate(value):
            walk(child, where + '/' + str(i), depth + 1)

inputs = []
for p in sorted(list((ci / 'transcripts').rglob('*.json')) +
                list((ci / 'reconstructed_receipts').rglob('*.json'))):
    raw = p.read_bytes()
    inputs.append({'path': str(p.relative_to(ROOT)), 'bytes': len(raw),
                   'sha256': hashlib.sha256(raw).hexdigest(), 'gitBlob': identity(raw)})
    walk(json.loads(raw), str(p.relative_to(ROOT)))

host_records = ROOT / 'host_transcript_originals'
host_records.mkdir(exist_ok=True)
host_record_count = 0
for p in sorted((host / 'logs').glob('*.stdout.log')):
    for index, line in enumerate(p.read_bytes().splitlines()):
        if not line.startswith(b'I4_'):
            continue
        marker, sep, raw = line.partition(b' ')
        if not sep or not raw.startswith(b'{'):
            continue
        obj = json.loads(raw)
        host_record_count += 1
        name = p.stem + '.' + str(index + 1) + '.' + marker.decode('ascii') + '.json'
        dest = host_records / name
        dest.write_bytes(raw)
        inputs.append({'path': str(dest.relative_to(ROOT)), 'originLog': str(p.relative_to(ROOT)),
                       'line': index + 1, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest(),
                       'gitBlob': identity(raw)})
        walk(obj, str(dest.relative_to(ROOT)))

report = {'schemaVersion': 1, 'scope': 'Inert nested original-byte checks; no project execution or semantic replay',
          'sourceCommit': '66a2c8ee0a624a6c1dd2628fc14430b492cfd789',
          'inputs': inputs, 'hostTranscriptRecords': host_record_count,
          'uniqueOriginalByteSequences': len(rows), 'originalOccurrences': len(references),
          'uniqueOriginalBytes': sum(x['bytes'] for x in rows.values()),
          'checks': dict(checks), 'supportedCheckMismatches': 0,
          'originals': sorted(rows.values(), key=lambda x: x['sha256']), 'references': references,
          'limits': ['Only supplied base64/utf8 originals and declared bytes/byteLength/SHA256/Git-blob/commit pins checked.',
                     'JSON originals are recursively inspected without reserialization for identity.',
                     'No missing byte original, signature key, custody fact or semantic execution is reconstructed.',
                     'Captured prefix stream hashes retain their declared scope.']}
(ROOT / 'ORIGINAL_BYTE_AUDIT.json').write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')
print(json.dumps({k: v for k, v in report.items() if k not in ('inputs','originals','references')}, indent=2))
