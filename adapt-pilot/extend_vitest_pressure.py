#!/usr/bin/env python3
"""Extend the frozen five-block Vitest experiment to ten blocks on the same host."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import fcntl
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from threading import Event, Lock

import run
import run_vitest_pressure as campaign
from summarize_vitest_pressure import write_summary


ORIGINAL_BLOCKS = 5
TOTAL_BLOCKS = 10
OUTPUT = campaign.OUTPUT.with_name("output-vitest-context-3a2-ten-blocks")


def initialize_output(origin, output):
    if output.exists():
        return
    design = campaign.load(origin / "design.json")
    status = campaign.load(origin / "status.json")
    if design["blocks"] != ORIGINAL_BLOCKS or status["counts"] != {"scored": 40}:
        raise run.Blocked("Finish all 40 original Vitest trials before extending the campaign.")
    for condition in design["conditions"]:
        attempt = campaign.slot(origin, condition)
        row = campaign.load(attempt / "result.json")
        if (row["status"] != "scored" or not row["effective_settings"]["passed"]
                or row["protocol_integrity"]["observed_user_message_sha256"] != row["prompt_messages_sha256"]
                or run.digest(attempt / "implementation.patch") != row["patch_sha256"]):
            raise run.Blocked(f"The original trial failed validation: {attempt.relative_to(origin)}")
    with TemporaryDirectory(prefix=".vitest-extension-", dir=output.parent) as temporary:
        staged = Path(temporary) / "campaign"
        staged.mkdir()
        for directory in ("controls", "attempts", "interrupted"):
            if (origin / directory).is_dir():
                shutil.copytree(origin / directory, staged / directory, symlinks=True,
                                ignore=shutil.ignore_patterns("auth.json", "credentials.json"))
        for name in ("recovery-plan.json", "manual-case-review.md", *[p.name for p in origin.glob("block*-worker.json")]):
            if (origin / name).is_file():
                shutil.copy2(origin / name, staged / name)
        frozen = staged / "first-five"
        frozen.mkdir()
        for name in ("design.json", "status.json", "summary.md", "summary.json"):
            shutil.copy2(origin / name, frozen / name)
        staged.rename(output)


def prepare(output, jobs):
    config, conditions, original, parts = campaign.prepare(output, TOTAL_BLOCKS)
    frozen_path = output / "first-five/design.json"
    frozen = campaign.load(frozen_path)
    extension = campaign.load(output / "design.json")
    initial = [condition for condition in conditions if condition["block"] <= ORIGINAL_BLOCKS]
    if {**extension, "blocks": ORIGINAL_BLOCKS, "conditions": initial} != frozen:
        raise run.Blocked("The proposed extension differs from the original settings, sources, or schedule.")
    waiting = conditions[len(initial):]
    plan = {
        "first_blocks": ORIGINAL_BLOCKS,
        "added_blocks": TOTAL_BLOCKS - ORIGINAL_BLOCKS,
        "worker_count": jobs,
        "original_design_sha256": run.digest(frozen_path),
        "original_results_sha256": run.digest(output / "first-five/summary.json"),
        "controller_sha256": run.digest(Path(__file__)),
        "conditions": waiting,
    }
    plan_file = output / "extension-plan.json"
    if plan_file.exists() and campaign.load(plan_file) != plan:
        raise run.Blocked("Use the same controller and worker count when resuming this extension.")
    run.save(plan_file, plan)
    return config, conditions, waiting, original, parts


def run_extension(output, jobs):
    config, conditions, waiting, original, parts = prepare(output, jobs)
    campaign.verify_controls(output, config)
    campaign.install_trial_hooks(original, parts)
    stop = Event()
    report_lock = Lock()

    def refresh(state, audit=False):
        with report_lock:
            counts = campaign.status(output, conditions, state)
            write_summary(output, expected_blocks=TOTAL_BLOCKS, include_request_audit=audit)
            return counts

    def run_pair(pair):
        for condition in pair:
            if stop.is_set():
                return
            result = campaign.slot(output, condition) / "result.json"
            if result.is_file() and campaign.load(result)["status"] == "scored":
                continue
            description = (f"Block {condition['block']} {condition['protocol']} "
                           f"{condition['context_window']} {condition['arm']}")
            print(f"Starting {description}", flush=True)
            try:
                row = campaign.attempt_slot(output, condition, config, recovery=True)
            except BaseException:
                stop.set()
                raise
            if row["status"] in {"quota", "protocol_error"}:
                stop.set()
            counts = refresh("running")
            print(f"Saved {description}: {row['status']} ({row.get('reward')}) "
                  f"— {counts['scored']}/{len(conditions)} scored", flush=True)

    refresh("running")
    pairs = zip(waiting[::2], waiting[1::2], strict=True)
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = [pool.submit(run_pair, pair) for pair in pairs]
        for future in as_completed(futures):
            future.result()

    counts = campaign.status(output, conditions, "finishing")
    if counts["quota"]:
        refresh("quota", audit=True)
        return 75
    if counts["protocol_error"]:
        refresh("protocol-error", audit=True)
        return 2
    all_scored = counts["scored"] == len(conditions)
    refresh("finished" if all_scored else "finished-with-unscored-slots", audit=True)
    return 0 if all_scored else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--origin", type=Path, default=campaign.OUTPUT)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--jobs", type=int, choices=(1, 2), default=2)
    args = parser.parse_args()
    origin, output = args.origin.resolve(), args.output.resolve()
    if origin == output or output.is_relative_to(origin) or origin.is_relative_to(output):
        parser.error("Use separate directories for the original and expanded results.")
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        with (output.parent / f".{output.name}.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            initialize_output(origin, output)
            return run_extension(output, args.jobs)
    except (run.Blocked, OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    sys.exit(main())
