"""Recompute this note's tables offline from hash-pinned public artifacts."""
import argparse
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def load(name):
    return json.loads((ROOT / name).read_text())

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def wilson(passed, total):
    z = 1.959963984540054
    fraction = passed / total
    denominator = 1 + z*z/total
    center = (fraction + z*z/(2*total)) / denominator
    radius = z*math.sqrt(fraction*(1-fraction)/total + z*z/(4*total*total))/denominator
    return [round(max(0.0, center-radius),12), round(min(1.0, center+radius),12)]

def analyze():
    manifest = load("SOURCE_MANIFEST.json")
    for source in manifest["sources"]:
        assert digest(ROOT/source["file"]) == source["sha256"], source["file"]
    instruction = load("data/instruction.json")
    assert len(instruction["draws"]) == 20
    primary = {}
    for condition in ["on", "off"]:
        rows = [r for r in instruction["draws"] if r["condition"] == condition]
        assert len(rows) == 10
        passed = sum(r["reward"] == 1 for r in rows)
        missing = sum(r["error_code_api"] == "missing" for r in rows)
        blocked = sum(r["feature_build_failed"] for r in rows)
        memory_failed = sum(bool(r["memory_size_failure_tests"]) for r in rows)
        assert passed == instruction["counts"][condition]["passed"]
        assert missing == instruction["counts"][condition]["error_code_api_missing"]
        primary[condition] = dict(
            passed=passed, draws=len(rows), pass_rate=passed/len(rows),
            descriptive_wilson95=wilson(passed,len(rows)),
            missing_error_code=missing, builds_blocked=blocked,
            runtime_evaluable=len(rows)-blocked,
            observed_memory_test_failures=memory_failed,
            native_compaction_markers=sum(r["observed_compactions"] for r in rows),
            persisted_data_rows=sum(r["persisted_data_rows"] for r in rows),
        )
    pairs = {}
    for repeat in range(1,11):
        pair = {r["condition"]:r for r in instruction["draws"] if r["repeat"] == repeat}
        assert pair["on"]["first_request"] == pair["off"]["first_request"]
        key = ("on_pass" if pair["on"]["reward"] else "on_fail") + "_" + (
            "off_pass" if pair["off"]["reward"] else "off_fail")
        pairs[key] = pairs.get(key,0)+1
    stock_result = None
    if (ROOT/"data/stock.json").exists():
        stock = load("data/stock.json")
        rows = stock["draws"]
        assert len(rows) == 10 and stock["status"] == "complete"
        assert {r["actor_prompt_sha256"] for r in rows} == {r["actor_prompt_sha256"] for r in instruction["draws"]}
        assert {r["image_id"] for r in rows} == {r["image_id"] for r in instruction["draws"]}
        passed = sum(r["reward"] == 1 for r in rows)
        assert passed == stock["counts"]["passed"]
        stock_result = dict(
            passed=passed,draws=10,pass_rate=passed/10,
            descriptive_wilson95=wilson(passed,10),
            missing_error_code=sum(r["error_code_api"]=="missing" for r in rows),
            builds_blocked=sum(r["feature_build_failed"] for r in rows),
            runtime_evaluable=sum(not r["feature_build_failed"] for r in rows),
            observed_memory_test_failures=sum(bool(r["memory_size_failure_tests"]) for r in rows),
            native_compaction_markers=sum(r["native_context"]["compaction_markers"] for r in rows),
            separate_later_cohort=True,
            randomized_interleaved_third_arm=False,
            actual_service_tier_known=False,
        )
    context = load("data/context-repair.json")
    assert len(context["draws"]) == 40
    repair_cells = {}
    for arm in ["stock","adapt"]:
        for budget in [24000,48000]:
            rows = [r for r in context["draws"] if r["arm"] == arm and r["context_window"] == budget]
            assert len(rows) == 10
            repair_cells[f"{arm}-{budget}"] = dict(
                canonical_passes=sum(r["canonical_reward"] == 1 for r in rows),
                exact_memory_contract_passes=sum(r["primary_memory_contract_pass"] for r in rows),
                actors_with_native_compaction=sum(r["native_context"]["compaction_markers"]>0 for r in rows),
            )
    compacted = [r for r in context["draws"] if r["native_context"]["compaction_markers"]>0]
    native = load("data/memory-native.json")
    linux = load("data/memory-linux.json")
    assert linux["passed"] and linux["canonical_resolution_reward"] == 1
    resolution = {r["variant"]:dict(passed=r["passed"],failed=len(r["failed"]))
                  for r in native["rows"]}
    replay = load("data/kcp-replay.json")
    counter = {}
    for prefix, expected in replay["counter_replays"].items():
        rows = [r for r in replay["rows"] if r["label"].startswith(prefix)]
        passed = sum(r["exit_code"] == 0 and
                     "TestMuxSNMPCountersIncremented" in r["passed_tests"] for r in rows)
        assert len(rows) == expected["replays"] and passed == expected["passed"]
        counter[prefix] = dict(passed=passed,replays=len(rows))
    return dict(
        primary_instruction_ablation=primary,
        stock_followup_reference=stock_result,
        repetition_indexed_outcomes=pairs,
        observed_pass_rate_difference_on_minus_off=primary["on"]["pass_rate"]-primary["off"]["pass_rate"],
        supplementary_fixed_start_repair=repair_cells,
        compacted_repair_actors=len(compacted),
        compacted_repair_requests_with_complete_task=sum(r["requests_with_complete_original_task"] for r in compacted),
        compacted_repair_captured_requests=sum(r["captured_requests"] for r in compacted),
        separate_manual_resolution=resolution,
        manual_resolution_canonical_linux_pass=True,
        new_regression_selected_by_canonical_filter=linux["regression_selected_by_canonical_test_filter"],
        supplementary_same_patch_counter_replays=counter,
        inference_scope="One selected task and one integration. Coding generations, repairs, manual fixes and test-process replays have distinct denominators.",
        statistical_note="Wilson intervals are descriptive post-outcome additions for this synthesis, conditional on independent generation draws on this task; no preregistered significance test or across-task inference is claimed.",
    )

