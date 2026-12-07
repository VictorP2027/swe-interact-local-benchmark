# Context Management for Coding Agents on SWE-Interact

Code and evidence for *Uncovering What Makes Coding Agents Fail* by Victor Chen and Victor Djasli Phisitkul, a Stanford CS224V project. We compare standard Codex (Stock) with the supplied ADAPT build and use Vitest and Wazero to study how implementation and verifier failures arise.

## Paper results

| Study | What we observed |
| --- | --- |
| [DeepSWE comparison](https://github.com/VictorP2027/swe-interact-local-benchmark/blob/66677d648aac64621e0dc606eeb4073777e3945c/adapt-pilot/results/deepswe-2026-11-24.md) | Across 48 scored runs on 24 tasks, Stock passes 0/24 and ADAPT passes 1/24. We attempted both configurations on 25 tasks. |
| [Vitest context and regrading](https://github.com/VictorP2027/swe-interact-local-benchmark/tree/66677d648aac64621e0dc606eeb4073777e3945c/adapt-pilot/results/vitest-context-management-2026-11-30) | Restoring the threshold checks raises a saved Stock patch from 61/79 to 79/79 tests passed. Guard removal recurs in runs with no compaction. |
| [Wazero repair feedback](adapt-pilot/diagnostics/repeated-feedback-2026-12-01-victor-p/) | Specific feedback raises passes on both verifiers from 2/20 to 20/20 on two fixed starting patches. An additional check finds a defect in 10 of the 20 accepted repairs. |

The [experiment index](docs/experiments.md) links both machines' repeat runs, the supporting ablations, and the earlier direct-chat assessment.

## Run the demo

Use Git and Python 3.11 or newer. This demo runs offline after cloning and verifies the Wazero results from saved evidence.

```sh
git clone https://github.com/VictorP2027/swe-interact-local-benchmark.git
cd swe-interact-local-benchmark/adapt-pilot/diagnostics/repeated-feedback-2026-12-01-victor-p
python3 analysis/reproduce.py --root . --check
```

The script verifies the reported acceptance counts, confidence intervals, repair attempts, and input-token means. Run the supplementary verifier's unit tests from the same directory:

```sh
python3 -m unittest discover -s . -p 'test_*.py' -q
```

## Reproduce more of the paper

- **Verify the Vitest analysis.** From the root of a clean checkout, use the archived campaign commit:

  ```sh
  git switch --detach 66677d648aac64621e0dc606eeb4073777e3945c
  python3 adapt-pilot/results/vitest-context-management-2026-11-30/verify_results.py
  ```

  The script checks the 80 graded runs, paired estimates, and guard removal in the ten live checkpoint pairs.

- **Regrade a saved Wazero patch.** Use the [Wazero replay instructions](adapt-pilot/diagnostics/repeated-feedback-2026-12-01-victor-p/README.md) with Docker and the pinned SWE-Interact checkout and image. The replay runs the original benchmark verifier on a frozen patch. The same artifact includes the supplementary test pack and the separate compression check.
- **Run new Stock and ADAPT sessions.** Follow the [paired runner setup](https://github.com/VictorP2027/swe-interact-local-benchmark/blob/66677d648aac64621e0dc606eeb4073777e3945c/adapt-pilot/README.md). It uses the supplied ADAPT release at `166c433f`, model access, and Linux task containers. The supplied release and full session traces are kept separately from the public evidence.

## Earlier direct-chat assessment

The exploratory 75-task assessment recorded **41/75** initial passes under a separate local grading workflow. It used direct Codex chat and some native or recovery fallbacks. The [task outcomes](results/README.md), [patches](patches/), and [original assessment](docs/original-final-results.md) document that workflow.

Upstream benchmark: [SWE-Interact](https://github.com/scaleapi/SWE-Interact) at `b32f98c3b8f76ca65e84341d1f30e5af7135f85d`. The dataset and upstream project dependencies are fetched separately. Their upstream licenses apply.
