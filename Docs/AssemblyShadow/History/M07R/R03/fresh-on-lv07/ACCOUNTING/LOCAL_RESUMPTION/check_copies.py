"""Replay the local observation and reject changes in independent in-memory copies."""
from copy import deepcopy
from pathlib import Path
import sys

from reconcile import inputs, reconcile


def run(path):
    original, result, design = inputs(path)
    print(reconcile(original, result, design))
    def reject(label, mutate):
        copy = deepcopy(original)
        mutate(copy)
        try:
            reconcile(copy, result, design)
        except ValueError:
            return
        raise RuntimeError('Unexpected pass: ' + label)

    def file(inv, role, name):
        return next(e for e in inv['entries'] if e['root'] == role and Path(e['path']).name == name)

    reject('absences', lambda v:v['absence'].clear())
    reject('truncation', lambda v:v['entries'].pop())
    reject('roster', lambda v:v['entries'][0]['children'].pop())
    reject('unbound omission', lambda v:v['unboundPaths'].pop())
    reject('allocation', lambda v:v['allocationBytes'].update(audit=0))
    reject('inode', lambda v:v['entries'][1]['after'].update(ino=0))
    reject('owner', lambda v:file(v,'lock','owner').update(sha256='0'*64))
    reject('seal', lambda v:file(v,'audit','tests.sha256').update(sha256='0'*64))
    reject('duplicate', lambda v:file(v,'external','preflight.json').update(sha256='0'*64))
    print('9/9 inventory mutations rejected')


if __name__ == '__main__':
    run(Path(sys.argv[1]))
