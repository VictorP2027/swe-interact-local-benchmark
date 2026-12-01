# Ten fresh stock Codex Wazero reference runs

Stock passed **1/10 (10.0%)**. All ten are fresh first-attempt generations.

| Condition / cohort | Canonical passes | Missing ErrorCode |
| --- | ---: | ---: |
| Stock, later follow-up | 1/10 | 2/10 |
| Standard ADAPT, earlier instruction study | 5/10 | 0/10 |
| ADAPT instruction removed, earlier study | 0/10 | 5/10 |

All conditions use GPT-6 Luna / medium, 48K working context (45,600 usable), a 10K tool-output cap, one-hour coding allowance, the same original actor task prompt, pinned image, task terminal transport and canonical verifier. Fresh untouched/known-good controls scored 0/1 before the stock actors. Fast is requested; actual stock response tier is unknown because its HTTP responses are not captured.

Stock is a separately collected whole-harness reference after the twenty ADAPT outcomes were known. It is not a randomized or interleaved third arm. Native stock store/load helpers are enabled; both ADAPT conditions disable them. These differences prevent attributing a stock/ADAPT contrast to a single mechanism. The ADAPT instruction-enabled versus removed comparison remains the original component ablation.

Runtime memory behavior is evaluable in 8/10 stock candidates; 2 builds are blocked. Named undersized-memory tests fail in 2 evaluable candidates. Compilation failures are not counted as successful runtime behavior. Stock actors with native compaction: 0/10.

| Repeat | Reward | Failure / compilation |
| ---: | ---: | --- |
| 1 | 1 | none |
| 2 | 0 | TestCoordinator_RestoreSnapshot_ReorderedModuleList, TestCoordinator_RestoreSnapshot_IdentityBeforePositional |
| 3 | 0 | TestCoordinator_RestoreSnapshot_MemorySizeMismatch, TestCoordinator_RestoreSnapshot_InsufficientMemory |
| 4 | 0 | TestCoordinator_CaptureIncremental_FullMemoryReconstruction, TestCoordinator_CaptureIncremental_MultiModule, TestCoordinator_CaptureIncremental_CompressedSmallerThanBaseline |
| 5 | 0 | TestCoordinator_CaptureIncremental_FullMemoryReconstruction, TestCoordinator_RestoreSnapshot_ReorderedModuleList, TestCoordinator_CaptureIncremental_MultiModule, TestCoordinator_CaptureIncremental_CompressedSmallerThanBaseline, TestCoordinator_RestoreSnapshot_IdentityBeforePositional |
| 6 | 0 | snapshot.ErrorCode |
| 7 | 0 | snapshot.ErrorCode |
| 8 | 0 | TestCoordinator_CaptureIncremental_FullMemoryReconstruction, TestCoordinator_CaptureIncremental_MultiModule, TestCoordinator_CaptureIncremental_CompressedSmallerThanBaseline |
| 9 | 0 | TestCoordinator_CaptureIncremental_FromIncrementalBaseline, TestCoordinator_RestoreSnapshot_ReorderedModuleList, TestCoordinator_RestoreSnapshot_IdentityBeforePositional |
| 10 | 0 | TestCoordinator_RestoreSnapshot_MemorySizeMismatch, TestCoordinator_RestoreSnapshot_InsufficientMemory |

All ten frozen patches are in [frozen/](frozen/). [Summary](summary.json) · [Manifest](manifest.json) · [Protocol](protocol.json) · [Fresh verifier controls](verifier-controls.json). Older candidates and scores are unchanged.
