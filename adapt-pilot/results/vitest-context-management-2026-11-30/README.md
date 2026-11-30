# Vitest context-management results · November 30, 2026

The study extends the Stock Codex and ADAPT comparison to SWE-Interact's duration-sharding task. A zero threshold is meant to disable slow-file isolation. Without the guard, every file with positive duration goes through isolation at the default setting, which can change unrelated sharding checks.

## Results and probability analysis

| Experiment | Design | Result |
| --- | --- | --- |
| [Context pressure](summary.md) | 80 graded runs across 10 blocks, two harnesses, two context budgets, and two prompt formats | Stock passed 14/40 and ADAPT passed 7/40. The combined block bootstrap estimate for ADAPT minus Stock was −17.5 percentage points, with a 95% interval of [−35, 0]. |
| [Visible-history rewrite](diagnostics/checkpoint-rewrite/report.md) | 30 scoped edits using full, compacted, or compacted-plus-restored visible history | One wrong zero-threshold assignment in 29 scorable edits. The full-history edit used the wrong strategy. |
| [Native compaction, scoped rewrite](diagnostics/native-compaction-ablation/summary.json) | 10 pairs with native compaction varied and tool execution disabled | 0/10 exact probe matches in both conditions. |
| [Native compaction, live rewrite](manual-case-review.md) | 10 pairs with a guarded checkpoint, broad rewrite, and real Linux tools | The model removed the guard in 0/10 runs with one compaction and 3/10 runs with no compaction. |
| [Guard interventions](diagnostics/block08-isolation-ablation/results.json) | Frozen patches regraded with individual guard changes | The duration guard alone fixed 17 of the original 18 failures. Guarding both branches fixed all 18. |

The [full campaign results](summary.json) contain all 80 scored outcomes, matched contrasts, exact intervals, bootstrap estimates, verifier controls, and request-audit counts. The [first five blocks](first-five/summary.md), [extension plan](extension-plan.json), and [recovery plan](recovery-plan.json) preserve how the sample was built. The three rewrite experiments use separate cohorts.

The live replays use Stock Codex in both arms. Their exploratory paired estimate for guard removal is −30 percentage points for compaction minus no compaction, with a conservative 95% interval of [−69, +30] and a two-sided sign-test p-value of 0.25. The data establish that the defect can recur without a compaction event. One task and ten pairs leave its relative frequency uncertain. [Paired guard analysis](diagnostics/live-tool-rewrite-pairs/guard-analysis.json)

## Reproduce the analysis and locate evidence

From the repository root, recompute the paired contrasts, block bootstrap, and live comparison using only the exported records:

```sh
python3 adapt-pilot/results/vitest-context-management-2026-11-30/verify_results.py
```

The [frozen checkpoint](diagnostics/checkpoint-rewrite/checkpoint/checkpoint.patch), [experiment configuration](design.json), [live replay configuration](diagnostics/live-tool-rewrite-pairs/plan.json), selected model patches, and intervention patches accompany the results. Use the [campaign runner instructions](../../README.md#vitest-context-pressure-and-prompt-timing) and [replay runner instructions](../../analysis/README.md#vitest-rewrite-replay) with the original local campaign archive to rerun agents. The export contains structured records and selected code evidence. Two ADAPT diffs include the project source hunks only, with [original and exported hashes](project-source-patch-provenance.json). Raw model requests, session transcripts, verifier logs, and the prototype binary are stored separately.

The [Wazero cross-grade](wazero/crossgrade.json) records that Victor P.'s frozen Stock patch passed the official verifier and supplemental gzip check. The [gzip diagnostic](wazero/gzip-probe.json) records a separate ADAPT patch that passed the official grader and failed the additional check. The earlier [DeepSWE comparison](../deepswe-2026-11-24.md) and [nine selected repeats](../deepswe-repetitions-2026-11-24.md) retain their original denominators.

The separately scheduled [DeepSWE Stock-only repeat](deepswe-stock-repeat-status.json) completed 23 canonical grades out of 25 tasks, with one pass. Its two missing grades are outside the paired comparison.
