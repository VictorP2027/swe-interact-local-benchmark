# Vitest context-pressure experiment

40/40 trial records, 40 with canonical scores.

5 planned blocks on `deepswe_vitest-duration-sharding`. Stock Codex and ADAPT use `gpt-6-luna` at medium effort, Codex `0.159.0`, a 10,000-token tool cap, and a 60-minute coding budget.

One prompt delivers the full specification. The three-turn protocol stages the same requirements and asks the agent to plan before editing. Both conditions use the same clarification about timestamp units.

The untouched control failed the upstream verifier and the known-good patch passed it.

The first pass yielded 36 scores. The recovery pass retries 4 unscored slots and preserves their original artifacts. The tables use the latest verdict for each planned slot.

Some pairs ran concurrently on the same host. The arms within each pair were scheduled sequentially.

The primary verifier assertion is `recorded duration is an integer and recordedAt is a recent timestamp`.

## Results by condition

| Protocol | Window | Arm | Records | Canonical passes | Timestamp | TTL | Legacy | Native traces | Median compactions | Wording in replacement history | Peak request input, median / max |
| --- | ---: | --- | ---: | ---: | --- | --- | --- | --- | ---: | ---: | ---: |
| single-turn | 24,000 | stock | 5/5 | 2/5 | 4/4 (1 missing) | 4/4 (1 missing) | 4/4 (1 missing) | 5 observed, 0 partial | 5 | 25/25 (25 native) | 21,648 / 21,857 |
| single-turn | 24,000 | adapt | 5/5 | 1/5 | 2/3 (2 missing) | 2/3 (2 missing) | 2/3 (2 missing) | 5 observed, 0 partial | 12 | 54/54 (54 native) | 27,262 / 28,161 |
| single-turn | 48,000 | stock | 5/5 | 0/5 | 3/5 | 3/5 | 3/5 | 5 observed, 0 partial | 1 | 3/3 (3 native) | 42,113 / 42,742 |
| single-turn | 48,000 | adapt | 5/5 | 1/5 | 5/5 | 5/5 | 5/5 | 5 observed, 0 partial | 1 | 6/6 (6 native) | 44,737 / 45,904 |
| scripted-multi-turn | 24,000 | stock | 5/5 | 3/5 | 5/5 | 5/5 | 5/5 | 5 observed, 0 partial | 9 | 44/44 (44 native) | 21,578 / 22,087 |
| scripted-multi-turn | 24,000 | adapt | 5/5 | 0/5 | 3/5 | 4/5 | 3/5 | 5 observed, 0 partial | 8 | 70/70 (70 native) | 27,296 / 27,515 |
| scripted-multi-turn | 48,000 | stock | 5/5 | 2/5 | 5/5 | 3/5 | 5/5 | 5 observed, 0 partial | 2 | 7/7 (7 native) | 41,149 / 42,879 |
| scripted-multi-turn | 48,000 | adapt | 5/5 | 1/5 | 4/4 (1 missing) | 4/4 (1 missing) | 4/4 (1 missing) | 5 observed, 0 partial | 2 | 9/9 (9 native) | 44,304 / 48,750 |

Assertion denominators count explicit pass or fail verdicts. Build and worker failures can prevent the individual assertions from running. Those trials can still receive a canonical reward of zero.
Peak input is native per-request input, including cached input when reported. A missing trace has an unknown compaction count.
Replacement-history counts show the exact phrase `Unix epoch milliseconds` in inspectable recorded histories. They measure presence in the native trace. Model request contents and use of the wording are unverified by this measure.

## Recorded requests after compaction

- stock: No populated request-body archive was available for scored trials.
- adapt: 139/139 next recorded inference request bodies contained the wording in a user message (139 successful compactions across 20 scored trials).

The audit reads header-free fields from the recorded request bodies and reports only counts. It establishes wording presence in the capture. Model use of that wording remains unverified.

## Matched block comparisons

The effect is the paired percentage-point change. The 95% intervals are conservative exact intervals under independent-block sampling and use observed right-win and left-win counts. Five blocks give wide intervals. The two-sided sign tests in JSON are exploratory and unadjusted.
Different prompt hashes are expected in the single-turn versus scripted multi-turn comparison.

