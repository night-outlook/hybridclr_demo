# C01 conditional Local deployment procedure

**Status: private, unpublished proposal; C01-A and C01-B remain unapproved.** The existing approval for `D5B-PRELIMINARY-INVENTORY-20261204-P01` is preserved. It does not approve this new capture facility, deployment, or additional administrative reads. This procedure records future conditional actions; no Mac action has been performed.

## 1. Establish the two decision gates

First obtain the separate source-only decision `D5B-P01-CAPTURE-C01-A` for the exact `PUBLICATION_PLAN.json` file set. After authorized publication, Primary must prepare the normal authoritative handoff identifying the actual published source commit, externally pinned release manifest, four freshly verified remote heads and the reviewed C01 procedure. This private packet is not that formal handoff. Source publication alone leaves `WEB_TO_LOCAL` at `CLOSED_NO_LOCAL_EXECUTION`.

Local use additionally requires explicit `D5B-P01-CAPTURE-C01-B` approval for this concrete deployment, verification writes, and bounded administrative reads, tied to the already approved Mac session and P01 scope. Check the authoritative handoff before using C01-B. Local result publication is a further, separate decision. Neither C01 decision grants a tool installation, repository mutation, new Runner/candidate, D5B execution, `D5LocalValidation`, Native/Unity/Player execution, or production admission.

## 2. Establish independent prerequisites

Use an existing, independently trusted transport, bounded read/hash capability, and installation evidence. Before executing these release bytes, establish the actual installed `/usr/bin/env`, `/usr/bin/python3` launcher, actual CPython interpreter, Python version, standard-library installation, and selected system Git provenance. The accepted runtime is installed CPython 3.9–3.14 on `darwin arm64`; no installation, upgrade, interpreter fallback, or substitute command is included.

Record actual paths, versions, digests, ownership observations, installation provenance references, and the operator/session evidence. A hash reported by the proposed program establishes observed bytes, not their trusted origin. The standard-library path and loaded-module list do not authenticate every installed library byte. Unknown facts remain unknown; do not fill them from this Linux review environment or from assumptions about a usual Mac installation.

If Local cannot independently establish runtime/Git provenance, authenticate the received source, or perform exclusive destination copies with the required path checks, stop and return that prerequisite. Do not invent an installer, bootstrap script, alternate CLI, or additional staging facility.

## 3. Admit and copy the exact deployment inputs

The sole deployment root is:

`/Users/ah/GitHub/hybridclr/d5b-p01-capture-1.0.0`

Its parent must already exist. Establish canonical absolute spelling, absence of the leaf, no symlink components, and stable named/held-descriptor identities through the existing ancestors. Establish lexical and physical separation from the workspace/source roots, Original-S and historical roots, Runner, receipt parent/candidate, and approved P01 evidence sink. Compare existing endpoint device/inode identities against opposite ancestors in both directions. Missing protected leaves have no invented identity: use their proposed spelling and held existing ancestors, record that limit, and refuse if separation cannot be established.

Using the already trusted exclusive-copy capability, create exactly one fresh `0700` deployment directory and these five flat `0600`, regular, single-link files:

| Filename | Exact bytes |
|---|---:|
| `p01_capture_v1.py` | 50,431 |
| `p01_capture_process.py` | 15,441 |
| `p01_capture_fs.py` | 37,430 |
| `p01_capture_selfcheck.py` | 25,790 |
| `RELEASE_MANIFEST.json` | 1,412 |

The five files total **130,504 bytes**. Verify each received source against its manifest byte count and SHA-256 using independently trusted read/hash evidence. Verify the final named files and descriptor identities before execution. Do not follow links, overwrite or adopt existing entries, extract a tree/archive, install the review ZIP, copy tests, or create staging/extra directories.

The complete deployment input allowance is **2,097,152 bytes**, including the five release files and the two later completed records: `LOCAL_ADMISSION.json` at most **65,536 bytes**, and `APPROVED_SCOPE.txt` at most **32,768 bytes**. Both also require exclusive `0600` regular-file creation. Later verification has its own separate budget below.

The reviewed manifest SHA-256 is:

`5384dd2c48fe21b97dd726312902b3ec6b9b99d169fceb72ed334696e7b72b26`

The authoritative handoff must bind this exact digest; a differently pinned release requires renewed review.

## 4. Verify the installed release and observed runtime

After those prerequisites, the approved launcher must execute this exact JSON argv record, with cwd `/`, closed/EOF stdin, and stdout/stderr retained through the existing session facility. Do not add output redirections or new transcript files.

```json
{
  "argv": [
    "/usr/bin/env", "-i",
    "PATH=/usr/bin:/bin:/usr/sbin:/sbin", "LANG=C", "LC_ALL=C",
    "/usr/bin/python3", "-I", "-S", "-B",
    "/Users/ah/GitHub/hybridclr/d5b-p01-capture-1.0.0/p01_capture_v1.py",
    "verify-deployment",
    "--manifest-sha256",
    "5384dd2c48fe21b97dd726312902b3ec6b9b99d169fceb72ed334696e7b72b26"
  ],
  "cwd": "/",
  "stdin": "closed/EOF"
}
```

