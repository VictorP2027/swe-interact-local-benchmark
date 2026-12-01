# SWE-Interact local benchmark

**Local adapted first-attempt pass rate: 54.7% — 41 of 75 tasks passed.**

| Outcome | Tasks |
| --- | ---: |
| Passed | 41 |
| Failed | 34 |
| Ungraded | 0 |

These implementations were authored directly in a Codex chat from SWE-Interact's single-turn specifications. GPT-6 Luna with medium reasoning was used for rubric grading, replacing the upstream default grader. **54.7% is not an official GPT-6 Luna coding-agent benchmark score.** The actor model was not independently established by these records.

The assessment includes documented native-runtime fallbacks, recovered artifacts and source-failure assessments whose full canonical evaluations did not finish. It does not represent 75 identical canonical invocations. Twenty failed tasks later received passing feedback-assisted grades; those corrections never replace the initial outcomes.

Results labeled ADAPT refer to the supplied **166c433f file-based build**. Equivalence to every feature of the paper is unverified; native store/load configuration and observed context-feature use are documented in the [feature audit](adapt-pilot/diagnostics/feature-use-2026-11-30-victor-p/README.md).

KCP qualification: one recorded paired difference involves a **timing-sensitive SNMP test**. Frozen replay outcomes and isolated concurrency repairs are documented in the [KCP audit](adapt-pilot/diagnostics/kcp-causes-2026-11-30-victor-p/README.md); original grades remain unchanged.

## Contents

