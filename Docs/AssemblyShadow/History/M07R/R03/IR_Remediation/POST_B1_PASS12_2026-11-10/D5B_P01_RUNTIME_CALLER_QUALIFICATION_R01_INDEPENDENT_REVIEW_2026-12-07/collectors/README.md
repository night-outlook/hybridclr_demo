# Inert evidence collectors

These files record the reviewer’s source-host analysis. They do not import or execute the fetched project, launch the reader or fixtures, or inspect any recorded Mac path. They are not a Local procedure or an execution assignment.

`reconcile_source_only.py` is the exact independent Git/byte/JSON/AST collector used for this review. Its recorded source-host invocation was `python runtime_caller_r01_review/reconcile_source_only.py`; it produced 203 matched inert assertions, including 45 reconstructed tree objects. The result is `../static/RECONCILIATION.json`.

To reproduce that analysis in an independently prepared source-host review directory, acquire the exact 18 H originals and 21 B input originals named by `../static/ACQUISITION_PINS.json` through GitHub Connector. Keep H originals under `repo/<repository-relative path>` and B originals under `inputs/<repository-relative path>`; put unchanged B inputs under `repo/` too. This is a copy of immutable repository data, not a checkout synchronization. Do not use the recorded Mac paths.

The collector’s input layout can be reconstructed entirely from the published records:

| Collector input filename | Published source |
| --- | --- |
| `config.json` | `static/SOURCE_PROVENANCE.json` → `config` |
| `live_provenance.json` | `static/SOURCE_PROVENANCE.json` → `initialCommitCompareAndHeadResponses` |
| `retained_commits.json` | `static/SOURCE_PROVENANCE.json` → `retainedCommitObjects` |
| `retrieved_files.json` | `static/ACQUISITION_PINS.json` → `publicationOriginals` |
| `git_tree_originals_complete.json` | Complete `static/GIT_OBJECTS.json` |

The collector accepts that source-host directory as its sole optional argument. `runtime_method_audit.py` is the runtime subreview’s additional inert AST/JSON/hash audit, retained with its original source-host paths and invocation assumptions. Its result is `../static/RUNTIME_METHOD_AUDIT.json`; it is not an installable runtime verifier. Caller and case audit JSON records contain the respective independently checked assertions and limitations. No source-only assertion is a fixture result or actual provider observation.

All repository originals remain at their immutable GitHub identities. The review does not duplicate complete canonical histories in this packet or embed private anchor values. No collector is permission to obtain new Local evidence.
