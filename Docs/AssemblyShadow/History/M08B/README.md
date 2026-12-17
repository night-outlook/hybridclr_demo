# M08B development verification

The [first admission run](initial.json) records the exact versions, command and log digests, identities and closure orders. Use a fresh V2 pool UUID under the PI lock with Unity 2022.3.62f2 macOS arm64. The run used the following commands from the demo checkout.

    python3 -B Tools/AssemblyShadow/M08/harbor.py <uuid> --delivery
    python3 -B Tools/AssemblyShadow/M08/relocate.py <job> <Unity>
    python3 -B Tools/AssemblyShadow/M08/verify_harbor.py <job>
    python3 -B Tools/AssemblyShadow/M08/smoke.py <job>

The relocation harness includes the preflight and journal improvements made after demo 8c55706cf. Both candidate manifests were regenerated and matched in a fresh Editor. This run predates the IR-M08B corrections. The ON and OFF apps passed strict signature checks and reached the bootstrap marker before controlled termination. The original application was moved aside for copied-baseline compilation, then restored with the same filesystem identity. This demonstrates relocation in the same project. It does not establish a portable Unity project, activation, distribution signing, final metadata allocation or production readiness.

For the native negative probe, put NativeTableProbe.cs in Assets/Editor of a separate clean Harbor test project in the pool with the same package checkout. Run probe.py with job, probe project and Unity paths. The initial probe used the same entry point via the scratch launcher, with addresses from nm on the captured dylib. The unmodified image passed. Four separate byte-array copies substituted another valid table target for the first method, thunk or struct row. All were rejected by WorkflowNativeTable. The fixture had zero reverse and calli entries.

Keep H2 R1–R3 in effect. To roll back, export the exact earlier package and demo revisions into a fresh isolated build, leaving all baseline trees, logs and initial failures intact. Legacy readers retain their original schemas.

## Original M07 fixtures

The [M07 interruption record](m07-interruption.json) preserves the initial setup failures, explicit mode check, successful fresh baseline, complete P01 analysis and controlled SIGTERM during preparation. The first export lacked the fixed M00 image. Its archived input has the exact configured SHA-256. A second attempt exposed missing compiler mode evidence in the general resource command. The original dedicated command succeeded, then the corrected shared command produced the seven-bundle baseline. The interrupted run had not entered the final marker operation. Opening and closing the same project in batch mode did not publish a candidate or change the analysis hash.

The P01 demand contained 11 AOT types and 16 AOT methods. The three providers matched the linked assemblies by name, MVID and SHA-256. The earlier producer would have rejected all supplemental metadata. The follow-up carries only exact linked images for Consistent mode. A consumer must check registration before staging. Successful registration and final page fit remain runtime responsibilities.

Reproduce the new development admission run from its recorded revisions under the PI lock with a fresh job.

    python3 -B Tools/AssemblyShadow/M08/m07_admission.py <uuid> <Unity> setup P01 P02 P03 P04 P05

Each phase uses a separate Editor process. P05 stages the original structural define before compilation and restores it in a fresh domain. A process interruption during that interval requires inspection of the job-local backup and recorded state before recovery. Never copy a ready marker out of an interrupted job.

## H3 review input

See [the bounded handoff](H3.md) and [five current readbacks](m07-final.json). The final run used the original demo fixture from 088eadd5d with package 04cb75c. Run setup P05 P01 P02 P03 P04 in that order. The isolated project exports tracked inputs and the fixed historical M00 image. Keep the first failure and restore settings before continuing if a run is interrupted.

After generation use the offline scripts from 4bc7c4f5b on the retained directory. The first prints the common index. The second checks the P05 selection, linked resource receipt, hashes, assets, dependencies and nine mutations on copies. The committed record also includes the Editor XML result, signature failure, restore digests, analysis seals and storage pause.

    python3 -B Tools/AssemblyShadow/M08/evidence.py <job-directory>
    python3 -B Tools/AssemblyShadow/M08/check_catalog.py <job-directory>
    PYTHONPATH=Tools/AssemblyShadow/M08 python3 -B -c 'from m07_admission import *; import sys; [verify(Path(sys.argv[1]), p) for p in ORDER]' <job-directory>

For the exact Editor arguments inspect each job's phase.args against its recorded SHA-256. Preserve the recorded source revisions when comparing runs. The checks above do not authorize activation or signing.
