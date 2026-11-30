#!/usr/bin/env python3
"""Recompute the reported paired estimates from the exported scored records."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys

PACKET = Path(__file__).resolve().parent
sys.path.insert(0, str(PACKET.parents[1]))
from summarize_vitest_pressure import bootstrap_arm_comparisons, contrast, paired_effect


def load(path):
    return json.loads(path.read_text())


def recorded(value):
    """Use the same tuple and dictionary-key representations as the JSON export."""
    return json.loads(json.dumps(value))


def verify_pressure(path):
    summary = load(path)
    blocks = range(1, summary["design"]["blocks"] + 1)
    trials = {(row["block"], row["protocol"], row["context_window"], row["arm"]): row
              for row in summary["trials"]}
    assert len(trials) == summary["scored_trials"] == summary["expected_trials"]
    recomputed = [
        contrast(trials, blocks, tuple(item["left"]), tuple(item["right"]), item["label"])
        for item in summary["contrasts"]
    ]
    assert recorded(recomputed) == summary["contrasts"]
    assert recorded(bootstrap_arm_comparisons(recomputed)) == summary["paired_bootstrap"]
    scored = Counter(row["arm"] for row in trials.values() if row["canonical_reward"] == 1)
    print(path.relative_to(PACKET), len(trials), "trials, passes", dict(scored))


def verify_live():
    path = PACKET / "diagnostics/live-tool-rewrite-pairs"
    rows = load(path / "results.json")
    guard = load(path / "guard-analysis.json")
    by_slot = {(row["block"], row["arm"]): row for row in rows}
    assert len(rows) == len(by_slot) == 20
    assert all(row["assignment_verified"] and row["settings_match"] for row in rows)
    for row in rows:
        assert row["native"]["total_compactions"] == int(row["arm"] == "early")
        assert row["history"]["loaded_before_rewrite"] == ["history.txt"]
        assert row["history"]["checkpoint_untouched_before_rewrite"]
    changes = {(row["block"], row["arm"]): row["changes"] for row in load(path / "snapshot-probes.json")}
    assert len(changes) == 20 and sum(map(len, changes.values())) == 94
    hits = set()
    for evidence in guard["evidence"]:
        slot = evidence["block"], evidence["arm"]
        change, = [row for row in changes[slot] if row["tool_call"] == evidence["tool_call"]]
        assert change["probe"]["zero_correct"] is False and change["compactions_before_call"] == 0
        assert (path / evidence["diff"]).is_file()
        trial = by_slot[slot]
        patch = path / trial["artifact"] / "implementation.patch"
        assert sha256(patch.read_bytes()).hexdigest() == trial["patch_sha256"]
        hits.add(slot)
    deltas = [int((block, "early") in hits) - int((block, "late") in hits)
              for block in range(1, 11)]
    assert recorded(paired_effect(deltas)) == guard["early_minus_late"]
    print("Verified 10 live pairs, 94 source changes, and", len(hits), "guard-removal witnesses.")


if __name__ == "__main__":
    verify_pressure(PACKET / "summary.json")
    verify_pressure(PACKET / "first-five/summary.json")
    verify_live()
