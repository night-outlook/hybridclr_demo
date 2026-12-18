# M09 macOS development startup

The fixed host owns the first managed startup operation. Keep the initial scene free of business types, ordinary images, DI scans and user resource registrations. Use FixedStartup.Activate from the native AfterRuntimeInit bootstrap. Return a nonzero code on failure and retain the returned coordinator only for one Finish call in the fixed scene. A failed handoff must stop the process. The synchronous Run API requires exclusive pre-use ordering and a host whose calls are already available. A Unity scene callback is too late for activation in the measured Player.

## Delivery

The host owns a private local root, a fixed build ID, contract identity, candidate and stable lists, one ordinary name, supplemental providers, all effective resource names, a minimum serial, RSA public moduli and independent admission digests. Supply these from trusted build inputs. Never take the policy or key from a network response. The compiled fixture pins only its own test admissions. No distribution keys are configured. Rotate keys with a new trusted host policy, remove retired keys and advance the serial floor. Reject expired data at installation and reopen. The clock and private local state are trusted. Restoring a prior disk snapshot can restore a prior serial. An authoritative external floor is required to claim protection against that threat.

AS09.1 has a four-byte unsigned little-endian header length capped at 65536, printable ASCII rows separated by LF without a final newline, an RSA-2048 PKCS#1 v1.5 SHA-256 signature on the exact header, and concatenated uncompressed bytes in row order. The first row has seven single-space-separated tokens.

```
AS09.1 key-id target patch-id serial expiry-unix-seconds install
dll/name size sha256
ordinary/name size sha256
metadata/name size sha256
resource/name size sha256
```

A signed disable command has no member rows, supersedes older serials and clears ready and healthy selections together. A newer signed installation can resume delivery. Key IDs select exponent 65537 public keys. An admission is SHA-256 of the member rows joined by LF. It binds exact closure order and all effective resources. A macOS target is SHA-256 of five LF-separated UTF-8 fields with no final LF. They are AS09-mac-arm64-abi2-budget2-recovery1, fixed build, fixed contract, GameAssembly.dylib digest and global-metadata.dat digest. Use lowercase hexadecimal. The fixture signs after final strict verification. The physical application seal and platform identity are separate prerequisites. The file digest alone cannot attest mapped code.

Use a bounded stream with transport timeouts from the host. The coordinator retries a failed read once, limits each member to 64 MiB and total payload to 128 MiB, and stops promotion on write errors. No URL, private signing material or raw exception text belongs in telemetry. A caller must never mutate or share Stage byte arrays while the runtime consumes them. There is no PDB delivery. Keep the active host and its pinned policy together for rollback.

## Recovery

A single owner holds an advisory directory lock through health. Durable writes flush the private temporary file, rename within a single directory, then sync that directory. A complete file is selectable only through the journal. A crash before Ready leaves the previous selection. A crash after Ready but before Starting leaves a verified candidate. Starting persists before Begin. A pending attempt on reopen removes the interrupted selection. If baseline itself failed, the next manually started process can retry it. Never launch an automatic restart loop. Healthy alone promotes the candidate. Discard orphaned generations on a later locked open. A corrupted journal stops startup. Treat the host directory as trusted against concurrent external writers. These tests kill processes and do not certify physical power loss.

Only failures before Begin can select another world in process. Verify every selected slot again and keep its actual bytes. An explicit correctable refusal can invoke Abort, followed by an observed Aborted state and mandatory restart. Partial Consistent registration, poison, publication, failed Abort, unknown state and business failures close the coordinator and require process termination. No thread cancellation or native freeze is implied. The fixed demo adapter checks catalog membership, prefab instantiation, Awake and OnEnable progress and versioned dispatch. It does not certify later scenes, first frame or service health.

## Reproduction

From the demo checkout use the shared PI lock for Unity jobs and a fresh UUID. UNITY points to Unity.app/Contents. JOB is the corresponding V2 output directory. HEAD and PACKAGE denote the tested demo and package commits.

