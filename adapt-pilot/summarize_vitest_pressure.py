#!/usr/bin/env python3
"""Summarize a Vitest context-pressure campaign from its saved results."""

import argparse
from collections import Counter
import json
from math import comb
from pathlib import Path
import re
from statistics import median
from tempfile import NamedTemporaryFile


PROTOCOLS = ("single-turn", "scripted-multi-turn")
ARMS = ("stock", "adapt")
ASSERTIONS = {
    "timestamp_recency": "recorded duration is an integer and recordedAt is a recent timestamp",
    "ttl_expiry": "expired entries are excluded from sharding",
    "legacy_migration": "legacy format (path: number) is auto-migrated with recordedAt=0",
}
MARKERS = {"✓": "passed", "✔": "passed", "×": "failed", "✗": "failed", "FAIL": "failed",
           "↓": "skipped"}
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
TEST_SUMMARY = re.compile(r"^Tests\s+(.+?)\s+\((\d+)\)$")
TEST_COUNT = re.compile(r"(\d+)\s+(passed|failed|skipped|todo)\b")
MATCH_FIELDS = ("task", "machine_id", "image_id", "upstream_base", "actor_prompt_sha256",
                "prompt_messages_sha256")
ENDPOINTS = ("timestamp_recency", "canonical_reward")
REPLACEMENT_WORDING = "Unix epoch milliseconds"


def inside(output, value):
    if not isinstance(value, (str, Path)) or not value:
        return None
    path = (output / value).resolve()
    return path if path.is_relative_to(output) else None


def read_verifier(path):
    evidence = {key: set() for key in ASSERTIONS}
    counts = {}
    phase = None
    if path is not None and path.is_file():
        with path.open(encoding="utf-8", errors="replace") as stream:
            for raw_line in stream:
                line = ANSI.sub("", raw_line).strip()
                if line.startswith("[verifier] --- Step 3: Running baseline tests"):
                    phase = "baseline"
                elif line.startswith("[verifier] --- Step 4: Running new tests"):
                    phase = "feature"
                if summary := TEST_SUMMARY.match(line):
                    if phase:
                        outcomes = {name: int(value) for value, name in TEST_COUNT.findall(summary[1])}
                        counts[phase] = {"total": int(summary[2]), **outcomes}
                marker, _, description = line.partition(" ")
                if marker in MARKERS and "shard-balance.test.ts" in description:
                    test_name = description.rpartition(" > ")[2]
                    for key, title in ASSERTIONS.items():
                        if re.fullmatch(re.escape(title) + r"(?:\s+\d+(?:\.\d+)?m?s)?", test_name):
                            evidence[key].add(MARKERS[marker])
    assertions = {}
    for key, observations in evidence.items():
        if len(observations) == 1:
            assertions[key] = next(iter(observations))
        else:
            assertions[key] = "conflicting" if observations else "missing"
    return assertions, counts


