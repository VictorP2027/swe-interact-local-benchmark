# Repeated ADAPT feedback ablation on Wazero

Forty new repair cells: two frozen failed implementations of one task × two feedback conditions × ten repetitions. The earlier pilot is excluded. Original generation and earlier repair-ablation scores are unchanged.

**Coverage finding:** 10/20 specific-feedback candidates that passed both registered verifiers fail the additional posthoc incremental-chain check. Registered test acceptance is not universal correctness; these secondary results are reported separately below.

Balanced aggregate over these two selected implementations (ADAPT): generic **2/20**, specific **20/20** pass both verifiers. Per-case results and descriptive intervals follow below.

![Repeated repair results](adapt-feedback-ablation.svg)

Repeated repair on two fixed failed implementations of ONE Wazero task; not original generation accuracy.

| Harness | Starting candidate | Feedback | Strict passes | Canonical passes | Public-gate passes | Descriptive Wilson 95% | Mean repairs |
|---|---|---|---:|---:|---:|---|---:|
| ADAPT | Identity-priority failure | generic | 0/10 | 5/10 | 0/10 | 0–27.8% | 2 |
| ADAPT | Identity-priority failure | specific | 10/10 | 10/10 | 10/10 | 72.2–100.0% | 1 |
| ADAPT | API + incremental failure | generic | 2/10 | 2/10 | 2/10 | 5.7–51.0% | 1.9 |
| ADAPT | API + incremental failure | specific | 10/10 | 10/10 | 10/10 | 72.2–100.0% | 1.5 |

Strict pass requires both the pinned nine-group public verifier and the original canonical verifier. Generic feedback reports only that verification failed; specific feedback supplies public failing-check output. Both conditions use the same gate, source fixture, model, instructions permitting focused tests, and two-repair maximum.

Model: GPT-6 Luna / medium; working context 48K; tool-output cap 10K; Fast requested with actual tier recorded separately. Each round starts a fresh model context in the same coding container; each cell uses a fresh container. The fresh untouched/known-good canonical verifier controls passed before model calls.

The earlier four-cell pilot and its stronger-matching follow-up are development evidence and are excluded here. Source fixtures, primary outcome, order and example-selection rule were registered before these new calls. Neither original generation result nor earlier repair-ablation scores are replaced.

## Representative comparisons

- adapt-1: generic [draw-002](draw-002/summary.json) versus specific [draw-001](draw-001/summary.json), draw 6. Selection follows the registered rule; draw numbers do not imply matching model sampling seeds.
- adapt-3: generic [draw-003](draw-003/summary.json) versus specific [draw-004](draw-004/summary.json), draw 6. Selection follows the registered rule; draw numbers do not imply matching model sampling seeds.

## Limits

Wilson intervals are descriptive of repeated outputs on fixed selected cases. Only one benchmark task and two starting implementations were selected; no benchmark-wide inference or seed-matched model pairing.

Canonical and public-gate disagreement must be reported explicitly. Public checks are finite and were developed after examining earlier failures. Generalizing across unrelated tasks, arbitrary incremental chains or concurrency schedules requires additional evaluation. Parallel execution is not a controlled latency study.

## Additional posthoc correctness probe

A separately labeled three-step incremental-chain probe checks reconstructed Data and gzip validity. It was developed after source review during the run and never entered model feedback or the primary metric. It does not assert strict size reduction. The original candidate-B full-gzip implementation passes as an independent property control. Diagnostic execution is native darwin/arm64 Go; canonical Linux/amd64 scores remain unchanged.

| Starting implementation / feedback | Chain property passes (all candidates) | Primary-passing candidates | Additional chain failures among primary passes |
|---|---:|---:|---:|
| adapt-1-generic | 5/10 | 0 | Not applicable |
| adapt-1-specific | 0/10 | 10 | 10/10 |
| adapt-3-generic | 6/10 | 2 | 0/2 |
| adapt-3-specific | 10/10 | 10 | 0/10 |

These are posthoc verifier-coverage findings, not revised primary success rates. The selected source comparison documents an inherited one-byte compression fallback that survives a focused matching repair. Passing the registered finite checks is not a universal correctness proof. [Code comparisons](CASE_STUDIES.md) · [Additional probe and outcomes](posthoc-chain/full-audit.json).

A prospective [v3 pack](future-pack-v3/pack.json) adds this chain check for future runs. It rejects the frozen failing example solely on that group and accepts a passing example, both without new model calls. Its model repair success rate has not been measured; all primary study results use the original pinned v2 pack.


## Reproduce the exported analysis

Python 3.11+ and its standard library suffice for the count analysis:

```sh
python3 analysis/reproduce.py --root . --check
python3 -m unittest discover -s . -p 'test_*.py' -v
```

The first command recomputes primary outcomes, descriptive intervals, repair counts and agent-token means from exported source evidence. It does not call a model. The second checks the portable controller, independently of benchmark outcomes. Rerendering figures requires Matplotlib.

Each draw includes a frozen full implementation patch and individual public-check reports. `gate/result.json` is a compact projection of acceptance fields, with the hash of its full retained local record. The complete local model traces, private instructions and source archives are not published. `frozen-manifest.json` records patch/tree/source-archive hashes; `configuration.json` pins the dataset, image and native release.

To regrade a frozen implementation, apply its `final.patch` to the pinned original Linux/amd64 task image, then run the original task tests from the recorded SWE-Interact commit. The coding agent never receives those canonical tests or their outputs. The public pack can be run with `python3 contract_guard.py check --repo /path/to/candidate --pack contract-pack/pack.json --report-dir /path/outside/candidate`.

New generation replication needs the supplied native ADAPT integration. The public bundle supports frozen-candidate evaluation and independent outcome analysis; it is not a public redistribution of that private integration.

For an independent frozen replay (Python 3.11+, Docker, the pinned image already pulled, and the original SWE-Interact checkout), run:

```sh
python3 analysis/replay_candidate.py --dataset-root /path/to/SWE-Interact \
  --work-dir ~/.cache/wazero-frozen-replay --cell draw-001
```

The work directory must be shared with Docker; a cache directory avoids macOS Documents-folder sharing restrictions. Omit `--cell` to regrade all candidates. The script verifies task/test/patch hashes, invokes no model, and retains any reward mismatches.

## Interpretation

This intervention changes diagnostic content and prompt length together. It measures repair under a verification gate, rather than fresh task generation, an ADAPT backend ablation or the official multi-turn maintainer track. Both conditions know verification failed. Each outer repair starts a new native session; project code persists, while the earlier session's data_structures are not carried over. The two starting implementations were selected after observing failures, and the public pack was developed on earlier examples. General claims about ADAPT versus stock Codex or long-context stress require separate experiments.