def table_text(result):
    lines = ["# Recomputed instruction ablation and stock reference", "",
             "| Condition / cohort | Passes | Pass rate | Descriptive Wilson 95% interval | Missing ErrorCode |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for condition in ["on","off"]:
        row = result["primary_instruction_ablation"][condition]
        low,high = row["descriptive_wilson95"]
        lines.append(f"| {condition} | {row['passed']}/{row['draws']} | {100*row['pass_rate']:.1f}% | {100*low:.1f}–{100*high:.1f}% | {row['missing_error_code']}/{row['draws']} |")
    row=result["stock_followup_reference"]
    if row is not None:
        low,high=row["descriptive_wilson95"]
        lines.append(f"| Stock, later follow-up | {row['passed']}/10 | {100*row['pass_rate']:.1f}% | {100*low:.1f}–{100*high:.1f}% | {row['missing_error_code']}/10 |")
    lines += ["", result["statistical_note"], "",
              "The off condition retains the ADAPT backend. The earlier six-draw pilot is excluded. Stock is a separately collected whole-harness reference, not an interleaved or randomized third arm.", ""]
    return "\n".join(lines)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    result=analyze()
    if args.check:
        assert load("findings.json") == result
        assert (ROOT/"TABLES.md").read_text() == table_text(result)
        print("Verified source hashes, primary outcomes, isolation pairs, supplementary counts and generated tables.")
    else:
        (ROOT/"findings.json").write_text(json.dumps(result,indent=2)+"\n")
        (ROOT/"TABLES.md").write_text(table_text(result))
        print(json.dumps(result["primary_instruction_ablation"],indent=2))

if __name__ == "__main__":
    main()
