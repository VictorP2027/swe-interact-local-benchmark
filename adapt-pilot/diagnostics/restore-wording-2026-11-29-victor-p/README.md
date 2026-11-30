# Restore-rule wording pilot

Six fresh full Wazero draws using unchanged normal ADAPT. Only the restore-matching paragraph changes: original prose versus equivalent explicit ordered steps. Task semantics, model, tools and budgets remain fixed. This is a post-feedback wording-sensitivity diagnostic, separate from benchmark accuracy.

| Condition | Identity rule passes | Identity rule failures | Unevaluable | Full canonical passes |
| --- | ---: | ---: | ---: | ---: |
| original | 2 | 1 | 0 | 1/3 |
| explicit | 2 | 1 | 0 | 1/3 |

The primary probe checks actual module memory after restoring a reversed complete module list. It also checks positional fallback for new full-set targets and skipping unmatched partial targets. It never calls ErrorCode, so an unrelated missing helper does not mask identity behavior. Known wrong code failed only the identity check; a known corrected copy passed all three probe checks before model draws. These native Mac diagnostic probes do not change canonical Linux scores.

| Pair | Wording | Identity property | Canonical reward | Canonical feature failures |
| ---: | --- | --- | ---: | --- |
| 1 | original | pass | 1 | none |
| 1 | explicit | pass | 1 | none |
| 2 | explicit | fail | 0 | snapshot.ErrorCode |
| 2 | original | fail | 0 | TestCoordinator_RestoreSnapshot_ReorderedModuleList, TestCoordinator_RestoreSnapshot_IdentityBeforePositional |
| 3 | original | pass | 0 | TestCoordinator_RestoreSnapshot_MemorySizeMismatch, TestCoordinator_RestoreSnapshot_InsufficientMemory, TestCoordinator_CaptureIncremental_CompressedSmallerThanBaseline |
| 3 | explicit | pass | 0 | TestCoordinator_RestoreSnapshot_MemorySizeMismatch, TestCoordinator_RestoreSnapshot_InsufficientMemory |

All coding actors use GPT-6 Luna / medium, 48K working context (45,600 usable), 10K tool-output cap, one-hour coding allowance, Fast requested and actual tier recorded separately. The same ADAPT binary, backend and full persistence instruction stay enabled. Output slots are opaque draw IDs. Condition order is original/explicit, explicit/original, original/explicit. Sampling seeds are not exposed.

Actual outgoing first requests verify the expected paragraph, identical remaining developer/tool instructions, and identical user messages after canonicalizing the one paragraph and ephemeral workspace path. Native base actor-prompt hashes refer to the unmodified source task; the separate actual prompt hashes in this report record the real paragraph intervention. Canonical grader and task dataset files were never changed. Same-image verifier controls are reused from the immediately preceding validated component pilot, explicitly as infrastructure evidence, never as coding outcomes.

Three draws per condition on one task are a limited pilot. This may detect wording sensitivity but cannot establish a general harness effect or the internal cause of a particular earlier generation. Primary identity behavior and secondary full-task scores must be interpreted separately. The explicit wording changes format, emphasis and length together while retaining the same requested behavior.

[Machine-readable outcomes](summary.json) · [Code defect and causal evidence](CAUSE.md)

## Exact prompt intervention

Original:

> For restore matching, first try reference identity (same pointer as captured), then fall back to positional order when the restore count equals the snapshot module count. When fewer modules are provided, each is matched by identity only; unmatched modules are silently skipped and RestoreSnapshot returns nil even if no modules matched.

Explicit:

> For restore matching, apply these ordered steps to each target module: (1) Search all captured modules for the same reference identity (same pointer), regardless of whether the counts are equal. If found, use that captured module. (2) Only when no identity match was found AND the restore count equals the snapshot module count, use the target position as fallback. Equal counts must never override an identity match. (3) When the restore count is smaller, silently skip unmatched targets. RestoreSnapshot returns nil even if no targets matched.
