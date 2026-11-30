#!/usr/bin/env python3
"""Run the matched 3.a.ii Vitest context-budget and prompt-timing experiment."""

import argparse
from collections import Counter
import fcntl
import hashlib
from itertools import product
import json
from pathlib import Path
import random
import shutil
import subprocess
import sys

import run
from provenance import machine_id
from summarize_vitest_pressure import write_summary

TASK = "deepswe_vitest-duration-sharding"
TASK_DIR = run.SINGLE_TURN / TASK
OUTPUT = run.ROOT / "output-vitest-context-3a2"
IMAGE = "sha256:7ea5066862dcde784cb49ba556e5989a3b48bbc82c99a492987e71a664d18d8b"
REGISTRY = ("public.ecr.aws/d3j8x8q7/swe-bench-202605@"
            "sha256:81a852ae3301cbe35183f00976a6c6a53ba7ebc1282fe0347fcc6a26e12ffdf2")
PROTOCOLS = ("single-turn", "scripted-multi-turn")
WINDOWS = (48000, 24000)
SEED = 224


def sha256(text):
    return hashlib.sha256(text.encode()).hexdigest()


def specification_parts(original):
    # Keep all substantive requirements the same across delivery protocols.
    if original.count('"recordedAt": 1700000000}') != 1:
        raise ValueError("Unexpected original timestamp example.")
    clarified = original.replace('"recordedAt": 1700000000}', '"recordedAt": 1700000000000}')
    clarified = clarified.replace("## Duration History File\n", (
        "## Duration History File\n\n"
        "Store and interpret `recordedAt` in Unix epoch milliseconds, in the same units as `Date.now()`.\n"
    ), 1)
    before_strategies, strategies = clarified.split("## Sharding Strategies", 1)
    strategies, behaviors = strategies.split("## Additional Behaviors", 1)
    return (before_strategies.rstrip(), "## Sharding Strategies" + strategies.rstrip(),
            "## Additional Behaviors" + behaviors.rstrip())


def messages(protocol, parts, environment):
    implement = "\n\nImplement the complete feature in the Linux workspace and validate your changes."
    if protocol == "single-turn":
        return ["\n\n".join(parts) + environment + implement]
    return [
        parts[0] + environment + "\n\nReview the repository and plan. Wait for the remaining requirements before editing.",
        parts[1] + "\n\nUpdate your plan. Wait for the final requirements before editing.",
        parts[2] + implement,
    ]


def schedule(blocks):
    conditions = list(product(PROTOCOLS, WINDOWS))
    for block in range(1, blocks + 1):
        order = conditions[:]
        random.Random(SEED + block).shuffle(order)
        if block == 1:
            # Verify that the scheduled multi-turn protocol works in both arms first.
            smoke = ("scripted-multi-turn", 24000)
            order.remove(smoke)
            order.insert(0, smoke)
        for protocol, window in order:
            parity = block + conditions.index((protocol, window))
            first = "stock" if parity % 2 else "adapt"
            if block == 1 and (protocol, window) == ("scripted-multi-turn", 24000):
                first = "stock"
            for arm in (first, "adapt" if first == "stock" else "stock"):
                yield {"block": block, "protocol": protocol, "context_window": window, "arm": arm}


def slot(output, condition):
    return (output / "attempts" / f"{condition['block']:02}" / condition["protocol"] /
            str(condition["context_window"]) / condition["arm"])


def load(path):
    return json.loads(path.read_text())


def native_turns(path, expected):
    rollouts = sorted((path / "harness" / "codex_home" / "sessions").rglob("rollout-*.jsonl"))
    matches = []
    observed_messages = []
    for rollout in rollouts:
        matched = []
        with rollout.open() as stream:
            for line in stream:
                item = json.loads(line)
                payload = item.get("payload", {})
                if item.get("type") != "response_item" or payload.get("role") != "user":
                    continue
                content = "".join(part.get("text", "") for part in payload.get("content", []))
                for index, message in enumerate(expected):
                    if message.strip() in content:
                        matched.append(index + 1)
                if content and not content.lstrip().startswith("<environment_context>"):
                    observed_messages.append(sha256(content))
        matches.append(matched)
    plan_order = list(range(1, len(expected) + 1))
    return {
        "passed": matches == [plan_order],
        "planned_count": len(expected),
        "observed_message_indexes_by_rollout": matches,
        "observed_user_message_sha256": observed_messages,
    }


