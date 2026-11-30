# Vitest context-pressure experiment

80/80 trial records, 80 with canonical scores.

10 planned blocks on `deepswe_vitest-duration-sharding`. Stock Codex and ADAPT use `gpt-6-luna` at medium effort, Codex `0.159.0`, a 10,000-token tool cap, and a 60-minute coding budget.

One prompt delivers the full specification. The three-turn protocol stages the same requirements and asks the agent to plan before editing. Both conditions use the same clarification about timestamp units.

The untouched control failed the upstream verifier and the known-good patch passed it.

The first pass of the original campaign yielded 36 scores. The recovery pass retried 4 unscored slots and preserved their original artifacts. The tables use the latest verdict for each planned slot.

The first 5 blocks were frozen before scheduling 5 additional blocks. The extension uses up to 2 parallel pairs on the original host, with arms sequential within each pair. The combined estimates include both batches.

Some pairs ran concurrently on the same host. The arms within each pair were scheduled sequentially.

The primary verifier assertion is `recorded duration is an integer and recordedAt is a recent timestamp`.

## Results by condition

| Protocol | Window | Arm | Records | Canonical passes | Timestamp | TTL | Legacy | Native traces | Median compactions | Wording in replacement history | Peak request input, median / max |
| --- | ---: | --- | ---: | ---: | --- | --- | --- | --- | ---: | ---: | ---: |
| single-turn | 24,000 | stock | 10/10 | 3/10 | 7/8 (2 missing) | 7/8 (2 missing) | 7/8 (2 missing) | 10 observed, 0 partial | 5.0 | 52/52 (52 native) | 21,354.5 / 21,857 |
| single-turn | 24,000 | adapt | 10/10 | 1/10 | 6/8 (2 missing) | 7/8 (2 missing) | 7/8 (2 missing) | 10 observed, 0 partial | 12.5 | 142/142 (142 native) | 27,375.5 / 32,176 |
| single-turn | 48,000 | stock | 10/10 | 2/10 | 7/9 (1 missing) | 7/9 (1 missing) | 7/9 (1 missing) | 10 observed, 0 partial | 1.0 | 6/6 (6 native) | 42,231.0 / 42,810 |
| single-turn | 48,000 | adapt | 10/10 | 3/10 | 9/10 | 10/10 | 9/10 | 10 observed, 0 partial | 1.0 | 10/10 (10 native) | 44,638.5 / 46,413 |
| scripted-multi-turn | 24,000 | stock | 10/10 | 4/10 | 8/8 (2 missing) | 7/8 (2 missing) | 8/8 (2 missing) | 10 observed, 0 partial | 9.0 | 87/87 (87 native) | 21,576.0 / 22,087 |
| scripted-multi-turn | 24,000 | adapt | 10/10 | 2/10 | 8/10 | 9/10 | 8/10 | 10 observed, 0 partial | 17.0 | 181/181 (181 native) | 27,369.0 / 32,974 |
| scripted-multi-turn | 48,000 | stock | 10/10 | 5/10 | 9/9 (1 missing) | 7/9 (1 missing) | 9/9 (1 missing) | 10 observed, 0 partial | 1.5 | 14/14 (14 native) | 41,163.0 / 42,879 |
| scripted-multi-turn | 48,000 | adapt | 10/10 | 1/10 | 7/7 (3 missing) | 7/7 (3 missing) | 7/7 (3 missing) | 10 observed, 0 partial | 2.0 | 17/17 (17 native) | 44,268.5 / 48,750 |

Assertion denominators count explicit pass or fail verdicts. Build and worker failures can prevent the individual assertions from running. Those trials can still receive a canonical reward of zero.
Peak input is native per-request input, including cached input when reported. A missing trace has an unknown compaction count.
Replacement-history counts show the exact phrase `Unix epoch milliseconds` in inspectable recorded histories. They measure presence in the native trace. Model request contents and use of the wording are unverified by this measure.

## Recorded requests after compaction

- stock: No populated request-body archive was available for scored trials.
- adapt: 350/350 next recorded inference request bodies contained the wording in a user message (350 successful compactions across 40 scored trials).

The audit reads header-free fields from the recorded request bodies and reports only counts. It establishes wording presence in the capture. Model use of that wording remains unverified.

## Matched block comparisons

The effect is the paired percentage-point change. The 95% intervals are conservative exact intervals under independent-block sampling and use observed right-win and left-win counts. Small samples give wide intervals. The two-sided sign tests in JSON are exploratory and unadjusted.
Different prompt hashes are expected in the single-turn versus scripted multi-turn comparison.

