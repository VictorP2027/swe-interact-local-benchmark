# Before Compaction: A Controlled Instruction Ablation and Failure Audit of an ADAPT Coding Harness

Research note · November 30, 2026

## Abstract

An agent's incorrect implementation does not by itself establish a context-management failure. We investigate one selected Wazero task using a supplied ADAPT integration, frozen generated patches, actual-request metadata, and controlled code repairs. In a fresh 20-generation instruction ablation, standard ADAPT with its persistence instructions passes the supplied verifier in 5/10 runs; removing only that instruction block yields 0/10. Both conditions retain the same context backend, model, tools, task and limits. The removed-instruction condition omits the required ErrorCode API in 5/10 runs, versus 0/10 for the standard condition. All 20 runs record zero native compactions. A separately collected stock reference passes 1/10; it is a later whole-harness cohort, not a randomized third arm. Undersized-memory tests nevertheless fail in both conditions, so that instruction block is not necessary for this observed failure class. Separately, correcting a concrete restore branch on a previously generated candidate changes 78/81 to 81/81 native tests with an added regression, and the corrected patch passes the original Linux verifier. Supplementary fixed-start repairs and same-patch test replays illustrate attribution and measurement limits. These findings support a narrow component-level case study; they do not establish a general ADAPT ranking, a complete memory-backend ablation, or a model-internal cause.

## 1. Research question and contribution

The motivating question is whether observed software-contract failures can be attributed to ADAPT's persistence instructions or to loss during context compaction. The useful contribution is an artifact-linked separation of three questions:

1. Does removing a specific instruction block change generated outcomes?
2. Which implementation behavior directly causes a concrete failure?
3. Does the measurement distinguish unavailable runtime evidence, code errors and timing-sensitive verifier outcomes?

We do not claim these failure classes are previously unknown. We provide a controlled case study and an auditable analysis bundle. Twenty coding generations on one task are twenty samples of generation variability, not twenty independent software tasks.