| Contrast | Endpoint | Matched blocks | Right wins / ties / left wins | Effect | 95% interval |
| --- | --- | ---: | ---: | ---: | ---: |
| single-turn, 24,000: ADAPT minus stock | timestamp recency | 2 | 0 / 2 / 0 | +0 pp | [-89, +89] pp |
| single-turn, 24,000: ADAPT minus stock | canonical reward | 5 | 0 / 4 / 1 | -20 pp | [-76, +58] pp |
| single-turn, 48,000: ADAPT minus stock | timestamp recency | 5 | 2 / 3 / 0 | +40 pp | [-55, +89] pp |
| single-turn, 48,000: ADAPT minus stock | canonical reward | 5 | 1 / 4 / 0 | +20 pp | [-58, +76] pp |
| single-turn, stock: 48,000 minus 24,000 | timestamp recency | 4 | 0 / 2 / 2 | -50 pp | [-95, +62] pp |
| single-turn, stock: 48,000 minus 24,000 | canonical reward | 5 | 0 / 3 / 2 | -40 pp | [-89, +55] pp |
| single-turn, adapt: 48,000 minus 24,000 | timestamp recency | 3 | 1 / 2 / 0 | +33 pp | [-76, +93] pp |
| single-turn, adapt: 48,000 minus 24,000 | canonical reward | 5 | 0 / 5 / 0 | +0 pp | [-58, +58] pp |
| scripted-multi-turn, 24,000: ADAPT minus stock | timestamp recency | 5 | 0 / 3 / 2 | -40 pp | [-89, +55] pp |
| scripted-multi-turn, 24,000: ADAPT minus stock | canonical reward | 5 | 0 / 2 / 3 | -60 pp | [-96, +47] pp |
| scripted-multi-turn, 48,000: ADAPT minus stock | timestamp recency | 4 | 0 / 4 / 0 | +0 pp | [-67, +67] pp |
| scripted-multi-turn, 48,000: ADAPT minus stock | canonical reward | 5 | 1 / 2 / 2 | -20 pp | [-88, +73] pp |
| scripted-multi-turn, stock: 48,000 minus 24,000 | timestamp recency | 5 | 0 / 5 / 0 | +0 pp | [-58, +58] pp |
| scripted-multi-turn, stock: 48,000 minus 24,000 | canonical reward | 5 | 0 / 4 / 1 | -20 pp | [-76, +58] pp |
| scripted-multi-turn, adapt: 48,000 minus 24,000 | timestamp recency | 4 | 1 / 3 / 0 | +25 pp | [-66, +85] pp |
| scripted-multi-turn, adapt: 48,000 minus 24,000 | canonical reward | 5 | 1 / 4 / 0 | +20 pp | [-58, +76] pp |
| 24,000, stock: scripted multi-turn minus single-turn | timestamp recency | 4 | 0 / 4 / 0 | +0 pp | [-67, +67] pp |
| 24,000, stock: scripted multi-turn minus single-turn | canonical reward | 5 | 2 / 2 / 1 | +20 pp | [-73, +88] pp |
| 24,000, adapt: scripted multi-turn minus single-turn | timestamp recency | 3 | 0 / 2 / 1 | -33 pp | [-93, +76] pp |
| 24,000, adapt: scripted multi-turn minus single-turn | canonical reward | 5 | 0 / 4 / 1 | -20 pp | [-76, +58] pp |
| 48,000, stock: scripted multi-turn minus single-turn | timestamp recency | 5 | 2 / 3 / 0 | +40 pp | [-55, +89] pp |
| 48,000, stock: scripted multi-turn minus single-turn | canonical reward | 5 | 2 / 3 / 0 | +40 pp | [-55, +89] pp |
| 48,000, adapt: scripted multi-turn minus single-turn | timestamp recency | 4 | 0 / 4 / 0 | +0 pp | [-67, +67] pp |
| 48,000, adapt: scripted multi-turn minus single-turn | canonical reward | 5 | 0 / 5 / 0 | +0 pp | [-58, +58] pp |

## Paired bootstrap for full-verifier success

Within each condition, resample Stock and ADAPT together. For the combined estimate, resample all conditions in a complete block together and weight them equally. The report enumerates all ordered empirical draws and uses the 2.5th and 97.5th percentiles.

With five blocks, the empirical interval can be too narrow. A direction absent in the observed pairs cannot appear in the resamples. Use the conservative exact intervals for the individual conditions when interpreting uncertainty. These results describe repeated runs of one task.

| ADAPT minus Stock | Blocks | Difference | 95% bootstrap interval | 95% conservative exact interval |
| --- | ---: | ---: | ---: | ---: |
| single-turn, 24,000: ADAPT minus stock | 5 | -20 pp | [-60, +0] pp | [-76, +58] pp |
| single-turn, 48,000: ADAPT minus stock | 5 | +20 pp | [+0, +60] pp | [-58, +76] pp |
| scripted-multi-turn, 24,000: ADAPT minus stock | 5 | -60 pp | [-100, -20] pp | [-96, +47] pp |
| scripted-multi-turn, 48,000: ADAPT minus stock | 5 | -20 pp | [-80, +40] pp | [-88, +73] pp |
| All conditions, complete blocks | 5 | -20 pp | [-45, +5] pp | — |

## ADAPT–stock gap by context window

The change is the ADAPT–stock gap at the lower window minus the gap at the higher window. These descriptive estimates use blocks with all four endpoint results.

| Protocol | Endpoint | Matched blocks | Change in gap |
| --- | --- | ---: | ---: |
| single-turn | timestamp recency | 2 | -50 pp |
| single-turn | canonical reward | 5 | -40 pp |
| scripted-multi-turn | timestamp recency | 4 | -25 pp |
| scripted-multi-turn | canonical reward | 5 | -40 pp |

See [summary.json](summary.json) for per-trial verifier counts, trace paths, and excluded blocks.
See the [manual case review](../manual-case-review.md) for the patch comparison.
