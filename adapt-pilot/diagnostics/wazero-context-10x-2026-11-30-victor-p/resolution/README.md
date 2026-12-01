# Resolution of the undersized-memory contract

The manually corrected candidate rejects a restore target whose memory is smaller than the snapshot instead of growing it and returning success. The new public regression instantiates a two-page source and a one-page target, then requires a non-nil error with ErrorCode equal to insufficient_memory.

| Native controlled stage | Passing tests | Failing tests |
| --- | ---: | ---: |
| Original quoted ADAPT candidate | 78/80 | 2 |
| Original plus new regression | 78/81 | 3 |
| Minimal branch fix plus regression | **81/81** | **0** |

The original 80 include 78 supplied feature tests and 2 actor-written tests. The new regression adds one. Native checks use darwin/arm64 Go1.27.3. The combined corrected patch is also independently verified by the original canonical Linux/amd64 grader with reward **1**. That grader selects its original task test-name prefixes; the new regression is tested by the independent native run and verified as present in the frozen Linux source.

This is a manual post-feedback resolution of a concrete candidate. It is not one of the 40 fresh actors, was not supplied to any of them, and changes none of their scores. It establishes the contract fix, not an internal cause of a model generation or universal correctness.

Artifacts:

- [Full corrected implementation patch](full-implementation.patch), applied directly to the pinned original Wazero base.
- [Minimal memory fix and regression delta](memory-contract-fix-and-regression.patch), applied after the [quoted actor implementation](actor-before-fix.patch).
- [Public regression test](restore_contract_regression_test.go.txt).
- [Native controlled verification](native-verification.json).
- [Canonical Linux verification](linux-verification.json).

The ablation itself uses the separate [starting implementation](../starting-implementation.patch); each of its 40 actors receives identical initial code and normal public instructions. Do not substitute the corrected patch into that comparison.