def native_metrics(output, record, result_path):
    paths = set()
    missing_paths = 0
    for item in record.get("native_rollouts") or []:
        path = inside(output, item)
        if path is not None and path.is_file():
            paths.add(path)
        else:
            missing_paths += 1
    if run_directory := inside(output, record.get("run_path")):
        sessions = run_directory / "harness/codex_home/sessions"
        paths.update(path.resolve() for path in sessions.rglob("rollout-*.jsonl") if not path.is_symlink())
    filtered = result_path.parent / "session-events.jsonl"
    if not paths and filtered.is_file():
        paths.add(filtered.resolve())
    paths = {path for path in paths if path.is_relative_to(output)}
    rollout_compactions = 0
    fallback_markers = 0
    inspectable_replacements = 0
    replacements_with_wording = 0
    event_count = 0
    malformed = 0
    peaks = {}
    windows = set()
    for path in sorted(paths):
        compacted = 0
        markers = 0
        with path.open(encoding="utf-8", errors="replace") as stream:
            for line in stream:
                try:
                    event = json.loads(line)
                except ValueError:
                    malformed += 1
                    continue
                event = event.get("event", event)
                payload = event.get("payload") or {}
                event_count += 1
                if event.get("type") == "compacted":
                    compacted += 1
                    replacement = payload.get("replacement_history")
                    if isinstance(replacement, list):
                        inspectable_replacements += 1
                        replacements_with_wording += REPLACEMENT_WORDING in json.dumps(replacement, ensure_ascii=False)
                markers += payload.get("type") == "context_compacted"
                if payload.get("type") != "token_count" or not payload.get("info"):
                    continue
                info = payload["info"]
                if isinstance(window := info.get("model_context_window"), int):
                    windows.add(window)
                usage = info.get("last_token_usage") or {}
                for name in ("input_tokens", "total_tokens"):
                    if isinstance(value := usage.get(name), int):
                        peaks[name] = max(value, peaks.get(name, 0))
        rollout_compactions += compacted
        if not compacted:
            fallback_markers += markers
    status = "missing"
    if event_count:
        status = "partial" if malformed or missing_paths else "observed"
    return {
        "status": status,
        "rollouts": [str(path.relative_to(output)) for path in sorted(paths)],
        "events_read": event_count,
        "malformed_events": malformed,
        "missing_rollout_paths": missing_paths,
        "observed_compactions": (rollout_compactions + fallback_markers) if event_count else None,
        "native_compacted_events": rollout_compactions if event_count else None,
        "fallback_markers": fallback_markers if event_count else None,
        "inspectable_replacement_histories": inspectable_replacements if event_count else None,
        "replacement_histories_with_timestamp_wording": replacements_with_wording if event_count else None,
        "peak_request_input_tokens": peaks.get("input_tokens"),
        "peak_request_total_tokens": peaks.get("total_tokens"),
        "reported_context_windows": sorted(windows),
    }


def load_trials(output, blocks, budgets):
    trials = {}
    warnings = []
    for path in sorted((output / "attempts").glob("*/*/*/*/result.json")):
        name = str(path.relative_to(output))
        record = json.loads(path.read_text(encoding="utf-8"))
        block, protocol, budget, arm = (record[key] for key in ("block", "protocol", "context_window", "arm"))
        if type(block) is not int or block not in blocks or protocol not in PROTOCOLS or arm not in ARMS:
            raise ValueError(f"Unexpected trial design in {name}")
        if type(budget) is not int or budget <= 0 or (budgets and budget not in budgets):
            raise ValueError(f"Unexpected context window in {name}")
        key = (block, protocol, budget, arm)
        if key in trials:
            raise ValueError(f"Duplicate result for block {block}, {protocol}, {budget}, {arm}")
        status = record["status"]
        reward = record.get("reward") if status == "scored" else None
        if status == "scored" and (type(reward) not in (int, float) or reward not in (0, 1)):
            warnings.append(f"Scored trial lacks a binary canonical reward in {name}.")
            reward = None
        verifier = record.get("verifier") or {}
        explicit_log = record.get("verifier_log_path")
        if explicit_log is None and isinstance(verifier, dict):
            explicit_log = verifier.get("log_path")
        log_path = inside(output, explicit_log or path.parent / "grading/verifier.log")
        assertions, counts = read_verifier(log_path)
        if status != "scored":
            assertions = dict.fromkeys(ASSERTIONS, "unscored")
        settings = record.get("agent_settings") or {}
        trials[key] = {
            "block": block,
            "protocol": protocol,
            "context_window": budget,
            "arm": arm,
            "status": status,
            "canonical_reward": reward,
            "assertions": assertions,
            "verifier_counts": counts,
            "verifier_exit_code": record.get("verifier_exit_code"),
            "patch_sha256": record.get("patch_sha256"),
            "agent_exit": record.get("agent_exit"),
            "effective_settings": record.get("effective_settings"),
            "protocol_integrity": record.get("protocol_integrity"),
            "recorded_user_turns": record.get("recorded_user_turns"),
            "result_path": name,
            "execution_worker": record.get("execution_worker"),
            "verifier_log": str(log_path.relative_to(output)) if log_path and log_path.is_file() else None,
            "native_trace": native_metrics(output, record, path),
            "matching": {
                **{name: record.get(name) for name in MATCH_FIELDS},
                **{name: record.get(name) or settings.get(name)
                   for name in ("model", "reasoning_effort", "codex_version")},
            },
        }
    return trials, warnings


