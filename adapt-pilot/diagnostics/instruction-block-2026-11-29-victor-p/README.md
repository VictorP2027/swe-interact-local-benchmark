# ADAPT persistence-instruction component pilot

Six fresh Wazero draws, using the same ADAPT binary, storage backend, tools and task. The only treatment is removing the data-persistence developer-instruction block through a per-invocation CLI override. This is not stock Codex and is separate from benchmark accuracy.

| Condition | Canonical passes | Missing ErrorCode API | Undersized-restore failures |
| --- | ---: | ---: | ---: |
| on | 1/3 | 1 | 0 |
| off | 0/3 | 0 | 0 |

| Repeat | Instruction | Reward | Feature failures / compilation | Compactions |
| ---: | --- | ---: | --- | ---: |
| 1 | on | 0 | TestCoordinator_RestoreSnapshot_ReorderedModuleList, TestCoordinator_RestoreSnapshot_IdentityBeforePositional | 0 |
| 1 | off | 0 | TestCoordinator_RestoreSnapshot_ReorderedModuleList, TestCoordinator_RestoreSnapshot_IdentityBeforePositional | 0 |
| 2 | off | 0 | TestCoordinator_CaptureIncremental_FullMemoryReconstruction, TestCoordinator_CaptureIncremental_MultiModule, TestCoordinator_CaptureIncremental_CompressedSmallerThanBaseline | 0 |
| 2 | on | 1 | none | 0 |
| 3 | on | 0 | snapshot.ErrorCode | 0 |
| 3 | off | 0 | TestCoordinator_RestoreSnapshot_ReorderedModuleList, TestCoordinator_RestoreSnapshot_IdentityBeforePositional | 0 |

Both conditions use GPT-6 Luna / medium, 48K working context (45,600 usable input), a 10K tool-output cap, one-hour coding allowance and Fast explicitly requested. Actual response tiers are preserved per draw. Counterbalanced order is on/off, off/on, on/off. Sampling seeds are not exposed.

Fresh untouched and positive verifier controls passed before coding. Outgoing request archives verify instruction presence/absence and identical remaining first-request instructions, task messages and tools after workspace-path normalization. Native images and actor prompts match. All previous benchmark records and original private binaries/instructions remain unchanged. No prior diagnosis or feature tests were supplied to coding actors.

## What the rapid iterations established

Removing the persistence block did not improve this pilot: enabled 1/3, removed 0/3. The intervention changed actual behavior: enabled draws persisted 4, 4 and 1 data rows, while removed draws persisted none. All six had zero compactions. The missing ErrorCode API occurred in one enabled draw and no removed draws; that single event is insufficient to attribute API omissions to the instruction block.

The strongest concrete mechanism is a shared implementation shortcut. In the first pair, both conditions generated this wrong rule: **if module counts match, use array position; otherwise try identity**. The task specifies **try identity first, then use position only for unmatched targets when counts match**. This causes memory to be restored into the wrong module when callers reorder a complete module list. An earlier stock run (Nov 24, Wazero repeat 2) also failed these same identity checks, so the error is not unique to ADAPT.

On isolated copies, changing only that matching order moved both first-pair candidates from **76/78 to 78/78** feature passes. Native Mac controls first reproduced the canonical Linux failure patterns; no original candidate or grade changed. [Controlled repair results](diagnostics/identity-first/summary.json) · [Enabled repair](diagnostics/identity-first/on-identity-first.patch) · [Removed repair](diagnostics/identity-first/off-identity-first.patch).

A concrete engineering gap remains: completion should require evidence for each requested API and behavior, rather than an implemented status plus compilation of a package with no feature tests. A checklist backed by client/API compilation and behavior probes could address this gap; that remedy has not been measured as a new harness condition in this pilot.

The sole canonical pass, enabled repeat 2, also passed an additional gzip-validity probe. That does not establish full correctness: on dense changes its incremental payload is 232,940 bytes versus a 106-byte baseline, violating the written strict-smaller condition for that additional input. This illustrates the limits of the supplied tests. [Additional probe](diagnostics/gzip-validity/summary.json).

Three draws per condition on one task are a component pilot. Differences can motivate a larger replication; equal outcomes do not establish equivalence. Errors in the instruction-removed condition would show that this instruction is not necessary for those errors. No outcome identifies the internal reason for a specific earlier generation.

[Machine-readable results](summary.json)
