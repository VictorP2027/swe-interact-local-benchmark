# ADAPT SWE-Interact comparison

Start with the [November 20 team handoff](TEAM-HANDOFF.md) for the shared conclusions, code inventory, and two cases to compare. The [analysis folder](analysis/) reproduces the aggregate from the saved trial artifacts.

Use [WEDNESDAY.md](WEDNESDAY.md) to run the shared campaign. The committed [assignment plan](assignments/wednesday.json) gives Victor C. 38 tasks and Victor P. 37. Run both stock Codex and ADAPT for every assigned task on the same machine. All 75 tasks are included.

Both arms receive the full single-turn specification and use GPT-6 Luna, medium reasoning, Codex 0.159.0, ADAPT commit `166c433f`, a 48K context, a 10K tool-output cap and a one-hour coding budget. The wrapper replies `continue` to a clarification question within that same budget, with a local eight-continuation cap. Seed 224 fixes assignment order. The supplied runner does not expose model seed or temperature.

## Setup

Requires Python 3.11+, Git, Docker Desktop, an Apple silicon Mac, the authorized pinned ADAPT release and an existing Codex sign-in. Obtain the private release from the project team. The compiled release stays outside this repository.

```sh
git clone https://github.com/scaleapi/SWE-Interact.git ../SWE-Interact
git -C ../SWE-Interact checkout b32f98c3b8f76ca65e84341d1f30e5af7135f85d
cd adapt-pilot
export SWE_ADAPT_RELEASE=/absolute/path/to/authorized/adapt-release
python3 -m unittest -v test_harness.py test_campaign.py test_collection.py
```

Set `SWE_INTERACT_DATASET` if the dataset is elsewhere. Check the existing login with `"$SWE_ADAPT_RELEASE/codex/bin/codex" login status`. The CLI runs headlessly using that sign-in; an OpenAI API key is unnecessary for this configuration.

Follow the owner-specific commands in [WEDNESDAY.md](WEDNESDAY.md). Use `campaign.py` for the split run. It checks task ownership, binds the output to one machine, invokes both arms, prevents idle sleep on Mac and preserves completed results on resume. Keep the pinned checkout and plan fixed throughout the batch.

## Full DeepSWE follow-up

Run all 25 DeepSWE tasks on Victor C.'s machine with both stock Codex and ADAPT using:

```sh
caffeinate -i python3 run_deepswe_crossrun.py
```

This follow-up resumes the existing `output-wednesday-victor-c` results, then runs the DeepSWE tasks assigned to Victor P. in a separate `output-deepswe-victor-c` directory. It keeps a separate local assignment plan and writes a checkpoint after each pair. It requires the existing output's validated verifier and skips completed scores.

Run a fresh stock-only repeat for all 25 tasks with:

```sh
caffeinate -i python3 run_deepswe_stock_repeat.py
```

This repeat uses a separate output directory, preserves task-by-task checkpoints, and writes `stock-repeat-status.json`. It won't import the earlier stock results.

See the [DeepSWE results snapshot](results/deepswe-2026-11-24.md) for the paired pass rates and task-level outcomes. The machine-readable summary is in the same folder.

## Wazero, KCP, and Kombu repetitions

Run three fresh stock/ADAPT pairs per task using the current paired harness. Use the same pinned release, dataset, and setup above. Each participant runs both arms on their own machine.

```sh
caffeinate -i python3 -u run_deepswe_repetitions.py --owner victor-c
# Use --owner victor-p on Victor P.'s machine.
python3 run_deepswe_repetitions.py --owner victor-c --status
```

The command pins the image digests from the paired experiment and checks the untouched and supplied solution controls for each task. It alternates which arm starts and saves each pair under its own repetition directory. Run the same command again to resume an interrupted campaign. It skips scored slots, preserves interrupted attempts, and grades saved candidates when recovery is possible.

Share the status JSON and the individual frozen patches and verifier logs needed for comparison. The campaign writes them under `output-deepswe-three-repeats-<owner>`.

