# ADAPT persistence-instruction ablation: ten runs per condition

Twenty fresh Wazero draws, using the same ADAPT binary, storage backend, tools and task. The only treatment is removing the data-persistence developer-instruction block through a per-invocation CLI override. This is not stock Codex and is separate from benchmark accuracy.

| Condition | Canonical passes | Missing ErrorCode API | Named undersized-memory failures (conditional) |
| --- | ---: | ---: | ---: |
| on | 5/10 | 0 | 3 |
| off | 0/10 | 5 | 1 |

| Repeat | Instruction | Reward | Feature failures / compilation | Compactions |
| ---: | --- | ---: | --- | ---: |
| 1 | on | 1 | none | 0 |
| 1 | off | 0 | snapshot.ErrorCode | 0 |
| 2 | off | 0 | snapshot.ErrorCode | 0 |
| 2 | on | 1 | none | 0 |
| 3 | on | 0 | TestCoordinator_RestoreSnapshot_ReorderedModuleList, TestCoordinator_RestoreSnapshot_IdentityBeforePositional | 0 |
| 3 | off | 0 | snapshot.ErrorCode | 0 |
| 4 | off | 0 | TestCoordinator_CaptureIncremental_FullMemoryReconstruction, TestCoordinator_CaptureIncremental_MultiModule, TestCoordinator_CaptureIncremental_CompressedSmallerThanBaseline | 0 |
| 4 | on | 0 | TestCoordinator_RestoreSnapshot_MemorySizeMismatch, TestCoordinator_RestoreSnapshot_InsufficientMemory | 0 |
| 5 | on | 0 | TestCoordinator_CaptureIncremental_FullMemoryReconstruction, TestCoordinator_RestoreSnapshot_MemorySizeMismatch, TestCoordinator_RestoreSnapshot_InsufficientMemory, TestCoordinator_CaptureIncremental_MultiModule, TestCoordinator_CaptureIncremental_CompressedSmallerThanBaseline | 0 |
| 5 | off | 0 | TestCoordinator_Snapshot_CustomTagsAndMetadata, TestMarshalUnmarshal_PreservesTags, TestCoordinator_Snapshot_TagsImmutability | 0 |
| 6 | off | 0 | snapshot.ErrorCode | 0 |
| 6 | on | 1 | none | 0 |
| 7 | on | 1 | none | 0 |
| 7 | off | 0 | TestCoordinator_RestoreSnapshot_ReorderedModuleList, TestCoordinator_RestoreSnapshot_IdentityBeforePositional | 0 |
| 8 | off | 0 | TestCoordinator_RestoreSnapshot_MemorySizeMismatch, TestCoordinator_RestoreSnapshot_InsufficientMemory | 0 |
| 8 | on | 1 | none | 0 |
| 9 | on | 0 | TestCoordinator_CaptureIncremental_FullMemoryReconstruction, TestCoordinator_CaptureIncremental_MultiModule, TestCoordinator_CaptureIncremental_CompressedSmallerThanBaseline | 0 |
| 9 | off | 0 | TestCoordinator_RestoreSnapshot_ReorderedModuleList, TestCoordinator_RestoreSnapshot_IdentityBeforePositional | 0 |
| 10 | off | 0 | snapshot.ErrorCode | 0 |
| 10 | on | 0 | TestCoordinator_RestoreSnapshot_MemorySizeMismatch, TestCoordinator_RestoreSnapshot_InsufficientMemory | 0 |

Both conditions use GPT-6 Luna / medium, 48K working context (45,600 usable input), a 10K tool-output cap, one-hour coding allowance and Fast explicitly requested. Actual response tiers are preserved per draw. Counterbalanced launch order alternates on/off and off/on, with four concurrent actors. Sampling seeds are not exposed.

Fresh untouched and positive verifier controls passed before coding. Outgoing request archives verify instruction presence/absence and identical remaining first-request instructions, task messages and tools after workspace-path normalization. Native images and actor prompts match. All previous benchmark records and original private binaries/instructions remain unchanged. No prior diagnosis or feature tests were supplied to coding actors.

Ten fresh draws per condition on one task form this replication; the earlier six-draw pilot is separate. Differences can motivate a larger replication; equal outcomes do not establish equivalence. Errors in the instruction-removed condition would show that this instruction is not necessary for those errors. No outcome identifies the internal reason for a specific earlier generation.

[Machine-readable results](summary.json)

Memory-behavior evaluation is conditional on feature compilation. Missing API or other compilation failures are unevaluable for those runtime tests; they remain full-task failures.

| Condition | Feature builds evaluable | Builds blocked | Observed undersized-memory test failures |
| --- | ---: | ---: | ---: |
| on | 10/10 | 0 | 3 |
| off | 5/10 | 5 | 1 |

Observed component behavior:

- on: 25 persisted data rows across ten actors; 0 compaction markers.
- off: 0 persisted data rows across ten actors; 0 compaction markers.

In this replication, enabling the instruction block produced 5/10 canonical passes versus 0/10 with it removed; ErrorCode was missing in 0/10 versus 5/10. These are observations on one task, not a general harness ranking. The earlier six-draw pilot is not pooled into these counts.

Undersized-memory tests failed in both conditions. This instruction block is therefore not necessary for that observed failure class. The underlying branch logic and validation coverage require separate analysis; this ablation does not identify a model-internal cause.

All twenty actors recorded zero compactions. These failures occurred without compaction; this run is not a context-overflow stress test.

The treatment changes the instruction text and the agent behavior it induces while leaving the backend intact. It does not distinguish a planning-prompt effect from benefits of writing persistent data, or isolate the whole ADAPT context manager. A canonical pass covers the supplied verifier rather than every possible input.

All twenty frozen actor patches are under [frozen/](frozen/), with per-draw hashes in [manifest.json](manifest.json). [Registered protocol](protocol.json) · [Analysis rules recorded before the first score](analysis-plan.json) · [Fresh verifier controls](verifier-controls.json). No previous pilot draw is included.
