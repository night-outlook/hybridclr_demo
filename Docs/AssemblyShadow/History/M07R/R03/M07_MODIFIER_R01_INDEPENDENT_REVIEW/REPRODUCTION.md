# Reproduce the M07 independent checks

Use a Linux Web source workspace with the four sibling names and exact clean HEADs H, N, hybridclr_unity and il2cpp_plus in the [report](INDEPENDENT_REVIEW.md). Keep the review directory outside those pinned worktrees. Supply native B, demo P and M, and the S checkpoint tree `2acdcc0ec3c0f15dea11f99bc9c5d6d0f431de79` with the physical evidence index, host files and source objects. Git downloads are disabled inside the checks. The scripts take one absolute argument, the parent of the four sibling checkouts. Run serially from this review directory with WEB set to that path.

```bash
set -eu
python3 -B replay.py "$WEB"
python3 -B reconcile.py "$WEB"
python3 -B challenge.py "$WEB"
```

Compare stdout to [REPLAY.json](REPLAY.json), [RECONCILIATION.json](RECONCILIATION.json) and [CHALLENGE.json](CHALLENGE.json). Two complete runs matched byte for byte after normalizing only the unittest durations in REPLAY.json. Host version banners may vary. Progress goes to stderr. Temporary compilations and signature extracts are scoped to Python TemporaryDirectory. No repository changes, installed Unity dependencies or Mac operations are needed.

## Published tests

[replay.py](replay.py) checks raw Git commit identities, sole parents, deltas, whitespace, protected evidence, pins and clean status. From Tools/AssemblyShadow/R03IR its command vectors are equivalent to the following.

```bash
set -eu
export CXX=g++ GIT_NO_LAZY_FETCH=1 GIT_ALLOW_PROTOCOL='' PYTHONDONTWRITEBYTECODE=1
unset R03_SANITIZERS
python3 -B -V
g++ --version
python3 -B admission_inventory.py
python3 -B -m unittest -v test_modifier_cache
ASAN_OPTIONS=detect_leaks=0 R03_SANITIZERS=1 python3 -B -m unittest test_modifier_cache
tests="test_modifier_cache test_method_contracts test_cumulative_player test_admission_inventory test_layout_controls test_layout_player test_role_package test_role_replay test_dispatch_matrix test_dispatch_generic test_dispatch_delegate test_dispatch_stack test_retained_handles test_reconcile_graph test_focused_player test_publication_boundary test_supervised_build test_bee_events test_release_trial test_resource_signing test_build_capture"
python3 -B -m unittest $tests
python3 -B -O -m unittest $tests
(cd ../Maintenance && python3 -B -m unittest test_space_policy)
```

The runner then passes the 12 exact test_release_player.ObserverTests names in the replay JSON to `python3 -B -m unittest`. It excludes test_fixture and test_open_handle_blocks_settlement. In hybridclr it compiles and runs the bounds test with a fresh temporary path.

```bash
g++ -std=c++11 -O2 -Wall -Wextra -Werror -I. tests/metadata/BlobReaderBoundsTests.cpp -o "$tmp/blob_test"
"$tmp/blob_test"
```

The inventory stdout SHA-256 is `031c0777d62258e88c5cfae7e5ec340fa8cf14dfbaf9100e8429d222d9a76bf3`. Its 17-pair comparison is independent of the pinned N versus B diff. There is no managed host rerun.

## Evidence and additional challenges

[reconcile.py](reconcile.py) reads the three original compact Git blobs at M. Its small, fixture-specific CLI reader finds the metadata streams, Module row, GUID, MethodDef row 2 and target TypeRef row 2 independently of the submitted driver. It uses the unchanged method oracle and cumulative fixture builder for the cross-checks. It performs no reconstruction of absent Mac evidence.

[challenge.py](challenge.py) uses R03IR/test_modifier_cache.py 22–50 to take unmodified function bodies from pinned blobs in a temporary input directory. All three negative controls compile the unchanged submitted NativeDiagnostics/ModifierCacheHost.cpp. Only the three files changed between B and N need selecting. The expected executable exits are 1 with the recorded diagnostic. Compiler failure never counts as a passing negative.

The four supplemental runs use [probe.cpp](probe.cpp) with the B or N bodies and Shadow 0 or 1. The script records exact compiler arguments in the execute function. It uses C++11, `-O2`, `HYBRIDCLR_UNITY_2021_OR_NEW=1`, the corresponding Shadow define, the temporary includes, HybridCLR and the pinned VM headers. The adapter changes only in a scratch copy. Added production bodies include ReadArrayType and RaiseBadImageException. A controlled IsStaging value and a throwing ordinary VM stand-in distinguish the branches. Resolver names are synthetic, and malformed reader errors are trapped. The N ON build compiles the four VM type and tuple hash/compare units, with a forward declaration for the unused StringUtils import to avoid the Unity SDK. It uses the standalone codec with synthetic offsets and a small charge limit. The actual VM registration table, allocator, mutex, image publication, error translation and call paths are outside the executable probes.

Signature output fields are label, entry count, return modifiers, parameter modifiers, local code, key and detail, separated by vertical bars. OFF uses -1 for no key call. The baseline key must equal the original Mac active key. The enabled N target must match the code, reason and empty key from mode 207. Each process starts a fresh host pool, then retains it between signatures. The reverse case places modreq on the return and a plain parameter second. The optional case puts modopt on the parameter.

The submitted test checks both directions, equal copies, pinned, byref, recursive keys, attributes and 0–31 counts. Its OFF profile omits the target and its ranked array check calls the pooling helper directly. The supplement covers both omissions at host level. Both harnesses retain host allocation, TypeRef resolution, class and formatted name substitutes. A host-created MethodInfo can exercise the actual logical-key header but cannot verify the installed Player's metadata handoff.
