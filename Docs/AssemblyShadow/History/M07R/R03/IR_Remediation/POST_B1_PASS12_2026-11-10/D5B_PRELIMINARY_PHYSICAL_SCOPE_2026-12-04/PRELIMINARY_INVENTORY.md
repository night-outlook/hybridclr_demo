# Fixed preliminary inventory protocol

**Proposed protocol for `D5B-PRELIMINARY-INVENTORY-20261204-P01`; not permission to execute.** Read [SCOPE_PROPOSAL.md](SCOPE_PROPOSAL.md) and its exact planning JSON first. No new preliminary CLI is supplied. The existing I4 `collect`, `assess` and `reconcile` commands are outside this preliminary scope.

## 1. Start prerequisites and evidence capture

The user must approve this scope for a concrete Local Mac/session. The operator records the independently trusted capture facility and actual tool executables before using it. A local terminal whose transcript captures raw child streams is not suitable for the `ioreg` query. If the facility cannot privately capture bounded streams or its identity is unavailable, mark the affected commands `Unavailable` and return that prerequisite. Do not create or run new wrapper code as an implicit part of this protocol. A new wrapper or deployment change returns to Primary for a concrete amendment.

If Python is part of an already installed trusted facility, record its actual absolute executable, interpreter version, standard-library/deployment provenance and read-only invocation with `-I -S -B`. No Python executable or deployment is claimed to exist on the Mac by this packet. No path search through user configuration, automatic installation, package installation or fallback interpreter is permitted. Trusted facility selection is an observed start prerequisite; a Linux interpreter or the source hash alone cannot establish it.

Capture one attempted/completed-stage record per group. Use closed stdin and cwd `/` for installed metadata commands. Preserve exit status, timeouts, truncation and errors; a failed query is not an empty successful result. Host times are labeled untrusted observation times. No qualified clock or authenticated operator identity is inferred from text fields.

The proposed evidence sink is `/Users/ah/GitHub/hybridclr/d5b-qualification-inventory-20261204-p01`. Capture initial path checks in bounded memory. Before creating it, validate the named parent and ancestor chain, verify absence without following a leaf, and check physical separation from the source roots, six historical roles, future receipt parent/candidate and runner. At most one new 0700 sink directory and exclusively created regular evidence files totaling at most 32 MiB are proposed. Existing objects, ambiguous paths, insufficient capture capability or inability to establish separation stop sink creation. Do not overwrite, append to an old result, select another suffix, create intermediate parent directories or clean up a partial sink. Return available findings through the authorized Local channel if the sink cannot be created; do not put raw identifiers into an automatic public transcript.

This is read-only inspection of project inputs with a separately enumerated evidence write. Reads may update atime and installed metadata tools remain trusted; no guarantee of a globally unchanged filesystem is made.

## 2. Location reads

Inspect only the exact roots in `SCOPE_PROPOSAL.json` and their relevant existing ancestor chains. No recursive traversal of source/history contents or broad disk search is included. Use ordinary no-follow metadata reads and directory descriptors: `lstat`, `O_RDONLY | O_DIRECTORY | O_NOFOLLOW`, named/descriptor device-inode comparisons, and canonical absolute spelling. Keep both endpoint and ancestor identities. Verify the four B1 child locations are strict descendants of their original B1 base and compare all six child pairs in both directions using endpoint-to-opposite-ancestor identities. A shared B1 ancestor alone is not overlap.

Existing source checkouts, Original-S and B1 history roots must remain as found. A missing expected history, symlinked ancestry, alias, mismatching root or failed read is a finding. Do not repair it. Original-S raw index/worktree cleanliness and full historical preservation remain unverified under this limited inventory.

If `/Users/ah/GitHub/hybridclr/d5b-dry-receipts` is a real canonical directory, read its device/inode, ancestors, available space and the candidate `R03-B2-D5-20261204-PQ01` with `stat(..., dir_fd=parent_fd, follow_symlinks=False)`. Only a successful lookup yielding `FileNotFoundError` establishes point absence under that actual parent. Any file, directory, symlink or dangling symlink is a collision; a lookup error is unavailable. If the parent itself is missing, record `ParentUnavailable_CandidateAbsenceNotEstablished` and inspect only its existing named ancestor chain. For sink separation from proposed missing leaves, use the canonical proposed spellings and the observed identities of their existing ancestors, recording which leaves do not exist; do not claim an observed identity for a future leaf. If those facts cannot establish separation, record `SeparationUnavailable` and do not create the sink. Do not create the parent or candidate.

