# Wazero validation

This pack was authored after examining the selected failures. The frozen-candidate check is an engineering validation on known examples, not held-out detection accuracy, an ablation, or a new benchmark score.

## Frozen candidates

The same eight public contract groups were applied to all 30 saved candidates from three previously published cohorts. Original source archives and original scores were preserved.

| Cohort | Candidates | Original grader passes | Public gate passes | Original failures flagged |
|---|---:|---:|---:|---:|
| Stock Codex | 10 | 1 | 0 | 9/9 |
| Standard ADAPT | 10 | 5 | 4 | 5/5 |
| ADAPT persistence instruction removed | 10 | 0 | 0 | 10/10 |
| Earlier manually fixed fixtures, separate from cohorts | 2 | 2 | 2 | Not applicable |

The two fixed fixtures respectively add the missing `ErrorCode` helper and reject undersized restore memory. They pass all eight groups (ten Go test functions). This rechecks previous manual fixes; it is not evidence that the harness generated better code.

The public gate rejects two original grader passes: stock repeat 1 returns an incomplete gzip stream in both dense and sparse examples, and standard ADAPT repeat 1 returns no valid gzip header in the dense example. These are additional requirement violations exposed by fully decoding compressed output. Original grader passes remain recorded as passes under the original metric. These findings also show why passing the original 78 tests is not an exhaustive correctness proof.

Each group is compiled separately. For example, a missing `ErrorCode` export does not make the independent undersized-memory check unevaluable. The final matrix includes individual statuses and source archive hashes. Native Go validation uses cached dependencies with network retrieval disabled. It is separate from the original Linux/amd64 grader.

Source cohorts:

- [Ten stock reference runs](https://github.com/VictorP2027/swe-interact-local-benchmark/tree/main/adapt-pilot/diagnostics/wazero-stock10-2026-11-30-victor-p)
- [Twenty ADAPT instruction runs](https://github.com/VictorP2027/swe-interact-local-benchmark/tree/main/adapt-pilot/diagnostics/instruction-block-10x-2026-11-30-victor-p)
- [Earlier fixed fixtures and canonical Linux reproduction](https://github.com/VictorP2027/swe-interact-local-benchmark/tree/main/adapt-pilot/diagnostics/wazero-failure-reproduction-2026-11-30-victor-p)

## Repair integration pilot

The local integration runs the external controller around each supplied native harness, starting from the same earlier ADAPT candidate missing `ErrorCode`. Each invocation uses GPT-6 Luna, medium reasoning, a 48,000-token context budget and a 10,000-token tool-output limit. Fast is requested; actual reported tier is recorded independently. A maximum of two repair invocations is allowed per harness, each with the native one-hour limit.

The initial gate runs before any repair. Only the original public task and failures from public probes are given to the agent. No minimal fix or hidden grader tests are supplied. Repair rounds start fresh model contexts while retaining the coding container. Trusted probe code is reinstalled outside the project on each check, temporary probe directories are removed, and the final implementation is frozen before the original canonical grader runs. Canonical feedback never enters the repair loop.

Results are recorded separately in the pilot summary. One selected seed per harness tests integration behavior; it cannot estimate success rates or establish superiority of either context manager. This adds a verification controller to both harnesses. It is not an ADAPT context-management patch.

| Corrected integration | Initial candidate | Repair invocations | Public gate after repair | Original canonical verifier |
|---|---|---:|---|---|
| Stock Codex | Missing `ErrorCode`; compilation blocked | 1 | Eight groups pass | 78/78; reward 1 |
| ADAPT | Same frozen candidate | 1 | Eight groups pass | 78/78; reward 1 |

Fast was requested in both. Captured ADAPT responses reported `default`; the stock transport does not expose actual response tier, so stock's actual tier is unknown. Both use GPT-6 Luna / medium / 48K.

An earlier integration attempt omitted the Linux project-routing instruction. Stock searched an empty host workspace and never edited the project; ADAPT discovered the terminal and repaired it. That attempt is retained as an integration defect and is excluded from the comparison above. The corrected pilot restored the original runner's project-routing instruction for both arms and started each from the original frozen seed. No failing coding sample was silently discarded or pooled into a benchmark rate.

The model pilot used controller v1.0, retained in `evidence/pilot-engine-v1.py` with its hash in the plan. Published v1.1 adds explicit rejection of all-skipped/incomplete Go test events and fixes per-check feedback truncation. Fourteen controller regression tests pass. Both frozen final pilot candidates were rechecked under v1.1 with the same pack; no additional model calls were used. The 32-candidate matrix also uses published v1.1.
