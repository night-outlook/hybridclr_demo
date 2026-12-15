"""Local LV07-R03 CLI. The LV supervisor owns the lock and captures stdout."""
import argparse
import json
from pathlib import Path
import sys

import lv07_successor


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('phase', choices=('preflight','generate'))
    parser.add_argument('--demo',required=True)
    parser.add_argument('--workspace',type=Path,required=True)
    parser.add_argument('--task',required=True)
    parser.add_argument('--preflight-sha256')
    if sys.platform!='darwin':
        parser.error('Mac required')
    print(json.dumps(lv07_successor.execute(parser.parse_args()),sort_keys=True,indent=2))
