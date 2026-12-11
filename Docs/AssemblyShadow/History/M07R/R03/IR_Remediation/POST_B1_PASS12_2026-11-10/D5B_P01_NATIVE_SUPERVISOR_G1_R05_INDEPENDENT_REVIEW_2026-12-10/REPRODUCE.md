# Reproducing the independent G1 R05 evidence

Use an isolated Linux source host with Python 3, GCC with ASan/UBSan, GNU nm and the Git history. The only build commands here are the bounded tests. The production Makefile, external runtime, accepted reader and platform APIs have no role in this replay.

## Check the archived bytes

From the review directory, run `python3 -I -B verify.py "$REPO"` with REPO set to the absolute path of a Git repository containing the pinned commits. This reads Git objects and the delivered packet. It never imports the reader or runs the supervisor. It checks exact raw files including empty streams, recorded command inputs after path substitutions, the prior comparisons, both loop slices and the independent index. It expects the published evidence layout. Fresh evidence from another machine may have different paths, timings, compiler banners and symbol addresses.

To check the containing publication separately, compare its only parent with H, its diff with the full path set in the index and its tree with a fresh Git readback. The index excludes its own byte pin. The containing Git tree binds that file.

## Repeat the bounded tests

Run the following Bash commands from this review directory. REPO points at the repository above. Use a fresh output directory. These commands assume a full checkout's Git objects are available. A filtered checkout can instead materialize exactly the same files by reading the blob identifiers from git ls-tree with git cat-file --batch.

```bash
set -eu
IR="$PWD"
python3 -I -B verify.py "$REPO"
A=4e5d17ed0f33940a6ed84bc15326a53e4e783134
P=395c90ccd2144c6c20ff5f603cdfa425458fbcb1
H=8e38bf0537325ec49157a56f8aff126fee7c3611
S=Tools/AssemblyShadow/R03IR/D5Local/P01NativeSupervisorV1
D=Docs/AssemblyShadow/History/M07R/R03/IR_Remediation/POST_B1_PASS12_2026-11-10
F="$D/D5B_P01_NATIVE_SUPERVISOR_G1_R05_2026-12-10"
R="$D/D5B_P01_NATIVE_SUPERVISOR_G1_R04_INDEPENDENT_REVIEW_2026-12-10"
WORK=$(mktemp -d)
mkdir "$WORK/P" "$WORK/A" "$WORK/H" "$WORK/results"
git -C "$REPO" archive "$P" -- "$S" | tar -xf - -C "$WORK/P"
git -C "$REPO" archive "$A" -- "$S" | tar -xf - -C "$WORK/A"
git -C "$REPO" archive "$H" -- "$F" "$R" | tar -xf - -C "$WORK/H"
SRC="$WORK/P/$S"
OLD="$WORK/A/$S"
OUT="$WORK/results"
RUNNER="$WORK/H/$F/replay/replay_probes.py"
REVIEW="$WORK/H/$R"
cd "$SRC"
timeout 240 python3 -I -B test_source_host.py --evidence-dir "$OUT/source_host" --sanitizers
timeout 240 python3 -I -B "$RUNNER" --source "$SRC" --review "$REVIEW" --out "$OUT" \
  --commit "$P" --tree 1319dbd7b29577f12255e135a931a7f61bd15554
sed -n '1224,1322p' driver.c | cmp - "$OUT/supplement/loop.inc"
mkdir "$OUT/edges"
cp "$IR/edges/edges.c" "$IR/edges/run.py" "$OUT/edges/"
timeout 240 python3 -I -B "$OUT/edges/run.py" "$SRC"
cd "$OLD"
status=0
timeout 240 python3 -I -B "$RUNNER" --source "$OLD" --review "$REVIEW" \
  --out "$OUT/baseline_r04" --commit "$A" --tree 2a0b18aa24172adfb84da1f6a5487f89c7cecbcd || status=$?
test "$status" = 1
sed -n '1175,1291p' driver.c | cmp - "$OUT/baseline_r04/supplement/loop.inc"
for group in probes supplement baseline_r04/probes baseline_r04/supplement edges
do
  for build in normal sanitized
  do
    for stream in stdout stderr
    do
      name="$group/${build}_run.$stream.txt"
      cmp "$OUT/$name" "$IR/$name"
    done
  done
done
```

The independent runs reconstructed P and A from validated Git blobs. The Git identity arguments to the probe runner are labels. The verifier checks the identities independently. In each new harness, full nm output is checked before running. The original worker probe uses the initialization gate. The supplement adds required backend start and command symbols. The P controller and extra harness also require the defined store cancel routine. No new import permission is needed.

The extra harness includes the unchanged reviewer doubles beside the regenerated P loop. Its runner independently extracts driver.c lines 1213–1324. It substitutes sleep and termination, caps this loop at one iteration and keeps real STOP publication. Each case has at most 32 scripted reads. The two completion cases exercise the sampler and STOP publisher directly. The controller harness in P uses two iterations and up to eight reads per case. The historical supplemental harness uses two iterations and up to 32 reads. Its old line-number comment has no bearing on the compiled include.

The expected R04 runner exit is 1 because each supplemental execution returns 1 against its contract expectation of 0. See [baseline output](replay/baseline.stdout.txt) for the nine exact names. The R04 original probe succeeds. The full R04 suite is compared from retained bytes. The full P suite runs fresh. In the suite only cases 1–9 of the short fixture recipe run, using the frozen synthetic input and replacement environment. Status −15 denotes signal 15. Sanitized runs specify ASAN_OPTIONS=detect_leaks=0 and UBSAN_OPTIONS=halt_on_error=1.

For the path-length control repeat the P probe command with a fresh absolute ASCII output path of 168 bytes, the length used by H. Compare all 24 probe stdout and stderr files with H. The [first run](replay/probes.json) and [matched-path control](replay/matched_path.json) retain their original paths and commands. The latter's complete output was moved beneath matched_path/ after comparison. On this host all raw bytes agreed at that length. In the first run only the address columns of four symbol listings changed. No symbol, type or imported version changed.

The suite and probe wrappers used a 240 s outer timeout, 45 s per recorded command and a 1 MiB check per captured stream. The extra runner uses the same inner limits. See [runner metadata](replay/COMMAND.json), [suite result](replay/suite.json), the corresponding separate raw streams, and each PROBE_RESULTS.json for details. The exact source and evidence remain the original P/H objects.
