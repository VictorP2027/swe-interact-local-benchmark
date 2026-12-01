# Why the other two initial ADAPT Wazero runs failed

Scope: the two unsuccessful **standard ADAPT** candidates in the initial persistence-instruction pilot (enabled condition, repeats 1 and 3). This is distinct from the separate restore-wording pilot, which also reported 1/3.

| Original candidate | Original canonical outcome | Concrete implementation defect |
|---|---|---|
| Enabled repeat 1 | 76/78; reward 0 | `RestoreSnapshot` uses positional indices immediately when counts match. Identity lookup only runs when counts differ. Reordering the full target list therefore restores a module's memory into the wrong target. |
| Enabled repeat 3 | Feature tests cannot compile; reward 0 | The required exported `snapshot.ErrorCode` helper is absent. Returning an error string from restore does not provide the exported API a client needs to compile. |

## Evidence and what it establishes

In repeat 1, `experimental/snapshot/snapshot.go` lines 181–194 select position before identity. The two original failures are `TestCoordinator_RestoreSnapshot_ReorderedModuleList` and `TestCoordinator_RestoreSnapshot_IdentityBeforePositional`. A previously recorded isolated identity-first edit moved this candidate from 76/78 to 78/78. This establishes the code mechanism for those failures, not an explanation of the model's internal decision process.

Repeat 3's source contains restore-size error handling but no `ErrorCode` export. Its original compiler output reports `undefined: snapshot.ErrorCode`. Compilation failure masks runtime feature outcomes, so it must not be described as passing or failing 78 individual runtime tests. Independently compiled public checks can inspect the remaining behavior without depending on that helper.

Neither original candidate compacted. The original pilot audited the full task in the initial captured requests. The evidence does not support attributing either failure to information lost during compaction.

The original visible completion report and persisted verification record for repeat 1 reported a successful `go test` invocation while the snapshot package had no test files. Its persisted review note also recorded a limitation concerning decodability of the incremental compressed payload. This is evidence of a completion/validation gap: maintaining a task-state record did not force a test of the requested behaviors or block acceptance of a known limitation. It does not show that ADAPT uniquely causes these errors; identity matching errors were also observed under stock Codex.

Repeat 3's visible completion report disclosed that recompressing full reconstructed memory does not guarantee smaller incremental output. That is an additional implementation/specification limitation, distinct from the compilation failure. The public requirement for strictly decreasing compressed sizes over an arbitrary incremental chain is itself not universally satisfiable; finite sparse cases and gzip validity must be reported separately from a universal compression guarantee.

## Improvement under test

The existing external Contract Guard is attached to standard ADAPT. Both feedback conditions start from the exact same frozen candidate within each case, retain the original task and project-routing instructions, explicitly permit focused tests, and use the same eight public check groups and two-repair stopping rule. The control receives a generic failed-verification notice. The intervention additionally receives the failing public check names and output. Hidden grader tests, previous minimal patches and canonical grader feedback are never supplied to either actor.

Canonical grading occurs only after each final candidate is frozen and temporary probes are removed. Original scores are preserved. These are four exploratory repair cells, one per case and condition; they are not new generation-accuracy estimates or statistically replicated proof of a feedback effect. The generic control still benefits from knowing that verification failed and from the acceptance gate.

## Additional matching regression discovered during review

The first specific-feedback repair corrected ordinary reordering and passed all 78 original feature tests. It also introduced a `used` array: each captured source could be selected only once. The public per-target identity/positional rules do not require unique source selection. With targets `[replacement, originalA]` for captured `[A, B]`, both targets legitimately select captured A: the first by position, the second by identity. The repaired candidate instead skips the replacement. With `[originalA, originalA]`, its fallback can overwrite A with B's data. Two new public tests reproduce these failures on isolated frozen sources.

These tests were authored after reviewing the first repair. They are **not** retroactively included in the registered eight-group ablation. The original source and first repaired source both fail the two new tests. On an isolated copy of the repair, removing only the source-uniqueness restriction makes all nine strengthened public groups pass. This is a narrow code-cause control, with no model invocation; it is not a new harness success-rate result.

A separate ADAPT follow-up starts from the first repaired, canonical-passing candidate and receives the stronger public-check feedback. The version-two pack retains all eight earlier groups and adds mixed/repeated target checks. The second specific-feedback candidate independently passes this version-two pack. Published results keep original task scores, registered repair outcomes and posthoc follow-up outcomes separate.

The stronger pack is still finite. It does not establish correctness on every module type, arbitrary incremental chain, memory-growth scenario or concurrent schedule. The added coverage and the external acceptance gate are engineering improvements; this study does not establish a change to ADAPT's private context-manager implementation or a general benchmark improvement.

[Original pilot and prior controlled identity fix](https://github.com/VictorP2027/swe-interact-local-benchmark/tree/main/adapt-pilot/diagnostics/instruction-block-2026-11-29-victor-p) · [Reusable controller and finite coverage limits](https://github.com/VictorP2027/swe-interact-local-benchmark/tree/main/adapt-pilot/tools/contract-guard-2026-11-30)