Inspect the proposed runner leaf and existing named ancestors without creating or adopting a repository. Repeat observed roots, relevant ancestors and any valid candidate lookup after the other groups. Label this as sequential preliminary sampling, with no continuous custody claim. No case/normalization probe names, mutation experiment, namespace enrollment, lock or reservation is permitted. Provider/volume metadata may be retained only if already present in the trusted facility's existing read result; this permits no additional command, probe or broad metadata collection, including no added diskutil invocation. It cannot silently establish filename-equivalence rules.

## 3. Existing Git metadata only

Apply this group to the four exact source roots and historical Original-S only, after verifying each is its owning repository root. Do not treat the workspace, history base, receipt parent or other B1 evidence directories as Git repositories. Do not fetch, checkout, reset, clean, restore, update the index, change configuration, add a worktree or invoke hooks. No remote Git query is needed for this preliminary local group.

Record the actual independently selected system Git executable. The accepted local helper uses `shutil.which("git", path=os.defpath)`; it does not universally pin `/usr/bin/git`. A trusted facility may reproduce that selection only with its known interpreter `os.defpath` and must record the actual resolved executable. Stop if selecting or executing Git would require developer-tool installation or a different unapproved environment.

Every Git read uses this fixed prefix (each root is exactly one of the five listed roots):

```text
<recorded-system-git> --no-replace-objects --literal-pathspecs
  -c core.fsmonitor=false -c core.hooksPath=/dev/null
  -c core.attributesFile=/dev/null -c protocol.allow=never
  -C <exact-existing-root> <one-read-command>
```

The angle-bracket terms describe the observed trusted executable and enumerated root parameters; this is a protocol, not a ready shell script with fabricated paths. Use an argument array, not interpolated shell command text. Replacement environment:

```text
PATH=<trusted-interpreter-os.defpath>
LANG=C
LC_ALL=C
GIT_CONFIG_NOSYSTEM=1
GIT_CONFIG_SYSTEM=/dev/null
GIT_CONFIG_GLOBAL=/dev/null
GIT_CONFIG_COUNT=0
GIT_OPTIONAL_LOCKS=0
GIT_TERMINAL_PROMPT=0
GIT_NO_REPLACE_OBJECTS=1
GIT_NO_LAZY_FETCH=1
GIT_ATTR_NOSYSTEM=1
GIT_ALLOW_PROTOCOL=
```

The exact read-command allowlist is:

```text
rev-parse --show-object-format
rev-parse --is-bare-repository
rev-parse --show-toplevel
rev-parse --absolute-git-dir
rev-parse --path-format=absolute --git-common-dir
config --local --no-includes --get-all remote.origin.url
rev-parse --verify HEAD
rev-parse --verify HEAD^{tree}
symbolic-ref --quiet HEAD
show-ref --verify --hash refs/heads/codex/assembly-shadow-r01b-h1
config --local --no-includes --get core.sparseCheckout
config --local --no-includes --get core.sparseCheckoutCone
config --local --no-includes --get index.sparse
```

The `show-ref` command applies to the four source roots, not detached Original-S. A detached Original-S with exact expected commit `fc55d8b8ce1738fda465c06cd97dc2a8f95ce34b` is recorded accurately. A source branch difference, absent local branch, dirty/sparse indication or missing object is a finding, not permission to synchronize it. Exit 1 for an absent optional configuration key or detached `symbolic-ref` is retained with its documented context; it is not represented as a command that returned a value.

Inspect only the origin identity. If a returned URL contains userinfo or a credential, retain the original privately with its digest and report repository equivalence without exposing the credential. Do not run an unrestricted configuration dump or environment dump. The three sparse settings are diagnostic observations only. This metadata roster does not audit all Git configuration, index flags, full raw worktree bytes or credential/helper behavior and cannot declare a clean qualification result.

The existing retained Git helper has a 30-second subprocess timeout and no hard in-flight output cap. This protocol requires the selected capture facility to impose a 30-second command deadline and a 1 MiB cap per stream; that is a proposed facility prerequisite, not a claim about the existing helper. If the facility cannot meet it, mark the command group unavailable rather than attribute the host helper's limits to Git.

## 4. Host command allowlist and reads

The fixed Apple argument arrays are copied from accepted host leaf blob `95274c17648433f6705f77343cf40dcba5b17a49`:

