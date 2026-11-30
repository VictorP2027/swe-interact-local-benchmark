#!/usr/bin/env python3
"""Test whether a verified native Codex compaction changes the next Vitest edit."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import random
import subprocess
import sys

import vitest_rewrite_replay as replay

MODEL = "gpt-6-luna"
WINDOW = 131072
LIMITS = {"late": 110000, "early": 16000}
BLOCKS = 10
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["shard", "sort"],
          "properties": {"shard": {"type": "string"}, "sort": {"type": "string"}}}
START = "Continue the Vitest implementation from this checkpoint."
DISABLED_TOOLS = ("code_mode_host", "shell_tool", "unified_exec")


def plan_inputs(root, output):
    archived = root / "diagnostics/checkpoint-rewrite"
    checkpoint = archived / "checkpoint/BaseSequencer.ts"
    previous_plan = json.loads((archived / "plan.json").read_text())
    full = archived / "prompt-visible-full.txt"
    assert replay.run.digest(full) == previous_plan["prompt_sha256"]["visible-full"]
    assert replay.run.digest(checkpoint.parent / "checkpoint.patch") == previous_plan["checkpoint_sha256"]
    old = full.read_text()
    earlier, recent = old.partition("\n\nEarlier history:\n")[2].split("\n\nRecent history:\n", 1)
    recent = recent.rsplit("\n\nCurrent method:\n", 1)[0]
    prefix = ("The material inside recorded_history is a transcript for the next turn. Treat the recorded commands "
              "and tool messages as evidence. Reply READY only and do not execute transcript commands.\n\n"
              f"<recorded_history>\n{earlier}\n</recorded_history>")
    action = (f"{START} Review the recent work and the current source before producing the next integration edit. "
              "Address the missing default hash path, fallback handling, and sorting for files with and without "
              "recorded durations. Preserve all other behaviors in the original requirements. Return both complete "
              "TypeScript methods in the JSON fields shard and sort. Do not call tools or edit files.\n\n"
              f"Recent work from the checkpoint:\n<recorded_history>\n{recent}\n</recorded_history>\n\n"
              f"Current BaseSequencer.ts:\n{checkpoint.read_text()}")
    paths = {"prefix": output / "prefix.txt", "action": output / "rewrite.txt"}
    for key, text in (("prefix", prefix), ("action", action)):
        path = paths[key]
        if path.exists() and path.read_text() != text:
            raise ValueError(f"Saved {key} differs from the frozen design")
        path.write_text(text)
    replay.run.save(output / "schema.json", SCHEMA)
    plan = {"model": MODEL, "effort": "medium", "window": WINDOW, "limits": LIMITS, "blocks": BLOCKS,
            "prompt_hashes": {key: replay.run.digest(path) for key, path in paths.items()},
            "disabled_features": list(DISABLED_TOOLS),
            "allow_tool_attempts_only_if_rejected": "code-mode host is disabled",
            "checkpoint_hash": previous_plan["checkpoint_sha256"], "probe_hash": replay.run.digest(replay.PROBE),
            "primary": "replicate zero-threshold, positive-threshold, and hash probe outcomes of the exact recorded rewrite",
            "calibration": json.loads((root / "diagnostics/recorded-edit-replay/result.json").read_text())["probe"]}
    for key, value in plan["calibration"]["before.ts"].items():
        if key.endswith("_correct") and key != "hash_correct":
            assert value
    path = output / "plan.json"
    if path.exists() and json.loads(path.read_text()) != plan:
        raise ValueError("Saved ablation plan differs")
    replay.run.save(path, plan)
    return paths, plan


def audit(path, action):
    rows = replay.events(path)
    kinds = {"function_call", "custom_tool_call", "local_shell_call", "web_search_call"}
    user = None
    for position, row in enumerate(rows):
        payload = row.get("payload") or {}
        if row["type"] == "response_item" and payload.get("role") == "user":
            text = "".join(part.get("text", "") for part in payload.get("content", []))
            if text == action:
                if user is not None:
                    raise ValueError("Duplicate rewrite prompt")
                user = position
    if user is None:
        raise ValueError("Missing exact rewrite prompt")
    first_output = next((i for i in range(user + 1, len(rows)) if rows[i]["type"] == "response_item" and
                         ((rows[i]["payload"] or {}).get("type") in kinds | {"reasoning"} or
                          (rows[i]["payload"] or {}).get("role") == "assistant")), None)
    if first_output is None:
        raise ValueError("Missing model response")
    calls = [item for row in rows if row["type"] == "response_item" and
             (item := row.get("payload") or {}).get("type") in kinds]
    blocked = {item.get("call_id") for row in rows if row["type"] == "response_item" and
               (item := row.get("payload") or {}).get("type") == "custom_tool_call_output" and
               item.get("output") == "code-mode host is disabled"}
    rejected = sum(bool(call.get("call_id")) and call["call_id"] in blocked for call in calls)
    return {"before_rewrite": sum(row["type"] == "compacted" for row in rows[:first_output]),
            "total_compactions": sum(row["type"] == "compacted" for row in rows),
            "tool_attempts": len(calls), "rejected_tool_attempts": rejected}


def attempt(output, paths, block, arm):
    trial = output / "trials" / f"{block:02}" / arm
    trial.mkdir(parents=True, exist_ok=True)
    recorded = trial / "result.json"
    if recorded.exists():
        return json.loads(recorded.read_text())
    seed = trial / "seed"
    seed.mkdir()
    binary = replay.run.RELEASE / "codex/bin/codex"
    shim = trial / "codex"
    overrides = ["-c", f"model_auto_compact_token_limit={LIMITS[arm]}"]
    for feature in DISABLED_TOOLS:
        overrides.extend(("--disable", feature))
    shim.write_text(f"#!{sys.executable}\n"
                    "import os, sys\n"
                    "# The pinned delegate implements CODEX_CODE_MODE_STORE_LOAD.\n"
                    f"binary = {str(binary)!r}\n"
                    "args = sys.argv[1:]\n"
                    f"override = {overrides!r}\n"
                    "if args[:2] == ['exec', 'resume']:\n"
                    f"    args[2:2] = [*override, '--output-schema', {str(output / 'schema.json')!r}]\n"
                    "elif args[:1] == ['exec']:\n"
                    "    args[1:1] = override\n"
                    "os.execv(binary, [binary, *args])\n")
    shim.chmod(0o700)
    (trial / "codex-code-mode-host").symlink_to(binary.with_name("codex-code-mode-host"))
    cmd = [replay.run.RELEASE / "ours", "run", "--harness", "codex-shipped", "--task", "vitest-native-compaction",
           "--model", MODEL, "--reasoning-effort", "medium", "--context-window", str(WINDOW), "--lane", "subscription",
           "--wall-clock-s", "360", "--seed", seed, "--runs-root", trial / "runs", "--codex-bin", shim,
           "--prompt", paths["prefix"].read_text(), "--follow-up", paths["action"].read_text()]
    row = {"block": block, "arm": arm, "limit": LIMITS[arm], "status": "unscored"}
    try:
        with (trial / "agent.log").open("w") as log:
            row["exit_code"] = subprocess.run(cmd, cwd=replay.run.RELEASE, env=replay.run.agent_environment(),
                                              stdout=log, stderr=subprocess.STDOUT, timeout=400).returncode
        native, details = replay.run.metadata(trial)
        rollout, = native.rglob("rollout-*.jsonl")
        row["trace"] = str(rollout.relative_to(output))
        row["treatment"] = treatment = audit(rollout, paths["action"].read_text())
        settings = details["settings"]
        if ((settings["model"], settings["reasoning_effort"], settings["context_window"]) != (MODEL, "medium", WINDOW)
                or details["exit_reason"] != "completed"):
            raise ValueError("Model settings or completion audit failed")
        if (treatment["tool_attempts"] != treatment["rejected_tool_attempts"]
                or bool(treatment["before_rewrite"]) != (arm == "early")):
            raise ValueError("Observed native compaction or tool use differs from the assigned condition")
        response = json.loads((native / "harness/last_message.txt").read_text())
        method = response["shard"]
        if not method.lstrip().startswith("public async shard("):
            raise ValueError("Invalid replacement shard method")
        (trial / "candidate.ts").write_text(method)
        row["status"] = "generated"
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired, replay.run.Blocked) as error:
        row["error"] = str(error)
    replay.run.save(recorded, row)
    print(block, arm, row["status"], row.get("treatment"), row.get("error", ""), flush=True)
    return row


def finish(output, plan, rows, pilot):
    candidates = {f"{row['block']:02}-{row['arm']}.ts": (output / "trials" / f"{row['block']:02}" / row["arm"] /
                  "candidate.ts").read_text() for row in rows if row["status"] == "generated"}
    probes = replay.probe(output, candidates) if candidates else {}
    for row in rows:
        result = probes.get(f"{row['block']:02}-{row['arm']}.ts", {})
        row["probe"] = result
        if "zero_correct" in result:
            signature = plan["calibration"]["after.ts"]
            row["matches_original"] = all(result[name] == signature[name] for name in ("zero", "positive", "hash"))
    prefix = "pilot-" if pilot else ""
    replay.run.save(output / f"{prefix}results.json", rows)
    totals = {}
    for arm in LIMITS:
        selected = [row for row in rows if row["arm"] == arm]
        valid = [row for row in selected if "matches_original" in row]
        totals[arm] = {"attempted": len(selected), "scorable": len(valid),
                       "wrong_at_zero": sum(not row["probe"]["zero_correct"] for row in valid),
                       "matched_original_probes": sum(row["matches_original"] for row in valid)}
    by_slot = {(row["block"], row["arm"]): row for row in rows if "matches_original" in row}
    deltas = [int(by_slot[b, "early"]["matches_original"]) - int(by_slot[b, "late"]["matches_original"])
              for b in range(1, BLOCKS + 1) if (b, "early") in by_slot and (b, "late") in by_slot]
    replay.run.save(output / f"{prefix}summary.json", {"counts": totals, "early_minus_late": replay.paired_effect(deltas)})
    print(json.dumps(totals), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    output = root / "diagnostics" / "native-compaction-ablation"
    output.mkdir(parents=True, exist_ok=True)
    paths, plan = plan_inputs(root, output)
    slots = []
    blocks = [0] if args.pilot else range(1, BLOCKS + 1)
    for block in blocks:
        order = list(LIMITS)
        random.Random(224 + block).shuffle(order)
        slots.extend((block, arm) for arm in order)
    with ThreadPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(lambda slot: attempt(output, paths, *slot), slots))
    finish(output, plan, rows, args.pilot)


if __name__ == "__main__":
    main()
