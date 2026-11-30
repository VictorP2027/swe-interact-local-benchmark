# Which context-management features were exercised?

These Wazero results concern the supplied **166c433f context-as-data-structures build**, not a verified reproduction of every feature and experiment in the ADAPT paper pasted in the conversation. The measured code failures and coverage gaps remain valid, but the runs did not exercise post-compaction recovery.

## A concrete configuration difference

| Component | Stock | Supplied ADAPT |
| --- | --- | --- |
| GPT-6 Luna / medium | Same | Same |
| Working context / usable input | 48K / 45,600 | 48K / 45,600 |
| Task tool and Linux project image | Same pinned transport/image | Same pinned transport/image |
| Codex code-mode `store()` / `load()` helpers | Enabled in all 8 audited stock actors | Disabled in all 20 audited ADAPT actors |
| Typed JSONL persistence instruction | Absent | Enabled except the three explicit instruction-removal controls |

The distribution's `LICENSES/codex/CHANGES` documents its patch: `CODEX_CODE_MODE_STORE_LOAD=0` removes those helpers from code-mode programs and the exec tool description. Run metadata records `store_load=true` for stock and `false` for ADAPT. The public run CLI does not expose a separate store/load flag. Disabling these generic helpers does **not** mean ADAPT's own file persistence is disabled.

None of the visible code-mode programs in these 28 actors contained a `store(...)` or `load(...)` call. Thus the configuration differs, but there is no recorded helper-mediated retrieval explaining a stock success. Availability and tool-description differences could still influence generation; this audit does not isolate such an effect.

The earlier instruction-removal condition retained the ADAPT backend and disabled stock helpers. It was a component control, not stock Codex, as previously reported. [Instruction-only pilot](../instruction-block-2026-11-29-victor-p/README.md).

## What was actually used

| Observation | Count |
| --- | ---: |
| Audited Wazero actors | 28 (20 ADAPT, 8 stock) |
| ADAPT actors with normal persistence instruction | 17 |
| Those actors saving at least one JSONL row | **16/17** |
| Those actors with a matched explicit saved-note read command | **0/17** |
| Those actors reporting `catalog_attached > 0` | **0/17** |
| Those actors with data-structure pytest files | **0/17** |
| ADAPT actors with recorded compaction | **0/20** |
| Actors with observed formal CDI-named tool calls | **0/28** |
| Actors with matched code-mode store/load calls | **0/28** |

Recorded peak input ranged from **17,162 to 34,895 tokens**, below the 45,600 usable budget. No post-compaction state recovery was observed. Manual persistence was active; the stored files commonly held findings, progress and verification summaries.

The saved-note read count is a deliberately narrow static check of visible native `exec_command` filesystem commands. It is not exhaustive proof of no reads. Internal manager reads, indirect programs, model attention, information still present in the transcript, and schema checking are not measured by this pattern. Similarly, `catalog_attached=0` is a recorded hook counter, not proof that every internal catalog operation is absent.

## The interface differs from the paper description supplied by the user

The bundled README and instruction tell the actor to create typed `data_structures/<name>.jsonl` files and resource descriptors directly, with file-based validation. Visible actor actions create and append those files themselves. The formal paper excerpt describes CDI operations including `declare_objective`, `save`, `ref`, `ls` and a persistence callback, plus an underlying manager that designs/adapts structures and backfills data.

No formal CDI-named tool calls or matching programmatic calls were observed in these runs, and those operations are not documented in the bundled run instructions. This establishes a documentation/usage distinction, **not** that the closed compiled binary contains no other functionality. The runner source is not distributed, so a complete implementation equivalence audit is unavailable from these artifacts.

The README additionally states that optional data-structure pytest checks run only on Linux/bubblewrap; this controller is native macOS. No actor in the normal-persistence group wrote those pytest files anyway. Those checks concern stored data structures, not the task's Go API, and would not by themselves verify restore error semantics.

## What this explains

The intended memory advantage was not demonstrated by these short Wazero cases: all recorded inputs fit the working budget, no compaction occurred, and explicit retrieval/catalog use was not observed by the stated measures. The file-persistence treatment adds observable bookkeeping, but these data do not establish that bookkeeping caused worse code.