SWE-Interact includes interactive, user-driven coding evaluation. Our main study uses its Wazero single-turn task with requirements supplied upfront and a fixed continuation policy; it does not evaluate the full adaptive-user or multi-turn tracks. [Official benchmark](https://github.com/scaleapi/SWE-Interact), [benchmark paper](https://arxiv.org/abs/2606.30573).

## 2. Experimental conditions: what was the control?

**The experimental control is standard ADAPT with the persistence instruction enabled.** The treatment removes only that developer-instruction block. Both retain the supplied ADAPT backend and storage implementation. There is no stock Codex arm in this 20-run component study. A stock follow-up was subsequently added with ten fresh generations, as reported separately below.

| Property | Control: instruction enabled | Treatment: instruction removed |
| --- | --- | --- |
| Fresh coding generations | 10 | 10 |
| Context backend and binary | Same supplied ADAPT integration | Same supplied ADAPT integration |
| Task and initial source | Original Wazero task/base | Identical task/base |
| Task model / reasoning | GPT-6 Luna / medium | GPT-6 Luna / medium |
| Working context / usable input | 48,000 / 45,600 tokens | 48,000 / 45,600 tokens |
| Tool-output cap | 10,000 tokens | 10,000 tokens |
| Coding allowance | One hour | One hour |
| Continuation and testing policy | Same native policy | Same native policy |
| Persistence developer instruction | Original block present | Only that block removed |
| Native store/load setting | Disabled | Disabled |

Launch order alternates enabled/removed and removed/enabled by repetition, with four concurrent actors. Model sampling seeds are not exposed, so these are fresh generations with repetition-indexed execution blocks, not seed-matched counterfactual trajectories. Actual request captures verify expected instruction presence/absence. Within each of ten pairs, remaining first-request instruction text, complete tool definitions, task-message hashes and task images match after workspace-path normalization.

Fast service was requested. All 312 captured responses reported the default tier. That observation is preserved rather than treating the request as proof of priority execution. The study uses the supplied release at commit 166c433f79dd667f76d093898a39aa795f3e3349, Codex CLI 0.159.0, and benchmark data pinned to b32f98c3b8f76ca65e84341d1f30e5af7135f85d. Canonical grading uses the pinned Linux/amd64 task image.

**Verifier controls are separate from the experimental control.** Before coding, a fresh untouched implementation scored 0 and an upstream known-good patch scored 1. These controls check the grading pipeline; they are not extra coding generations and do not enter the 10-per-condition denominators.

Task and component selection followed earlier failure inspection and a six-draw pilot. The pilot is excluded from all primary counts below. The execution protocol was recorded before the 20 new actors. Analysis rules and the finalizer hash were recorded before the first scored outcome, after coding had begun. All selected generations were attempt 0001. No prior candidate patch, diagnostic result or feature-test feedback was supplied to them.

[Original protocol and controls](https://github.com/VictorP2027/swe-interact-local-benchmark/tree/93fc95efa47af1dd4ff9a89deacf02f5035daaa8/adapt-pilot/diagnostics/instruction-block-10x-2026-11-30-victor-p).

## 3. Primary results: instruction removal did not eliminate the failures

| Outcome | Control: enabled | Treatment: removed |
| --- | ---: | ---: |
| Canonical verifier passes | **5/10 (50%)** | **0/10 (0%)** |
| Required ErrorCode API omitted | 0/10 | 5/10 |
| Feature builds blocked | 0/10 | 5/10 |
| Runtime memory behavior evaluable | 10/10 | 5/10 |
| Actors failing undersized-memory tests | 3/10 evaluable | 1/5 evaluable |
| Recorded native compaction markers | 0 | 0 |
| Persisted data rows | 25 | 0 |

The observed pass-rate difference is 50 percentage points in favor of retaining the instruction block on this selected task. The treatment changed observable behavior: enabled actors wrote data rows and removed-instruction actors wrote none. It also coincided with more API omissions in the removed condition.

The experiment does not isolate the benefit of actual storage from the organizational or planning effect of the additional instruction text. It therefore does not prove a general advantage for the memory backend. The control also fails five times, including identity ordering, incremental reconstruction/compression and undersized-memory behavior.

Both conditions exhibit undersized-memory test failures. The persistence instruction is consequently not necessary for that observed test-failure class. Its removal also does not guarantee correctness. The internal reason a particular generation chose a wrong implementation remains unknown.

The five removed-condition compilation failures provide no runtime evidence about undersized-memory behavior. Counting those as successful error handling would create an invalid comparison. They count as full-task failures and remain unevaluable for the runtime tests.

All 20 runs have zero recorded native compactions. The observed instruction contrast therefore occurs without a recorded native compaction event. This is not a context-overflow stress test, and it does not establish that every internal context transformation is lossless; the complete context-manager source is not provided with the supplied compiled build.

For scale, descriptive Wilson 95% intervals for the two generation pass proportions are 23.7–76.3% and 0–27.8%. These intervals were added for this synthesis after outcomes were observed. They condition on generation sampling on this task, are not a preregistered significance analysis, and do not quantify generalization across software tasks. [Recomputed table](TABLES.md).

### Stock follow-up reference

| Cohort | Canonical passes | Missing ErrorCode | Runtime memory evaluable |
| --- | ---: | ---: | ---: |
| Stock, later follow-up | **1/10 (10%)** | 2/10 | 8/10 |
| Standard ADAPT, instruction control | **5/10 (50%)** | 0/10 | 10/10 |
| ADAPT instruction removed | **0/10 (0%)** | 5/10 | 5/10 |

The stock cohort consists of ten new from-scratch runs on the same original task prompt, pinned image and canonical grader. Model identifier, reasoning effort, working budget, task terminal transport, output cap, coding allowance and continuation policy match the earlier ADAPT study. Fresh untouched and known-good verifier controls passed again before coding.

Stock was collected after the twenty ADAPT results were known. The three-cohort table is descriptive; stock is not a randomized or interleaved third arm, and repetition numbers do not identify matched model seeds. Stock native store/load helpers are enabled, while both ADAPT conditions disable them, so the model-visible helper interface also differs. Fast is requested for all cohorts, but the actual stock response tier remains unknown because its HTTP responses are not captured.

Stock records 0 native compaction markers. Its memory-test failures occur in 2/8 runtime-evaluable candidates; 2 builds are blocked. These denominators remain separate from the API omission count and whole-task pass rate.

[Stock protocol, frozen patches and audit](https://github.com/VictorP2027/swe-interact-local-benchmark/tree/main/adapt-pilot/diagnostics/wazero-stock10-2026-11-30-victor-p) · [Immutable stock summary](https://github.com/VictorP2027/swe-interact-local-benchmark/blob/926165483eff24f07e1408a6bd6047be9283aa51/adapt-pilot/diagnostics/wazero-stock10-2026-11-30-victor-p/summary.json).

## 4. Controlled code repair: what actually caused the concrete restore failure?

On a separate previously generated ADAPT candidate, restore grew a target whose memory was smaller than the snapshot and returned success. The public task instead required an insufficient-memory error. Changing that branch to reject the undersized target resolves the concrete behavior.

| Isolated native verification stage | Passing | Failing |
| --- | ---: | ---: |
| Original selected candidate | 78/80 | 2 |
| Original plus new public regression | 78/81 | 3 |
| Branch correction plus regression | **81/81** | **0** |

The original 80 comprise 78 supplied feature tests and two actor-written tests. The new regression adds one test that creates a two-page source and a one-page target, then requires a non-nil error and the insufficient_memory error code. The corrected full patch also receives reward 1 from the original canonical Linux verifier.

The native verification uses darwin/arm64 Go 1.27.3. The canonical Linux test-name filter excludes the newly named regression; the independent native run executes it, and its presence in the frozen Linux candidate is checked separately. We do not claim the new regression was executed by the canonical filter.

This is a post-feedback code-level intervention on one selected candidate. It is not a harness patch and is not one of the 20 instruction-ablation generations or the 40 repair generations below. None of their recorded scores is changed.

[Full corrected patch, minimal delta, regression and verification](https://github.com/VictorP2027/swe-interact-local-benchmark/tree/ede77b54de9d8dac09c60eddd31627642550372e/adapt-pilot/diagnostics/wazero-context-10x-2026-11-30-victor-p/resolution).

## 5. Supplementary diagnostics: distinct experiments and denominators

### Fixed-start repair under 24K and 48K budgets

A separate 40-generation diagnostic starts every actor from the same frozen, already-buggy implementation. It compares stock and ADAPT at 24K and 48K working budgets, ten actors per cell. Every cell produces 0/10 full canonical passes and 0/10 exact memory-error-contract passes. This selected repair setting has a floor effect and cannot establish harness equivalence or general benchmark accuracy.

ADAPT passes more targeted API checks, 9/20 versus stock's 2/20, and more gzip checks, 8/20 versus 3/20. These partial outcomes do not satisfy the whole task. Four ADAPT actors at 24K record native compaction; the complete original task remains present in all 97 captured requests from those four runs. Literal removal of the original task is therefore not demonstrated in those captures. Failing to use available information remains possible.

The coding schedule changed from two to four concurrent actors after a user speed request; timing comparisons are exploratory. Independent public-contract probes run on copied source under native darwin/arm64, while canonical grading uses Linux/amd64. These repairs are not pooled with the fresh instruction-ablation generations.

[Forty frozen repair outputs and protocol](https://github.com/VictorP2027/swe-interact-local-benchmark/tree/ede77b54de9d8dac09c60eddd31627642550372e/adapt-pilot/diagnostics/wazero-context-10x-2026-11-30-victor-p).

### A same-patch verifier-stability example

An earlier KCP diagnostic demonstrates a separate measurement issue. One frozen stock implementation passes a targeted counter test in 13/20 separate-process replays; its paired ADAPT implementation passes 19/20. Waiting for byte-counter updates before sampling makes the unchanged stock code pass 20/20 diagnostic replays. These are test-process repetitions of fixed programs, not new coding generations or original grading failure probabilities. The original recorded grades remain unchanged.

Three other paired KCP failures have code-level notification/lifecycle mechanisms with targeted repairs: absent deadline-expiry wakeup, missing remote-close cleanup, and a reader waiting on a notification primitive that incoming data does not signal. Those repairs settle selected tests, not complete correctness of each candidate or a model-level cause.

The purpose of this supplement is methodological: frozen-patch replay can reveal measurement variability that an original binary score does not show. Finite repeated passes do not certify freedom from timing bugs. [KCP evidence and patches](https://github.com/VictorP2027/swe-interact-local-benchmark/tree/c1deb52c86b3fd791885b4db1f2a4421f63b34d0/adapt-pilot/diagnostics/kcp-causes-2026-11-30-victor-p).

## 6. What this evidence supports

The strongest supported result is an observed contrast under a controlled instruction intervention: the removed-instruction condition has fewer canonical passes and more API omissions on the selected Wazero task, without recorded native compaction. Persistence instructions are nevertheless insufficient to enforce every software contract, and the same memory-test failure class occurs with the block absent.

The selected branch repair establishes a concrete implementation failure mechanism. It does not establish why the model chose that implementation or that ADAPT caused the mistake. The available data do not justify a general claim that ADAPT is worse than stock, that task loss explains the errors, or that the entire context manager has been ablated.

The evidence motivates a distinction between retaining information and checking executable requirements. An explicit requirement-validation intervention is a hypothesis for follow-up, not a remedy whose harness-level effectiveness has been demonstrated here.

## 7. Limitations and next experiment

The primary study has one selected task, ten generations per condition, one model/service configuration and one supplied integration. It follows exploratory inspection. Repetition indices are not matched model seeds, and counterbalanced launch order does not remove every temporal or service correlation. Descriptive intervals cannot replace replication across tasks.

The provided compiled ADAPT build is not redistributed. Public artifacts permit independent inspection and patch-level replay; end-to-end actor reproduction additionally requires access to that build and the model service. We do not establish equivalence to every mechanism in the supplied ADAPT manuscript or reproduce its LOCA/WANDR results. Raw requests, credentials and private model reasoning are not published.

A stronger generalization study should preselect held-out task IDs independently of these outcomes, keep the model/build/tier/working budget fixed, randomize blocked launch order and report task-level outcomes. A second intervention should separate organizational instruction content from storage use. Backend on/off comparisons require a supported switch or inspectable implementation; changing instruction text alone is not sufficient.

The next design and its safeguards are specified in [FOLLOWUP.md](FOLLOWUP.md). The separately requested ten-stock follow-up is reported above; no held-out multi-task or backend-intervention campaign is launched here.

## Artifact verification

The bundle contains thirteen exact copies of already-public evidence files. Their immutable upstream commit URLs and SHA-256 hashes appear in [SOURCE_MANIFEST.json](SOURCE_MANIFEST.json). The portable standard-library script recomputes the primary table, verifies all ten initial-request isolation pairs, and checks supplementary counts.

    python3 analyze.py
    python3 analyze.py --check

[Machine-readable findings](findings.json) · [Recomputed table](TABLES.md) · [Evidence manifest](SOURCE_MANIFEST.json).

Recomputing the synthesis performs no model calls and changes no original candidate or score. The separately requested ten-stock follow-up has its own generation protocol and does not change the twenty-run instruction ablation. The primary study's 300 integrity checks and the separate repair study's 613 checks passed before their original publication. Each experiment retains its own protocol and denominator.

The stock follow-up passed 194 integrity checks before publication. Its ten frozen patches and original outcomes are preserved separately.