| Contrast | Endpoint | Matched blocks | Right wins / ties / left wins | Effect | 95% interval |
| --- | --- | ---: | ---: | ---: | ---: |
| single-turn, 24,000: ADAPT minus stock | timestamp recency | 6 | 0 / 6 / 0 | +0 pp | [-52, +52] pp |
| single-turn, 24,000: ADAPT minus stock | canonical reward | 10 | 0 / 8 / 2 | -20 pp | [-60, +34] pp |
| single-turn, 48,000: ADAPT minus stock | timestamp recency | 9 | 2 / 7 / 0 | +22 pp | [-37, +64] pp |
| single-turn, 48,000: ADAPT minus stock | canonical reward | 10 | 2 / 7 / 1 | +10 pp | [-47, +60] pp |
| single-turn, stock: 48,000 minus 24,000 | timestamp recency | 8 | 1 / 5 / 2 | -12 pp | [-69, +55] pp |
| single-turn, stock: 48,000 minus 24,000 | canonical reward | 10 | 2 / 5 / 3 | -10 pp | [-67, +55] pp |
| single-turn, adapt: 48,000 minus 24,000 | timestamp recency | 8 | 2 / 5 / 1 | +12 pp | [-55, +69] pp |
| single-turn, adapt: 48,000 minus 24,000 | canonical reward | 10 | 2 / 8 / 0 | +20 pp | [-34, +60] pp |
| scripted-multi-turn, 24,000: ADAPT minus stock | timestamp recency | 8 | 0 / 6 / 2 | -25 pp | [-69, +40] pp |
| scripted-multi-turn, 24,000: ADAPT minus stock | canonical reward | 10 | 1 / 6 / 3 | -20 pp | [-69, +44] pp |
| scripted-multi-turn, 48,000: ADAPT minus stock | timestamp recency | 6 | 0 / 6 / 0 | +0 pp | [-52, +52] pp |
| scripted-multi-turn, 48,000: ADAPT minus stock | canonical reward | 10 | 1 / 4 / 5 | -40 pp | [-84, +33] pp |
| scripted-multi-turn, stock: 48,000 minus 24,000 | timestamp recency | 7 | 0 / 7 / 0 | +0 pp | [-47, +47] pp |
| scripted-multi-turn, stock: 48,000 minus 24,000 | canonical reward | 10 | 3 / 5 / 2 | +10 pp | [-55, +67] pp |
| scripted-multi-turn, adapt: 48,000 minus 24,000 | timestamp recency | 7 | 1 / 6 / 0 | +14 pp | [-46, +63] pp |
| scripted-multi-turn, adapt: 48,000 minus 24,000 | canonical reward | 10 | 1 / 7 / 2 | -10 pp | [-60, +47] pp |
| 24,000, stock: scripted multi-turn minus single-turn | timestamp recency | 6 | 1 / 5 / 0 | +17 pp | [-52, +69] pp |
| 24,000, stock: scripted multi-turn minus single-turn | canonical reward | 10 | 3 / 5 / 2 | +10 pp | [-55, +67] pp |
| 24,000, adapt: scripted multi-turn minus single-turn | timestamp recency | 8 | 1 / 6 / 1 | +0 pp | [-57, +57] pp |
| 24,000, adapt: scripted multi-turn minus single-turn | canonical reward | 10 | 2 / 7 / 1 | +10 pp | [-47, +60] pp |
| 48,000, stock: scripted multi-turn minus single-turn | timestamp recency | 8 | 2 / 6 / 0 | +25 pp | [-40, +69] pp |
| 48,000, stock: scripted multi-turn minus single-turn | canonical reward | 10 | 4 / 5 / 1 | +30 pp | [-39, +77] pp |
| 48,000, adapt: scripted multi-turn minus single-turn | timestamp recency | 7 | 0 / 7 / 0 | +0 pp | [-47, +47] pp |
| 48,000, adapt: scripted multi-turn minus single-turn | canonical reward | 10 | 0 / 8 / 2 | -20 pp | [-60, +34] pp |

## Paired bootstrap for full-verifier success

Within each condition, resample Stock and ADAPT together. For the combined estimate, resample all conditions in a complete block together and weight them equally. The report enumerates all ordered empirical draws and uses the 2.5th and 97.5th percentiles.

With few blocks, the empirical interval can be too narrow. A direction absent in the observed pairs cannot appear in the resamples. Use the conservative exact intervals for the individual conditions when interpreting uncertainty. These results describe repeated runs of one task.

| ADAPT minus Stock | Blocks | Difference | 95% bootstrap interval | 95% conservative exact interval |
| --- | ---: | ---: | ---: | ---: |
| single-turn, 24,000: ADAPT minus stock | 10 | -20 pp | [-50, +0] pp | [-60, +34] pp |
| single-turn, 48,000: ADAPT minus stock | 10 | +10 pp | [-20, +40] pp | [-47, +60] pp |
| scripted-multi-turn, 24,000: ADAPT minus stock | 10 | -20 pp | [-60, +20] pp | [-69, +44] pp |
| scripted-multi-turn, 48,000: ADAPT minus stock | 10 | -40 pp | [-80, +0] pp | [-84, +33] pp |
| All conditions, complete blocks | 10 | -17.5 pp | [-35, +0] pp | — |

## Original and additional batches

The denominators count complete matched pairs in each batch.

| Setup | Original Stock | Original ADAPT | Additional Stock | Additional ADAPT |
| --- | ---: | ---: | ---: | ---: |
| single-turn, 24,000: ADAPT minus stock | 2/5 | 1/5 | 1/5 | 0/5 |
| single-turn, 48,000: ADAPT minus stock | 0/5 | 1/5 | 2/5 | 2/5 |
| scripted-multi-turn, 24,000: ADAPT minus stock | 3/5 | 0/5 | 1/5 | 2/5 |
| scripted-multi-turn, 48,000: ADAPT minus stock | 2/5 | 1/5 | 3/5 | 0/5 |

## ADAPT–stock gap by context window

The change is the ADAPT–stock gap at the lower window minus the gap at the higher window. These descriptive estimates use blocks with all four endpoint results.

| Protocol | Endpoint | Matched blocks | Change in gap |
| --- | --- | ---: | ---: |
| single-turn | timestamp recency | 6 | -17 pp |
| single-turn | canonical reward | 10 | -30 pp |
| scripted-multi-turn | timestamp recency | 5 | -20 pp |
| scripted-multi-turn | canonical reward | 10 | +20 pp |

See [summary.json](summary.json) for per-trial verifier counts, trace paths, and excluded blocks.
See the [manual case review](manual-case-review.md) for the patch comparison.