`-I -S -B` requires isolated execution, no site initialization, and no bytecode writes. `verify-deployment` checks release pins and reports observed runtime identities; it creates no verification fixtures or P01 evidence. Compare its actual Mac version, launcher/interpreter hashes, `sysExecutable`, base prefix, standard-library root, and selected Git path/hash against independent installation evidence. Stop on mismatch or missing provenance.

## 5. Complete and externally pin Local admission

Complete the exact schema in `LOCAL_ADMISSION.template.json` using actual Local facts. Preserve the session/operator references, C01-B and existing P01 decision references, runtime and Git provenance references, observed runtime/Git values, and one to sixteen independently retained bootstrap-evidence records with their actual SHA-256 values. Retain the applicable actual approval text in `APPROVED_SCOPE.txt` and bind its digest in admission.

Complete these records before their exclusive destination writes, without an extra staging directory. Never deploy the null-filled template as admission or invent a provenance reference. Independently read back and hash the final admission bytes. Record that actual admission digest externally alongside the handoff and verification evidence. No actual Mac admission digest exists in this proposal.

## 6. Run the bounded P01 operation once

Only after all preceding gates pass, complete the following command record by replacing its single marked admission value with the independently obtained 64-character lowercase SHA-256. The marked record is not executable as printed; every other argument remains exact.

```json
{
  "argv": [
    "/usr/bin/env", "-i",
    "PATH=/usr/bin:/bin:/usr/sbin:/sbin", "LANG=C", "LC_ALL=C",
    "/usr/bin/python3", "-I", "-S", "-B",
    "/Users/ah/GitHub/hybridclr/d5b-p01-capture-1.0.0/p01_capture_v1.py",
    "run-p01",
    "--manifest-sha256",
    "5384dd2c48fe21b97dd726312902b3ec6b9b99d169fceb72ed334696e7b72b26",
    "--admission-sha256", "<ACTUAL_LOCAL_ADMISSION_SHA256>"
  ],
  "cwd": "/",
  "stdin": "closed/EOF"
}
```

The driver validates admission, runs synthetic self-checks, and proceeds to P01 inventory only after `Passed`. Its approved evidence sink is `/Users/ah/GitHub/hybridclr/d5b-qualification-inventory-20261204-p01`, with the existing **33,554,432-byte** limit. Raw ioreg-like streams remain private bounded memory; they are not written to files or transcript. No direct evidence output is authorized elsewhere.

## 7. Account for the exact self-check writes

The fresh root is `/Users/ah/GitHub/hybridclr/d5b-p01-capture-1.0.0/verification`; its only child directory is `results`. Both are `0700`. Flat regular files are `0600`:

| Relative filename | Bytes or maximum |
|---|---:|
| `fixture_environment.py` | 425 |
| `fixture_normal.py` | 68 |
| `fixture_nonzero.py` | 87 |
| `fixture_stdout_limit.py` | 34 |
| `fixture_stderr_limit.py` | 34 |
| `fixture_timeout.py` | 28 |
| `fixture_uuid_unique.py` | 204 |
| `fixture_uuid_duplicate.py` | 265 |
| `read_fixture.bin` | 23 |
| `exclusive_fixture.bin` | 28 |
| `results/selfcheck_report.json` | 524,288 maximum |

The sole permitted symlink fixture is `nofollow-link -> read_fixture.bin`; its target spelling is 16 bytes. `budget-refusal` must remain absent. Fixed files total 1,196 bytes; reservation including the target and report is **525,500 bytes**, under the **4,194,304-byte** cap. No captured subprocess stream files are retained.

Fixed subprocesses use `sys.executable -I -S -B -c`, cwd `/`, EOF stdin, 256-byte stream caps, five-second deadlines except the 0.25-second timeout fixture, and five-second cleanup. Deadlines cannot preempt stalled kernel calls. Exact fixture code, replacement environment, arguments, limits, and outcomes are retained. The twelve review self-check tests passed in the synthetic test environment; they establish no actual Mac result or continuous custody.

## 8. Preserve failure effects and report the boundary

Expected negative fixtures pass only when their specified refusal occurs. For every other collision, drift, failure, interruption, limit, or cleanup uncertainty, stop. Preserve all created objects. Do not retry automatically, overwrite, adopt, delete, or choose a new sink. A failed/interrupting syscall can leave effects even when no completed archive outcome is available. Retain safe stage/error metadata, attempted operations, reported byte counts, observed entries, and unknown-effect/reconciliation indicators through the existing reporting channel.

The stored self-check report precedes its own exclusive archive write; the returned outcome records that final write. An interrupted fixture creates no report afterward. These limits require read-only reconciliation before any new decision. Return the blocked prerequisite or preliminary outcome to Primary; Local report publication remains separately authorized. No outcome advances R03, H2, production qualification, or the human-review gate automatically.