```sh
python3 -B Tools/AssemblyShadow/M09/player.py "$UUID" "$UNITY/MacOS/Unity"
python3 -B Tools/AssemblyShadow/M09/campaign.py "$JOB/vectors" "$JOB/player3" "$JOB/Probe.app/Contents/MacOS/project"
python3 -B Tools/AssemblyShadow/M09/fixtures.py "$JOB/mono-vectors"
"$UNITY/MonoBleedingEdge/bin/mcs" -out:"$JOB/Probe.exe" Assets/AssemblyShadowDemo/Startup/{Startup,Delivery,Repository}.cs ../hybridclr_unity/Runtime/AssemblyShadow/AssemblyShadowErrorCode.cs Tools/AssemblyShadow/M09/Probe.cs "$JOB/mono-vectors/TestKey.cs"
python3 -B Tools/AssemblyShadow/M09/campaign.py "$JOB/mono-vectors" "$JOB/mono3" "$UNITY/MonoBleedingEdge/bin/mono" "$JOB/Probe.exe"
python3 -B Tools/AssemblyShadow/M09/verify.py "$JOB" "$HEAD" "$PACKAGE"
python3 -B Tools/AssemblyShadow/M09/check_entry.py "$UNITY" "$JOB/compile1"
python3 -B Tools/AssemblyShadow/M09/materialize.py "$H3_PROJECT"
python3 -B Tools/AssemblyShadow/run-r01-recovery-native-tests.py --il2cpp-root ../il2cpp_plus --output "$JOB/native.json"
```

Use the matched prior baseline and tool revisions together on rollback. Retain all failed samples. The historical materializer checks the five pinned untrusted development inputs offline only. No command here activates them.

## Opt-in fixed scene

The default demo stays unchanged. An isolated ON build must include the FixedEntry and Startup assemblies and only an empty startup scene, with all other hooks and early candidate touches excluded. Generate EmbeddedPolicy.cs into the FixedEntry assembly from a separately reviewed immutable profile using emit_policy.py PROFILE EXPECTED_SHA256 OUTPUT. Check the supplied pin independently of the input file. Compile with ASSEMBLY_SHADOW_M09_FIXED_PLAYER. Never enable this define with a compile-only profile. The emitter has no release approval function. A production admission must be available before embedding it. Where final build receipts would introduce a self-reference, keep them outside the compiled policy and obtain an independently authenticated post-build admission before deployment. No such release path is authorized here.

The AfterAssembliesLoaded callback is for an isolated host whose reviewed startup constraints exclude other earlier callbacks. It opens the offline inbox AS09.download under persistentDataPath and reads embedded baseline resources from StreamingAssets/AS09/baseline. The transport owns timeout, download and atomic handoff. No networking runs inside the coordinator. A generated policy is intentionally absent from the checkout. The non-runnable compile test supplies synthetic zero pins. Keep H3 packages offline.

Additional commands for a completed fixture job follow. The fourth retained job uses player4 as the last argument of verify.py to match its campaign output directory. The verification script checks the 103-run suite.

```sh
python3 -B Tools/AssemblyShadow/M09/check_policy.py "$JOB" "$UNITY" "$JOB/policy1"
python3 -B Tools/AssemblyShadow/M09/storage_cases.py "$JOB" "$UNITY" "$JOB/storage"
python3 -B Tools/AssemblyShadow/M09/offline_sets.py "$H3_PROJECT" "$UNITY" "$JOB/offline"
```

The policy source explicitly selects CompileOnly or IsolatedDevelopment. CompileOnly emits a compiler error under Unity and is also refused by the callback. IsolatedDevelopment rejects the reserved test identifiers and all-zero hashes. The callback additionally requires a development build. A profile label is never proof of approval. Review the trusted profile externally and verify the complete build and earliest entry constraints before relying on it.

## Real ON development campaign

The empty scene uses a fixed, preserved int callback in the Startup assembly. The test wrapper delegates to the same coordinator and native operations, records observations and supports injected failures. The fixed scene has the only business entry. Use an isolated export and a private job directory. Stop on any failed prerequisite. Never reuse a signed packet on another build, including a rebuild from the same sources.

The PI lock owner runs each command below via exec in its command subshell. Supply a new UUID in TASK and the pinned Unity 2022.3.62f2 Contents directory in UNITY. JOB is the shared output pool followed by TASK. These are fresh reproduction commands. The measured campaign used separate phase commands documented in the native archive.

```sh
export M09_RUN_MATRIX=1
exec python3 -B Tools/AssemblyShadow/M09/ON/build.py "$TASK" "$UNITY/MacOS/Unity"
python3 -B Tools/AssemblyShadow/M09/ON/archive.py "$JOB" "$JOB/recheck-index"
```

