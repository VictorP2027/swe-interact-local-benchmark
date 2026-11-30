# The concrete failure path: unchecked restore contract

The strongest supported explanation of the observed code failures is incomplete contract validation. This four-cell experiment starts both harnesses from identical faulty code, explicitly requests tests in two cells, and then inspects the actual code and test coverage. It does not establish a model-internal cause or a systematic ADAPT disadvantage.

## A request for tests produced tests, but left the failing API untested

The ADAPT require-tests actor added two tests:

- `TestSnapshotCopiesCompareAndSerialization`: constructs internal `snap` objects directly and checks copies, diffs and serialization.
- `TestFullCompressedDataIsGzipOfConcatenatedMemory`: checks the full-snapshot gzip helper.

Neither test calls `Coordinator`, `CaptureSnapshot` or `RestoreSnapshot`. Both pass while the actual public restore error contract remains wrong. The actor's final answer described the changes as implemented and verified; it noted a separate compression-size edge case, but did not report the remaining restore error.

The unchanged failing branch is:

```go
for mem.Size() < uint32(len(d[match])) {
    if _, ok := mem.Grow(1); !ok {
        return errors.New("insufficient_memory")
    }
}
// Successful growth permits writing the snapshot and eventually returning nil.
```

The public task says that an insufficient restore target must produce `insufficient_memory`. Growing the target and returning nil violates that contract. Because the new tests bypass the Coordinator API, they never exercise this branch.

An isolated copy reproduced exactly the two canonical restore failures. Changing only the growth branch to return the specified error gave:

| Native diagnostic | Passing tests | Failing tests |
| --- | ---: | ---: |
| Actor output, unchanged | 78/80 | 2 |
| Replace growth with required error | **80/80** | **0** |

These counts include 78 supplied feature tests and the actor's two own tests. They are native darwin/arm64 diagnostics, not new canonical scores. [Minimal repair](diagnostics/required-memory/return-error.patch) · [Controlled measurements](diagnostics/required-memory/summary.json) · [Actor's frozen implementation and tests](patches/draw-02.patch).

## Controlled repair outcomes

| Harness | Request | Canonical reward | API probe | Matching probe | Memory probe | Gzip probe | Authored test files |
| --- | --- | ---: | --- | --- | --- | --- | ---: |
| stock | normal | 0 | pass | pass | fail | fail | 0 |
| adapt | require-tests | 0 | pass | pass | fail | pass | 1 |
| adapt | normal | 0 | pass | pass | fail | fail | 0 |
| stock | require-tests | 0 | fail | pass | fail | fail | 1 |

Each cell has one independent generation. A difference between cells cannot be attributed confidently to the instruction alone. The final source/patches and exact prompt treatment are included so the observed case can be inspected without treating four repairs as a benchmark pass rate.

Both normal-instruction actors retained the undersized-memory error and invalid gzip; their four-probe outcomes are identical. Stock's normal-instruction actor added no tests, ran existing package checks, and explicitly noted that the snapshot package had no existing tests. Thus this failure mode is not exclusive to ADAPT. [Stock normal frozen code](patches/draw-01.patch).

The stock require-tests actor also wrote two tests, for registry/context/chain helpers and serialization error handling. Neither references `RestoreSnapshot` or `ErrorCode`. Its own package tests passed while the canonical external consumer could not compile because the named exported helper was missing. The independent memory and gzip probes additionally fail even though the compile error masks those behaviors in the canonical suite. [Stock require-tests frozen code](patches/draw-04.patch).

All four repair outputs still contain the auto-growth branch and fail the independent insufficient-memory probe. Both explicit test requests produced test files, but neither produced a test of the core restore method. In this selected fixed-start case, the request changed testing activity without closing the shared coverage hole. The restore failure persisted after testing was explicitly authorized, so simply removing the shared testing restriction is insufficient as a remedy in this case.

## What is now established

1. The complete original task was available in 329/329 captured requests in the preceding input audit. Literal loss of the original requirement is unsupported for those runs.
2. The specific failure is an incorrect restore contract, not an unavailable memory API: the code deliberately calls `Memory.Grow`.
3. Simply requesting tests did not force coverage of that contract in the ADAPT case. The two authored tests inspect internal snapshot data and gzip, and never exercise Coordinator restore.
4. A targeted public-contract check exposes the error, and a minimal isolated code change removes both remaining feature failures.

This explains how the wrong implementation survived validation. It does not tell us why one stochastic generation chose it, or establish that ADAPT is systematically worse. Prior cohorts reversed ranking, and the same restore error survived stock's repair here. [Prior input-retention and public-contract audit](../input-retention-2026-11-30-victor-p/README.md).

The practical remedy suggested by this case is a completion gate that checks public API contracts individually, including failure paths, rather than accepting any passing test command as sufficient verification. The targeted gate used here still has incomplete coverage; this study does not claim a proven general generation improvement.

## Frozen reproduction artifacts

All four actors started from the same [starting implementation](patches/starting-implementation.patch), applied to the pinned original Wazero base in an isolated task image. Its Git tree and source hashes were verified before every actor. The original public instruction and execution environment are unchanged except for the common review-existing-code sentence and the registered testing request shown in the main report. No diagnostic tests, repair diff, grader feedback or failure names were supplied during coding.

Final frozen patches: [draw 1](patches/draw-01.patch), [draw 2](patches/draw-02.patch), [draw 3](patches/draw-03.patch), [draw 4](patches/draw-04.patch). All original benchmark candidates and scores remain unchanged.
