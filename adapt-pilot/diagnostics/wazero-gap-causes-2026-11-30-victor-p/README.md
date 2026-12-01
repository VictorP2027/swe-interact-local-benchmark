# Code-level causes of the Wazero stock/ADAPT score differences

This addendum distinguishes observable program defects from an explanation of why a model generated them. It adds no coding-model calls and changes no original score.

## Latest local cohorts

The latest selected-task cohorts scored stock 1/10 and standard ADAPT 5/10. Stock was a later whole-harness follow-up, not a randomized third arm. The implementation failures differ; the rates do not identify a universally better harness.

| Recorded failure class | Stock | Standard ADAPT |
| --- | ---: | ---: |
| Missing ErrorCode API | 2/10 candidates | 0/10 candidates |
| Identity-before-position tests | 3/8 compilable | 1/10 compilable |
| Incremental snapshot tests | 4/8 compilable | 2/10 compilable |
| Undersized-memory tests | 2/8 compilable | 3/10 compilable |

Failure classes overlap. The stock API omissions block runtime evidence in two candidates; they are not successful memory or compression implementations. ADAPT has more observed memory-test failures in this sample, despite more full-task passes overall. These small conditional counts are descriptive.

## Controlled interventions on current frozen stock programs

| Candidate | Isolated change | Before | After |
| --- | --- | ---: | ---: |
| stock2 | Identity matching before positional fallback | 76/78 tests | 78/78 tests |
| stock4 | Indexed-change compression instead of full-memory recompression | 75/78 tests | 78/78 tests |
| stock6 | Add only missing ErrorCode helper | Compilation blocked | 73/78 tests |
| stock7 | Add only missing ErrorCode helper | Compilation blocked | 75/78 tests |

**Identity ordering:** stock repeat 2 chose array position immediately whenever module counts matched. This writes snapshot data into the wrong module when a complete restore list is reordered. Trying captured-reference identity first removes both failing identity tests, with capture, compression and memory-write code unchanged. [Minimal diff](stock2-repair.patch).

**Incremental payload:** stock repeat 4 recompressed the full memory instead of encoding the changes. This violated the supplied incremental-size checks even though Data retained reconstructed memory. Compressing indexed changed-byte records removes the three observed failures. No artificial size clamp, baseline corruption or truncation is used. The fix settles these sparse-change tests; it does not guarantee a smaller payload for arbitrary dense changes. [Minimal diff](stock4-repair.patch).

**API omission masked more defects:** API-only additions in stock repeats 6/7 unblock compilation but do not make either program pass. Repeat 6 then fails two memory-error tests and three incremental tests; repeat 7 fails three incremental tests. In repeat6, inspection also finds automatic memory growth and a fallback that copies baseline compressed bytes then flips the last byte. These are generated implementation choices, not evidence of a missing task prompt. [API-only diff6](stock6-repair.patch) · [API-only diff7](stock7-repair.patch).

## Why stock passed in two earlier local pairs

In the host’s Nov 28 Wazero repeat1 and repeat3 pairs, stock passed and ADAPT failed. Previously completed isolated native controls reproduced those recorded failure patterns:

| Earlier local ADAPT candidate | Isolated change | Before | After |
| --- | --- | ---: | ---: |
| Repeat 1 | Add missing ErrorCode API only | Compilation blocked | 78/78 tests |
| Repeat 3 | Reject undersized target instead of growing it | 76/78 tests | 78/78 tests |

These establish concrete code-level reasons for those earlier local stock-only wins. They are different generations from the latest ten-per-condition study. They do not explain every task in another researcher’s aggregate, nor why the model chose a particular program. [Earlier controls](earlier-adapt-controls.json) · [API repair](earlier-adapt-r1-repair.patch) · [Memory repair](earlier-adapt-r3-repair.patch). The two original host-generated patches are under [frozen/](frozen/).

## What can and cannot be attributed

The apparent reversal reflects different generated implementations and different experimental scopes. Stock’s additional API, identity and incremental failures explain its lower measured score in the latest local cohort. ADAPT’s API omission and wrong undersized-memory policy explain the two earlier local pairs through controlled code changes. Neither observation proves that the context-manager backend caused a model to choose those implementations.

All thirty recent coding generations recorded zero native compactions. This supplies no evidence for compaction-induced task loss in these cohorts. It does not exclude attention failures, other context transformations or requirement-tracking errors.

The instruction-only study remains standard ADAPT 5/10 versus instruction-removed 0/10 under the same backend. That intervention changes instructions and downstream persistence behavior together; it does not separate planning-prompt effects from storage benefits. Stock’s native helpers differ, its actual served tier is unknown, and it ran later. No model sampling seed is exposed.

## Diagnostic validity and scope

The four stock originals reproduced their canonical failure patterns under native darwin/arm64 Go 1.27.3 before repairs. An untouched latest ADAPT passing candidate passed 78/78 as a positive control. Nine native test invocations cover five originals/controls and four repairs, with module network disabled. These new repaired copies were not counted as original canonical passes or new coding accuracy. Original result, patch and source hashes remain unchanged.

Private external comparison records inspected during the investigation are excluded from this public bundle. Any explanation of a broader cross-task aggregate needs its own task/trajectory evidence and should not be inferred from this single case.

[Machine-readable summary](summary.json) · [Original sources and hashes](source-manifest.json) · [Research note](../../research-notes/before-compaction-2026-11-30-victor-p/README.md).