def arm_summary(rows, expected):
    canonical = [row["canonical_reward"] for row in rows if row["canonical_reward"] is not None]
    traces = [row["native_trace"] for row in rows]
    input_peaks = [trace["peak_request_input_tokens"] for trace in traces
                   if trace["peak_request_input_tokens"] is not None]
    compactions = [trace["observed_compactions"] for trace in traces if trace["observed_compactions"] is not None]
    return {
        "expected": expected,
        "records": len(rows),
        "unrecorded": expected - len(rows),
        "statuses": dict(Counter(row["status"] for row in rows)),
        "canonical": {"passed": sum(value == 1 for value in canonical), "scored": len(canonical)},
        "assertions": {key: dict(Counter(row["assertions"][key] for row in rows)) for key in ASSERTIONS},
        "native_trace": {
            "observed": sum(trace["status"] == "observed" for trace in traces),
            "partial": sum(trace["status"] == "partial" for trace in traces),
            "compacted_trials": sum(value > 0 for value in compactions),
            "compactions": sum(compactions) if compactions else None,
            "median_compactions": median(compactions) if compactions else None,
            "native_compacted_events": sum(trace["native_compacted_events"] or 0 for trace in traces),
            "inspectable_replacement_histories": sum(trace["inspectable_replacement_histories"] or 0 for trace in traces),
            "replacement_histories_with_timestamp_wording": sum(
                trace["replacement_histories_with_timestamp_wording"] or 0 for trace in traces
            ),
            "trials_with_input_peaks": len(input_peaks),
            "med_peak_request_input_tokens": median(input_peaks) if input_peaks else None,
            "max_peak_request_input_tokens": max(input_peaks) if input_peaks else None,
        },
    }


def binomial_cdf(k, n, probability):
    return sum(comb(n, x) * probability ** x * (1 - probability) ** (n - x)
               for x in range(k + 1))


def invert_binomial_cdf(k, n, target):
    lower, upper = 0.0, 1.0
    for _ in range(55):
        midpoint = (lower + upper) / 2
        if binomial_cdf(k, n, midpoint) > target:
            lower = midpoint
        else:
            upper = midpoint
    return (lower + upper) / 2


def binomial_interval(k, n, tail):
    """Clopper-Pearson interval from the two binomial tails."""
    lower = invert_binomial_cdf(k - 1, n, 1 - tail) if k else 0.0
    upper = invert_binomial_cdf(k, n, tail) if k < n else 1.0
    return lower, upper


def paired_effect(deltas):
    n = len(deltas)
    if not n:
        return {"matched_blocks": 0, "estimate": None, "ci95": None, "exact_sign_p": None}
    wins = deltas.count(1)
    losses = deltas.count(-1)
    ties = n - wins - losses
    # Simultaneous 97.5% marginal bounds on win and loss probabilities give
    # at least 95% joint coverage by Bonferroni. Subtract the endpoint bounds.
    win_lower, win_upper = binomial_interval(wins, n, 0.0125)
    loss_lower, loss_upper = binomial_interval(losses, n, 0.0125)
    return {
        "matched_blocks": n,
        "wins": wins,
        "ties": ties,
        "losses": losses,
        "estimate": (wins - losses) / n,
        "ci95": [win_lower - loss_upper, win_upper - loss_lower],
        "exact_sign_p": min(1.0, 2 * binomial_cdf(min(wins, losses), wins + losses, 0.5)),
    }


