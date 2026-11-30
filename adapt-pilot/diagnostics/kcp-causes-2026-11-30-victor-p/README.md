# Why ADAPT scored higher on KCP in the three batches

The overall matched score difference came entirely from KCP: stock passed 1/9 and ADAPT 5/9. Wazero tied 3/9 each; Kombu produced no passes. The four ADAPT-only KCP results have identifiable implementation/test mechanisms. Three paired cases contain reproducible concurrency/lifecycle defects in stock; the fourth is a timing-sensitive counter test that also sometimes fails for the paired ADAPT implementation.

These are code-level explanations of the recorded results, not proof that ADAPT's context manager caused better reasoning. All 18 KCP actors used GPT-6 Luna / medium with a 48K working budget; 180/180 captured ADAPT requests retained the full task, and no KCP actor recorded compaction.

## The four ADAPT-only paired results

| Batch / repeat | Recorded stock failure | Controlled observation |
| --- | --- | --- |
| Nov 24 /1 | Future read deadline never wakes a blocked read; other lifecycle/counter failures also occur | Add a deadline-expiry wakeup: selected deadline test changes from timeout to pass; paired ADAPT passes |
| Nov 27 /1 | Both-closed drained streams remain in the map; counter failure also occurs | Call existing cleanup after receiving remote close: all three selected cleanup failures change to passes; paired ADAPT passes |
| Nov 27 /3 | Only SNMP data-counter test fails in the original grade | Untouched stock passes13/20 targeted replays, paired ADAPT19/20; test-only counter synchronization makes unchanged stock pass20/20 |
| Nov 28 /1 | Basic open/accept/echo hangs | Reader waits on a different notification primitive from the one data arrival signals; consistent notification changes selected test from timeout to pass; paired ADAPT passes |

The targeted fixes do not claim the whole faulty candidate is corrected. Other failures remain in some of these candidates. [Complete original failure inventory](inventory.json).

## Reproducible concurrency defects

**Missing deadline-expiry notification.** The Nov 24 stock reader checks whether its deadline has expired and then waits on `sync.Cond`. Setting a future deadline broadcasts once, but nothing wakes the wait when the deadline subsequently expires. A timer that broadcasts at expiry makes `TestMuxReadDeadlineTimeout` pass. The original times out even with an 8-second test deadline; its canonical grade timed out at 120 seconds. [Minimal diagnostic patch](stock-deadline-wakeup.patch).

**Missing remote-close cleanup.** The Nov 27 repeat 1 stock code already contains `maybeRemove`, with the correct both-closed-and-drained predicate. It calls it on local close and draining reads, but not after a remote-close transition. If local close occurs first and remote close finishes the condition, the stream leaks in the session map. Calling cleanup after that transition fixes `NumStreamsDecreasesAfterClose`, `StreamNotRemovedUntilBothClosed` and `StreamRetainedUntilDataDrained`. [Minimal diagnostic patch](stock-remote-close-cleanup.patch).

**Mismatched reader wakeup.** The Nov 28 stock `Read` waits on `deadlineChanged`, while incoming data only broadcasts a condition variable. The reader can remain asleep with data already buffered. Making state changes signal the channel on which it waits fixes `TestMuxOpenAcceptAndEcho`. [Notification patch](stock-reader-wakeup.patch).

For all three cases, an untouched paired ADAPT candidate passes the same selected tests. [Controlled deadline/cleanup results](lifecycle-summary.json) · [Echo and counter results](replay-summary.json).

## The counter result is timing-sensitive

The SNMP test sends 17 payload bytes and a 10-byte reply. It waits for a stream-close counter, then immediately expects `MuxBytesSent == 27`. In these implementations, byte counts update after the underlying connection's `Write` returns, while a close counter can become visible before the final byte-counter update. A snapshot can therefore see 17 instead of 27 even though the reply has been delivered.

We replayed the exact frozen candidates in separate Go processes, alternating stock and ADAPT order:

| Diagnostic condition | Passing separate-process replays |
| --- | ---: |
| Original stock code / original counter test | **13/20** |
| Original paired ADAPT code / original counter test | **19/20** |
| Original stock code / wait for byte counters before sampling | **20/20** |

The synchronization condition changes only the diagnostic test; candidate code is unchanged. An additional untouched-stock replay passed all 30 mux feature tests. Thus its original grade 0 is not a stable invariant of that frozen implementation under repeated execution. Its original recorded grade remains 0; this study does not retroactively regrade it.

These fractions are diagnostic replays in the current environment, not coding-model pass rates or estimates of the original grading failure probability. JSON logging, selected-test execution and ordinary scheduling can affect timing. Finite repeated passes do not prove that all timing problems are absent. The observation supports a sampling/synchronization issue; it does not certify either implementation as fully correct. [Test-only synchronization diff](snmp-test-synchronization.patch).

## Why the actors' own checks did not settle correctness

None of the 18 final KCP patches contains an added test file. Eleven actors used a compile-only selection such as `go test -run '^$'`; several attempted existing tests first and encountered failures or tool timeouts. Those compile checks do not execute any tests. The task's new mux feature tests were unavailable during coding and require the `kcpmux` build tag in grading. Passing existing tests or compilation did not verify the new wakeup, lifecycle and counter behavior.

## Scope and preservation

There are 70 valid feature-test process invocations: 64 in the echo/counter sequence and 6 deadline/cleanup controls. Three initial infrastructure executions omitted the required build tag and ran no selected tests; they were rejected, retained locally as excluded infrastructure records, and are not counted. The corrected runner explicitly requires a selected-test run event.

All diagnostics use the pinned linux/amd64 task image, offline module lookup and no new coding-model calls. Shorter test timeouts accelerate detection of the known blocking cases. Dataset instructions, binary build, original candidates and all canonical scores remain unchanged. Full failing and paired passing patches for the four selected pairs are under [frozen/](frozen/); the source hashes and verifier-log hashes are in the inventory. Apply them to the pinned KCP base `56b1fffecd743df1e7490235e69b51c44701f34c` and use the original SWE-Interact test.patch at dataset commit b32f98c3b8f76ca65e84341d1f30e5af7135f85d.

The result supports a narrower conclusion than a memory-management win: ADAPT happened to produce more complete synchronization/lifecycle code in three paired samples, while an additional recorded difference is timing-sensitive. Repeated tasks and unexposed sampling seeds prevent a general causal claim about the harness. Future comparisons should disclose verifier variability and keep any synchronized-test protocol separate from the original benchmark protocol.