- [Dec 1 forty-cell ADAPT feedback replication](adapt-pilot/diagnostics/repeated-feedback-2026-12-01-victor-p/README.md): generic 2/20, specific 20/20 pass both verifiers on two frozen Wazero implementations; per-case intervals, frozen patches, reproducible analysis and unchanged original scores.
- [Dec 1 repair-feedback ablation on two failed ADAPT Wazero candidates](adapt-pilot/diagnostics/failed-two-feedback-2026-12-01-victor-p/README.md): generic 1/2 versus specific 2/2, separate stronger matching follow-up, frozen patches and unchanged original scores.
- [Reusable contract verification and repair for Codex and ADAPT](adapt-pilot/tools/contract-guard-2026-11-30/README.md): public Wazero checks, 32 frozen-candidate validations, two repaired pilots passing78/78, and [repetition/repair-ablation results](adapt-pilot/tools/contract-guard-2026-11-30/WAZERO_RESULTS.md).
- [Nov 30 exact Linux replay of two ADAPT Wazero failures](adapt-pilot/diagnostics/wazero-failure-reproduction-2026-11-30-victor-p/README.md): missing API compilation failure and memory76/78 reproduce; minimal fixes each pass78/78 and receive original verifier reward1. Four frozen conditions, standalone script, no model calls.
- [Nov 30 Wazero code-level gap audit](adapt-pilot/diagnostics/wazero-gap-causes-2026-11-30-victor-p/README.md): isolated identity and incremental-compression fixes, API omissions masking runtime failures, and earlier local ADAPT controls. Original coding scores unchanged; private external comparison records excluded.
- [Before Compaction: ADAPT instruction ablation, stock reference and failure audit](adapt-pilot/research-notes/before-compaction-2026-11-30-victor-p/README.md): research note with 20 instruction-ablation generations, ten separately collected stock runs, contract-level repair evidence and offline reproducible tables.
- [Nov 30 ten-run stock Wazero follow-up](adapt-pilot/diagnostics/wazero-stock10-2026-11-30-victor-p/README.md): stock **1/10**, alongside earlier standard ADAPT **5/10** and instruction-removed **0/10**. Separately collected whole-harness reference, not an interleaved third arm. [Manifest](adapt-pilot/diagnostics/wazero-stock10-2026-11-30-victor-p/manifest.json).
- [Nov 30 ten-repeat ADAPT instruction ablation](adapt-pilot/diagnostics/instruction-block-10x-2026-11-30-victor-p/README.md): twenty fresh Wazero draws; persistence instructions enabled **5/10**, removed **0/10**. Same ADAPT backend; earlier six-draw pilot excluded. [Manifest](adapt-pilot/diagnostics/instruction-block-10x-2026-11-30-victor-p/manifest.json).
- [Nov 30 Wazero 24K/48K harness ablation](adapt-pilot/diagnostics/wazero-context-10x-2026-11-30-victor-p/README.md): 40 fresh fixed-start stock/ADAPT repair draws, 10 per harness/context cell; exact memory-error contract checks and a separately verified code fix. These are repair diagnostics, not original benchmark accuracy. [Resolution](adapt-pilot/diagnostics/wazero-context-10x-2026-11-30-victor-p/resolution/README.md).
- [Nov 30 KCP code causes and counter timing](adapt-pilot/diagnostics/kcp-causes-2026-11-30-victor-p/README.md): the four ADAPT-only paired results, controlled wakeup/cleanup fixes, and counter-test replays (stock 13/20, ADAPT 19/20); original grades unchanged.
- [Nov 30 observed context-feature audit](adapt-pilot/diagnostics/feature-use-2026-11-30-victor-p/README.md): 28 archived Wazero actors; stock store/load helpers enabled versus disabled in supplied ADAPT, structured notes saved in 16/17 normal-persistence actors, zero recorded compactions. No new coding runs.
- [Nov 30 fixed-start repair case study](adapt-pilot/diagnostics/fixed-start-repair-2026-11-30-victor-p/README.md): four fresh stock/ADAPT repair conditions from identical faulty source, normal versus explicit testing request; probes and frozen code included. Separate from original benchmark accuracy. [Case analysis](adapt-pilot/diagnostics/fixed-start-repair-2026-11-30-victor-p/CASE.md).
- [Nov 30 input retention and public-contract audit](adapt-pilot/diagnostics/input-retention-2026-11-30-victor-p/README.md): full task retained in **329/329** captured ADAPT requests; targeted checks caught **7/8** archived failures and invalid gzip in **2/4** canonical passes. No new coding draws or score changes.
- [Nov 29 restore-wording and code-cause pilot](adapt-pilot/diagnostics/restore-wording-2026-11-29-victor-p/README.md): six fresh Wazero draws with normal ADAPT; original **1/3**, explicit **1/3** canonical passes, plus independent identity probes and an isolated code repair. Separate from benchmark accuracy. [Cause](adapt-pilot/diagnostics/restore-wording-2026-11-29-victor-p/CAUSE.md).
- [Nov 29 instruction-only ADAPT pilot](adapt-pilot/diagnostics/instruction-block-2026-11-29-victor-p/README.md): six fresh Wazero draws, persistence instruction enabled **1/3**, removed **0/3**; separate from benchmark accuracy. [Results](adapt-pilot/diagnostics/instruction-block-2026-11-29-victor-p/summary.json).
- [Nov 28 three-case Fast-requested stock/ADAPT rerun](adapt-pilot/results/threecase-fast-requested-2026-11-28-victor-p/README.md): **18 coding draws; 17 scored, 1 unscored; stock 3/8, ADAPT 2/9**. GPT-6 Luna / medium; requested tier and actual-tier evidence recorded separately. [Status](adapt-pilot/results/threecase-fast-requested-2026-11-28-victor-p/status.json) · [Manifest](adapt-pilot/results/threecase-fast-requested-2026-11-28-victor-p/manifest.json).
- [Three-case Fast-requested stock/ADAPT rerun](adapt-pilot/results/threecase-fast-requested-2026-11-27-victor-p/README.md): **18 scored outcomes; stock 1/9, ADAPT 4/9**. GPT-6 Luna / medium; requested tier and actual-tier evidence recorded separately. [Status](adapt-pilot/results/threecase-fast-requested-2026-11-27-victor-p/status.json) · [Manifest](adapt-pilot/results/threecase-fast-requested-2026-11-27-victor-p/manifest.json).
- [Three-case stock/ADAPT repeats](adapt-pilot/results/threecase-repeat-2026-11-24-victor-p/README.md): **18 scored outcomes; stock 0/9, ADAPT 2/9**. This is a separate experiment. [Status](adapt-pilot/results/threecase-repeat-2026-11-24-victor-p/status.json) · [Manifest](adapt-pilot/results/threecase-repeat-2026-11-24-victor-p/manifest.json).
- [All 75 task outcomes](results/README.md) and [machine-readable summary](results/summary.json).
- [First-attempt implementation patches](patches/): all 75, including Arcane reconstructed from its recorded commits.
- [Sanitized per-task result records](results/tasks/), [provenance and hashes](results/provenance.json).
- [Original final assessment and limitations](docs/original-final-results.md).
- [Original harness scripts with minimal portability edits](harness/), and [usage notes](docs/harness.md).

The code and result records allow inspection of the local work. Raw execution/model logs, credentials, environment files, build caches and full upstream checkouts are retained locally and are not bundled. References starting with `LOCAL_WORKSPACE` identify those omitted local artifacts. This export is not a self-contained replay of the original chat or the full evaluation environment.

## Separate context-loss pilot

A later six-call Bandit pilot compared original requirements with one short summary. Both conditions had zero task passes; three calls returned no edits. It did not establish that context loss caused earlier failures. The pilot does not contribute to the 41/75 score.

## Upstream

Benchmark: [scaleapi/SWE-Interact](https://github.com/scaleapi/SWE-Interact). The exact checkout commit and original artifact hashes are recorded in provenance. Upstream benchmark files and dependencies are not vendored. Patches target the upstream projects identified by each task; their applicable licenses remain relevant.
