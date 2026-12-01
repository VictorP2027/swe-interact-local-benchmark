# Illustrative frozen-source comparisons

These examples follow the registered selection rule: the first discordant generic/specific pair in scheduled order for each starting implementation. Both pairs happen to be draw 6. They illustrate mechanisms; frequencies come from the full forty-cell result, not these selected comparisons. All four use the same task agent, GPT-6 Luna / medium / 48K, and identical source within each pair.

## Candidate A: repairing identity priority while introducing other failures

The original standard-ADAPT repeat 1 implementation used position immediately when restore counts matched, trying identity only for a partial restore. It originally passed 76/78 canonical tests. The new public pack also tests mixed replacement/identity targets and repeated references.

| New cell | Feedback | Repairs | Canonical outcome | Remaining registered public failures |
|---|---|---:|---|---|
| draw-001 | Specific check output | 1 | 78/78 | None |
| draw-002 | Generic failure notice | 2 | 75/78 | Incremental behavior and mixed/repeated target matching |

The specific repair changes only the matching block, applying identity first independently to each target and using positional fallback only for unmatched targets when counts match. Its repair-only unified diff has 33 lines.

The generic repair changes comparison, compression and matching code; its repair-only unified diff has 140 lines. It replaces the original invalid compressed-size fallback with full-memory gzip compression rather than a sparse representation, and introduces source-uniqueness bookkeeping. The final canonical failures are the three incremental-related tests; the independent mixed-target checks also fail. This example supports a narrow observation: broad self-review repaired some behavior but did not reliably close the actual acceptance gaps. It does not establish that every broad edit is harmful or that smaller patches are generally better.

### A residual bug beyond both registered verifiers

Source inspection found that draw-001 retains the original compression fallback. If its full-memory compressed bytes are too large, it substitutes a gzip encoding of a placeholder, and can eventually substitute a one-byte slice. The registered gzip probe covers a first dense incremental capture; the incremental-baseline probe checks reconstructed Data without decoding the later compressed stream.

A separate posthoc probe performs three incremental captures and decodes the returned gzip stream after each. Draw-001 fails at step 2 with an unexpected EOF, despite passing both registered verifiers. Draw-002 passes this additional gzip-validity property while failing the registered size/matching requirements. Both can be true: the metrics check different properties. This extra diagnostic runs on isolated source copies under native darwin/arm64 Go; original canonical grading remains Linux/amd64. No primary score or repair feedback was changed after this discovery.

This counterexample is an inherited uncovered defect, not evidence that specific feedback newly introduced invalid gzip. It demonstrates that measured test-pass improvement is bounded by verifier coverage. The extra test makes no strict-size assertion; unbounded strictly decreasing compressed lengths are not a universally satisfiable requirement. This is a software API-chain test, not a language-model context-retention stress test.

## Candidate B: a required API remains absent after generic repair

The original standard-ADAPT repeat 3 implementation omitted exported ErrorCode and recompressed full memory for incrementals. Canonical compilation failed before runtime tests could execute. Independent public groups expose the sparse-incremental defect even when the API consumer cannot compile.

| New cell | Feedback | Repairs | Canonical outcome | Remaining registered public failures |
|---|---|---:|---|---|
| draw-003 | Generic failure notice | 2 | Compilation blocked: missing ErrorCode | API consumer and error-code consumer cannot compile |
| draw-004 | Specific check output | 1 | 78/78 | None |

The generic repair adds delta-compression code and improves tag copying, but never exports the required helper. Internal package compilation cannot verify that an external client can call a missing exported symbol. The specific condition receives the explicit undefined-symbol failure together with sparse-incremental feedback, and its final implementation passes those checks and the canonical verifier.

The additional gzip-chain probe passes on both candidate-B repairs. The original candidate-B source, which uses ordinary full gzip, also serves as a passing property control. Its missing ErrorCode does not block this independent test because the probe does not call that helper.

## Context and causal scope

Native counters for these six repair invocations recorded the requested model/effort, a45,600-token usable input window, approximately15.5K–17.9K peak recorded input, and zero compaction markers. The direct evidence is an implementation/verification failure, not eviction of task requirements through compaction.

Each outer repair starts a fresh native session while retaining the project. This experiment does not isolate an ADAPT storage component or compare it with stock Codex. Specific feedback changes diagnostic information, salience and prompt length together. The full repeated outcome and its uncertainty must be interpreted on these two selected implementations of one task.
