"""Offline reconciliation only. Never open a path supplied by the inventory."""
import hashlib
import json
from pathlib import Path
import stat
import sys

HERE = Path(__file__).resolve().parent
INVENTORY = 'dc0f9214d9b2ca077bae3be989baa5be3d160e7c0744525ca7f67316120f94b7'
RETURN = '40b6f3daf6ba489695c1b9049582e787ef9b02f513130ab76904f6279424511d'
DESIGN = 'f17fda9f42b0cdcecc16ee8b3877e9d706e842b25500a51600e1cdb948677e2a'
EXTRAS = {'owner', 'prechecks.log', 'tests.log', 'hybridclr_demo.log', 'hybridclr.log',
          'il2cpp_plus.log', 'hybridclr_unity.log'}


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load(path, expected):
    raw = path.read_bytes()
    check(digest(raw) == expected, 'Changed input ' + path.name)
    return json.loads(raw)


def reconcile(inv, result, design):
    occupied, proposed = design['occupied'], design['proposal']
    roots = {key:occupied[key]['path'] for key in ('audit','external')}
    roots['lock'] = result['lock']['archive']
    check(inv['roots'] == roots, 'Wrong roots')
    pool = Path(roots['audit']).parent
    absent = [occupied['trial']['path'], pool/proposed['newTrialId'], pool/proposed['newAuditId'],
              Path(roots['external']).parent/proposed['newExternalDirectory']]
    check(inv['absence'] == {str(p):{'absent':True} for p in absent}, 'Missing absence observation')
    expected = {}
    for command, entry in result['commands'].items():
        parts = entry['sha256']
        names = [entry['stdout']] + [command+'.'+s for s in ('command','stderr','start','end','exit')]
        check(set(names) == set(parts), 'Component list')
        seal = ''.join(parts[name]+'  '+name+'\n' for name in names)
        check(digest(seal.encode()) == entry['sealSha256'], 'Seal bytes')
        for role in entry['locations']:
            for name, sha in {**parts, command+'.sha256':entry['sealSha256']}.items():
                expected[role,name] = sha
    check(len(expected) == 147, 'Command coverage')
    counts = dict.fromkeys(roots, 0)
    rows, identities = {}, set()
    for row in inv['entries']:
        meta = row['before']
        key = (meta['dev'], meta['ino'])
        check(key not in identities and meta['dev'] == inv['volumeDevice'] and meta == row['after']
              and row['link'] is None, 'Changed or aliased entry')
        identities.add(key)
        role, path = row['root'], Path(row['path'])
        if role in roots:
            counts[role] += meta['allocated']
        if row['type'] == 'directory':
            check(stat.S_ISDIR(meta['mode']) and str(path) == roots[role], 'Unexpected directory')
            names = {k for r,k in expected if r == role}
            check(row['children'] == sorted(names | (EXTRAS if role == 'lock' else set())), 'Roster')
            continue
        check(row['type'] == 'regular' and stat.S_ISREG(meta['mode']) and meta['nlink'] == 1,
              'Unexpected file type')
        if role in roots:
            check(str(path.parent) == roots[role], 'Different parent')
        check((role,path.name) not in rows, 'Duplicate entry')
        rows[role,path.name] = row['sha256']
    check(counts == inv['allocationBytes'] and all(counts[k] == occupied[k]['allocatedBytes']
          for k in ('audit','external')), 'Allocation change')
    check(len(identities) == 170 and len(rows) == 167, 'Incomplete roster')
    check(set(inv['unboundPaths']) == {str(Path(roots['lock'])/x) for x in EXTRAS}, 'Unknown archive')
    for name in EXTRAS:
        value = rows.pop(('lock',name))
        if name == 'owner':
            check(value == digest((result['lock']['owner']+'\n').encode()), 'Owner mismatch')
    expected['return','RESULT.json'] = RETURN
    for name, sha in result['exactCopies'].items():
        expected['committed-copy',name] = sha
        check(digest((HERE.parent/'LV07-R02'/name).read_bytes()) == sha, 'Changed Git copy')
    check(rows == expected, 'Missing or changed command evidence')
    return dict(allocatedBytes=counts, commandFiles=147, exactCopies=12, unsealedArchive=sorted(EXTRAS),
                historicalCustodyProven=False, executionAuthorized=False)


def inputs(path):
    return (load(path, INVENTORY), load(HERE.parent/'LV07-R02/RESULT.json', RETURN),
            load(HERE.parent/'R03_PATH_RECONCILIATION/RECONCILIATION.json', DESIGN))


if __name__ == '__main__':
    print(json.dumps(reconcile(*inputs(Path(sys.argv[1]))), sort_keys=True))
