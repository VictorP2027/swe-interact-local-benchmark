# Wazero: input retention and public-contract validation

The complete task remained available in every captured ADAPT request. The reproducible failures are implementation errors that escaped validation. This audit finds no literal loss of task requirements; it does not identify an ADAPT-specific reason for generating worse code in a particular draw.

## What the actors actually received

| Evidence | Result |
| --- | ---: |
| Audited completed Wazero actors | 24 |
| ADAPT actors with actual outgoing request archives | 18 |
| Captured outgoing requests | 329 |
| Requests retaining the entire original task | **329/329** |
| Native input records retaining the task | 24/24 |
| Native actors with a shared restriction on testing | 24/24 |
| Recorded compactions | 0 |

The 18 actual-wire actors include five canonical passes and thirteen failures. For the wording pilot only, the one rewritten paragraph is normalized back to its equivalent original before testing whole-task presence. The error-code, identity-matching and compression clauses are also checked individually. The complete task therefore remained available during the requests that generated the faulty implementations, not just at startup.

The six stock actors have native input/session evidence but no captured outgoing HTTP body. This audit does not claim actual-wire verification for stock. All 24 native records have the same base-instruction hash, and all 329 captured ADAPT requests include the shared testing restriction.

The shared base instruction says: **“Do not add or run tests unless the user asks you to test or verify implementation.”** The public Wazero task asks for implementation without explicitly asking for tests. This is a concrete setup issue to investigate: it can discourage task-specific verification. However, some actors did run tests anyway, and no instruction-toggle experiment was performed here. Its presence does not prove that it caused an individual bug or a stock-versus-ADAPT difference.

Settings are GPT-6 Luna / medium, 48K working budget (45,600 usable input tokens), 10K tool-output cap, and the same pinned task/image and tool transport. This audit covers Nov 27/28 Wazero stock/ADAPT draws, the six instruction-block draws and the six wording draws. These are repeated draws on one task, not 24 independent task types. [Input metadata and per-request checks](summary.json).

## Would a small public-contract check have caught the defects?

Four independently compiled diagnostic packages check requirements stated in the public task:

- A consumer can compile a call to the named `ErrorCode` API.
- Identity takes precedence over position; new full-set targets use positional fallback; unmatched partial targets are skipped.
- An undersized restore target returns an error instead of being silently grown and accepted.
- Incremental `CompressedData` is a valid, complete gzip stream after deterministic dense edits.

The packages compile independently so a missing helper cannot mask matching or memory behavior. No hidden grader tests were copied into this suite. It was designed after observing earlier failures and evaluated on frozen source copies; its detection rate is descriptive, not an unseen-test estimate.

| Archived candidates | Result |
| --- | ---: |
| Candidates checked | 12 |
| Canonically failing candidates caught by these checks | **7/8** |
| Canonically passing candidates rejected by these checks | **2/4** |
| Candidates passing all four packages | 3/12 |

Both rejected canonical passes are Nov 28 stock Wazero candidates. They return invalid or truncated gzip data despite passing the supplied grader. All three Nov 28 ADAPT Wazero failures are caught by these checks. One canonically failing stock candidate passes this limited suite: its failures concern incremental reconstruction, multiple modules and strict compressed size, which these probes do not fully cover. A limited gate is not a correctness proof.

| Cohort | Condition | Repeat | Canonical reward | API | Matching | Insufficient memory | Valid gzip |
| --- | --- | ---: | ---: | --- | --- | --- | --- |
| threecase-fast-20261128 | stock | 1 | 1 | pass | pass | pass | fail |
| threecase-fast-20261128 | adapt | 1 | 0 | fail (compile) | pass | pass | pass |
| threecase-fast-20261128 | stock | 2 | 0 | pass | pass | pass | pass |
| threecase-fast-20261128 | adapt | 2 | 0 | pass | pass | pass | fail |
| threecase-fast-20261128 | stock | 3 | 1 | pass | pass | pass | fail |
| threecase-fast-20261128 | adapt | 3 | 0 | pass | pass | fail | pass |
| wording-ablation-20261129 | original | 1 | 1 | pass | pass | pass | pass |
| wording-ablation-20261129 | explicit | 1 | 1 | pass | pass | pass | pass |
| wording-ablation-20261129 | explicit | 2 | 0 | fail (compile) | fail | fail | fail |
| wording-ablation-20261129 | original | 2 | 0 | pass | fail | pass | pass |
| wording-ablation-20261129 | original | 3 | 0 | pass | pass | fail | fail |
| wording-ablation-20261129 | explicit | 3 | 0 | pass | pass | fail | fail |

[Gate outcomes and source hashes](public-contract-gate/summary.json) · [API probe](public-contract-gate/sources/api.go.txt) · [Matching probe](public-contract-gate/sources/matching.go.txt) · [Memory probe](public-contract-gate/sources/memory.go.txt) · [Gzip probe](public-contract-gate/sources/gzip.go.txt)

To reproduce on a disposable copy of a Wazero candidate, put each linked source in its own directory `diagnostic_public_contract_api`, `diagnostic_public_contract_matching`, `diagnostic_public_contract_memory` or `diagnostic_public_contract_gzip`, named `contract_test.go`. From that candidate's module root run:

```sh
GOWORK=off go test -json -count=1 ./diagnostic_public_contract_api ./diagnostic_public_contract_matching ./diagnostic_public_contract_memory ./diagnostic_public_contract_gzip
```

These diagnostics used native darwin/arm64 Go 1.27.3 with network-disabled module lookup; canonical grading used linux/amd64 Docker. The gzip probe checks validity/completeness, not a particular delta format or strict size over every possible input. The memory probe checks error occurrence, not the full `ErrorCode` runtime behavior.

## What this settles

Literal removal of the task by context management does not explain these captured ADAPT failures: the full instruction is in every request. Presence is not evidence of attention or comprehension. The concrete matching, API and memory-contract defects are reproducible, and existing checks often did not exercise the new requirements.

The instruction-only pilot scored enabled 1/3 versus removed 0/3; the wording pilot scored original 1/3 versus explicit 1/3, with identity behavior 2/3 in each. These small pilots did not establish either proposed component as the cause. There is still no established systematic ADAPT-specific generation failure or general harness winner. [Prior controlled repairs and wording pilot](../restore-wording-2026-11-29-victor-p/CAUSE.md).

A concrete prevention experiment should explicitly authorize tests in both arms and require a public-contract validation gate before completion. This audit demonstrates that such checks can detect archived defects; it does not claim improved coding pass rates, because no new actors were run. Genuine context stress testing needs a separate run that reaches compaction and measures recovery of earlier evidence.

No new model calls, frozen candidate edits, canonical regrades or benchmark score changes were made. Publication contains metadata, public-contract probes and outcomes, not raw requests, response reasoning, credentials or private binaries.
