# Primary source analysis for the successor proposal

Date: 2026-11-30 (America/Los_Angeles)  
Method: GitHub Connector reads at immutable demo commit 2c83dc916c5ef68a9f791b1fe612330a068f400f; inert source inspection  
Classification: Primary planning evidence, supported by two bounded read-only peer analyses; not independent acceptance

No subject code was imported or executed. No tests, Local admission, Unity/native build, Player or CI dispatch was run. Source definitions and historical results are distinguished from new execution.

## 1. Material source facts

| Observation | Exact source location | Design consequence |
|---|---|---|
| Adapter lists seven names and omits FAILURE.json | Adapter lines 25–33 | Specify eight lifecycle names separately from final success |
| Compiler independently fixes the adapter and exact-compares it | Compiler _expected_adapter, lines 121–156; _run, line 417 | New data hash alone cannot extend V1; version compiler and adapter |
| Successful physical roster is exactly five files | Writer _committed_receipt_structure, lines 640–691 | Failure marker and staging must never enter success roster |
| Ledger has four unique members, excluding itself | Writer lines 646–676 and 787–802 | Distinguish expected final hash from observed publication |
| FAILURE.json is optional, pre-final-unlink diagnostic | Writer lines 848–870 | Absence/partial diagnostics cannot prove success or absence |
| Creation is armed before its return is recorded | Writer lines 738–758; CreationFailure and main | Preserve unknown ownership and no pathname recovery |
| First root open or initial marker can fail after recorded creation | Writer lines 749–760 | Empty or partially written roots remain consumed |
| Final-unlink uncertainty prohibits later diagnostic writes | Writer lines 839–870; main lines 1004–1069 | Keep unknown/visible/failed outcomes distinct |
| Individual file creation is exclusive; final publication uses ordinary rename | Writer _write_locked, lines 537–550; lines 827–833 | Do not claim a no-replace publication primitive |
| Final unlink is not followed by directory fsync | Writer lines 831–844 and docstring 708–713 | Retain visible-only guarantee and future custody requirement |
| Writer return, structural check and adapter completion shape differ | Writer lines 517–529, 640–691, 901; adapter completion object | Define explicit physical/command projection |
| Response delivery is a separate fallible stage | Writer _emit_cli_response and main, lines 921–1073 | Sealed files cannot prove terminal response success |
| R5 public sealing requires its literal and V1 envelope | Writer approved_envelope 454–465; seal 715; main 974–982 | Separate v2 writer; preserve old null literal |

Sources: [writer][W], [adapter][A], [compiler][C]. These are source deductions; this task did not exercise the failure paths.

## 2. Qualification selection is fixed, not extensible by new hashes

| Boundary | Inspected policy | Consequence |
|---|---|---|
| AP1 publication | R5 writer path/blob, proposal_writer_bytes 135–145, audit_publication 419–440 | New writer transformation needs a new policy |
| AP2 closure | FIXED_FILES 37–42, _catalog 232–242, _proposal 245–270 | Old six-artifact inventory does not capture new compiler/adapter |
| AP3 imports | MODULE_PATHS/ARTIFACT_PATHS/IMPORT_FORMS 35–60; snapshot 177–201; initialization 234–292 | New modules and call ownership need a distinct import graph |
| AP4 consumers | CONSUMERS line 31; _consume_configuration 173–214 | Old read_plan/checked_profile calls do not demonstrate adapter use |
| AP6 composition | HELPERS 23–25; relation 197–215; composition 337–360 | New closure and child report need explicit relation/validation |
| AP7 post-composition | HELPERS 20–22; consumer roster 45; child validation 282–312 | Old success report cannot stand in for new consumption |

An adapter can be inherited in the source tree while the old publication and consumer checks continue to select only old artifacts. Presence and hash equality therefore do not establish actual semantic use.

## 3. Bounded AP5 reuse

AP5 _proposal (151–168), _local_pass (334–346) and observe_five_identities (443–480) support its exact identity projection and sole-parent runner topology. Its retained AP2/AP1 helpers provide primitives without selecting their old artifact catalog or publication audit. Reuse is supported as a candidate, subject to the compatibility gate in DESIGN.md. No successor compatibility test ran. Its old module-name accounting cannot cover new modules without additional outer observation.

The accepted AP1 design separates H, E, A and later Q, and explicitly makes the proposal envelope non-executable. The successor preserves this distinction and adds externally pinned C/I. No concrete production chain was created.

## 4. Retained tests and evidence limits

The 94-method R5 suite defines success-roster, partial-output, publication, ownership and response cases. Tests 35/66 cover final structure; 57–81 address custody/publication; 82–94 include response and creation uncertainty. Test 60 starts its receipt-write fault list at ADMISSION, so initial-marker boundaries need explicit successor cases. Definitions were inspected, not executed.

AP8's independent review records 312 host methods and 315 exact-source CI methods at its tested source. This cycle adds no executed method and makes no new CI claim. The 63 Planned_NotRun matrix rows are proposed cases, not unittest method counts.

## Source references

Every source named above is under Tools/AssemblyShadow/R03IR/D5Local at the inspected commit. The following immutable directory contains the publication, closure, imports, configuration, AP5/AP6/AP7 and retained test files:

[Complete pinned source directory](https://github.com/night-outlook/hybridclr_demo/tree/2c83dc916c5ef68a9f791b1fe612330a068f400f/Tools/AssemblyShadow/R03IR/D5Local)

[W]: https://github.com/night-outlook/hybridclr_demo/blob/2c83dc916c5ef68a9f791b1fe612330a068f400f/Tools/AssemblyShadow/R03IR/D5Local/d5b_local_admission.py
[A]: https://github.com/night-outlook/hybridclr_demo/blob/2c83dc916c5ef68a9f791b1fe612330a068f400f/Tools/AssemblyShadow/R03IR/D5Local/d5b_plan_authority_adapter_v1.json
[C]: https://github.com/night-outlook/hybridclr_demo/blob/2c83dc916c5ef68a9f791b1fe612330a068f400f/Tools/AssemblyShadow/R03IR/D5Local/d5b_plan_authority_contract.py
