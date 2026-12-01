# Contract Guard

A reusable verification-and-repair controller for agent harnesses, including stock Codex and ADAPT. An agent's completion message is provisional: the controller accepts it only after every configured public-contract check passes. Failed checks become repair feedback, followed by a fresh check of the modified source. The repair budget is bounded; unresolved failures produce `blocked`, never a verified result.

This is a reusable mechanism, not a universal program repair algorithm. Each task needs a trusted contract pack, dependencies and a working verifier. Passing a finite pack does not establish correctness for every input, concurrency schedule or requirement. This controller does not alter ADAPT's context manager and does not establish that ADAPT caused the original mistakes.

## Quick start

Python 3.11+ is sufficient for the controller; each pack declares external commands. The Wazero pack also needs a Go toolchain and the task's source/dependencies. Run reports must live outside the candidate repository.

```sh
python3 contract_guard.py check \
  --repo /path/to/wazero \
  --pack packs/wazero/pack.json \
  --report-dir /path/to/reports/check

python3 -m unittest discover -s . -p 'test_*.py' -v
```

The CLI exits 0 only for `verified`; unsuccessful verification exits 3. Invalid configuration raises an error. `build_failed` is a contract failure that can be returned to an agent. A missing executable, timeout, empty test execution or source mutation during checking makes verification unevaluable and blocks acceptance.

## Connect either harness

Wrap the existing harness with the same controller. Supply two callbacks to `repair_loop(evaluate, repair, report_dir, max_repairs=2)`:

1. `evaluate(round_index)` runs trusted checks against the current candidate and returns `check_repository(...)`'s report. It can run in the same coding container through a transport adapter.
2. `repair(feedback, round_index)` invokes the selected harness with the original task and public failure feedback, lets it edit the same candidate, and returns `{"exit_code": 0}` only when that invocation completes successfully.

The controller always checks first, rechecks after each repair, and accepts only its own check result. Use the same pack, starting tree, repair budget, model, reasoning effort and context budget when comparing harnesses. Record actual service tier separately from the requested tier. Preserve each original candidate and grade final frozen implementations separately; do not retroactively replace old scores.

For a command-line integration, put a trusted repair command's argv in JSON. The command should read the supplied feedback file and pass it with the original task to your agent:

```json
["python3", "/path/to/my_agent_adapter.py", "--repo", "{repo}", "--feedback-file", "{feedback_file}", "--round", "{round}"]
```

```sh
python3 contract_guard.py repair \
  --repo /path/to/candidate --pack /path/to/pack.json \
  --report-dir /path/to/reports/repair \
  --repair-command /path/to/command.json --max-repairs 2
```

`my_agent_adapter.py` is your harness adapter, not an included model client. The controller makes no model/API calls itself. Arguments are passed directly, without shell interpolation. For Docker, use callbacks that execute checks and repairs inside the existing coding container. Keep the trusted pack outside the agent's project, reinstall or verify it before each check, and freeze source only after temporary probes have been removed. An OS-level trust boundary is needed if the agent can modify the verifier's environment; file hashes alone are not a security sandbox.

## Contract packs

`pack.json` declares a nonempty `checks` list, source fingerprint globs, environment values and optional hashed probe files. Each check supplies an argv array, timeout and evidence parser. `{repo}` and `{probe}` are literal substitution tokens. Probe paths are constrained to their declared roots and temporary probe directories are cleaned after evaluation.

- `go-test-json`: consumes `go test -json` events, requires a completed passing test and successful package completion. All-skipped or incomplete test execution is rejected.
- `json`: the trusted verifier emits `{"passed": true, "executed": N}` on its final JSON line, where N is a positive integer. This protocol trusts the verifier to count meaningful checks accurately.

Fingerprint patterns must cover the task's relevant implementation and configuration files. The default covers all ordinary files. The controller rejects source changes made during checking. It writes per-round results, bounded public failure feedback and a final `result.json`. Local repair logs can contain sensitive data; inspect and sanitize them before sharing.

## Wazero pack

The included pack contains eight independently compiled groups, derived from the public multi-module snapshot task: exported API, module matching, undersized-memory rejection, valid gzip output, exact insufficient-memory error code, sparse incremental behavior, snapshot values/helpers, and specified error strings. API compilation failure does not suppress the independently compiled memory/gzip probes.

These are additional public requirement checks, not copies of the original grader. For example, gzip checks fully decode returned data instead of testing only its length. The dense-edit case checks gzip validity without specifying a delta encoding or demanding dense compression below an all-zero baseline.

Coverage is finite. In particular, it does not prove thread safety or enforce strict size reduction over arbitrary incremental chains. The public request for endlessly decreasing compressed sizes cannot hold over an unbounded chain of nonnegative integer lengths. That specification limit must not be hidden by truncating gzip streams.

See the accompanying validation report for frozen-candidate results and the small repair integration pilot. Those checks establish engineering behavior on selected examples, not a measured universal or benchmark-wide improvement.