def install_trial_hooks(original, parts):
    agent_command = run.agent_command
    record_agent = run.record_agent

    def with_script(attempt, config, task, harness, seed, prompt, delegate):
        if not prompt.startswith(original):
            raise ValueError("Actor prompt does not start with the pinned Vitest specification.")
        plan = messages(config["protocol"], parts, prompt[len(original):])
        run.save(attempt / "prompt-plan.json", {"messages": plan, "sha256": [sha256(text) for text in plan]})
        command = agent_command(attempt, config, task, harness, seed, plan[0], delegate)
        for follow_up in plan[1:]:
            command.extend(("--follow-up", follow_up))
        return command

    def verify_protocol(out, manifest, attempt, row, run_path, details):
        completed = record_agent(out, manifest, attempt, row, run_path, details)
        plan = load(attempt / "prompt-plan.json")
        evidence = native_turns(run_path, plan["messages"])
        row["actor_prompt_sha256"] = plan["sha256"][0]
        row["prompt_messages_sha256"] = plan["sha256"]
        row["protocol_integrity"] = evidence
        continuations = row.get("continuations", 0)
        if completed and (not evidence["passed"] or continuations):
            row.update(status="protocol_error", detail="The native trace did not verify the planned user turns.")
        run.save(attempt / "result.json", row)
        return completed and row["status"] == "agent_complete"

    # The base runner reports a 75-task, single-turn campaign. This campaign's
    # own status and report consume the same checkpointed attempt records.
    run.report = lambda *_args, **_kwargs: None
    run.agent_command = with_script
    run.record_agent = verify_protocol


def status(output, conditions, state, detail=None):
    counts = Counter()
    rows = []
    for condition in conditions:
        file = slot(output, condition) / "result.json"
        row = load(file) if file.is_file() else {"status": "pending"}
        counts[row["status"]] += 1
        rows.append({**condition, "status": row["status"], "reward": row.get("reward")})
    run.save(output / "status.json", {"updated": run.now(), "state": state, "counts": counts,
                                      "detail": detail, "slots": rows})
    return counts


def prepare(output, blocks):
    (output / "controls").mkdir(exist_ok=True)
    config, _ = run.load_experiment(output / "controls")
    config.update(image_overrides={TASK: IMAGE}, max_continuations=0)
    original = (TASK_DIR / "instruction.md").read_text()
    parts = specification_parts(original)
    conditions = list(schedule(blocks))
    design = {
        "goal": "3.a.ii: evaluate how ADAPT transfers to a real software-engineering task",
        "task": TASK,
        "blocks": blocks,
        "context_windows": list(WINDOWS),
        "protocols": list(PROTOCOLS),
        "conditions": conditions,
        "task_order_seed": SEED,
        "configuration": config,
        "image_id": IMAGE,
        "registry_reference": REGISTRY,
        "source_sha256": {**run.source_hashes(), Path(__file__).name: run.digest(Path(__file__))},
        "original_specification_sha256": sha256(original),
        "clarified_specification_sha256": sha256("\n\n".join(parts)),
        "clarification": "recordedAt is Unix epoch milliseconds; updated the conflicting example.",
        "arms": run.ARMS,
        "machine_id": machine_id(),
        "three_checks": [
            "recorded duration is an integer and recordedAt is a recent timestamp",
            "expired entries are excluded from sharding",
            "legacy format (path: number) is auto-migrated with recordedAt=0",
        ],
    }
    if (output / "design.json").exists() and load(output / "design.json") != design:
        raise ValueError("The saved campaign design differs. Use a fresh output for a changed design.")
    run.save(output / "design.json", design)
    return config, conditions, original, parts


def verify_controls(output, config):
    try:
        observed = run.docker("image", "inspect", "--format", "{{.Id}}", IMAGE,
                              stderr=subprocess.DEVNULL)
    except subprocess.CalledProcessError:
        run.docker("pull", "--platform", config["platform"], REGISTRY)
        observed = run.docker("image", "inspect", "--format", "{{.Id}}", REGISTRY)
    if observed != IMAGE:
        raise run.Blocked("The pinned Vitest image is unavailable.")
    if REGISTRY not in json.loads(run.docker("image", "inspect", "--format", "{{json .RepoDigests}}", IMAGE)):
        raise run.Blocked("The Vitest image does not match the published registry digest.")
    controls_path = output / "controls" / "verifier-validation.json"
    if not controls_path.is_file():
        patch = run.ROOT.parent / "patches" / f"{TASK}.patch"
        if run.digest(patch) != "c68cb8d4cee97c4c4a48f28fae04c42d1dece9ff8da3d470bfc5f1342a26d911":
            raise run.Blocked("The known-good Vitest control patch does not match its recorded hash.")
        if run.validate_verifier(output / "controls", config, {}, TASK, patch):
            raise run.Blocked("Vitest verifier controls did not score 0 and 1.")
    row = load(controls_path)
    tests = {str(path.relative_to(TASK_DIR)): run.digest(path)
             for path in (TASK_DIR / "tests").rglob("*") if path.is_file()}
    if not (row["passed"] and row["image_id"] == IMAGE and row["tests_sha256"] == tests
            and row["source_sha256"] == run.source_hashes()
            and row["controls"]["untouched"]["reward"] == 0
            and row["controls"]["known-good"]["reward"] == 1
            and row["configuration"]["platform"] == config["platform"]):
        raise run.Blocked("The fresh Vitest verifier controls do not match the campaign.")


