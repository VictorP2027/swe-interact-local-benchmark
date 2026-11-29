# Matched-case verifier review

This review uses frozen new candidates and their canonical verifier results. No repairs, diagnostic patches, feedback, regrading or additional benchmark outcomes are introduced. Repetition numbers identify independent draws; model seed and temperature are unavailable.

## Same outcome: deepswe_kcp-go-multiplexed-kcp-streams, repetition 3

| Arm | Reward | Baseline exits | Feature exits | Observed compactions |
| --- | ---: | --- | --- | ---: |
| stock | 1 | 0 | 0 | 0 |
| adapt | 1 | 0 | 0 | 0 |

stock passes both supplied verifier stages. [Frozen patch](passing-artifacts/current-kcp-stock-repeat-3/implementation.patch) · [Recorded verifier summary](passing-artifacts/current-kcp-stock-repeat-3/verifier-summary.json).

adapt passes both supplied verifier stages. [Frozen patch](passing-artifacts/current-kcp-adapt-repeat-3/implementation.patch) · [Recorded verifier summary](passing-artifacts/current-kcp-adapt-repeat-3/verifier-summary.json).

## Different outcomes: deepswe_wazero-multi-module-snapshots, repetition 1

| Arm | Reward | Baseline exits | Feature exits | Observed compactions |
| --- | ---: | --- | --- | ---: |
| stock | 1 | 0 | 0 | 0 |
| adapt | 0 | 0 | 1 | 0 |

stock passes both supplied verifier stages. [Frozen patch](passing-artifacts/current-wazero-stock-repeat-1/implementation.patch) · [Recorded verifier summary](passing-artifacts/current-wazero-stock-repeat-1/verifier-summary.json).

adapt fails the supplied verifier.

- Feature compilation reports undefined symbol `snapshot.ErrorCode`.

## Post-freeze source inspection

Post-freeze source inspection only; no edits, actor feedback, tests or regrading.

**deepswe_wazero-multi-module-snapshots, repetition 1, stock**: CaptureIncremental initially gzip-compresses change records, but replaces the result with []byte{0} when its length is not smaller than the baseline compressed bytes. That fallback is not a gzip representation of the delta. Restore uses separately retained full-memory data; canonical verifier success does not establish a valid compressed round trip.

Frozen patch SHA-256: `d50ecc4789a360526af08adb6c1fdf8914e56bba98250a79f3fc383b08fb7b38`.

**deepswe_wazero-multi-module-snapshots, repetition 3, stock**: CaptureIncremental gzip-compresses indexed change records, but truncates that gzip payload to baseline compressed length minus one when it is not smaller. Arbitrary truncation can destroy the compressed stream; separately retained full memory is used for restoration. This source inspection limits what its canonical pass establishes; no additional test or regrading was performed.

Frozen patch SHA-256: `1a01a95d5e56eb2d36cb097448d8b00163eefdbb5f8ad46965d10290516b83ca`.

## Missing canonical grades

1 frozen coding draw(s) have no completed canonical grade and are excluded from scored denominators. No timeout is converted to zero.

- deepswe_kombu-single-active-consumer-priority, repetition 3, stock: native status `grading`; 2 recorded outer verifier timeout(s). Last emitted verifier lines: ['t/unit/transport/test_filesystem.py::test_FilesystemTransport::test_produce_consume ', 't/unit/transport/test_filesystem.py::test_FilesystemTransport::test_produce_consume ']. Frozen patch SHA-256 `bd603c5c123bc320402c38d131e297acc4b5fa8321d9b3c7ef5beb37785f7425`.

## Context, tier and interpretation

All actors use GPT-6 Luna / medium, 48K working context (45,600 usable input), a 10K tool-output cap and one-hour coding allowance. **0/18** completed actors have observed compaction markers. The context cap alone does not demonstrate a context-retention stress test.

Fast was explicitly requested in both arms. Across 192 captured ADAPT requests, response-tier counts are `{"default": 192}`. Stock response-tier capture is unavailable. A requested tier does not establish acceleration.

The verifier identifies implementation/API behaviors that pass or fail. It does not establish that an ADAPT memory heuristic caused an outcome. These single-turn repetitions do not isolate a context-management effect; such a claim requires a controlled ablation and evidence that earlier information must be recovered across compaction.

A canonical pass is test-suite success. The previous Nov 27 matched Wazero pair contained compression fallbacks that did not encode the new delta despite passing tests. That earlier source-review finding is not automatically transferred to these new candidates; frozen patches remain available for review.

[Full results](README.md) · [All draws and settings](manifest.json) · [Passing patches](passing-artifacts/README.md)
