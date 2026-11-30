# Two-week analysis

The [published snapshot](summary-2026-11-20.json) contains the November 20 task-level scores and failure labels. Atlas task IDs use the last eight characters after the `atlas/` prefix. Use the [team handoff](../TEAM-HANDOFF.md) for the scope and the cases to compare.

To reproduce the two-week checkpoint on a machine with the trial artifacts, run from the repository root:

```sh
python3 adapt-pilot/analysis/build_review.py \
  --historical /path/to/nov-13/output-singleturn \
  --current /path/to/nov-20/output-wednesday-victor-c \
  --output /path/to/private-review
python3 adapt-pilot/analysis/build_aggregate.py --review /path/to/private-review
```

The first script matches complete pairs by task ID and prefers the later complete pair for repeated tasks. The second checks the parsed verifier results and joins against the direct-chat archive. The generated Markdown and evidence include links to private local files. Share the summary snapshot across machines.

## Vitest rewrite replay

From the repository root, use the saved ten-block campaign and pinned Docker image:

```sh
python3 adapt-pilot/analysis/vitest_rewrite_replay.py adapt-pilot/output-vitest-context-3a2-ten-blocks --prepare-only
python3 adapt-pilot/analysis/vitest_rewrite_replay.py adapt-pilot/output-vitest-context-3a2-ten-blocks
```

The first command reconstructs the checkpoint, calibrates the shard probe, and freezes the history conditions and trial order. The second requests one replacement method per trial, reuses saved responses, and scores the methods in the isolated probe. See `diagnostics/checkpoint-rewrite/report.md` under the campaign output. Keep the archived prompts and session files local.

For the native compaction experiment, run the same frozen checkpoint with the recorded-edit probe calibration and the pinned subscription build:

```sh
python3 adapt-pilot/analysis/vitest_native_compaction.py adapt-pilot/output-vitest-context-3a2-ten-blocks --pilot
python3 adapt-pilot/analysis/vitest_native_compaction.py adapt-pilot/output-vitest-context-3a2-ten-blocks
```

The runner freezes both prompts and thresholds. It saves each generated rewrite, checks the native trace for the assigned compaction behavior, and scores the result in Docker. The pilot stays separate from the ten measured pairs. Find the plan and results under `diagnostics/native-compaction-ablation`.

## Vitest live rewrite replay

Use the same checkpoint and recorded-edit calibration to run ten matched pairs with actual Linux tool calls:

```sh
python3 adapt-pilot/analysis/vitest_live_rewrite.py \
  adapt-pilot/output-vitest-context-3a2-ten-blocks \
  --output adapt-pilot/output-vitest-context-3a2-ten-blocks/diagnostics/live-tool-rewrite-pairs
```

Both arms read the same archived history through the terminal tool. The early arm uses a low threshold on a short acknowledgement turn to trigger native compaction. Both arms use the same high threshold throughout the subsequent implementation and testing. The runner verifies the actual number of compactions from the native logs. Each arm starts in a fresh container with the guarded checkpoint and gets up to 15 minutes before grading.

Read `plan.json` for the frozen settings and `results.json` for the trial paths. Each trial saves the terminal calls, native trace, frozen patch, verifier log, and the sequencer source after every tool call. `snapshot-probes.json` links each observed source change to its command and diff, and records the shard assignment probes. Inspect matching diffs to establish whether a particular edit removed the guard. Rerunning the command with the same output directory reuses completed trials. Keep the raw traces and recorded history local.

Add `--reconcile` to rescore saved observations when rejected tool requests produced extra, unchanged snapshots. This uses the existing traces and patches without another Codex run.
