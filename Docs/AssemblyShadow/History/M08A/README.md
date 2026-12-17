# M08A development record

The [first clean run](harbor-first.json) used Unity 2022.3.62f2 macOS arm64 Development. The run ID is relative to the external V2 pool. Reproduce from the recorded demo and package revisions with the four sibling repositories, Unity installed and the workspace lock held. Run the V2 guard with a 16 GiB additional peak estimate, then run the following from the demo root with a fresh UUID.

    python3 -B Tools/AssemblyShadow/M08/harbor.py <uuid>
    python3 -B Tools/AssemblyShadow/M08/verify_harbor.py <job-directory>

The readback script was added in demo 873582275 after generation. Both signed applications passed strict deep verification. The two independent launches used Contents/MacOS/project with -batchmode -nographics -logFile and stopped under test control after the Harbor bootstrap marker. The recorded analyses use one compile snapshot per patch, the same installed baseline and no deployment receipt. Consumer changed in v1. Provider and Consumer changed in v2 and load provider first. No activation was attempted.

The earlier scratch attempt lost unsaved settings across a scene change, omitted an explicit NUnit capability and used an unindexable text asset. The fixture now creates the scene before saving settings, declares NUnit as non-Shadow and uses a serialized prefab. The first v1 layout rejection was ParentChanged. The linked runtime referenced mscorlib and the compiler used netstandard. The clean run captured Unity's actual runtime forwarding facade and revalidated compiler references against the target framework. The legacy checks remain in place.

This run predates native bridge inventory binding. Keep original evidence and exclusions. Changes to executable inputs require new validation. Revert to the pinned input set in a separate clean project for comparison. Preserve the original immutable baseline.