def archive_attempt(output, attempt):
    root = output / "interrupted" / attempt.relative_to(output / "attempts")
    root.mkdir(parents=True, exist_ok=True)
    destination = root / f"{len(list(root.iterdir())) + 1:02}"
    shutil.move(attempt, destination)
    manifest = load(destination / "result.json")
    if manifest.get("run_path"):
        run_dir = Path(manifest["run_path"]).relative_to(attempt.relative_to(output))
        manifest["run_path"] = str((destination / run_dir).relative_to(output))
    manifest["artifact_path"] = str(destination.relative_to(output))
    run.save(destination / "result.json", manifest)


def attempt_slot(output, condition, config, recovery=False):
    attempt = slot(output, condition)
    config = dict(config, protocol=condition["protocol"], context_window=condition["context_window"])
    manifest = {"configuration": config}
    previous = attempt / "result.json"
    row = load(previous) if previous.is_file() else {}
    if row.get("status") == "scored":
        return row
    retry_grade = row.get("patch_sha256") and row.get("agent_exit") == "completed"
    if row and not retry_grade:
        if not recovery or row["status"] not in {"quota", "interrupted", "running"}:
            return row
        archive_attempt(output, attempt)
        row = {}
    if not row:
        attempt.mkdir(parents=True)
        row = {**condition, "task": TASK, "family": "DeepSWE", "attempt": attempt.name,
               "started": run.now(), "status": "running", "machine_id": machine_id(),
               "artifact_path": str(attempt.relative_to(output))}
        run.save(previous, row)
    try:
        if retry_grade:
            patch = attempt / "implementation.patch"
            if run.digest(patch) != row["patch_sha256"]:
                raise ValueError("Frozen candidate hash changed.")
            reward, code = run.verify_candidate(TASK, TASK_DIR, IMAGE, row["repository_path"], patch, config, attempt)
            row.update(status="scored", reward=reward, verifier_exit_code=code)
        else:
            run.trial(output, manifest, config, TASK, condition["arm"], attempt, row)
    except run.QuotaReached as exc:
        row.update(status="quota", detail=str(exc))
    except (run.Blocked, OSError, ValueError, subprocess.SubprocessError) as exc:
        row.update(status="unscored", detail=str(exc))
    except KeyboardInterrupt:
        row.update(status="interrupted", detail="Experiment stopped during this slot.")
        raise
    finally:
        logs = sorted(attempt.glob("grading*/verifier.log"), key=lambda p: p.stat().st_mtime_ns)
        if logs:
            row["verifier_log_path"] = str(logs[-1].relative_to(output))
        row["updated"] = run.now()
        run.save(previous, row)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--blocks", type=int, choices=(4, 5), default=5)
    parser.add_argument("--limit", type=int, help="Stop after this many newly attempted slots")
    parser.add_argument("--resume", action="store_true", help="Reattempt quota-interrupted actors")
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    with (output / ".campaign.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        config, conditions, original, parts = prepare(output, args.blocks)
        verify_controls(output, config)
        install_trial_hooks(original, parts)
        status(output, conditions, "running")
        write_summary(output, expected_blocks=args.blocks)
        new_trials = 0
        for condition in conditions:
            file = slot(output, condition) / "result.json"
            if file.exists() and load(file)["status"] == "scored":
                continue
            if args.limit is not None and new_trials >= args.limit:
                status(output, conditions, "paused")
                return 0
            print(f"Block {condition['block']} {condition['protocol']} "
                  f"{condition['context_window']} {condition['arm']}", flush=True)
            row = attempt_slot(output, condition, config, recovery=args.resume)
            new_trials += 1
            write_summary(output, expected_blocks=args.blocks)
            print(f"Saved {row['status']} (reward={row.get('reward')})", flush=True)
            if row["status"] == "quota":
                status(output, conditions, "quota", row.get("detail"))
                return 75
            status(output, conditions, "running")
            if row["status"] == "protocol_error" and condition["block"] == 1:
                status(output, conditions, "protocol-error", row["detail"])
                return 2
        write_summary(output, expected_blocks=args.blocks)
        counts = status(output, conditions, "finished")
        if counts["scored"] != len(conditions):
            status(output, conditions, "finished-with-unscored-slots")
        return 0


if __name__ == "__main__":
    sys.exit(main())