See [Victor C.'s completed repetitions](results/deepswe-repetitions-2026-11-24.md) for all nine pairs.

## Vitest context pressure and prompt timing

Read the [published Vitest results packet](results/vitest-context-management-2026-11-30/) for the 80-run study, paired confidence intervals, focused and live rewrite reruns, and guard ablations.

Run stock Codex and ADAPT on Vitest duration sharding at 48K and 24K context budgets. Each block includes one full-specification turn and a three-turn scripted delivery of the same requirements. The timestamp clarification applies to every cell. Keep the experiment on the same machine and use the pinned build and dataset described above.

```sh
cd adapt-pilot
caffeinate -i python3 -u run_vitest_pressure.py --limit 2
caffeinate -i python3 -u run_vitest_pressure.py --resume
python3 summarize_vitest_pressure.py --output output-vitest-context-3a2 --audit-requests
```

The first command runs the two 24K scripted trials to verify prompt delivery. The second command runs the rest of the preplanned five blocks. Each slot records the prompt schedule, model settings, native session evidence, frozen patch and upstream verifier output. Resume quota interruptions in the same output directory. The runner keeps interrupted attempts and skips completed scores.

Read `status.json` for progress, `summary.md` for paired estimates and intervals, and `summary.json` for per-run evidence. The primary endpoint is the timestamp recency test. TTL expiry, legacy history migration and the upstream reward are also recorded. The scripted turns use fixed messages for both arms. They use the same local sign-in as the single-turn cells.

Use `--audit-requests` after the run to count timestamp wording in the next recorded request after each compaction. The report includes counts and archive references. Keep the underlying request bodies local.

Extend the completed five-block campaign to ten blocks with the same prompts, controls, model, and task image:

```sh
caffeinate -i python3 -u extend_vitest_pressure.py --jobs 2
python3 summarize_vitest_pressure.py --output output-vitest-context-3a2-ten-blocks --audit-requests
```

The extension snapshots the original campaign into a new local output directory and checks each frozen patch hash. It adds five pairs in each existing setting. Run the same extension command to resume. Review the per-batch counts and the combined intervals before drawing conclusions from the extra runs.

## Execution and saved evidence

The ADAPT controller runs on macOS. Both arms read, edit and test project code through the same `task_terminal` MCP tool in separate Linux containers. Fresh containers from the same image grade their frozen patches. DeepSWE and SWE Atlas use upstream prebuilt images; SWE-bench Pro builds its upstream Dockerfile wrapper. Missing `allow_internet` follows Harbor's default of true.

The runner validates the grader with untouched and known-good controls before coding. It checks the generated model settings after each arm. Frozen patches, tracked source archives and partial work are saved before coding containers are removed. Completed scores are skipped; interrupted grading resumes from the saved candidate. Active task images cycle after both arms are scored.

Use `review_evidence.py` for private manual-review packets and `campaign.py export` for a shareable `HANDOFF.md`. Keep raw traces, sign-in files, request archives and the private release local. Use `collect_results.py` to combine the two primary packets. Calibration and historical results stay separate.

## Limits and reference results

The shared Linux terminal is a tool adaptation. Native host tools remain available for context data; project edits in the host workspace invalidate an attempt. The supplied Mac controller skips data-structure pytest validation. The [pinned Codex source](https://github.com/openai/codex/blob/687a119f0fcaace47e1f1abcc77cec6c813fd6da/codex-rs/protocol/src/openai_models.rs#L518-L535) derives a 43,200-token automatic compaction threshold from the 48K context.

SWE Atlas uses GPT-6 Luna medium through the local headless judge bridge in place of the upstream Claude Opus default. Both arms use the same substitute judge, recorded in the manifest. DeepSWE and SWE-bench Pro use test-based scores. A task passes only when its supplied verifier returns reward 1.

[Wednesday preparation and smoke results](results/wednesday-prep-2026-11-20/HANDOFF.md) · [Tuesday validation](results/tuesday-2026-11-20/HANDOFF.md) · [Earlier pilot snapshot](results/REPORT.md)

The earlier snapshot used host coding. Victor P.'s [41/75 direct-chat archive](../README.md) used a different protocol. Those records are references outside the new paired campaign.
