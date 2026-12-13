"""Run five K or G controls once against the retained Release package and replay the result."""
import argparse
import json
from pathlib import Path
import sys
import uuid

import focused_player as focused
import layout_controls as layout
import replay_focused
from build_capture import file, require, sha


def find_package(pool):
    matches = []
    for path in pool.iterdir():
        try:
            key = uuid.UUID(path.name)
        except ValueError:
            continue
        if str(key) != path.name or path.is_symlink() or not path.is_dir():
            continue
        receipt = path/'supervised.json'
        if receipt.is_file() and not receipt.is_symlink() and sha(file(receipt)) == layout.PACKAGE:
            matches.append(path)
    require(len(matches) == 1, f'Expected one retained Release package, found {len(matches)}')
    return matches[0]


def main(output, cumulative=False):
    role = focused.CUMULATIVE if cumulative else focused.LAYOUT
    require(str(uuid.UUID(output.name)) == output.name and output.parent == focused.POOL and
            not output.exists() and not output.is_symlink(), 'New pool UUID required')
    control = find_package(focused.POOL)
    print('Retained package', control, 'output', output, file=sys.stderr, flush=True)
    focused.run(output, control, layout.PACKAGE, role)
    matrix = sha(file(output/'matrix.json'))
    print('Matrix SHA-256', matrix, file=sys.stderr, flush=True)
    count = replay_focused.replay(output, matrix, control, layout.PACKAGE, role)
    require(count == len(focused.cases(role)) == 5, 'Missing Release observations')
    print(json.dumps(dict(result='Observed', replayed=count, matrixSha256=matrix,
                          root=str(output), control=str(control), receipt=layout.PACKAGE,
                          buildAccepted=False, runtimeAcceptance=False), sort_keys=True))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--cumulative', action='store_true', help='Select G00-G04 instead of K00-K04')
    main(**vars(parser.parse_args()))
