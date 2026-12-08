# Evidence layout and reproduction boundary

This directory is a source-workflow review publication. It contains no Mac observation, private anchor, provider fixture, reader result or Local validation. The only project execution in this review was the explicitly authorized new pure synthetic unittest suite at P. A published collector is historical evidence, not authorization to run it in another environment.

## Primary evidence and immutable originals

The reviewed repository is `night-outlook/hybridclr_demo`:

- B: `7e34273f69775ccf162a055b99e0c73e8fdc4ad3`.
- P: `b9296a3866ab42afdde55047d1f64278866dc161`.
- H: `041c8d38be2714fbe9273f8e37a02827730dedc7`.

`RETRIEVED_ORIGINAL_PINS.json` lists every original path, immutable source commit, byte count, SHA-256 and Git blob. Repository originals remain in their existing commits and are not duplicated as new authoritative source. `GIT_TREE_EVIDENCE.json` preserves complete nonrecursive tree responses, their independently recomputed Git IDs, full-path resolutions and both complete deltas. Git commit metadata and Connector comparisons are in `GIT_PROVENANCE.json`. Recomputed tree identities do not claim independent signature authentication of the GitHub service.

`SOURCE_HOST_STATIC.json` is the coordinating inert reconciliation result. `SOURCE_HOST_EXECUTION.json` records the single fresh process, all method rows and before/after source pins. Its two stream path names resolve directly to `independent_unittest.stdout.txt` and `independent_unittest.stderr.txt` in this directory. Streams are complete raw bytes, not excerpts. The Primary raw streams remain at H and are identified in the static result. The fresh and Primary stderr streams agree apart from the unittest duration line.

`parser_api_review.md`, `graph_plan_review.md` and `tests_evidence_review.md` contain the separate source assessments. Their JSON records are inert AST/hash/log inventories. The three subreviews did not run project code. The coordinating report integrates their conclusions with the independently observed replay and complete Git preservation proof.

## Historical source-host tooling

`replay_pure_suite.py`, `inert_review_checks.py` and `parser_api_audit.py` are retained exactly as used. They expect a source-host evidence workspace, not a checkout on the recorded Mac. `config.json` records that historical source-host layout and immutable identities; its `root` is a scratch provenance path, not a required future location or Local synchronization instruction.

An independently authorized future source-host reproduction can reconstruct the inputs without any Mac access:

1. Acquire each `publicationOriginals` item from its exact commit through GitHub Connector, verify its pins and place it under `repo/<repository path>`.
2. Acquire each `incomingRetainedInputs` item at B, verify its pins and place it under `inputs/<repository path>`. Also place those inputs under `repo/` except for README.md and WEB_TO_LOCAL.md, where the H originals must remain.
3. The historical replay collector creates `exact_source/hybridclr_demo` once from the three authenticated source additions, executes only the authorized new suite and writes `independent_execution.json` plus the two raw streams. The current saved execution record is published as `SOURCE_HOST_EXECUTION.json`; copying it to its historical name supports inert reconciliation without another replay.
4. The historical inert script's `retrieved_files.json` and `retrieved_inputs.json` are path-keyed projections of the two pin lists, with `sourceCommit` renamed to `ref`. Its `git_tree_originals.json` needs the `trees` mapping from `GIT_TREE_EVIDENCE.json`; the script reconstructs all full-path resolutions and complete deltas independently and does not rely on a saved resolution list.
5. Its `live_provenance.json` can be reconstructed from `GIT_PROVENANCE.json`: `commit_B`, `commit_P` and `commit_H` are the respective `commits` objects; `source_delta` and `evidence_delta` are `comparisons.B_to_P` and `comparisons.P_to_H`. The four `ref_<repository basename>` objects are the original `refObject` entries in `REMOTE_STATE_BEFORE_PUBLICATION.json`, which matched the same requested heads. The static script accepts these parsed commit/ref objects directly.

The inert script performs only its own byte/hash/JSON/AST arithmetic and checks the saved evidence. It never imports or executes fetched project source. Its output `independent_static.json` is published as `SOURCE_HOST_STATIC.json`; the corresponding tree, pin, preservation and Git provenance outputs are published under their uppercase descriptive names. No reproduction here requires the old reader, launch, anchor values, preserved archive, provider or a Local fixture.

## Acyclic publication proof

`INDEPENDENT_EVIDENCE.json` identifies the review result and pins the supporting files, excluding itself and the publication contract. `PUBLICATION_CONTRACT.json` enumerates every intended addition and pins the other files, excluding only itself. Neither embeds a containing self-commit hash or claims a future remote update has already succeeded.

The requested review directory was absent at H. Publication must create a commit with sole parent H, prove that its complete delta consists only of the listed additions, update the branch with an expected-H lease and no force, then read back every added file and all four repository heads. The final reply supplies the actual resulting commit and verified outcome. Existing README/WEB_TO_LOCAL, Local-owned records, prior evidence and all implementation files must retain their H tree entries in this review publication.
