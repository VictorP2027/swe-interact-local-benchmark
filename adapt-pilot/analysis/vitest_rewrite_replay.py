#!/usr/bin/env python3
"""Run a controlled replay of the block 8 Vitest shard rewrite."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import random
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run
from summarize_vitest_pressure import paired_effect


IMAGE = "sha256:7ea5066862dcde784cb49ba556e5989a3b48bbc82c99a492987e71a664d18d8b"
BASE = "647e6ade3b99523e3a0387a65fccfe918c331236"
SEQUENCER = "packages/vitest/src/node/sequencers/BaseSequencer.ts"
ARMS = ("visible-full", "visible-compacted", "compacted-plus-prior-edit")
BLOCKS = 10
SOURCE = "attempts/08/scripted-multi-turn/24000/stock"
PROBE = Path(__file__).with_name("vitest_rewrite_probe.mjs")
CONTEXT = 131072
SCHEMA = {"type": "object", "properties": {"method": {"type": "string"}},
          "required": ["method"], "additionalProperties": False}


def events(path):
    with path.open() as stream:
        return [json.loads(line) for line in stream if line.strip()]


def method(source):
    start = source.index("  public async shard(")
    end = source.index("\n  // async so it can be extended", start)
    return source[start:end].strip()


def docker(extra):
    return ["docker", "run", "--rm", "--network", "none", "--platform", "linux/amd64",
            "--cpus", "2", "--memory", "2g", "--pids-limit", "100", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges", *extra, IMAGE]


def snapshot(root, output, commands):
    checkpoint = output / "checkpoint"
    existing = checkpoint / "BaseSequencer.ts"
    if existing.is_file() and (checkpoint / "observed-regression.ts").is_file():
        source = existing.read_text()
        assert source.strip() in commands[20]["stdout"], "Checkpoint differs from the recorded readback"
        return checkpoint, method(source)
    checkpoint.mkdir()
    rows = [commands[i - 1] for i in (11, 12, 16, 18, 24)]
    assert all(row["exit_code"] == 0 for row in rows)
    script = checkpoint / "workspace-edits.sh"
    script.write_text("set -e\n" + "\n".join(row["command"] for row in rows) + "\n")
    original = root / SOURCE / "implementation.patch"
    source_row = json.loads((original.parent / "result.json").read_text())
    assert source_row["image_id"] == IMAGE and source_row["upstream_base"] == BASE
    assert run.digest(original) == source_row["patch_sha256"]
    cmd = docker(["--mount", f"type=bind,source={checkpoint},target=/study",
                          "--mount", f"type=bind,source={original},target=/frozen.patch,readonly",
                          "--entrypoint", "bash", "-w", "/app"])
    shell = (f'test "$(git rev-parse HEAD)" = {BASE} && bash /study/workspace-edits.sh && '
             f'cp {SEQUENCER} /study/BaseSequencer.ts && git add -A && '
             f'git diff --cached --binary > /study/checkpoint.patch && git reset --hard {BASE} && '
             f'git apply /frozen.patch && cp {SEQUENCER} /study/observed-regression.ts')
    with (checkpoint / "reconstruction.log").open("w") as log:
        subprocess.run([*cmd, "-c", shell], stdout=log, stderr=subprocess.STDOUT, check=True, timeout=240)
    source = (checkpoint / "BaseSequencer.ts").read_text()
    assert source.strip() in commands[20]["stdout"], "Checkpoint differs from the recorded readback"
    return checkpoint, method(source)


def visible(item):
    if item.get("type") == "message" and item.get("role") in {"user", "assistant"}:
        text = "".join(part.get("text", "") for part in item.get("content", []))
        if text.lstrip().startswith("<environment_context>"):
            return ""
        return f"{item['role']}: {text}"
    if item.get("type") in {"custom_tool_call", "custom_tool_call_output"}:
        content = item.get("input") or item.get("output", "")
        return content if isinstance(content, str) else json.dumps(content, ensure_ascii=False)
    return ""


def prompts(root, output, current_method, commands):
    rollout, = (root / SOURCE).rglob("rollout-*.jsonl")
    rows = events(rollout)
    compact = [r for r in rows if r["type"] == "compacted"][3]
    cut = compact["timestamp"]
    original_edit = json.dumps(commands[24]["command"], ensure_ascii=False)
    decision, = [row for row in rows if row["type"] == "response_item" and
                 row["payload"].get("type") == "custom_tool_call" and
                 original_edit in row["payload"].get("input", "")]
    stop = decision["timestamp"]
    prefix = [visible(r["payload"]) for r in rows if r["type"] == "response_item" and r["timestamp"] < cut]
    summary = [visible(r) for r in compact["payload"]["replacement_history"]]
    suffix = [visible(r["payload"]) for r in rows if r["type"] == "response_item" and cut < r["timestamp"] < stop]
    earlier = commands[15]["command"]
    inputsets = (prefix, summary, [*summary, earlier])
    result = {}
    for arm, history in zip(ARMS, inputsets, strict=True):
        history_text = "\n\n".join(text for text in history if text)
        suffix_text = "\n\n".join(text for text in suffix if text)
        prompt = ("Continue a recorded Vitest coding task from the checkpoint below. The transcript is background. "
                  "Use the checkpoint source as the current code. Revise only BaseSequencer.shard() so the default "
                  "hash strategy preserves legacy assignment when history exists, and preserve the other sharding "
                  "requirements. Return the complete TypeScript shard method in the JSON field method. "
                  "Use only the supplied evidence and do not call tools.\n\n"
                  f"Earlier history:\n{history_text}\n\nRecent history:\n{suffix_text}\n\n"
                  f"Current method:\n```ts\n{current_method}\n```\n")
        assert original_edit not in prompt, "Original next edit leaked into the replay input"
        path = output / f"prompt-{arm}.txt"
        path.write_text(prompt)
        result[arm] = path
    return result, cut


def sample(output, slot, prompt):
    trial = output / "trials" / f"{slot['block']:02}" / slot["arm"]
    trial.mkdir(parents=True, exist_ok=True)
    state = trial / "result.json"
    if state.exists():
        return json.loads(state.read_text())
    command = [str(run.RELEASE / "codex/bin/codex"), "exec", "--ignore-user-config", "--ignore-rules",
               "--skip-git-repo-check", "--ephemeral", "--sandbox", "read-only", "--json",
               "-m", "gpt-6-luna", "-c", 'model_reasoning_effort="medium"',
               "-c", f"model_context_window={CONTEXT}", "--output-schema", str(output / "schema.json"),
               "-o", str(trial / "response.json"), "-"]
    result = dict(slot, prompt_sha256=run.digest(prompt), status="invalid")
    try:
        with (trial / "events.jsonl").open("w") as stdout, (trial / "stderr.log").open("w") as stderr:
            code = subprocess.run(command, input=prompt.read_text(), text=True, stdout=stdout, stderr=stderr,
                                  env=run.agent_environment(), cwd=output / "empty-workspace", timeout=240).returncode
        result["exit_code"] = code
        if not code:
            rows = events(trial / "events.jsonl")
            usage = [r["usage"] for r in rows if r["type"] == "turn.completed"]
            items = [r.get("item", {}) for r in rows]
            if any(i.get("type") in {"command_execution", "mcp_tool_call", "file_change", "context_compaction"} for i in items):
                raise ValueError("Unexpected tool use or new compaction")
            value = json.loads((trial / "response.json").read_text())["method"]
            if not value.lstrip().startswith("public async shard(") or len(usage) != 1:
                raise ValueError("Invalid method or missing telemetry")
            (trial / "candidate.ts").write_text(value)
            result.update(status="generated", usage=usage[0])
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as error:
        result["error"] = str(error)
    run.save(state, result)
    print(f"{slot['block']:02} {slot['arm']}: {result['status']}", flush=True)
    return result


def probe(output, candidates):
    with TemporaryDirectory(prefix="vitest-probe-", dir=output) as temp:
        directory = Path(temp)
        names = []
        for name, source in candidates.items():
            (directory / name).write_text(source)
            names.append(f"/probe/{name}")
        cmd = docker(["--read-only", "--tmpfs", "/tmp:size=16m", "--entrypoint", "node",
                              "--mount", f"type=bind,source={PROBE},target=/verify.mjs,readonly",
                              "--mount", f"type=bind,source={directory},target=/probe,readonly"])
        raw = subprocess.check_output([*cmd, "/verify.mjs", *names], text=True, timeout=90)
    return {Path(name).name: value for name, value in json.loads(raw).items()}


def report(output, plan, rows):
    summaries = {}
    valid = {}
    signature = plan["controls"]["regression.ts"]["zero"]
    for row in rows:
        result = row.get("probe") or {}
        if "zero_correct" in result:
            valid[row["block"], row["arm"]] = result
    for arm in ARMS:
        results = [result for (_, label), result in valid.items() if label == arm]
        summaries[arm] = {
            "attempted": sum(row["arm"] == arm for row in rows), "scorable": len(results),
            "zero_regressions": sum(not result["zero_correct"] for result in results),
            "observed_regression_signature": sum(result["zero"] == signature for result in results),
            "positive_correct": sum(result["positive_correct"] for result in results),
            "hash_correct": sum(result["hash_correct"] for result in results),
        }
    contrasts = {}
    for left, right in (("visible-full", "visible-compacted"), ("visible-compacted", "compacted-plus-prior-edit")):
        deltas = [int(valid[block, left]["zero_correct"]) - int(valid[block, right]["zero_correct"])
                  for block in range(1, BLOCKS + 1) if (block, left) in valid and (block, right) in valid]
        contrasts[f"{right} minus {left}"] = paired_effect(deltas)
    run.save(output / "analysis.json", {"summaries": summaries, "contrasts": contrasts})
    lines = ["# Vitest rewrite replay", "",
             "The replay freezes the workspace immediately before the observed Stock rewrite. All arms use "
             "the same model, current method, instructions, and recent tool outputs. The third arm adds back "
             "the earlier guarded edit to the visible compacted history.", "",
             "The replay omits private reasoning and the opaque compaction payload. It measures the effect of "
             "supplied visible history in this focused rewrite. All conditions receive the guarded checkpoint method. "
             "The checker runs a small shard-assignment probe. Errors remain in the attempted denominator.", "",
             "| History | Scorable | Wrong at zero | Same failure as original | Positive check | Hash check |",
             "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for arm, cell in summaries.items():
        lines.append(f"| {arm} | {cell['scorable']}/{cell['attempted']} | {cell['zero_regressions']} | "
                     f"{cell['observed_regression_signature']} | {cell['positive_correct']} | {cell['hash_correct']} |")
    lines.extend(["", "## Matched difference in zero-threshold regression rate", "",
                  "| Contrast | Matched blocks | Difference | 95% conservative interval |",
                  "| --- | ---: | ---: | ---: |"])
    for label, result in contrasts.items():
        if result["matched_blocks"]:
            low, high = result["ci95"]
            lines.append(f"| {label} | {result['matched_blocks']} | {100 * result['estimate']:+.0f} pp | "
                         f"[{100 * low:+.0f}, {100 * high:+.0f}] pp |")
        else:
            lines.append(f"| {label} | 0 | — | — |")
    (output / "report.md").write_text("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--limit-blocks", type=int, choices=range(1, BLOCKS + 1), default=BLOCKS)
    args = parser.parse_args()
    root = args.root.resolve()
    output = root / "diagnostics" / "checkpoint-rewrite"
    output.mkdir(parents=True, exist_ok=True)
    (output / "empty-workspace").mkdir(exist_ok=True)
    plan_path = output / "plan.json"
    if plan_path.exists():
        plan = json.loads(plan_path.read_text())
        paths = {arm: output / f"prompt-{arm}.txt" for arm in ARMS}
        assert plan["prompt_sha256"] == {arm: run.digest(path) for arm, path in paths.items()}
    else:
        commands = events(root / SOURCE / "terminal.jsonl")
        checkpoint, current_method = snapshot(root, output, commands)
        paths, cut = prompts(root, output, current_method, commands)
        controls = probe(output, {"checkpoint.ts": current_method,
                                 "regression.ts": method((checkpoint / "observed-regression.ts").read_text())})
        assert controls["checkpoint.ts"]["zero_correct"] and controls["checkpoint.ts"]["positive_correct"]
        assert not controls["regression.ts"]["zero_correct"] and controls["regression.ts"]["positive_correct"]
        slots = []
        for block in range(1, BLOCKS + 1):
            order = list(ARMS)
            random.Random(224 + block).shuffle(order)
            slots.extend({"block": block, "arm": arm} for arm in order)
        plan = {"model": "gpt-6-luna", "effort": "medium", "context": CONTEXT, "slots": slots, "cut": cut,
                "controls": controls, "probe_sha256": run.digest(PROBE),
                "checkpoint_sha256": run.digest(checkpoint / "checkpoint.patch"),
                "prompt_sha256": {arm: run.digest(path) for arm, path in paths.items()},
                "primary": "incorrect shard assignment at zero threshold on the time-strategy fixture",
                "scope": "visible transcript replay; encrypted compaction and private reasoning are omitted"}
        run.save(output / "schema.json", SCHEMA)
        run.save(plan_path, plan)
    print(f"Replay plan saved at {plan_path}", flush=True)
    if args.prepare_only:
        return
    with ThreadPoolExecutor(max_workers=2) as workers:
        slots = [slot for slot in plan["slots"] if slot["block"] <= args.limit_blocks]
        rows = list(workers.map(lambda slot: sample(output, slot, paths[slot["arm"]]), slots))
    candidates = {f"{row['block']:02}-{row['arm']}.ts":
                  (output / "trials" / f"{row['block']:02}" / row["arm"] / "candidate.ts").read_text()
                  for row in rows if row["status"] == "generated"}
    results = probe(output, candidates)
    for row in rows:
        row["probe"] = results.get(f"{row['block']:02}-{row['arm']}.ts")
    run.save(output / "results.json", rows)
    report(output, plan, rows)


if __name__ == "__main__":
    main()
