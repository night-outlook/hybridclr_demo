"""V4 dry-admission entry. A trusted live worker session is required."""
import argparse
import json


_attested_import = None


def main(argv=None, *, originals=None, session=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--execute", required=True, action="store_true")
    parser.add_argument("--evidence", action="append", default=[])
    parser.parse_args(argv)
    if _attested_import is None or originals is None:
        result = {"result": "TrustedBootstrapRequired", "canDispatch": False,
                  "canWrite": False, "outputCreated": False,
                  "WEB_TO_LOCAL": "CLOSED_NO_LOCAL_EXECUTION"}
    else:
        result = _attested_import("writer").seal(originals=originals, session=session)
    status = 0 if result.get("result") == "DryAdmissionWriterReturnedV4" else 1
    print(json.dumps(result, sort_keys=True, allow_nan=False), flush=True)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
