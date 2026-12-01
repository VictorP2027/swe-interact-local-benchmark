# Wazero stock/ADAPT context ablation: ten repeats per cell

Status: **complete**; scored and independently probed **40/40**.

| Harness | Working context | Full canonical passes | Exact memory-error contract passes | Runtime error passes / evaluable | Actors with compaction |
| --- | ---: | ---: | ---: | ---: | ---: |
| stock | 24,000 | 0/10 | 0/10 | 0/10 | 0/10 |
| stock | 48,000 | 0/10 | 0/10 | 2/8 | 0/10 |
| adapt | 24,000 | 0/10 | 0/10 | 1/10 | 4/10 |
| adapt | 48,000 | 0/10 | 0/10 | 0/10 | 0/10 |

All actors start from the identical frozen buggy Wazero tree and receive the original public task plus the same request to review/complete the existing implementation. There is no explicit test-request intervention. Only context budget varies within each stock/ADAPT harness. This is a selected fixed-start repair study, not original benchmark accuracy.

GPT-6 Luna / medium; 24K or 48K working budget (22,800 or 45,600 usable; these are imposed working budgets, not the backbone maximum), 10K tool-output cap, one-hour allowance, initial concurrency 2. A user-requested speed amendment may raise concurrency to 4; its exact activation is recorded in the manifest. Fast is requested and actual response tier is reported separately. No exposed model sampling seed. Repeats alternate balanced cross-arm launch waves.

Primary: an undersized target must return an error with ErrorCode equal to insufficient_memory. The separate runtime error probe does not depend on the helper, so a missing API does not hide the wrong nil-error behavior. API/build failures count as failed full primary contracts. A library build failure makes the separate runtime probe unevaluable; that probe reports passes over evaluable cases, with missing counts recorded separately. Additional API, identity and gzip checks remain targeted, not complete correctness proofs.

Fresh positive/untouched grader controls are validated for each isolated budget configuration. The native runner source files are byte-for-byte copies; only context_window changes in configuration. Binaries, model catalog, original candidates and older benchmark grades remain unchanged.

Canonical grading uses Linux/amd64. Independent public-contract probes use copied frozen source under native darwin/arm64 Go1.27.3 with module network disabled; they never feed back into actors or modify canonical scores. Actual compaction events and input peaks are recorded. A 24K limit is not proof that context pressure occurred.

[Machine-readable status](status.json) · [Manifest](manifest.json) · [Full summary](summary.json)

Recorded agent input includes cached input and is cumulative across model calls; it is not the context window or a dollar-cost estimate. Native coding duration excludes grading and is measured under the recorded concurrency schedule (initial2, up to4 after the user speed amendment); this is not a controlled latency comparison. Exploratory per-cell resource summaries, added after initial scores, are in status.json; actual stock response tier remains unobserved.

The full-task and exact-contract results do not establish that either harness is generally better or that the harnesses are equivalent. This selected repair case can have a floor effect: several independent requirements remain broken. Runtime-only error handling is a narrower outcome and does not count as a full contract pass.

Recorded compaction affected 4/40 actors. For compacted actors with request captures, the complete original task remained present in 97/97 captured requests. This provides no evidence of literal task removal in those captures; it does not rule out failures to use available information.

Actors added test files in 0/40 cases. Both arms receive the same native testing instructions, and this comparison has no explicit request to add tests. Test-coverage differences cannot be attributed specifically to ADAPT from these results.

The harness comparison includes the released ADAPT integration and its recorded store/load setting. It does not isolate a single ADAPT heuristic or establish equivalence to every mechanism described in the paper. A cause inside the model remains unproven.

Independent secondary contract checks (passes / scored candidates; build failures count as failures here):

| Harness | Working context | API | Identity matching | Gzip |
| --- | ---: | ---: | ---: | ---: |
| stock | 24,000 | 1/10 | 10/10 | 1/10 |
| stock | 48,000 | 1/10 | 8/10 | 2/10 |
| adapt | 24,000 | 5/10 | 10/10 | 4/10 |
| adapt | 48,000 | 4/10 | 10/10 | 4/10 |

These checks can reveal mixed strengths even when the full task score is zero. They are diagnostics on one frozen starting implementation and must not be extrapolated to the 25-task benchmark.

The concrete code bug is separately resolved with a new regression: native 81/81 tests and canonical Linux reward 1. This manual result is excluded from all actor counts. [Fix and verification](resolution/README.md).

All 40 frozen actor patches are under [frozen/](frozen/); per-draw hashes and cell assignments are in the manifest. [Registered protocol](protocol.json).
