# What caused the Wazero failures?

The code defects are reproducible. The evidence does not identify an ADAPT-specific cause of generation errors. Two controlled component pilots failed to establish the suspected persistence-instruction or task-wording explanation.

## The new failed case: the identity comparison used the wrong collection

Explicit-wording draw-03 (pair 2) saved module memory bytes but never retained the captured module references. `RestoreSnapshot` searched `ms`, the list of restore targets, for each target. Each distinct target therefore matched itself at its current index. That is positional matching disguised as identity matching.

For capture `(A=11, B=22)`, followed by restore with targets `(B, A)`, it produced **A=22, B=11**, instead of A=11, B=22. It also overwrote an unmatched partial target instead of skipping it. The same run independently omitted the required `ErrorCode` API, preventing the canonical feature suite from compiling; the standalone identity probe does not depend on that helper.

On a frozen source copy, retaining the captured references and searching those instead changed **1/3 to 3/3** standalone property checks. No actor was rerun for this repair, and no canonical score changed. This repair establishes the implementation-level cause of those two observed matching failures; it does not repair the missing API or prove full correctness.

[Repair diff](diagnostics/captured-identity/retain-captured-identities.patch) · [Repair measurements](diagnostics/captured-identity/summary.json) · [Standalone probe](identity-probe.go.txt)

Original-wording draw-04 (pair 2) made a different error: it retained captured references, but took a positional fast path whenever counts were equal, bypassing identity matching. Both conditions therefore reproduced the identity-property failure through distinct incorrect algorithms.

## Tests of the proposed harness explanations

| Diagnostic intervention | Observed outcomes | Supported conclusion |
| --- | --- | --- |
| Prior six-draw pilot: persistence instruction enabled vs removed, with ADAPT backend unchanged | Enabled 1/3 canonical passes; removed 0/3. Both first-pair candidates made the same identity-priority mistake. | Removing the instruction did not eliminate the mistake in this pilot. The removed-instruction condition is not stock Codex. |
| Current six-draw pilot: original vs explicit ordered restore paragraph, with normal ADAPT unchanged | Original 1/3 canonical passes, 2/3 identity passes; explicit 1/3 canonical passes, 2/3 identity passes. | Clearer wording did not reliably prevent identity errors; a general wording effect cannot be estimated from three draws per condition. |
| Retain captured references in the failed explicit candidate | Original fails identity and partial-unknown checks; corrected copy passes all three standalone checks. | Missing captured-reference provenance caused these particular matching failures. |

[Prior instruction-only pilot](../instruction-block-2026-11-29-victor-p/README.md) · [Current controlled-wording results](README.md)

Actual initial requests verify the intended one-paragraph intervention and unchanged remaining task/developer instructions after normalizing ephemeral workspace paths. GPT-6 Luna / medium, 48K working context (45,600 usable), 10K tool-output cap and one-hour coding allowance stayed fixed. Fast was requested; recorded response tiers: `{"default": 119}`. Per-draw peak recorded input ranged from 19,342–29,612 tokens (a request-level measure, distinct from cumulative usage). There were **0 observed compactions** across these six draws, and zero across the preceding 18-run cohort and six-draw instruction pilot. This provides no observed compaction-loss mechanism, while leaving possible attention or interpretation errors within intact context unresolved.

## Why stock scored higher in the Nov 28 cohort

That cohort's Wazero result was stock 2/3 versus ADAPT 0/3. Controlled repairs of the three frozen ADAPT candidates reproduced their failures before changing only the relevant defect:

| Candidate | Defect | Isolated diagnostic result |
| --- | --- | --- |
| ADAPT repeat 1 | Omitted the required exported `ErrorCode` helper | Compilation failure to 78/78 supplied feature tests passing |
| ADAPT repeat 2 | Incorrect incremental compression representation/fallback | 75/78 to 78/78 |
| ADAPT repeat 3 | Grew undersized target memory rather than returning the required error | 76/78 to 78/78 |

The visible validation for repeats 1 and 3 ran the new package with **[no test files]** and passed existing tests. Those checks did not exercise the new API and memory-size contracts. Persistent notes can preserve an inaccurate completion claim; storage does not itself verify behavior. This is an observed validation gap, not proof that ADAPT's added instructions caused the mistake.

Stock's two canonical Wazero passes also failed an additional valid-gzip property, showing that the supplied tests do not establish complete implementation correctness. These additional probes do not retroactively change their scores. [Prior contract-repair and gzip measurements](prior-contract-diagnostics.json).

Across the Nov 27 and Nov 28 Fast-requested cohorts, the 17 fully scored matched pairs were stock 4/17 versus ADAPT 6/17, over only three unique task IDs. The ranking reversed between cohorts. That is insufficient evidence for a general harness winner; independent generations have no exposed matched sampling seed. The currently supported explanation of the recorded score difference is which concrete defects each candidate happened to contain and which the supplied tests detected. The cause of a systematic ADAPT-versus-stock generation difference remains unestablished.

A useful next remedy experiment is a completion gate requiring runnable tests derived from the public API and behavioral contracts, before declaring the task complete. That would test prevention, not retrospectively prove an internal cause. It has not been run here. Context stress testing should separately force and record compaction, then test retrieval of earlier facts; these runs did not exercise that mechanism.

All repairs/probes are separate native darwin/arm64 diagnostics; canonical grading uses linux/amd64 Docker. Prior benchmark records and all frozen candidates remain unchanged. No private binary, raw request, credential or hidden model reasoning is published. This investigation ends at the registered six draws; it does not add draws until a preferred result appears.
