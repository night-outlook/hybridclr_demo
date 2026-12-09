# Declaration-only source-host support

These minimal declarations are handwritten compile/test scaffolding. They are
not an Apple SDK, ABI verification, production headers, an alternate backend,
or evidence that a Darwin API was built or exercised. Only the source-host
runner adds this directory to its include search path. The native recipe must
never include it.

The pure backend test retains only clock/fault/start/command functions by GNU
linker section garbage collection. Its fake Mach clock is confined to that test
translation unit. The runner rejects the resulting binary if `nm` contains
process creation, exec, wait, signal, kqueue or libproc API symbols. Full native
translation units also receive declaration-only syntax checks, explicitly
labelled as such. Actual compiler, SDK, ABI, linking and API evidence remain G2–G4.
