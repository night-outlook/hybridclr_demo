# Independent parser and pure-API subreview

## Disposition and exact scope

**Supports `PassRuntimePlanValidatorSourceOnly` within the parser/API scope. No material parser/API correction was identified.** The function validates supplied declarations and grants no candidate, runtime, caller or invocation authority. This conclusion does not independently authenticate the provider, an installation, a Mac object, or the caller that will eventually use the library.

Reviewed source P: `night-outlook/hybridclr_demo@b9296a3866ab42afdde55047d1f64278866dc161`, tree `2dabc16de58a756d0fb56c56d220a8813b31af3d`. Evidence publication H: `041c8d38be2714fbe9273f8e37a02827730dedc7`. The coordinator acquired exact originals through GitHub Connector. This subreview recomputed the bytes, SHA-256 and Git blobs of all three source additions against `SOURCE_IDENTITY.json`; all matched. Complete remote-delta and preservation proof belongs to the coordinating review.

Source shorthand below is `Tools/AssemblyShadow/R03IR/D5Local/P01RuntimePlanV1/runtime_plan_v1.py`; test shorthand is its sibling `test_runtime_plan_v1.py`. Design references mean the immutable packet's `DESIGN.md` under `D5B_P01_RUNTIME_PLAN_VALIDATOR_R01_2026-12-08`.

I read the complete module, the design contract and relevant tests. I used only my own inert AST/JSON/hash analysis of fetched bytes. **I did not import or execute the new project module, replay its suite, add/run counterexample probes, or perform any Mac/provider/reader/fixture operation.** The coordinator owns the separately authorized suite replay. Supporting inert results are in `parser_api_audit.json`, with the exact audit script retained as `parser_api_audit.py`.

## Implementation assessment

| Boundary | Exact source evidence | Independent assessment |
| --- | --- | --- |
| Exact public input types | Source 582–597, `_digest` 125–126; design 21 | Both payloads require exact `bytes`; the expected pin requires exact `str` before regex comparison. Subclasses cannot supply overriding decode/equality/encoding behavior through this interface. The separate lowercase 64-hex pin is checked against the original profile bytes, before parsing; a rewritten plan pin cannot override it. |
| Pre-parse bounds | Source 141–163, 218–233, 590–599; design 31 | Both payload lengths are bounded to 131,072 bytes. UTF-8 decoding is strict. A quote/escape-aware scan bounds container depth at 24 before `json.loads` constructs containers. Syntax and delimiter correctness remain the decoder's job; malformed depth-balanced syntax is not admitted. |
| Duplicate keys and numerals | Source 166–191, 227–232 | The object-pairs hook checks decoded keys, so escaped aliases cannot conceal duplicate names. Integers longer than 11 characters are refused before construction. Nonfinite constants and float overflow are refused; finite floats still fail every integer schema position because `_integer_between` uses exact type checks. |
| Unicode, nodes and strings | Source 194–233 | The decoded tree includes keys, values and containers in its 16,384-node count. Every decoded string/key is UTF-8 encodable and at most 2,048 bytes; lone surrogates are refused. A leading UTF-8 BOM is refused. These post-parse bounds operate behind the independent byte/depth bounds, so parsing cannot consume an unbounded input tree. |
| Exact schemas and equality | Source 112–138, 237–259, 485–508, 513–578 | Every schema mapping is checked for exact keys. Versions, record metadata, file sizes, operation numbers and budgets reject bool/float through exact `int` checks. Reader/provider/installation equality cannot exploit numeric coercion because the corresponding validated profile fields are exact strings. JSON parsing yields ordinary built-in containers and scalar types rather than caller-defined equality objects. |
| Bounded resource behavior | Source 16–26, 129–138, 194–215, 297–344, 386–455 | All external bytes and decoded strings are finite; record, graph and operation loops have explicit ceilings. The dotted-name regex is evaluated only after its 64-character bound. Identifiers and container locators have bounded regexes. No source path is opened or followed. Full graph/operation semantics receive their separate subreview. |
| Pure library boundary | Source imports 9–11; complete module | Imports are exactly `hashlib`, `json`, `re`. The module contains declaration constants, regex construction and pure helpers, with no CLI entrypoint, input-directed import/evaluation, file/process/environment/network/clock operation, or stdout/stderr write. `provider_adapter_status` accepts no arguments and returns an unconditional unavailable envelope. |
| Result shape and authority | Source 86–109, 570–579, 602–612; design 23–27 | Every normal return constructs a fresh fixed-key envelope with `SuppliedDeclarationsOnly`, `Unavailable` adapter, four exact false authority flags and `CLOSED_NO_LOCAL_EXECUTION`. Refusal/unavailable counts are null. Success counts are newly constructed nonnegative integers derived from validated bounded data. No input value or path is returned. |
| Diagnostics and output bound | Source 78–109, 603–607; design 98 | Explicit refusals use the fixed reason vocabulary. Parser/type/unexpected ordinary exceptions become a fixed refusal rather than exposing their messages. Canonical ASCII serialization is checked against 2,048 bytes, with a fixed bounded fallback. In the public paths, the only variable success data is small bounded integer counts; oversized arbitrary fields cannot reach that envelope. |

