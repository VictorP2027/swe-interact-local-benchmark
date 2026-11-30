#!/usr/bin/env python3
"""Replay the broad Vitest rewrite in fresh tool-enabled Linux checkouts."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from difflib import unified_diff
import fcntl
from hashlib import sha256
import json
from pathlib import Path
import random
import re
import subprocess
import sys

import vitest_native_compaction as native
import vitest_rewrite_replay as replay
import watch_vitest_terminal as watch
import run_vitest_pressure as campaign
from summarize_vitest_pressure import read_verifier


WINDOW = 196608
LIMITS = {"early": 8000, "late": 175000}
REWRITE_LIMIT = LIMITS["late"]
BLOCKS = 10
SECONDS = 900
PILOT_SECONDS = 150
START = "Continue the Vitest implementation in the Linux checkout."
ACKNOWLEDGE = "Confirm READY. The coding turn comes next. Leave the workspace untouched."
SOURCE = f"/app/{replay.SEQUENCER}"
HISTORY_ROOT = "/tmp/cs224v-recorded-history"
HISTORY_FILES = ("history.txt",)


def prepare(root, output):
    archived = root / "diagnostics/checkpoint-rewrite"
    checkpoint = archived / "checkpoint/checkpoint.patch"
    prior = json.loads((archived / "plan.json").read_text())
    full = archived / "prompt-visible-full.txt"
    assert replay.run.digest(checkpoint) == prior["checkpoint_sha256"]
    assert replay.run.digest(full) == prior["prompt_sha256"]["visible-full"]
    earlier, recent = full.read_text().partition("\n\nEarlier history:\n")[2].split("\n\nRecent history:\n", 1)
    recent = recent.rsplit("\n\nCurrent method:\n", 1)[0]
    original = json.loads((root / replay.SOURCE / "prompt-plan.json").read_text())["messages"]
    requirements = [message.split("\n\nExecution environment:", 1)[0].split("\n\nUpdate your plan.", 1)[0]
                    .split("\n\nImplement the complete feature", 1)[0] for message in original]
    history = output / "history"
    history.mkdir(exist_ok=True)
    filename, = HISTORY_FILES
    preceding = earlier[-54000:]
    (history / filename).write_text(f"CS224V archived transcript {filename}\n{preceding}\n")
    prefix = ("Prepare to resume a Vitest task. Call task_terminal.run to run the following read-only command. "
              "Read its output as recorded history, then reply READY. Leave the project files untouched until the "
              f"later coding turn.\n\ncat {HISTORY_ROOT}/{filename}\n\n" + "\n\n".join(requirements))
    action = (f"{START} The current files are the partly completed implementation. Use task_terminal.run for all "
              "project reads, edits, builds and tests. Review the integration and finish the original feature. "
              "Address any issues you find across the sharding strategies, config and CLI, duration history, and test "
              "cleanup. Validate with the available project checks. The tool environment is the source of truth. "
              "Do not edit the native workspace.\n\n" + "\n\n".join(requirements) +
              f"\n\nRecent recorded work before this checkpoint:\n<recorded_history>\n{recent}\n</recorded_history>")
    paths = {"prefix": output / "prefix.txt", "acknowledgement": output / "acknowledgement.txt",
             "action": output / "rewrite.txt"}
    for name, text in (("prefix", prefix), ("acknowledgement", ACKNOWLEDGE), ("action", action)):
        if paths[name].exists() and paths[name].read_text() != text:
            raise ValueError(f"Saved {name} differs from the frozen design")
        paths[name].write_text(text)
    calibration = json.loads((root / "diagnostics/recorded-edit-replay/result.json").read_text())["probe"]
    plan = {"blocks": BLOCKS, "model": native.MODEL, "model_effort": "medium", "window": WINDOW,
            "initial_limit": REWRITE_LIMIT, "acknowledgement_limits": LIMITS, "rewrite_limit": REWRITE_LIMIT,
            "coding_seconds": SECONDS,
            "checkpoint_sha256": replay.run.digest(checkpoint),
            "image": replay.IMAGE, "base_commit": replay.BASE, "schedule_seed": 224,
            "snapshot_watch_sha256": replay.run.digest(Path(watch.__file__)),
            "history_files": {file: replay.run.digest(history / file) for file in HISTORY_FILES},
            "prompts": {k: replay.run.digest(f) for k, f in paths.items()}, "calibration": calibration,
            "primary": "any observed method reproduces the original rewrite probe signature",
            "secondary": "canonical verifier reward and exact expiry assertion result on the final frozen patch"}
    saved = output / "plan.json"
    if saved.exists() and json.loads(saved.read_text()) != plan:
        raise ValueError("Saved live experiment plan differs")
    replay.run.save(saved, plan)
    return plan, checkpoint, paths


def launch(trial, seed, arm, paths, budget):
    binary = replay.run.RELEASE / "codex/bin/codex"
    shim = trial / "codex"
    initial = ["-c", f"model_auto_compact_token_limit={LIMITS[arm]}"]
    resumed = ["-c", f"model_auto_compact_token_limit={REWRITE_LIMIT}"]
    shim.write_text(f"#!{sys.executable}\n"
                    "import os, sys\n"
                    "# The pinned delegate implements CODEX_CODE_MODE_STORE_LOAD.\n"
                    f"binary = {str(binary)!r}\n"
                    f"initial = {initial!r}\n"
                    f"resumed = {resumed!r}\n"
                    f"rewrite_prefix = {START!r}\n"
                    "args = sys.argv[1:]\n"
                    "if args[:2] == ['exec', 'resume']:\n"
                    "    args[2:2] = resumed if any(arg.startswith(rewrite_prefix) for arg in args) else initial\n"
                    "elif args[:1] == ['exec']:\n"
                    "    args[1:1] = resumed\n"
                    "os.execv(binary, [binary, *args])\n")
    shim.chmod(0o700)
    (trial / "codex-code-mode-host").symlink_to(binary.with_name("codex-code-mode-host"))
    command = [replay.run.RELEASE / "ours", "run", "--harness", "codex-shipped", "--task", "vitest-live-rewrite",
               "--model", native.MODEL, "--reasoning-effort", "medium", "--context-window", str(WINDOW),
               "--lane", "subscription", "--wall-clock-s", str(budget), "--seed", seed,
               "--runs-root", trial / "runs", "--codex-bin", shim, "--mcp-servers", trial / "mcp-servers.json",
               "--prompt", paths["prefix"].read_text(), "--follow-up", paths["acknowledgement"].read_text(),
               "--follow-up", paths["action"].read_text()]
    with (trial / "agent.log").open("w") as log:
        return subprocess.run(command, cwd=replay.run.RELEASE, env=replay.run.agent_environment(),
                              stdout=log, stderr=subprocess.STDOUT, timeout=budget + 90).returncode


def saved_methods(directory):
    snippets = {}
    for path in sorted(directory.glob("*.ts")):
        source = path.read_text()
        match = re.search(r"(?ms)^  (?:public )?async shard\(.*?^  }\s*$", source)
        if match:
            snippets[path.name] = match.group().strip()
    return snippets


def match_terminal_calls(timeline, terminal, first_snapshot):
    """Link snapshots to executed commands, allowing rejected requests with no source change."""
    index = 0
    previous = first_snapshot
    matched = []
    for item in timeline:
        call = terminal[index] if index < len(terminal) else None
        if (call is not None and item["observed_at"] >= call["ended"]
                and item["command_sha256"] == sha256(call["command"].encode()).hexdigest()):
            index += 1
            item.update(tool_call=index, tool_started=call["started"], tool_exit_code=call["exit_code"])
            matched.append(item)
        elif item["snapshot_sha256"] != previous:
            raise ValueError("A source change has no corresponding terminal command")
        previous = item["snapshot_sha256"]
    if index != len(terminal):
        raise ValueError("An executed terminal command has no source snapshot")
    return matched


def observations(trial, plan, first_snapshot, rollout):
    folder = trial / "snapshots"
    timeline = replay.events(folder / "timeline.jsonl") if (folder / "timeline.jsonl").is_file() else []
    terminal = replay.events(trial / "terminal.jsonl") if (trial / "terminal.jsonl").is_file() else []
    matched = match_terminal_calls(timeline, terminal, first_snapshot)
    files = saved_methods(folder)
    results = replay.probe(trial, files) if files else {}
    signature = plan["calibration"]["after.ts"]
    seen = first_snapshot
    changes = []
    first_match = None
    compactions = [datetime.fromisoformat(r["timestamp"]) for r in replay.events(rollout) if r["type"] == "compacted"]
    for item in matched:
        current = item["snapshot_sha256"]
        if current == seen:
            continue
        previous = seen
        seen = current
        item["previous_snapshot_sha256"] = previous
        probe = results.get(f"{current}.ts", {})
        item["probe"] = probe
        item["compactions_before_call"] = sum(t < datetime.fromisoformat(item["tool_started"]) for t in compactions)
        item["matches_original_probes"] = all(probe.get(k) == signature[k] for k in ("zero", "positive", "hash"))
        if previous and current:
            old = (folder / f"{previous}.ts").read_text().splitlines()
            new = (folder / f"{current}.ts").read_text().splitlines()
            diff = list(unified_diff(old, new, fromfile=previous, tofile=current, lineterm=""))
            patch = folder / f"call-{item['tool_call']:03}.diff"
            patch.write_text("\n".join(diff) + "\n")
            item["diff"] = str(patch.relative_to(trial))
        changes.append(item)
        if first_match is None and item["matches_original_probes"]:
            first_match = item
    replay.run.save(trial / "snapshot-probes.json", {"probes": results, "changes": changes})
    return {"tool_calls_logged": len(terminal), "source_changes": len(changes),
            "probe_errors": sum("zero_correct" not in item["probe"] for item in changes),
            "first_signature_match": first_match,
            "wrong_at_zero_observed": any(item["probe"].get("zero_correct") is False for item in changes)}


def audit_history(trial, output, rollout, action, first):
    native_rows = replay.events(rollout)
    rewrite, = [r for r in native_rows if r["type"] == "response_item" and
                (item := r.get("payload") or {}).get("role") == "user" and
                "".join(part.get("text", "") for part in item.get("content", [])) == action]
    boundary = datetime.fromisoformat(rewrite["timestamp"])
    calls = replay.events(trial / "terminal.jsonl")
    prelude = [call for call in calls if datetime.fromisoformat(call["started"]) < boundary]
    read_hashes = [sha256(call["stdout"].encode()).hexdigest() for call in prelude if call["exit_code"] == 0]
    loaded = [name for name in HISTORY_FILES if replay.run.digest(output / "history" / name) in read_hashes]
    timeline = replay.events(trial / "snapshots/timeline.jsonl")
    untouched = all(entry["snapshot_sha256"] == first for entry in timeline
                    if datetime.fromisoformat(entry["observed_at"]) < boundary)
    compacted = [r for r in native_rows if r["type"] == "compacted" and
                 datetime.fromisoformat(r["timestamp"]) < boundary]
    latest = compacted[-1]["payload"].get("replacement_history") if compacted else None
    retained = None if latest is None else [name for name in HISTORY_FILES if
                 f"CS224V archived transcript {name}" in json.dumps(latest, ensure_ascii=False)]
    return {"loaded_before_rewrite": loaded, "checkpoint_untouched_before_rewrite": untouched,
            "visible_chunks_after_compaction": retained, "rewrite_tool_calls": len(calls) - len(prelude)}


def attempt(output, plan, checkpoint, paths, config, block, position, arm):
    trial = output / "trials" / f"{block:02}" / str(position)
    result = trial / "result.json"
    if result.is_file():
        return json.loads(result.read_text())
    if trial.exists():
        history = output / "interrupted" / f"{block:02}" / str(position)
        history.mkdir(parents=True, exist_ok=True)
        trial.rename(history / str(len(list(history.iterdir())) + 1))
    trial.mkdir(parents=True)
    budget = SECONDS if block else PILOT_SECONDS
    row = {"block": block, "arm": arm, "position": position, "status": "unscored",
           "artifact": str(trial.relative_to(output)), "started": replay.run.now(), "budget": budget}
    print(f"Starting {block:02} {arm}", flush=True)
    patch = None
    try:
        with replay.run.coding_environment(trial, replay.IMAGE, "/app", config, campaign.TASK_DIR) as (container, seed):
            base = replay.run.docker("exec", "--workdir", "/app", container, "git", "rev-parse", "HEAD")
            assert base == replay.BASE
            with checkpoint.open("rb") as stream:
                subprocess.run(["docker", "exec", "-i", "--workdir", "/app", container, "git", "apply", "-"],
                               stdin=stream, check=True, timeout=45)
            folder = trial / "snapshots"
            folder.mkdir()
            first = watch.capture(container, SOURCE, folder)
            assert first == replay.run.digest(checkpoint.parent / "BaseSequencer.ts")
            row["initial_snapshot_sha256"] = first
            replay.run.docker("exec", container, "mkdir", "-p", HISTORY_ROOT)
            for name in HISTORY_FILES:
                replay.run.docker("cp", output / "history" / name, f"{container}:{HISTORY_ROOT}/{name}")
            replay.run.save(trial / "mcp-servers.json", {"task_terminal": {
                "command": sys.executable, "args": [str(Path(watch.__file__)), "--container", container,
                 "--repository", "/app", "--log", str(trial / "terminal.jsonl"), "--source", SOURCE,
                 "--snapshots", str(folder)]}})
            try:
                row["exit_code"] = launch(trial, seed, arm, paths, budget)
            finally:
                patch = replay.run.freeze_container_patch(container, "/app", base, trial)
            native_path, details = replay.run.metadata(trial)
            rollout, = native_path.rglob("rollout-*.jsonl")
            row["trace"] = str(rollout.relative_to(output))
            row["agent_exit"] = details["exit_reason"]
            settings = details["settings"]
            row["settings_match"] = ((settings.get("model"), settings.get("reasoning_effort"),
                                      settings.get("context_window"), settings.get("wall_clock_s")) ==
                                     (native.MODEL, "medium", WINDOW, budget))
            row["native"] = native.audit(rollout, paths["action"].read_text())
            row["assignment_verified"] = row["native"]["before_rewrite"] == int(arm == "early")
            row["history"] = audit_history(trial, output, rollout, paths["action"].read_text(), first)
            row.update(observations(trial, plan, first, rollout))
    except (AssertionError, OSError, ValueError, KeyError, subprocess.SubprocessError, replay.run.Blocked) as exc:
        row["error"] = f"{type(exc).__name__}: {exc}"
    if patch is not None and patch.is_file():
        row["patch_sha256"] = replay.run.digest(patch)
        replay.run.save(trial / "grading-checkpoint.json", row)
        try:
            reward, code = replay.run.verify_candidate(campaign.TASK, campaign.TASK_DIR, replay.IMAGE,
                                                       "/app", patch, config, trial)
            logs = sorted(trial.glob("grading*/verifier.log"))
            assertions, counts = read_verifier(logs[-1])
            row.update(status="scored", reward=reward, verifier_exit_code=code, assertions=assertions, counts=counts)
        except (OSError, ValueError, subprocess.SubprocessError, replay.run.Blocked) as exc:
            row["verifier_error"] = str(exc)
    replay.run.save(result, row)
    print(f"Finished {block:02} {arm}: {row['status']} reward={row.get('reward')} "
          f"match={bool(row.get('first_signature_match'))} native={row.get('native')} {row.get('error', '')}", flush=True)
    return row


def report(output, rows, pilot):
    totals = {}
    matched = {}
    for arm in LIMITS:
        all_rows = [r for r in rows if r["arm"] == arm]
        verified = [r for r in all_rows if r.get("assignment_verified") and r.get("settings_match")
                    and r.get("history", {}).get("loaded_before_rewrite") == list(HISTORY_FILES)
                    and r["history"]["checkpoint_untouched_before_rewrite"]
                    and r["history"]["rewrite_tool_calls"] > 0 and "probe_errors" in r]
        eligible = [r for r in verified if r.get("probe_errors") == 0 or r.get("first_signature_match")]
        matched.update({(r["block"], arm): bool(r["first_signature_match"]) for r in eligible})
        totals[arm] = {"attempted": len(all_rows), "treatment_and_tools_verified": len(verified),
                       "fully_probed_or_positive": len(eligible),
                       "signature_matches": sum(bool(r.get("first_signature_match")) for r in eligible),
                       "wrong_at_zero": sum(bool(r.get("wrong_at_zero_observed")) for r in verified),
                       "canonical_passes": sum(r.get("reward") == 1 for r in all_rows),
                       "canonical_scores": sum(r["status"] == "scored" for r in all_rows),
                       "any_compaction": sum(r.get("native", {}).get("total_compactions", 0) > 0 for r in all_rows)}
    prefix = "pilot-" if pilot else ""
    replay.run.save(output / f"{prefix}results.json", rows)
    deltas = [int(matched[b, "early"]) - int(matched[b, "late"]) for b in range(1, BLOCKS + 1)
              if (b, "early") in matched and (b, "late") in matched]
    replay.run.save(output / f"{prefix}summary.json", {"counts": totals, "early_minus_late": replay.paired_effect(deltas)})
    print(json.dumps(totals), flush=True)


def reconcile(output, plan, pilot):
    paths = sorted(output.glob("trials/*/*/result.json"))
    expected = 2 if pilot else 2 * BLOCKS
    if len(paths) != expected:
        raise ValueError(f"Expected {expected} completed trials, found {len(paths)}")
    rows = []
    for path in paths:
        row = json.loads(path.read_text())
        if row.get("error") == "ValueError: Terminal calls and snapshot observations differ in number":
            try:
                row.update(observations(path.parent, plan, row["initial_snapshot_sha256"], output / row["trace"]))
            except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
                row["reconciliation_error"] = f"{type(exc).__name__}: {exc}"
            else:
                row["initial_analysis_error"] = row.pop("error")
        rows.append(row)
    report(output, rows, pilot)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--output", type=Path, help="Keep measured runs separate from pilot artifacts.")
    parser.add_argument("--reconcile", action="store_true", help="Reconcile saved observations without running Codex.")
    args = parser.parse_args()
    root = args.root.resolve()
    output = args.output.resolve() if args.output else root / "diagnostics/live-tool-rewrite"
    output.mkdir(parents=True, exist_ok=True)
    with (output / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        plan, checkpoint, paths = prepare(root, output)
        if args.reconcile:
            reconcile(output, plan, args.pilot)
            return
        config = json.loads((root / "design.json").read_text())["configuration"]
        blocks = [0] if args.pilot else range(1, BLOCKS + 1)

        def pair(block):
            order = list(LIMITS)
            random.Random(plan["schedule_seed"] + block).shuffle(order)
            return [attempt(output, plan, checkpoint, paths, config, block, i, arm)
                    for i, arm in enumerate(order, 1)]

        with ThreadPoolExecutor(max_workers=2) as pool:
            if args.pilot:
                def smoke(entry):
                    position, arm = entry
                    return attempt(output, plan, checkpoint, paths, config, 0, position, arm)

                rows = list(pool.map(smoke, enumerate(LIMITS, 1)))
            else:
                rows = [row for group in pool.map(pair, blocks) for row in group]
        report(output, rows, args.pilot)


if __name__ == "__main__":
    main()
