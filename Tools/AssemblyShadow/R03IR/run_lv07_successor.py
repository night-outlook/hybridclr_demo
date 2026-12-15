"""Local LV07-R03 CLI. The LV supervisor owns the lock and captures stdout."""
import argparse
import json
from pathlib import Path
import sys

import lv07_successor


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('phase', choices=('preflight','verify-copy','generate','settle'))
    parser.add_argument('--demo',required=True)
    parser.add_argument('--workspace',type=Path,required=True)
    parser.add_argument('--task',required=True)
    parser.add_argument('--preflight-sha256')
    if sys.platform!='darwin':
        parser.error('Mac required')
    args = parser.parse_args()
    if args.phase == 'verify-copy':
        if args.workspace != lv07_successor.COORD/'WORKSPACE.json' or not args.preflight_sha256:
            parser.error('Exact workspace and preflight SHA-256 required')
        data = lv07_successor.verify_for_copy(args.task,args.demo,args.preflight_sha256)
        sys.stdout.buffer.write(data)
    else:
        print(json.dumps(lv07_successor.execute(args),sort_keys=True,indent=2))
