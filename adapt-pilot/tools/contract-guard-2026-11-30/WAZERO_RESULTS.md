# Wazero repetitions and repair ablations

These completed studies use GPT-6 Luna with medium reasoning. They are different cohorts and must not be pooled as one benchmark score.

## Repeated generation from the original task

| Condition | Canonical task passes | Missing ErrorCode export | Canonical runtime evaluation |
|---|---:|---:|---:|
| Stock Codex | 1/10 (10%) | 2/10 | 8/10 compiled |
| Standard ADAPT | 5/10 (50%) | 0/10 | 10/10 compiled |
| ADAPT persistence instruction removed | 0/10 (0%) | 5/10 | 5/10 compiled |

All used the 48K working-context budget and 10K tool-output limit. No native compaction occurred in these 30 runs. Thus these outcomes do not demonstrate failures caused by information lost during compaction. Removing the persistence instruction leaves ADAPT's backend/storage in place; it is not a full context-manager ablation. The ten stock runs were collected later, not randomized/interleaved with the two ADAPT conditions. Native helper interfaces also differ between stock and ADAPT.

[Stock records](https://github.com/VictorP2027/swe-interact-local-benchmark/tree/main/adapt-pilot/diagnostics/wazero-stock10-2026-11-30-victor-p) · [ADAPT instruction ablation](https://github.com/VictorP2027/swe-interact-local-benchmark/tree/main/adapt-pilot/diagnostics/instruction-block-10x-2026-11-30-victor-p)

## Forty repairs from the same flawed starting candidate

| Harness | 24K context | 48K context |
|---|---:|---:|
| Stock Codex | 0/10 (0%) | 0/10 (0%) |
| ADAPT | 0/10 (0%) | 0/10 (0%) |

All 40 failed the original canonical task verifier and the exact insufficient-memory contract. A few returned some nonnil error, which is weaker than providing the required `insufficient_memory` code. None added actor-authored test files. These runs used the normal test policy and received no diagnostic-probe feedback; they are distinct from the new public-feedback verification-and-repair pilot. Four ADAPT 24K runs compacted, but the full original task remained present in captured requests. This repair study has a floor effect and cannot establish a context-size benefit.

[Forty-run repair study](https://github.com/VictorP2027/swe-interact-local-benchmark/tree/main/adapt-pilot/diagnostics/wazero-context-10x-2026-11-30-victor-p)

## Isolated manual fixes on two earlier ADAPT candidates

| Candidate defect | Before minimal fix | After minimal fix |
|---|---|---|
| Missing exported `ErrorCode` | Canonical feature tests could not compile | 78/78; canonical reward 1 |
| Undersized restore target was grown instead of rejected | 76/78; canonical reward 0 | 78/78; canonical reward 1 |

These before/after outcomes were reproduced in fresh Linux/amd64 verifier containers. They establish concrete implementation defects and effective candidate-specific fixes. They do not show that a harness-level change improves generation across tasks or that ADAPT uniquely causes these mistakes. The separate earlier 78/80 result includes extra actor-authored tests and must not be substituted for the canonical 78-test denominator.

[Frozen patches and standalone replay](https://github.com/VictorP2027/swe-interact-local-benchmark/tree/main/adapt-pilot/diagnostics/wazero-failure-reproduction-2026-11-30-victor-p)

## Reusable follow-up

Contract Guard checks explicit public requirements and returns failures to either harness for bounded repair. The same controller can be attached to different tasks, but each needs a trusted pack of checks. Its validation and small integration pilot are reported separately; original repetition and repair-ablation scores above remain unchanged.