The concrete Wazero failures remain missing API implementation, incorrect memory error behavior and compression mistakes. The fixed-start experiment showed both harnesses retaining the same undersized-memory defect; requesting tests produced tests that omitted the relevant restore API. [Controlled repair case](../fixed-start-repair-2026-11-30-victor-p/CASE.md).

These findings do not establish a systematic ADAPT disadvantage or a model-internal cause. They do establish what was compared: a file-oriented supplied build against stock, with different generic persistence helpers, on repeated coding cases that did not exercise post-compaction recovery. Claims about the full paper or long-context superiority should not be inferred from these scores.

## Per-actor metadata

| Cohort | Arm / condition | Draw | JSONL rows | Explicit read pattern | Catalog attached | store/load enabled | Compactions |
| --- | --- | ---: | ---: | ---: | ---: | --- | ---: |
| threecase-fast-20261127 | stock / stock | 1 | 0 | 0 | 0 | True | 0 |
| threecase-fast-20261127 | adapt / adapt | 1 | 0 | 0 | 0 | False | 0 |
| threecase-fast-20261127 | stock / stock | 2 | 0 | 0 | 0 | True | 0 |
| threecase-fast-20261127 | adapt / adapt | 2 | 4 | 0 | 0 | False | 0 |
| threecase-fast-20261127 | stock / stock | 3 | 0 | 0 | 0 | True | 0 |
| threecase-fast-20261127 | adapt / adapt | 3 | 11 | 0 | 0 | False | 0 |
| threecase-fast-20261128 | stock / stock | 1 | 0 | 0 | 0 | True | 0 |
| threecase-fast-20261128 | adapt / adapt | 1 | 1 | 0 | 0 | False | 0 |
| threecase-fast-20261128 | stock / stock | 2 | 0 | 0 | 0 | True | 0 |
| threecase-fast-20261128 | adapt / adapt | 2 | 3 | 0 | 0 | False | 0 |
| threecase-fast-20261128 | stock / stock | 3 | 0 | 0 | 0 | True | 0 |
| threecase-fast-20261128 | adapt / adapt | 3 | 13 | 0 | 0 | False | 0 |
| instruction-ablation-20261129 | adapt / on | 1 | 4 | 0 | 0 | False | 0 |
| instruction-ablation-20261129 | adapt / on | 2 | 4 | 0 | 0 | False | 0 |
| instruction-ablation-20261129 | adapt / on | 3 | 1 | 0 | 0 | False | 0 |
| instruction-ablation-20261129 | adapt / off | 1 | 0 | 0 | 0 | False | 0 |
| instruction-ablation-20261129 | adapt / off | 2 | 0 | 0 | 0 | False | 0 |
| instruction-ablation-20261129 | adapt / off | 3 | 0 | 0 | 0 | False | 0 |
| wording-ablation-20261129 | adapt / original | 1 | 1 | 0 | 0 | False | 0 |
| wording-ablation-20261129 | adapt / explicit | 1 | 1 | 0 | 0 | False | 0 |
| wording-ablation-20261129 | adapt / explicit | 2 | 1 | 0 | 0 | False | 0 |
| wording-ablation-20261129 | adapt / original | 2 | 1 | 0 | 0 | False | 0 |
| wording-ablation-20261129 | adapt / original | 3 | 1 | 0 | 0 | False | 0 |
| wording-ablation-20261129 | adapt / explicit | 3 | 5 | 0 | 0 | False | 0 |
| fixed-start-repair-20261130 | stock / normal | 1 | 0 | 0 | 0 | True | 0 |
| fixed-start-repair-20261130 | adapt / require-tests | 1 | 13 | 0 | 0 | False | 0 |
| fixed-start-repair-20261130 | adapt / normal | 1 | 1 | 0 | 0 | False | 0 |
| fixed-start-repair-20261130 | stock / require-tests | 1 | 0 | 0 | 0 | True | 0 |

[Machine-readable feature inventory](summary.json). Source instruction, distribution README and CHANGES hashes are included; private binaries, raw requests, hidden model reasoning and credentials are excluded. No new model calls, Docker launches, candidate changes or score changes were made for this audit.
