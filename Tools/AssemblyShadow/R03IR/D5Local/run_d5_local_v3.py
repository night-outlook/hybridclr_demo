"""CLI for the V3 source-only executable admission runner."""
import argparse
import json


# Installed only on a module initialized from the trusted host’s captured bytes.
_attested_import = None


def main(argv=None, *, originals=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--execute", action="store_true", required=True)
    parser.add_argument("--evidence", action="append", default=[])
    args = parser.parse_args(argv)
    if _attested_import is None or originals is None:
        result = {"result": "TrustedBootstrapRequired", "canDispatch": False, "canWrite": False,
                  "outputCreated": False, "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION"}
    else:
        writer = _attested_import("writer")
        result = writer.seal(originals=originals, evidence=args.evidence)
    print(json.dumps(result, sort_keys=True))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
