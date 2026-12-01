# Repairing the two failed ADAPT Wazero candidates

Specific public-check feedback repaired both selected original failures in one round each. The original standard-ADAPT generation result remains 1/3. This is a posthoc repair diagnostic, not an updated benchmark accuracy estimate.

| Original failed candidate | Before | Generic failure notice | Specific public-check feedback |
|---|---|---|---|
| Enabled repeat 1 | 76/78; incorrect identity priority | 77/78; 2 repair(s) | 78/78; 1 repair(s) |
| Enabled repeat 3 | Compilation blocked; missing ErrorCode | 78/78; 2 repair(s) | 78/78; 1 repair(s) |

Canonical successes: generic 1/2; specific 2/2. Each cell has one draw. Do not interpret these as population success-rate estimates.

Both conditions use standard ADAPT, GPT-6 Luna / medium, 48K context, a 10K output cap, the same frozen starting candidate within each case, and at most two repair invocations. Both know that public verification failed and may write/run focused tests. Only the specific condition receives failing check names and output. Each repair invocation starts a fresh model context in the same persistent coding container. Canonical grading follows the final freeze and is never returned to the agent. Fast was requested; captured actual responses reported default.

Neither original generation compacted. The concrete defects were incorrect identity priority and a missing exported API, with an additional incremental-size defect masked by compilation. The saved verification record accepted a successful package test command despite no snapshot test files. Persisting a task-state record did not enforce behavioral verification. [Failure analysis](CAUSE.md).

## Stronger completion checks after code review

The first specific repair passed78/78 but imposed an unrequested source-uniqueness restriction. Two new mixed/repeated-target tests exposed it. This follow-up was authored after registration and does not change the four-cell outcome. An isolated branch-only correction passes all nine strengthened groups. A separate ADAPT follow-up also repairs it in one additional round, passes all nine public groups (twelve test functions), and passes78/78 in the original verifier. The second specific candidate independently passes the stronger pack.

[Version-two public contract pack](hardened-pack/pack.json) · [Posthoc follow-up](followup/public-summary.json) · [Original controller](../../tools/contract-guard-2026-11-30/README.md)

Use the existing controller with this version-two pack for future Wazero runs. It adds the new group while retaining the earlier eight. No private ADAPT binary or context-manager implementation is changed. These checks remain finite; arbitrary chains and concurrency are not certified.

## Limits

Two selected cases and one draw per condition cannot establish a general ADAPT advantage or a statistically replicated feedback effect. Public checks were designed after examining failures. The generic control is a verification-gated repair condition, not untreated ADAPT. The new matching tests and follow-up are separate posthoc evidence. Original benchmark scores and the forty-run repair ablation are unchanged. Raw model traces, private runner code and private instructions are excluded.