Build from the measured demo revision for identical inputs with the archived runner revision outside Assets. The runner exports the demo, installs the pinned sources, prepares resources, generates a new local development key and declares the two fixed dependencies. The DLL guard binds an exact method body. Revalidate both editor and Player variants if they change. Structural compilation restores the original settings. The initializer fixture changes only conditional test sources inside the export and restores them in finally. Keep the job private and remove the job-specific signing key after the last signature.

Verify the retained pre-final strict failure, final ad hoc seal, signed inventory, key binding, build identity, linked inputs and ordered payloads before launching. This runner assumes a trusted local operator and immutable paths between verification and execution. Its admission signature and payload signature share a development key. No remote service, key custody service or attestation of mapped pages is provided. Platform identity and the build GUID receive additional confirmation at handoff.

For a fresh process use a unique numeric evidence prefix and a separate stable repository path. A successful commit does not mark a slot healthy. A pending attempt at restart loses eligibility. A healthy earlier version can be selected under the retained serial floor. Signed disable retires both pointers. An invalid delivery may leave the previous selection intact. Once providers have been registered the measured coordinator never enters a second world after a failure. Managed post-commit faults can leave native state Committed until exit. An initializer fault must show the native terminal disposition. Neither a zero harness exit nor a log line alone proves recovery.

After a failing integration restore the prior fixed host, matching policy, native runtime, metadata and complete resource world together. Remove the test host from the active launch path. Keep the broken job isolated for diagnosis. A stale receipt requires the pinned installer again. Never edit its digest or relax a resource rule to accept a fixture.

### H4 recovery and evidence contract

Use a fresh private root per test case. Never share this journal with a legacy reader. The single writer requires the same admission policy across restarts. The runner uses Node to launch the selected Unity installation's Package Manager server over a unique local socket. An optional M09_PACKAGE_CACHE seeds a private APFS clone. M09_RUN_MATRIX=1 runs the entire matrix in the supervised build job. For separate admission omit that variable and run ON/matrix.py with JOB and UNITY under the lock.

A framed, target-matched disable passes the local expiry check at intake. Before RSA verification, the exact bounded envelope including signature is synced as control.pending. No signature approval follows from the marker alone. A definitive signature rejection during intake clears the marker before another transport attempt. Exceptions after capture block selection. On restart the same policy verifies the marker again, retaining intake-time expiry semantics so downtime cannot revive a patch. Unreadable or unverifiable pending evidence requires operator reconciliation. Persist the serial and cleared choices before clearing the marker. An interruption before capture cannot prove receipt, so the delivery service must retain and redeliver unacknowledged controls. No offline inference of an unseen control is possible.

After readiness the durable BusinessStarted record becomes health.pending. While that backup exists, an identical attempt or its exact Healthy transition is uncommitted. On restart restore the attempt before recovery and orphan cleanup. A conflicting record stops startup. Interrupted attempts retire the attempted digest, including when it was itself the last good patch. Successful removal of the backup after sync of the new journal commits health for process restart. Subsequent logging and caller acknowledgement errors cannot undo it. Loss of the acknowledgement alone gives the sender no evidence of failure. No guarantee extends to power loss, snapshot rollback or a malicious local writer.

ON/boundaries.py injects exceptions at the named call boundaries through the internal development trace sink, plus real SIGKILL controls. For Healthy and OK the sink throws after appending. These are deterministic exceptions and process interruptions, without kernel or hardware fault simulation. ON/OnProbe.cs supplies a previously staged nonempty member again or omits the final submission in a test-only internal mode. Both paths observe actual VM returns through the coordinator after delivery verification.

The direct job requires export.json, the exact git archive, pins and overlay. Historical replacement requires initial-pins.json and the exact delta.json instead. ON/test_provenance.py takes the direct and historical job paths. ON/archive.py checks the required series, stages all output together and publishes a new directory by rename. Keep original failed runs and any missing or inconsistent evidence isolated.

ON/restarts.py also obstructs pending-file creation, explicitly redelivers the unacknowledged control before resumption, interrupts recovery itself and checks two different occupied slots. Its malformed marker cases restore the exact retained operand under the single test supervisor. The clock test crosses expiry only after capture. RepositoryFaults.cs is a separate Mono fixture using TestKey.cs from fixtures.py, Delivery.cs and Repository.cs. It throws inside source Dispose and drops Healthy before writing the line. Neither fixture replaces a native observation.

For a second index, invoke archive.py from the parent shell after the supervised command returns. A successful direct campaign currently has 281 processes across the basic, mixed, boundary and restart suites. Review the raw exit and successor records as well as counts.
