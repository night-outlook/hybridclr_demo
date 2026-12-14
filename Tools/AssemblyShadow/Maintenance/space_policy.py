"""Local planning and staged-content checks. No deletion or execution authority."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

MIB = 1024 ** 2
GIB = 1024 ** 3
DEFAULT_CAP = 16 * GIB
# Owner option B: only the focused LV06 successor is active. The ceiling
# records a future planning limit; no planner or monitor can select it.
VARIANT_CAP = 17 * GIB
R03_CEILING = 26 * GIB
VARIANT_SCOPE = 'R03-M07-VARIANTS-LV06-B'
VARIANT_POOL = Path('/Users/ah/GitHub/hybridclr/.assembly-shadow-outputs')
VARIANT_PHASES = {'audit': (1024, 16), 'build': (6144, 640), 'player': (1024, 512)}


def cap_for(peak, growth, variant_phase=None):
    if variant_phase is None:
        return DEFAULT_CAP
    if (type(variant_phase) is not str or variant_phase not in VARIANT_PHASES or
            (peak, growth) != tuple(v * MIB for v in VARIANT_PHASES[variant_phase])):
        raise ValueError('Unknown LV06 variant capacity phase or budget')
    return VARIANT_CAP


def check_variant_pool(pool):
    if pool != VARIANT_POOL or not pool.is_dir() or pool.resolve(strict=True) != pool:
        raise ValueError('LV06 requires the approved canonical Mac pool')


def staged_errors():
    # Raw diff reports the actual staged blob, even with partial staging.
    diff = subprocess.check_output([
        "git", "diff", "--cached", "--raw", "--no-abbrev", "--no-renames",
        "--diff-filter=AMT", "-z", "--",
    ])
    fields = diff.split(b"\0")[:-1]
    blobs = {}
    for header, path in zip(fields[::2], fields[1::2], strict=True):
        _, mode, _, oid, _ = header.split()
        if mode != b"160000":
            blobs.setdefault(oid, []).append(os.fsdecode(path))
    if not blobs:
        return []
    sizes = subprocess.check_output(
        ["git", "cat-file", "--batch-check=%(objectsize)"],
        input=b"\n".join(blobs) + b"\n").splitlines()
    total = 0
    errors = []
    for paths, size in zip(blobs.values(), sizes, strict=True):
        total += int(size)
        for path in paths:
            parts = Path(path).parts
            if (any(p.endswith((".app", ".dSYM", ".tar.gz.parts")) for p in parts)
                    or path.endswith((".apk", ".aab", ".ipa", ".part"))):
                errors.append("Generated output: " + repr(path))
            elif int(size) > 5 * MIB:
                errors.append("Staged file exceeds 5 MiB: " + repr(path))
    if total > 20 * MIB:
        errors.append("Distinct staged blobs exceed 20 MiB")
    return errors


def plan(free, peak, retained, growth, *, variant_phase=None):
    if peak <= 0 or min(retained, growth) < 0 or growth > peak:
        raise ValueError("Specify positive peak and valid nonnegative output sizes")
    cap = cap_for(peak, growth, variant_phase)
    # Include scratch, both sides of copies, intermediate and final products in peak.
    required = max(64 * GIB, peak + 50 * GIB)
    return required, free >= required and retained + growth <= cap


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("staged")
    budget = actions.add_parser("plan", allow_abbrev=False)
    budget.add_argument("output_parent", type=Path)
    for name in ("peak", "growth"):
        budget.add_argument("--" + name + "-mib", type=int, required=True)
    budget.add_argument("--variant-phase", choices=VARIANT_PHASES)
    args = parser.parse_args()
    if args.action == "staged":
        errors = staged_errors()
        if errors:
            print(*errors, sep="\n", file=sys.stderr)
            print("Keep generated files outside Git. Commit a compact result and hashes.",
                  file=sys.stderr)
        return int(bool(errors))
    pool = args.output_parent
    if not pool.is_dir() or pool.resolve() != pool.absolute():
        parser.error("Use the canonical output pool directory")
    try:
        cap = cap_for(args.peak_mib * MIB, args.growth_mib * MIB, args.variant_phase)
        if args.variant_phase is not None:
            check_variant_pool(pool)
    except ValueError as exc:
        parser.error(str(exc))
    # Count everything still occupying the pool, including interrupted scratch.
    retained = int(subprocess.check_output(["du", "-sk", str(pool.resolve())]).split()[0]) * 1024
    free = shutil.disk_usage(pool).free
    try:
        required, fits = plan(free, args.peak_mib * MIB, retained,
                              args.growth_mib * MIB, variant_phase=args.variant_phase)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"free={free // MIB} MiB required={required // MIB} MiB "
          f"retained_after={(retained + MIB - 1) // MIB + args.growth_mib}/{cap // MIB} MiB "
          f"budget={'fits' if fits else 'blocked'}")
    if args.variant_phase is not None:
        print(f"scope={VARIANT_SCOPE} phase={args.variant_phase} executionAuthorized=false")
    return int(not fits)


if __name__ == "__main__":
    sys.exit(main())
