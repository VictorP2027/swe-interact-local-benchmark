# Follow-up design: separate instruction effects, storage effects and validation

This is a proposed protocol, not a completed experiment or an authorization to launch a new model campaign.

## Confirmatory question

Does the persistence-instruction effect replicate across held-out SWE-Interact single-turn tasks, and is any difference explained by organizational instruction content, actual persistence, or requirement validation?

The Wazero case and earlier inspected tasks belong to the exploratory set. They should not be relabeled as held-out evidence. Choose and publish a task-ID list before observing new outcomes. Select tasks by a documented rule that does not use prior success/failure, and report the task as the unit of generalization. A task-count or power justification must precede a claim of sufficient sample size.

## Phase A: instruction content under the same backend

Use standard ADAPT as the control. Compare its original persistence instruction with:

1. The same supported instruction-removal setting used in the present study.
2. A prewritten organization-only instruction that encourages a requirement checklist without requesting persistent storage.

Define and freeze the alternative instruction text before coding. Match other developer instructions, task messages, tools, model, reasoning effort, working budget, continuation policy and execution limits. Report prompt-length differences rather than assuming that similar length makes prompts equivalent.

This design can compare prompting strategies. It still cannot establish the benefit of the entire memory backend.

## Phase B: actual backend ablation, if supported

Obtain inspectable source or a documented backend switch. Hold the instruction text and model-visible tool contracts fixed where technically possible, and independently vary persistence behavior. Verify through logs that disabled storage is actually disabled and that enabled storage remains available.

Do not substitute filesystem permission failures, silent tool errors or an undocumented instruction override for a clean backend control. If equivalent tool behavior cannot be preserved, disclose those differences as part of the treatment.

## Phase C: public-contract validation

Compare standard completion with a predeclared requirement-validation step. Apply the same validation budget and feedback policy to every relevant harness arm.

Write checks from the public task specification before viewing new implementations or grading results. Keep canonical feature tests unavailable to coding actors. Record whether probes use task-specific oracle feedback. Do not describe post-feedback repair accuracy as from-scratch benchmark accuracy.

## Outcomes and execution

- Primary: canonical pass rate per task and condition; report task-level differences before any pooled summary.
- Secondary: API availability, runtime-contract failures among compilable candidates, compaction markers, actual request retention, persistence writes, token use and completion time.
- Distinguish compile-blocked runtime behavior from runtime passes.
- Keep sampling seeds explicit when available; record their absence otherwise.
- Randomize launch order within task/repetition blocks using a scheduling seed that is clearly distinct from a model seed.
- Request and record service tier; a requested priority tier is not evidence it was delivered.
- Freeze each patch and source archive before grading. Permit only documented infrastructure recovery, with interrupted generations retained separately.
- Run fresh positive and untouched verifier controls. Where the task is timing-sensitive, predeclare identical replay rules for every condition.

Estimate uncertainty at the task level for generalization claims. Within-task generation intervals can describe generation variability, but repeating a single task does not create a multi-task sample.

## Context-pressure extension

Vary the working budget in a separate blocked factor and measure actual compaction and truncation events. Use the benchmark's multi-turn track only with a common, recorded maintainer/user policy across arms. Do not infer long-horizon context stress from a low budget alone, or pool single-turn and interactive results.

## Release conditions

Publish the preselected task IDs, complete condition text when redistributable, build/configuration hashes, model settings, actual service tiers, verifier versions, every frozen patch and all exclusions. Keep new results distinct from the exploratory Wazero study and all post-feedback diagnostic repairs. Claims about a full ADAPT backend require the corresponding actual backend intervention.
