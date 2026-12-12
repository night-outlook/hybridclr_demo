"""Check the two constructed-generic diagnostics without changing the H/B contracts."""
import re

from build_capture import require
from batch_contract import fields, integer
from publication_boundary import verify_visibility as verify_ordinary


def verify(mode, detail, old, active):
    require(integer(mode) and mode in (0, 1), 'Wrong generic mode')
    common = 'retained baseline node object argument '
    fields(detail, common + ('saved savedArg resolved fresh capacity add get receiver keep result' if mode == 0
                             else 'definition method repeat array again element length'), 'Generic diagnostic')
    ids = [old, active, detail['baseline'], detail['node'], detail['object']]
    require(detail['retained'] == old and detail['argument'] == detail['node'], 'Wrong generic argument')
    if mode == 0:
        require(detail['keep'] == active and detail['receiver'] == detail['object'] and
                integer(detail['result']) and detail['result'] == 42, 'Wrong receiver or active body')
        ids.extend([detail['saved'], detail['resolved']])
        capacity = detail['capacity']
        require(detail['savedArg'] == detail['baseline'] and detail['resolved'] == detail['fresh'] and
                integer(capacity, 1) and capacity < 65536, 'Wrong constructed type remap')
        for key in ('add', 'get'):
            row = detail[key]
            fields(row, 'contract declaration implementation entry slot offset index owner', 'Interface call')
            ids.extend([row['contract'], row['declaration'], row['implementation']])
            require(row['entry'] == row['implementation'] and row['owner'] == detail['resolved'] and
                    all(integer(row[k]) for k in ('slot', 'offset', 'index')) and
                    row['slot'] + row['offset'] == row['index'] < capacity, 'Wrong interface dispatch')
        require(detail['add']['index'] != detail['get']['index'], 'Aliased interface slots')
    else:
        ids.extend([detail['definition'], detail['method'], detail['array']])
        require(detail['method'] == detail['repeat'] and detail['array'] == detail['again'] and
                detail['element'] == detail['node'] and integer(detail['length']) and detail['length'] == 0,
                'Wrong closed Array.Empty result')
    require(all(type(p) is str and re.fullmatch('0x[1-9a-f][0-9a-f]{0,15}', p) for p in ids) and
            len(set(ids)) == len(ids), 'Missing or aliased generic identity')
    if mode == 0:
        return dict(operation='List<Node>', addSlot=detail['add']['index'], getSlot=detail['get']['index'],
                    result=detail['result'])
    return dict(operation='Array.Empty<Node>', length=detail['length'])


def verify_visibility(diag, mode):
    """Node[] and instantiated BCL classes can reference active Node metadata after commit."""
    require(integer(mode) and mode in (0, 1), 'Wrong generic mode')
    classes = diag.get('ordinaryClasses')
    require(type(classes) is list and classes, 'Missing generic visibility')
    ordinary, staged = [], set()
    arrays = 0
    for row in classes:
        fields(row, 'assemblyName typeName isInterpreter isConstructedGeneric usesStagedMetadata',
               'Generic class visibility')
        name = row['typeName']
        if row['assemblyName'] == 'Methods' and name == 'R03.Node[]':
            require(row['isInterpreter'] is True and row['isConstructedGeneric'] is False and
                    row['usesStagedMetadata'] is True, 'Unexpected Node array')
            arrays += 1
        elif row['assemblyName'] == 'mscorlib' and row['usesStagedMetadata'] is True:
            require(type(name) is str and name and row['isConstructedGeneric'] is True and
                    row['isInterpreter'] is False, 'Unexpected constructed core type')
            staged.add(name)
        else:
            ordinary.append(row)
    require(arrays == 1 and type(diag.get('ordinaryAssemblies')) is list and
            dict(name='mscorlib', isInterpreter=False) in diag['ordinaryAssemblies'],
            'Missing or duplicate active array or core owner')
    if mode == 0:
        required = {'System.Collections.Generic.' + n + '`1' for n in ('List', 'IList', 'ICollection')}
        require(required <= staged, 'Missing active list or interface projection')
    verify_ordinary(dict(diag, ordinaryClasses=ordinary), True, instantiated=True)
    return classes
