#!/usr/bin/env python3
"""Regrade single-branch changes to the frozen block 8 Vitest patches."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run
import run_vitest_pressure as campaign
from summarize_vitest_pressure import read_verifier


CONDITION = Path("attempts/08/scripted-multi-turn/24000")
FILTER = "durations[i] > seq.isolateSlowThreshold!"
GUARDED = f"seq.isolateSlowThreshold! > 0 && {FILTER}"
VARIANTS = {
    "stock-hash-guard-only": ("stock", f"files.map((_, i) => i).filter(i => {FILTER})",
                              f"files.map((_, i) => i).filter(i => {GUARDED})"),
    "stock-duration-guard-only": ("stock", f"all.filter(i => {FILTER})", f"all.filter(i => {GUARDED})"),
    "adapt-enable-isolation-at-zero": ("adapt", "if (seq.isolateSlowThreshold > 0) {",
                                       "if (seq.isolateSlowThreshold >= 0) {"),
}


def grade(root, out, config, name):
    arm, original, replacement = VARIANTS[name]
    source = root / CONDITION / arm
    row = campaign.load(source / "result.json")
    patch = source / "implementation.patch"
    if row["status"] != "scored" or run.digest(patch) != row["patch_sha256"]:
        raise ValueError(f"Frozen source mismatch for {arm}")
    contents = patch.read_text()
    if contents.count(original) != 1:
        raise ValueError(f"Expected exactly one changed line for {name}")
    attempt = out / name
    attempt.mkdir()
    candidate = attempt / "implementation.patch"
    candidate.write_text(contents.replace(original, replacement, 1))
    result = {
        "status": "grading", "source_result": str((source / "result.json").relative_to(root)),
        "image_id": row["image_id"], "upstream_base": row["upstream_base"],
        "original_patch_sha256": row["patch_sha256"], "modified_patch_sha256": run.digest(candidate),
        "edit": {"from": original, "to": replacement}, "counted_in_trial_totals": False,
    }
    run.save(attempt / "result.json", result)
    print(f"Grading {name}", flush=True)
    try:
        reward, code = run.verify_candidate(campaign.TASK, campaign.TASK_DIR, row["image_id"],
                                            row["repository_path"], candidate, config, attempt)
    except (run.Blocked, OSError) as exc:
        result.update(status="unscored", detail=str(exc))
    else:
        assertions, counts = read_verifier(attempt / "grading" / "verifier.log")
        result.update(status="scored", reward=reward, exit_code=code, assertions=assertions, verifier_counts=counts)
    run.save(attempt / "result.json", result)
    print(f"{name}: {result['status']}, reward={result.get('reward')}", flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Completed ten-block Vitest output directory")
    args = parser.parse_args()
    root = args.root.resolve()
    out = root / "diagnostics" / "block08-isolation-ablation"
    out.mkdir()
    config = campaign.load(root / "design.json")["configuration"]
    with ThreadPoolExecutor(max_workers=2) as workers:
        results = dict(zip(VARIANTS, workers.map(lambda name: grade(root, out, config, name), VARIANTS), strict=True))
    run.save(out / "results.json", results)
    return 0 if all(row["status"] == "scored" for row in results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