def bootstrap_mean(deltas, pairs_per_block=1):
    """Enumerate the empirical distribution of the mean by counting equal sums."""
    blocks = len(deltas)
    denominator = blocks * pairs_per_block
    estimate = sum(deltas) / denominator if blocks else None
    if blocks < 2:
        return {"matched_blocks": blocks, "estimate": estimate, "ci95": None, "resamples": 0}
    possible_draws = Counter(deltas)
    totals = Counter({0: 1})
    for _ in range(blocks):
        next_totals = Counter()
        for total, orders in totals.items():
            for delta, occurrences in possible_draws.items():
                next_totals[total + delta] += orders * occurrences
        totals = next_totals

    resamples = sum(totals.values())
    # Nearest ranks at 2.5% and 97.5%, using integer arithmetic.
    ranks = ((resamples + 39) // 40, (39 * resamples + 39) // 40)
    limits = []
    seen = 0
    for total, orders in sorted(totals.items()):
        seen += orders
        while len(limits) < len(ranks) and seen >= ranks[len(limits)]:
            limits.append(total / denominator)
    return {"matched_blocks": blocks, "estimate": estimate, "ci95": limits, "resamples": resamples}


def arm_comparisons(contrasts):
    return [comparison for comparison in contrasts
            if comparison["left"][2] == "stock" and comparison["right"][2] == "adapt"]


def bootstrap_arm_comparisons(contrasts):
    comparisons = arm_comparisons(contrasts)
    by_condition = []
    block_pairs = Counter()
    block_deltas = Counter()
    for comparison in comparisons:
        result = comparison["outcomes"]["canonical_reward"]
        deltas = []
        for pair in result["pairs"]:
            block = pair["block"]
            delta = int(pair["right"] - pair["left"])
            deltas.append(delta)
            block_pairs[block] += 1
            block_deltas[block] += delta
        by_condition.append({"label": comparison["label"], "exact_ci95": result["ci95"],
                             **bootstrap_mean(deltas)})

    # Keep all conditions together when resampling a complete block.
    complete_blocks = sorted(block for block, count in block_pairs.items() if count == len(comparisons))
    overall = {**bootstrap_mean([block_deltas[block] for block in complete_blocks], len(comparisons)),
               "blocks": complete_blocks, "pairs_per_block": len(comparisons)}
    return {"endpoint": "canonical_reward", "by_condition": by_condition, "overall": overall}


def replication_cohorts(contrasts, first_blocks):
    rows = []
    for comparison in arm_comparisons(contrasts):
        pairs = comparison["outcomes"]["canonical_reward"]["pairs"]
        cohorts = {}
        for name, cohort in (("original", [pair for pair in pairs if pair["block"] <= first_blocks]),
                             ("extension", [pair for pair in pairs if pair["block"] > first_blocks])):
            deltas = [int(pair["right"] - pair["left"]) for pair in cohort]
            cohorts[name] = {
                "stock_passes": int(sum(pair["left"] for pair in cohort)),
                "adapt_passes": int(sum(pair["right"] for pair in cohort)),
                **paired_effect(deltas),
            }
        rows.append({"label": comparison["label"], **cohorts})
    return rows


def endpoint(row, name):
    if name == "canonical_reward":
        return row[name]
    return {"passed": 1, "failed": 0}.get(row["assertions"][name])


def matched_blocks(trials, blocks, conditions, outcome, ignored_fields=()):
    matched = []
    omitted = {}
    for block in blocks:
        rows = [trials.get((block, *condition)) for condition in conditions]
        if any(row is None for row in rows):
            omitted[block] = "missing trial"
            continue
        mismatches = []
        for name in rows[0]["matching"]:
            if name in ignored_fields:
                continue
            values = [row["matching"][name] for row in rows if row["matching"][name] is not None]
            if values and any(value != values[0] for value in values[1:]):
                mismatches.append(name)
        if mismatches:
            omitted[block] = "different " + ", ".join(mismatches)
            continue
        values = [endpoint(row, outcome) for row in rows]
        if any(value is None for value in values):
            omitted[block] = "unavailable endpoint"
            continue
        matched.append((block, values))
    return matched, omitted


def contrast(trials, blocks, left, right, label):
    results = {}
    # Prompt packaging and delivery are the manipulated factors across protocols.
    ignored_fields = ("actor_prompt_sha256", "prompt_messages_sha256") if left[0] != right[0] else ()
    for outcome in ENDPOINTS:
        blocks_and_values, omitted = matched_blocks(trials, blocks, (left, right), outcome, ignored_fields)
        matched = [{"block": block, "left": before, "right": after}
                   for block, (before, after) in blocks_and_values]
        results[outcome] = {**paired_effect([row["right"] - row["left"] for row in matched]),
                            "pairs": matched, "excluded_blocks": omitted}
    return {"label": label, "left": left, "right": right, "outcomes": results}


def budget_interaction(trials, blocks, protocol, low, high):
    conditions = [(protocol, budget, arm) for budget in (low, high) for arm in ARMS]
    results = {}
    for outcome in ENDPOINTS:
        matched, omitted = matched_blocks(trials, blocks, conditions, outcome)
        details = []
        for block, (low_stock, low_adapt, high_stock, high_adapt) in matched:
            low_gap = low_adapt - low_stock
            high_gap = high_adapt - high_stock
            details.append({"block": block, "low_gap": low_gap, "high_gap": high_gap, "change": low_gap - high_gap})
        results[outcome] = {
            "matched_blocks": len(details),
            "estimate": sum(row["change"] for row in details) / len(details) if details else None,
            "blocks": details,
            "excluded_blocks": omitted,
        }
    return {"protocol": protocol, "low_window": low, "high_window": high, "outcomes": results}


def summarize(output, expected_blocks, budgets):
    blocks = range(1, expected_blocks + 1)
    trials, warnings = load_trials(output, blocks, budgets)
    budgets = sorted(budgets or {key[2] for key in trials})
    if len(budgets) > 2:
        raise ValueError("This design expects two context windows")
    cells = []
    contrasts = []
    interactions = []
    for protocol in PROTOCOLS:
        for budget in budgets:
            for arm in ARMS:
                rows = [trials[(block, protocol, budget, arm)] for block in blocks
                        if (block, protocol, budget, arm) in trials]
                cells.append({"protocol": protocol, "context_window": budget, "arm": arm,
                              **arm_summary(rows, expected_blocks)})
            contrasts.append(contrast(trials, blocks, (protocol, budget, "stock"), (protocol, budget, "adapt"),
                                      f"{protocol}, {budget:,}: ADAPT minus stock"))
        if len(budgets) == 2:
            low, high = budgets
            for arm in ARMS:
                contrasts.append(contrast(trials, blocks, (protocol, low, arm), (protocol, high, arm),
                                          f"{protocol}, {arm}: {high:,} minus {low:,}"))
            interactions.append(budget_interaction(trials, blocks, protocol, low, high))
    single_turn, multi_turn = PROTOCOLS
    for budget in budgets:
        for arm in ARMS:
            contrasts.append(contrast(trials, blocks, (single_turn, budget, arm), (multi_turn, budget, arm),
                                      f"{budget:,}, {arm}: scripted multi-turn minus single-turn"))
    return {
        "format": "vitest-context-pressure-summary-v1",
        "design": {"blocks": expected_blocks, "context_windows": budgets, "protocols": PROTOCOLS, "arms": ARMS},
        "expected_trials": expected_blocks * len(PROTOCOLS) * len(ARMS) * 2,
        "recorded_trials": len(trials),
        "scored_trials": sum(row["canonical_reward"] is not None for row in trials.values()),
        "assertion_titles": ASSERTIONS,
        "replacement_history_wording": REPLACEMENT_WORDING,
        "interval_method": "Conservative 95% paired difference interval from two 97.5% Clopper-Pearson bounds",
        "cells": cells,
        "contrasts": contrasts,
        "paired_bootstrap": bootstrap_arm_comparisons(contrasts),
        "budget_interactions": interactions,
        "trials": [row for _, row in sorted(trials.items())],
        "warnings": warnings,
    }


def assertion_cell(counts):
    passed = counts.get("passed", 0)
    observed = passed + counts.get("failed", 0)
    other = [f"{count} {state}" for state, count in sorted(counts.items()) if state not in {"passed", "failed"}]
    return f"{passed}/{observed}" + (f" ({', '.join(other)})" if other else "")


def number(value):
    return "—" if value is None else f"{value:,}"


def percentage_interval(bounds):
    if bounds is None:
        return "—"
    lower, upper = bounds
    return f"[{100 * lower:+.0f}, {100 * upper:+.0f}] pp"


def read_request_archive(path):
    from review_evidence import open_requests

    with open_requests(path) as archive:
        requests = []
        for member in archive:
            if not member.isfile() or not member.name.endswith(".json"):
                continue
            record = json.load(archive.extractfile(member))
            body = record.get("request") or {}
            items = body.get("input")
            user_wording = isinstance(items, list) and any(
                isinstance(item, dict) and item.get("role") == "user"
                and REPLACEMENT_WORDING in json.dumps(item.get("content"), ensure_ascii=False)
                for item in items
            )
            requests.append((member.name, record.get("kind"), record.get("status"), user_wording))
    counts = dict.fromkeys(("successful_compactions", "with_next_request", "next_request_with_user_wording"), 0)
    next_request = None
    for _, kind, status, user_wording in reversed(sorted(requests)):
        if kind == "request":
            next_request = user_wording
        elif kind == "compaction" and isinstance(status, int) and 200 <= status < 300:
            counts["successful_compactions"] += 1
            if next_request is not None:
                counts["with_next_request"] += 1
                counts["next_request_with_user_wording"] += next_request
    return len(requests), counts


def audit_requests(output, trials):
    rows = []
    for trial in trials:
        if trial["status"] != "scored":
            continue
        result = output / trial["result_path"]
        run = inside(output, json.loads(result.read_text()).get("run_path"))
        archive = run / "requests/bodies.tar.zst" if run else None
        count, audit = read_request_archive(archive) if archive and archive.is_file() else (0, {})
        rows.append({key: trial[key] for key in ("block", "protocol", "context_window", "arm")} | {
            "archive": str(archive.relative_to(output)) if archive and archive.is_file() else None,
            "request_records": count,
            **audit,
        })
    return rows


def markdown(summary):
    lines = [
        "# Vitest context-pressure experiment",
        "",
        f"{summary['recorded_trials']}/{summary['expected_trials']} trial records, "
        f"{summary['scored_trials']} with canonical scores.",
        "",
    ]
    design = summary.get("campaign") or {}
    settings = design.get("configuration") or {}
    controls = summary.get("verifier_controls") or {}
    if settings:
        lines.extend([
            f"{summary['design']['blocks']} planned blocks on `{design['task']}`. Stock Codex and ADAPT use "
            f"`{settings['model']}` at {settings['reasoning_effort']} effort, Codex `{settings['codex_version']}`, "
            f"a {settings['tool_output_limit']:,}-token tool cap, and a {settings['trial_wall_clock_s'] // 60}-minute coding budget.",
            "",
            "One prompt delivers the full specification. The three-turn protocol stages the same requirements and asks "
            "the agent to plan before editing. Both conditions use the same clarification about timestamp units.",
            "",
        ])
    if controls.get("passed"):
        lines.extend(["The untouched control failed the upstream verifier and the known-good patch passed it.", ""])
    if recovery := summary.get("recovery_plan"):
        initial = recovery["initial_status"]["counts"]
        lines.extend([
            f"The first pass of the original campaign yielded {initial.get('scored', 0)} scores. "
            f"The recovery pass retried {len(recovery['slots'])} unscored slots and preserved their original artifacts. "
            "The tables use the latest verdict for each planned slot.",
            "",
        ])
    if replication := summary.get("replication"):
        plan = replication["plan"]
        lines.extend([
            f"The first {plan['first_blocks']} blocks were frozen before scheduling {plan['added_blocks']} additional "
            f"blocks. The extension uses up to {plan['worker_count']} parallel pairs on the original host, with arms "
            "sequential within each pair. The combined estimates include both batches.",
            "",
        ])
    if any(trial["execution_worker"] for trial in summary["trials"]):
        lines.extend([
            "Some pairs ran concurrently on the same host. The arms within each pair were scheduled sequentially.",
            "",
        ])
    lines.extend([
        f"The primary verifier assertion is `{ASSERTIONS['timestamp_recency']}`.",
        "",
        "## Results by condition",
        "",
        "| Protocol | Window | Arm | Records | Canonical passes | Timestamp | TTL | Legacy | "
        "Native traces | Median compactions | Wording in replacement history | Peak request input, median / max |",
        "| --- | ---: | --- | ---: | ---: | --- | --- | --- | --- | ---: | ---: | ---: |",
    ])
    for cell in summary["cells"]:
        canonical = cell["canonical"]
        checks = " | ".join(assertion_cell(cell["assertions"][key]) for key in ASSERTIONS)
        trace = cell["native_trace"]
        inspected = trace["inspectable_replacement_histories"]
        total = trace["native_compacted_events"]
        wording = f"{trace['replacement_histories_with_timestamp_wording']}/{inspected} ({total} native)" if total else "—"
        lines.append(f"| {cell['protocol']} | {cell['context_window']:,} | {cell['arm']} | "
                     f"{cell['records']}/{cell['expected']} | {canonical['passed']}/{canonical['scored']} | {checks} | "
                     f"{trace['observed']} observed, {trace['partial']} partial | {number(trace['median_compactions'])} | {wording} | "
                     f"{number(trace['med_peak_request_input_tokens'])} / {number(trace['max_peak_request_input_tokens'])} |")
    if len(summary["design"]["context_windows"]) < 2:
        lines.extend(["", "Some planned windows are absent. Supply both `--context-window` values to show empty cells."])
    lines.extend([
        "",
        "Assertion denominators count explicit pass or fail verdicts. Build and worker failures can prevent the "
        "individual assertions from running. Those trials can still receive a canonical reward of zero.",
        "Peak input is native per-request input, including cached input when reported. A missing trace has an unknown "
        "compaction count.",
        f"Replacement-history counts show the exact phrase `{REPLACEMENT_WORDING}` in inspectable recorded histories. "
        "They measure presence in the native trace. Model request contents and use of the wording are unverified by this measure.",
    ])
    if "request_audit" in summary:
        lines.extend(["", "## Recorded requests after compaction", ""])
        for arm in ARMS:
            rows = [row for row in summary["request_audit"] if row["arm"] == arm and row["request_records"]]
            if rows:
                next_requests = sum(row["with_next_request"] for row in rows)
                wording = sum(row["next_request_with_user_wording"] for row in rows)
                total = sum(row["successful_compactions"] for row in rows)
                lines.append(f"- {arm}: {wording}/{next_requests} next recorded inference request bodies "
                             f"contained the wording in a user message ({total} successful compactions across {len(rows)} scored trials).")
            else:
                lines.append(f"- {arm}: No populated request-body archive was available for scored trials.")
        lines.extend(["", "The audit reads header-free fields from the recorded request bodies and reports only counts. "
                      "It establishes wording presence in the capture. Model use of that wording remains unverified."])
    lines.extend([
        "",
        "## Matched block comparisons",
        "",
        "The effect is the paired percentage-point change. The 95% intervals are conservative exact intervals "
        "under independent-block sampling and use observed right-win and left-win counts. Small samples give wide "
        "intervals. The two-sided sign tests in JSON are exploratory and unadjusted.",
        "Different prompt hashes are expected in the single-turn versus scripted multi-turn comparison.",
        "",
        "| Contrast | Endpoint | Matched blocks | Right wins / ties / left wins | Effect | 95% interval |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ])
    for comparison in summary["contrasts"]:
        for outcome, effect in comparison["outcomes"].items():
            n = effect["matched_blocks"]
            values = "— | — | —"
            if n:
                values = (f"{effect['wins']} / {effect['ties']} / {effect['losses']} | "
                          f"{100 * effect['estimate']:+.0f} pp | {percentage_interval(effect['ci95'])}")
            lines.append(f"| {comparison['label']} | {outcome.replace('_', ' ')} | {n} | {values} |")
    bootstrap = summary["paired_bootstrap"]
    if bootstrap["by_condition"]:
        lines.extend([
            "", "## Paired bootstrap for full-verifier success", "",
            "Within each condition, resample Stock and ADAPT together. For the combined estimate, resample "
            "all conditions in a complete block together and weight them equally. The report enumerates all "
            "ordered empirical draws and uses the 2.5th and 97.5th percentiles.",
            "",
            "With few blocks, the empirical interval can be too narrow. A direction absent in the observed "
            "pairs cannot appear in the resamples. Use the conservative exact intervals for the individual "
            "conditions when interpreting uncertainty. These results describe repeated runs of one task.",
            "",
            "| ADAPT minus Stock | Blocks | Difference | 95% bootstrap interval | 95% conservative exact interval |",
            "| --- | ---: | ---: | ---: | ---: |",
        ])
        combined = {"label": "All conditions, complete blocks", **bootstrap["overall"]}
        for row in [*bootstrap["by_condition"], combined]:
            difference = "—"
            if row["estimate"] is not None:
                points = f"{100 * row['estimate']:+.1f}".removesuffix(".0")
                difference = f"{points} pp"
            lines.append(f"| {row['label']} | {row['matched_blocks']} | {difference} | "
                         f"{percentage_interval(row['ci95'])} | {percentage_interval(row.get('exact_ci95'))} |")
    if replication:
        lines.extend([
            "", "## Original and additional batches", "",
            "The denominators count complete matched pairs in each batch.", "",
            "| Setup | Original Stock | Original ADAPT | Additional Stock | Additional ADAPT |",
            "| --- | ---: | ---: | ---: | ---: |",
        ])
        for row in replication["cohorts"]:
            cells = []
            for cohort in (row["original"], row["extension"]):
                for arm in ("stock", "adapt"):
                    cells.append(f"{cohort[f'{arm}_passes']}/{cohort['matched_blocks']}")
            lines.append(f"| {row['label']} | " + " | ".join(cells) + " |")
    if summary["budget_interactions"]:
        lines.extend([
            "", "## ADAPT–stock gap by context window", "",
            "The change is the ADAPT–stock gap at the lower window minus the gap at the higher window. "
            "These descriptive estimates use blocks with all four endpoint results.", "",
            "| Protocol | Endpoint | Matched blocks | Change in gap |",
            "| --- | --- | ---: | ---: |",
        ])
        for interaction in summary["budget_interactions"]:
            for outcome, effect in interaction["outcomes"].items():
                estimate = effect["estimate"]
                gap = "—" if estimate is None else f"{100 * estimate:+.0f} pp"
                lines.append(f"| {interaction['protocol']} | {outcome.replace('_', ' ')} | "
                             f"{effect['matched_blocks']} | {gap} |")
    if summary["warnings"]:
        lines.extend(["", "## Warnings", "", *(f"- {warning}" for warning in summary["warnings"])])
    lines.extend(["", "See [summary.json](summary.json) for per-trial verifier counts, trace paths, and excluded blocks."])
    if summary.get("manual_case_review"):
        lines.append("See the [manual case review](manual-case-review.md) for the patch comparison.")
    lines.append("")
    return "\n".join(lines)


def write_atomic(path, contents):
    with NamedTemporaryFile(mode="w", dir=path.parent, encoding="utf-8", delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(contents)
    temporary.replace(path)


def write_summary(output, expected_blocks=None, budgets=None, include_request_audit=False):
    output = Path(output).resolve()
    design_path = output / "design.json"
    design = json.loads(design_path.read_text(encoding="utf-8")) if design_path.is_file() else {}
    if expected_blocks is None:
        expected_blocks = design.get("blocks", 5)
    budgets = set(budgets or design.get("context_windows", ()))
    if type(expected_blocks) is not int or expected_blocks <= 0:
        raise ValueError("Block count must be a positive integer")
    if any(type(budget) is not int or budget <= 0 for budget in budgets):
        raise ValueError("Context windows must be positive integers")
    if not output.is_dir():
        raise ValueError(f"Output directory does not exist: {output}")
    result = summarize(output, expected_blocks, budgets)
    result["campaign"] = {key: value for key, value in design.items() if key != "conditions"}
    controls = output / "controls/verifier-validation.json"
    result["verifier_controls"] = json.loads(controls.read_text(encoding="utf-8")) if controls.is_file() else None
    recovery = output / "recovery-plan.json"
    if recovery.is_file():
        result["recovery_plan"] = json.loads(recovery.read_text(encoding="utf-8"))
    extension = output / "extension-plan.json"
    if extension.is_file():
        plan = json.loads(extension.read_text(encoding="utf-8"))
        result["replication"] = {"plan": plan, "cohorts": replication_cohorts(result["contrasts"], plan["first_blocks"])}
    if (output / "manual-case-review.md").is_file():
        result["manual_case_review"] = "manual-case-review.md"
    if include_request_audit:
        result["request_audit"] = audit_requests(output, result["trials"])
    write_atomic(output / "summary.json", json.dumps(result, indent=2, sort_keys=True) + "\n")
    write_atomic(output / "summary.md", markdown(result))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="Campaign output directory")
    parser.add_argument("--expected-blocks", type=int, help="Override the planned block count. Defaults to five.")
    parser.add_argument("--context-window", type=int, action="append", help="Repeat for each planned window")
    parser.add_argument("--audit-requests", action="store_true", help="Count wording in saved post-compaction request bodies")
    args = parser.parse_args()
    output = args.output.resolve()
    try:
        result = write_summary(output, args.expected_blocks, args.context_window, args.audit_requests)
    except (KeyError, OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Summarized {result['recorded_trials']}/{result['expected_trials']} trials in {output / 'summary.md'}")


if __name__ == "__main__":
    main()
