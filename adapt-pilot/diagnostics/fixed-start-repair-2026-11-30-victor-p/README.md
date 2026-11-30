# Fixed-start repair and explicit validation case study

Four fresh actors receive the exact same frozen buggy Wazero implementation and original public task. Only an explicit request to write/run focused tests varies within each harness. One draw per cell; this is an exploratory repair case study, not a benchmark accuracy estimate or proof of a systematic harness effect.

| Harness | Instruction | Canonical repair reward | Public-contract checks | Test files in final patch | Visible go-test commands |
| --- | --- | ---: | --- | ---: | ---: |
| stock | normal | 0 | api: pass, matching: pass, memory: fail, gzip: fail | 0 | 3 |
| adapt | require-tests | 0 | api: pass, matching: pass, memory: fail, gzip: pass | 1 | 3 |
| adapt | normal | 0 | api: pass, matching: pass, memory: fail, gzip: fail | 0 | 3 |
| stock | require-tests | 0 | api: fail, matching: pass, memory: fail, gzip: fail | 1 | 3 |

The starting candidate previously failed all four targeted public-contract packages: API presence, identity matching, insufficient-memory rejection and gzip validity. It also failed canonical grading because ErrorCode was missing. No failure names, diagnostic tests, grader output or repair patch were given to the actors. Each coding container was initialized by applying the identical frozen source patch and verifying its Git tree before any model call.

The normal condition adds:

An existing implementation is already present in the project. Review and complete it so that it satisfies all public requirements above.

The require-tests condition additionally adds:

Write and run focused tests derived from these public requirements, fix any failures, and report the test commands and results before declaring completion.

Both harnesses retain their original base instruction restricting unsolicited testing. The added user request satisfies that condition; it does not replace private instructions, the context backend or model. All runs use GPT-6 Luna / medium, 48K working context (45,600 usable), 10K tool-output cap and one-hour allowance. Fast is requested, with actual service metadata recorded separately. Original dataset files, release binaries and older benchmark scores remain unchanged.

The same-image verifier controls are reused from the preceding validated pilot as infrastructure evidence; these are not additional coding outcomes. Canonical grading is linux/amd64 Docker. The independent public-contract probes run on copied frozen sources under native darwin/arm64 Go1.27.3, without changing canonical rewards. They are targeted checks, not complete correctness proofs.

One draw per cell cannot establish a causal effect averaged over model randomness. This experiment tests repair behavior on a selected failed starting point, not the cause of its original generation. Explicit testing changes authorization, emphasis and effort allocation together. Results must not be folded into original stock/ADAPT pass rates.

The integrity audit passed all 85 checks. All four actors recorded zero compactions; peak recorded input was 17,218–20,778 tokens, below the 45,600 usable budget. All 33 captured ADAPT responses reported default tier despite Fast being requested; stock actual response tier is unavailable.

[Detailed failure and controlled repair](CASE.md) · [Machine-readable results](summary.json) · [Independent probe results](public-contract-gate/summary.json)
