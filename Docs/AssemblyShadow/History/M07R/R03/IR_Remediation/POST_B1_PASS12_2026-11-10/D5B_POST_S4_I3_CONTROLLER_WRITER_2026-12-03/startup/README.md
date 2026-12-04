# Bounded startup-pipe correction evidence

Baseline source: night-outlook/hybridclr_demo at 48a3edc54bf0846895f1ef9973607ced464727b5.

Only d5b_trusted_bootstrap_v4.py and test_d5b_trusted_bootstrap_v4.py were edited in the shared source snapshot. No remote writes or integration run were performed by this task.

## Change

The parent sends the exact serialized startup bytes through _send_worker_startup. The helper accepts nonempty immutable bytes up to the existing 24 MiB worker limit, uses nonblocking pipe writes with a monotonic deadline (120 seconds by default), and detaches and closes stdin on success, timeout, reader loss, or invalid input. The fresh stream has no pending Python-buffer writes. Existing parent kill/communicate cleanup and closed entry behavior are retained.

## Focused validation

- StartupPipeTransfer: 4 tests passed; unittest reported 0.257 seconds.
- Complete test_d5b_trusted_bootstrap_v4.py: 21 tests passed; unittest reported 0.335 seconds.
- The 4 new tests are included in the 21-test full module. These are 21 distinct test methods, not 25.
- Real child cases cover exact byte delivery plus EOF, a nonreader with a 0.1-second transfer timeout, a closed reader, and invalid bounded input/deadline rejection without delivery.
- Each test registers kill/reap cleanup for every child. The full suite also retains standalone bootstrap and CLI no-authority checks.

Exact commands, interpreter identity, timing, exit codes and stream hashes are in test_runs.json. Exact stdout/stderr logs are retained separately.

## Original-path reproduction

reproduce_original_startup.py is a transfer-only demonstration. A supervising process owns two direct children: a ready nonreader and a writer executing the original blocking stdin.write/close sequence. The write was still blocked at the supervisor's 0.25-second deadline. Both children were killed and reaped; original_path_reproduction.json records the process identities, commands, byte count, stream hashes and outcomes. No controller, grant, dry receipt writer or Local operation is invoked by this demonstration.

This demonstrates the startup robustness gap; it does not claim that the green intermediate CI run at 48a3edc was hung.

## Source identities

| File | Bytes | Git blob | SHA-256 |
|---|---:|---|---|
| d5b_trusted_bootstrap_v4.py | 51834 | 951467838b6e03a0c4f806f2b218bcf72ac10ffd | b1974dcf80da273c7d79c53667b6bb05df2c0a4fac02143422f9b410bdeacab2 |
| test_d5b_trusted_bootstrap_v4.py | 22085 | 053ea29b93541f2020440937b1d3fe892cdeb6fa | e3968096c16ddc0abf97ff1b7c3de59fb388a76256326fc004f8b1201dc1cae3 |

baseline.json and changed_sources.json provide machine-readable identities. Before/after byte copies and startup_fix.patch retain the exact change. Final remote source publication, rebuilt full CI evidence and independent acceptance remain the Primary workflow's separate steps.

