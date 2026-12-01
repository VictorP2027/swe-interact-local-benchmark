# Presentation-ready findings: repeated ADAPT repair ablation

Forty new repair cells on two frozen failed implementations of one Wazero task. All use GPT-6 Luna / medium /48K, the same fixed v2 public checks, and at most two repairs. The four-cell development pilot is excluded.

| Starting implementation | Generic notice: both verifiers | Specific check output: both verifiers | Generic: canonical only | Specific: canonical only |
|---|---:|---:|---:|---:|
| Identity-priority failure | 0/10 | 10/10 | 5/10 | 10/10 |
| Missing API + incremental-size failure | 2/10 | 10/10 | 2/10 | 10/10 |
| **Total** | **2/20 (10%)** | **20/20 (100%)** | **7/20 (35%)** | **20/20 (100%)** |

Specific feedback improved the registered joint acceptance rate by 90 percentage points on these selected implementations. Mean outer repairs were 1.25 versus 1.95. Mean recorded agent input tokens, including cached input, were 170,411 versus 360,521; these are cumulative usage figures, not context sizes or billing estimates.

## What failed

- With a generic notice,8/10 API/incremental-case repairs still omitted ErrorCode. Independent checks exposed other behavior despite the compilation mask.
- In the identity case, ordinary matching checks passed after generic repair, but8/10 still failed mixed/repeated-target requirements. Four also failed the registered gzip check; categories overlap.
- Specific-feedback candidates passed all registered public groups and canonical grading. The first scheduled discordant pairs are examined in CASE_STUDIES.md.

## Remaining defect, measured separately

The additional posthoc chain probe finds invalid gzip in all 10 specific-feedback repairs of candidate A. These candidates passed both registered verifiers. Their CaptureIncremental functions are byte-identical to the starting implementation in 10/10 cases, and all 10/10 retain the one-byte fallback. The repair fixed reported matching errors while inheriting an uncovered compression error. Candidate-B specific repairs pass the extra chain probe10/10.

Thus20/20 is success on the registered finite checks, not20 universally correct programs. Among those 20 registered passes,10 also pass the additional chain check. This secondary probe was created after source review, never supplied as repair feedback, and does not replace the primary metric. It runs on isolated native darwin/arm64 source copies; canonical grading remains Linux/amd64.

A separate version-three public pack adds the chain check for future use. Its acceptance behavior is validated on a failing and a passing frozen candidate; repair performance under v3 has not been measured. The registered study continues to refer to v2.

## Context and scope

All40 cells have native context measurements and zero recorded compaction markers. Peak recorded input is 24,823 tokens versus 45,600 usable under the48K budget. No frozen candidate changes a Go test file. The evidence concerns implementation completeness and verifier coverage before recorded compaction; an ADAPT-specific internal cause remains unproven.

Both conditions are ADAPT with the same acceptance gate. Generic feedback says verification failed; specific feedback provides public failing-check output, changing content and prompt length. Each outer repair starts a new native session and preserves project code, not the prior session's data_structures. These are two selected source implementations of one task, not40 distinct tasks or original-generation accuracy. Prior scores remain unchanged.

## Three sentences for the presentation

> On two frozen failed Wazero implementations, specific public-test feedback yielded20/20 repairs passing both registered verifiers versus 2/20 with a generic failure notice; canonical-only counts were 20/20 versus 7/20. All runs used GPT-6 Luna / medium /48K, and no native compaction was recorded, placing these failures in implementation and verification rather than demonstrated compaction loss. A separate chain test still exposed inherited invalid gzip in10 of the20 registered passes, showing why improved test acceptance is not universal correctness.
