# Increment 1 · immutable executable admission records

## Public entry

Call `validate_admission_records(raw_by_role, pins_by_role)` in `Tools/AssemblyShadow/R03IR/D5Local/d5b_executable_admission_contract.py`. Each argument is a dictionary with exactly the eight roles below. Each raw value is immutable `bytes`. Each corresponding pin object has exactly `gitBlob` (Git blob SHA-1, including the Git blob header) and `sha256` (SHA-256 of the original bytes). The caller must obtain the expected basis and pins independently. A caller who invents a consistent packet can only obtain a structural result.

The four admission records are the executable envelope, decision subject, decision and grant. The four supporting inputs are the basis, closure descriptor, five-checkout identity descriptor and independent review record. The V3 closure and identity descriptors represent original input documents in this contract. Comparing them establishes their declared content. Checking a real tree transformation, executable import, AP5 observation or physical checkout belongs to a later increment.

| Role | Content and binding |
|---|---|
| `basis` | Independently supplied expected source/runner identities, semantic and operation pins, locations, runtime and trusted-host inventory, review/decision channels, publication policy and final external handoff reference. Its digest is excluded from the published record chain so late facts in this input cannot create a forward hash dependency. |
| `envelope` (E) | Exact four-repository source tuple, closed H writer, immutable plan/adapter/compiler/profile, fixed normalized policy and operation, intended target and locations. Fields that try to identify A or Q fail schema reconstruction. |
| `closure` (C) | Source and runner writer identities, exact E path/mode/original pins, semantic inputs, code and data inventory, entry, consumers, authority callables, controller and dependencies. |
| `identity` (I) | Ordered four source rows and distinct demo runner, reconstructed checkout roots and the historical original-S identity. |
| `review` | Pass disposition for the canonical upstream review packet, plus reviewer identity, channel and record ID. The digest covers E/C/I original pins and the intended operation, destination, custody and grant parameters. Its publication commit and path are supplied separately. |
| `subject` | The complete upstream packet and the original review byte pins joined to its expected publication and reviewer. |
| `decision` | Expected approving principal, channel, record ID, issuance, exact original subject byte pins, affirmative intent, dry-only one-use operation and validity interval. |
| `grant` (Q file) | Subject and decision original pins, decision provenance, independently published review, approval policy, grant ID and destination key. The final Q **commit/tree** arrive through the external handoff. The pure API validates the grant file as bytes and does not resolve its containing Git object or current ref. |

## Encoding, ordering and observation

1. Check exact role sets. Bound each raw input to 1 MiB and authenticate both of its pins in the declared role order. A late bad pin causes zero JSON parser calls.
2. Parse each authenticated original as strict UTF-8 JSON. Limits are 32 levels of containers, 10,000 nodes per input (keys count) and signed 64-bit JSON integers. Duplicate keys, escaped lone surrogates, floats, nonfinite numbers and unsupported or extra fields reject. Derived digests use sorted JSON keys, compact separators, ASCII escapes and no trailing newline. Original-byte identities preserve all formatting.
3. Validate the independent basis, then E. Reconstruct both entire upstream descriptors, check Git object types and shared hash facts, and then verify the review, subject, decision and grant. Each comparison uses exact JSON types and ordered arrays. On success return fresh original-pin and obligation inventories and closed authority facts. On failure `ContractError.progress` reports which byte pins, parses, upstream structures and records were checked to completion.
4. Check interval structure with UTC epoch seconds. A proposed issuance can precede the opening of a grant interval. Issuance at or after exclusive expiry rejects, and proposed custody must cover the entire interval. This API never samples a clock. A future controller still must establish both timely dispatch and timely release, including rejecting a definite positive acknowledgement arriving at expiry.
5. Treat source/runner Git IDs, physical paths, host facts, review publication, decision provenance and the Q handoff as independently supplied assertions at this stage. Typed structural checks include lexical path separation, exact source-role and runtime joins, and declared authority order. Actual code identity, grant spending, production ref governance, identity of the human decision maker, filesystem equivalence and continuous custody require separate evidence.

The exact schema and a complete byte-preserving example are kept with the source. The synthetic fixture is in `Tools/AssemblyShadow/R03IR/D5Local/Fixtures/d5b_executable_admission_i1_golden.json`. Each row contains original UTF-8 text and both hashes. The test fixture builder constructs the same bytes from predecessors. A formatting change to a referenced file needs a new pin and regenerated downstream bytes, including the review where applicable. An externally expected Q commit may change without changing the grant file. Such a change never grants authority.
