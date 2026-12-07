# Experiment index

Use the [README](../README.md) for the paper's main results and demo commands.

## Benchmark comparisons

- [DeepSWE task scores and Stock-only rerun](https://github.com/VictorP2027/swe-interact-local-benchmark/blob/66677d648aac64621e0dc606eeb4073777e3945c/adapt-pilot/results/deepswe-2026-11-24.md).
- [Machine 1 repeats on Wazero, KCP, and Kombu](https://github.com/VictorP2027/swe-interact-local-benchmark/blob/66677d648aac64621e0dc606eeb4073777e3945c/adapt-pilot/results/deepswe-repetitions-2026-11-24.md).
- Machine 2 repeat results, manifests, and selected patches: [batch 1](../adapt-pilot/results/threecase-repeat-2026-11-24-victor-p/), [batch 2](../adapt-pilot/results/threecase-fast-requested-2026-11-27-victor-p/), [batch 3](../adapt-pilot/results/threecase-fast-requested-2026-11-28-victor-p/).
- [KCP timing-sensitive test and patch analysis](../adapt-pilot/diagnostics/kcp-causes-2026-11-30-victor-p/).

## Failure analysis

- [Vitest context-pressure runs, guard regrades, and checkpoint ablations](https://github.com/VictorP2027/swe-interact-local-benchmark/tree/66677d648aac64621e0dc606eeb4073777e3945c/adapt-pilot/results/vitest-context-management-2026-11-30).
- [Wazero feedback experiment and additional compression check](../adapt-pilot/diagnostics/repeated-feedback-2026-12-01-victor-p/).
- [Wazero minimal code fixes and frozen Linux verifier replay](../adapt-pilot/diagnostics/wazero-failure-reproduction-2026-11-30-victor-p/).
- [Wazero context-budget ablation](../adapt-pilot/diagnostics/wazero-context-10x-2026-11-30-victor-p/) and [persistence-instruction ablation](../adapt-pilot/diagnostics/instruction-block-10x-2026-11-30-victor-p/).
- [Wazero context-feature audit](../adapt-pilot/diagnostics/feature-use-2026-11-30-victor-p/) and [supplementary verifier](../adapt-pilot/tools/contract-guard-2026-11-30/). Browse [other diagnostic experiments](../adapt-pilot/diagnostics/).

## Exploratory and historical work

- [Direct-chat assessment](original-final-results.md), [per-task outcomes](../results/README.md), [patches](../patches/), [result provenance](../results/provenance.json), and [grading harness](harness.md).
- [Initial headless pilot](../adapt-pilot/README.md). For the paper's matched runs, use the [later paired runner](https://github.com/VictorP2027/swe-interact-local-benchmark/blob/66677d648aac64621e0dc606eeb4073777e3945c/adapt-pilot/README.md).