| Order | Exact argv | Retention |
|---|---|---|
| Before identity | `/usr/sbin/ioreg -rd1 -c IOPlatformExpertDevice` | Selected UUID and captured-stream metadata only, as below. |
| Before boot | `/usr/sbin/sysctl -n kern.bootsessionuuid` | Bounded original streams and parsed UUID. |
| Xcode | `/usr/bin/xcodebuild -version` | Bounded original streams. |
| License status | `/usr/bin/xcodebuild -license check` | Bounded original streams; no license acceptance. |
| SDK selection | `/usr/bin/xcrun --sdk macosx --show-sdk-path` | Bounded original streams and resolved directory identity. |
| Clang selection | `/usr/bin/xcrun --sdk macosx --find clang` | Bounded original streams and resolved executable identity/hash. |
| After identity | `/usr/sbin/ioreg -rd1 -c IOPlatformExpertDevice` | Same private retention rule. |
| After boot | `/usr/sbin/sysctl -n kern.bootsessionuuid` | Bounded original streams and parsed UUID. |

Use cwd `/`, closed stdin and exactly `PATH=/usr/bin:/bin:/usr/sbin:/sbin`, `LANG=C`, `LC_ALL=C`. Do not inherit `DEVELOPER_DIR`, SDK, loader, proxy, HOME or user PATH settings. Missing tools or a license/first-launch prompt stop the group. No `-license accept`, `-runFirstLaunch`, install, update or alternate-tool fallback is included.

The host capture requirement is a 45-second deadline and 1 MiB per stdout/stderr stream. On failure, terminate/reap only the query's owned process group (up to five seconds for reaping), preserving timeout, truncation and cleanup uncertainty. These are the accepted host leaf's stated limits. Verify the selected facility actually provides them before running a query.

For each `ioreg` sample, capture stdout and stderr only in private bounded memory. Retain byte counts, SHA-256, completeness, observed-byte lower bounds and digest scope for both streams, plus exactly one syntactically valid selected `IOPlatformUUID` on a successful sample. Require exactly one occurrence of the `"IOPlatformUUID"` key and exactly one matching complete field; duplicate, malformed or missing occurrences reject the sample rather than select the first match. Failed or truncated capture may have no UUID. Do not retain the raw/base64 streams. A truncated digest is a captured-prefix digest. Do not use `tee`, a raw terminal transcript or a `grep`/`awk` pipeline assumed equivalent to this behavior. If private capture is unavailable, do not invoke `ioreg`; report machine UUID unavailable.

The direct read allowlist additionally covers actual platform/architecture metadata; `/Applications/Unity/Hub/Editor/2022.3.62f2/Unity.app/Contents/MacOS/Unity` before/after SHA-256 and executable identity; the invoked metadata executables before/after; the SDK and clang paths returned by the fixed queries; and available space on the existing proposed receipt parent. No executable is launched to obtain its hash. Unity and clang are never invoked. The accepted host executable reader requires canonical regular executable files, one hard link, a nonzero size no greater than 4 GiB, 64 KiB reads, and a 120-second deadline checked between reads. A blocked kernel read cannot be interrupted by that between-read deadline; preserve uncertainty if the facility cannot finish. Symlinked installed tools may be unavailable under these strict requirements; do not rewrite the policy to obtain success.

Machine UUID, boot UUID and Unity hash are newly observed discovery values, not independently authenticated facts merely because they are later copied into a target object. Do not call `observe_host` with invented expected values or claim it is a discovery CLI. Do not load project modules under this manual protocol.

## 5. Result and return format

Use the following evidence names inside the one approved sink: `APPROVED_SCOPE.txt`, `CAPTURE_IDENTITY.json`, `LOCATION_OBSERVATIONS.json`, `GIT_METADATA.json`, `HOST_METADATA.json`, `READ_OUTCOMES.json`, `ORIGINALS_INDEX.json`, and `SUMMARY.md`. Permitted bounded original streams use flat filenames such as `STREAM-0001-stdout.bin` and `STREAM-0001-stderr.bin`; they count toward the 32 MiB total. No child directory is created. `ioreg` originals are deliberately absent according to its retention rule. Create only needed files; never synthesize a missing command original.

Every original index row records relative path, byte length and SHA-256; JSON originals may also carry Git blob hashes. Keep observed facts, comparisons with old leads, unavailable facts and future proposed inputs separate. A rejection retains genuine completed earlier stages. Unknown is not false, a missing parent is not candidate absence, and an absent result is not evidence that no operation occurred.

Return a concise documentation report and original index under this proposal directory in a later evidence-only commit, appending factual results to Local-owned records. Keep raw machine/local configuration identifiers in the named sink pending an explicitly chosen production evidence channel. Stop after that return. No bounded Local source fix, retry, candidate adoption, cleanup, new ref, new runner, grant, claim, dispatch or runtime operation is assigned.