The `except Exception` boundary intentionally does not promise a return after asynchronous process cancellation, arbitrary interpreter failure, out-of-memory inability to construct a result, or mutation of module internals by an already executing caller. Those are not supplied-data behaviors or promises in this pure-library contract. This review does not add such a promise or reopen the accepted R05 terminal behavior.

## Test expectations inspected

The test source contains nine public-contract methods and fifteen parser methods. I inspected their code without running them. The public assertions independently spell out result keys, fixed closed gates, permitted reasons, counts types and the 2,048-byte ASCII bound (test lines 208–238). The main fixture's expected operations and counts are literal test data, not values returned by implementation helpers (test lines 143–182).

Relevant coverage is concrete:

- Exact byte and expected-pin types include hostile subclasses whose overridden methods must never run (test 308–344).
- Both inputs exercise 131,072/131,073 bytes, invalid UTF-8/BOM/surrogates, decoded duplicate keys, malformed JSON, 24/25 depth, node counts including object keys, and UTF-8 rather than character string lengths (test 348–455).
- The profile size/depth test replaces `json.loads` with a sentinel and asserts it is not reached for those pre-parse refusals (test 361–370).
- Result mutability, no stdout/stderr, refusal redaction, an argument-free unavailable adapter and fabricated-but-consistent declarations remaining unauthenticated are explicit tests (test 245–306).
- Exact profile-byte digest changes, independent expected-pin refusal and fixed reader/provider/installation bindings are separately checked (test 459–511).

The node/depth/string boundary tests deliberately distinguish parser acceptance followed by `SchemaInvalid` from the parser's own limit refusal. They do not misreport malformed root values as valid profiles. The nonfinite fixture set covers NaN/Infinity; the source additionally handles float overflow via `_parse_float`. I found no missing parser obligation that requires a correction merely because every possible malformed numeral is not a separate test method.

No pass count in this subreview represents fresh suite execution. The coordinator must reconcile the actual complete replay streams, status and method count separately.

## Inert counterexample reasoning

These are source traces through the documented API, not executed probes or observed Local behavior.

| Supplied condition | Source-derived outcome |
| --- | --- |
| A `bytes` subclass or string subclass supplies overridden methods intended to affect decoding or pin comparison. | Exact-type checks reject it as `InputTypeInvalid` or `ExpectedProfilePinInvalid` before those methods are called. |
| The profile is reserialized with whitespace changes and the embedded plan pin is updated, but the separate expected profile digest is stale. | Source 596–597 returns `ProfilePinMismatch`; parsed equivalence cannot override exact-byte binding. |
| An otherwise correctly pinned JSON object contains both `a` and escaped `\u0061` keys, including inside a nested object. | `_decoded_pairs` sees equal decoded names and raises `JsonDuplicateKey` before schema validation. |
| A huge or deeply nested payload tries to reach the JSON decoder, while quoted brackets try to inflate apparent depth. | Byte/depth excess is refused first; quoted or escaped content is not counted as container depth. Any remaining malformed syntax is refused by the decoder. |
| A JSON string or key contains a lone surrogate; a valid surrogate pair represents a scalar string root. | The lone surrogate becomes `InvalidUtf8`; the valid pair is encodable and then fails the profile/plan root schema. No raw contents are echoed. |
| A field changes integer 1 to `true` or `1.0`, exploiting Python equality. | Schema/version/operation/budget integer paths reject exact type mismatch. Validated binding values are strings, so equality does not create a separate numeric-coercion acceptance path. |
| A fabricated profile supplies all required declarations, internally matching pins and budgets, but omits an undeclared real-world dependency. | Structural consistency may succeed as explicitly designed, while candidate/admission/caller/invocation flags remain false and the adapter stays Unavailable. That is a disclosed limit, not actual qualification. |

## Findings and retained boundary

**Material findings in this scope: none. Bounded Primary correction request: none.** The parser and public API implement their declared supplied-data boundary without a material contradictory path found by this source review.

Actual provider evidence, authentication, installation/dependency completeness, current state, observation feasibility and time enforcement remain external requirements. Candidate binding remains BindingBlocked; PE-01/02/03 and the 25 actual qualification requirements are not closed by this analysis or by synthetic library tests. R05 source/launch acceptance and the passed generic method review are not reopened. No private anchors were read or published, no original source/evidence was modified, and no Local authorization is supplied.
