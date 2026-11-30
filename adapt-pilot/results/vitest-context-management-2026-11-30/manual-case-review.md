# Vitest guard failure and live replay

## Original finding

In the 24K scripted Stock run, the agent initially guarded slow-file isolation at zero. A later rewrite removed the check in the time-based branch, and another edit omitted it in the hash branch. That Stock patch passed 61/79 selected tests. The matched ADAPT patch retained the guard and passed 79/79. The visible compacted histories still contained the timestamp wording. The timestamp assertion and the guard are different failure mechanisms. [Archived Stock patch](attempts/08/scripted-multi-turn/24000/stock/implementation.patch) · [Archived ADAPT source diff](attempts/08/scripted-multi-turn/24000/adapt/project-source.patch)

With the frozen Stock patch, changing only the duration branch restored 17 failures, including the expiry assertion. Changing only the hash branch restored the remaining default-hash test. Fixing both restored all 18. A separate 48K run removed the guard and failed those same 18 tests. Another 48K run omitted the guard from its first implementation with zero compactions. [Branch ablations](diagnostics/block08-isolation-ablation/results.json) · [Independent cases](diagnostics/independent-zero-threshold-cases/results.json)

The recorded-edit replay applied the original shell edit to a byte-matched checkpoint. The zero-threshold duration probe failed after the edit while the positive-threshold probe continued to pass. The live experiment tested whether a fresh model would independently make that edit. [Recorded-edit calibration](diagnostics/recorded-edit-replay/result.json)

## Live checkpoint replay

Both arms used GPT-6 Luna at medium effort, Codex 0.159.0, the same guarded checkpoint, a 196,608-token context window, real Linux tools and a 15-minute agent budget. Both read the same archived terminal output. One arm triggered native compaction on an acknowledgement turn before coding. The ten comparison runs had zero native compactions. Both used the same threshold while coding. [Plan](diagnostics/live-tool-rewrite-pairs/plan.json) · [All 20 trial records](diagnostics/live-tool-rewrite-pairs/results.json)

| Condition | Guard removed during coding | Guard absent at grading | Canonical full passes |
| --- | ---: | ---: | ---: |
| One compaction before coding | 0/10 | 0/10 | 9/10 |
| Zero compactions | 3/10 | 2/10 | 5/10 |

- Pair 3 removed the guard at [call 19](diagnostics/live-tool-rewrite-pairs/trials/03/2/snapshots/call-019.diff) and restored it at [call 25](diagnostics/live-tool-rewrite-pairs/trials/03/2/snapshots/call-025.diff). Its final result passed 79/79. Removing only the restored guard from that final patch reproduced the same 18 named failures as the original run. [Diagnostic result](diagnostics/live-tool-rewrite-pairs/diagnostics/pair03-no-compaction-guard-only/result.json)
- Pair 7 removed the guard at [call 34](diagnostics/live-tool-rewrite-pairs/trials/07/1/snapshots/call-034.diff) and left it absent. Restoring it alone took the result from 71/79 to 79/79. [Diagnostic result](diagnostics/live-tool-rewrite-pairs/diagnostics/pair07-no-compaction-guard-only/result.json)
- Pair 10 removed the guard at [call 15](diagnostics/live-tool-rewrite-pairs/trials/10/2/snapshots/call-015.diff). Restoring it while preserving the model's later sort took the result from 71/79 to 79/79. [Diagnostic result](diagnostics/live-tool-rewrite-pairs/diagnostics/pair10-no-compaction-guard-only/result.json)

The frozen behavioral probe required the same zero-threshold time, positive-threshold time, and default hash assignments as the original first bad edit. None of the eight fully scorable pairs reproduced that entire signature. A helper-inclusive check recovered one further pair and found no exact match there. Pair 5 had an invalid intermediate TypeScript snapshot whose diff retained the guard. The model-generated removals above were established separately by reading the source diffs and testing the guard in the verifier. [Probe summary](diagnostics/live-tool-rewrite-pairs/summary.json) · [Source snapshots and probe outcomes](diagnostics/live-tool-rewrite-pairs/snapshot-probes.json) · [Helper check](diagnostics/live-tool-rewrite-pairs/diagnostics/full-class-probe/results.json)

The spec gives zero as the default and describes slow files as `duration > threshold`. Its wording leaves zero's disabling behavior implicit. In pair 3, the model described its work as tightening literal edge cases just before removing the guard. The record supports the code-level cause of failure. The model's reason for choosing that edit remains uncertain.
