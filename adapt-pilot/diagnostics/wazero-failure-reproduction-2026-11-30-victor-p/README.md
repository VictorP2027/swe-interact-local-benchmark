# Reproduced: two ADAPT Wazero failures and their isolated fixes

Both recorded failures and both fixes reproduced in fresh Linux/amd64 verifier containers. This replays frozen host-owned generated programs; it does not sample the model again. No ADAPT executable, model API or API key is required for verification.

| Frozen candidate | Before minimal fix | After minimal fix | Original verifier reward |
| --- | --- | --- | --- |
| Missing ErrorCode API | Feature package does not compile | **78/78 feature tests pass** | **0 → 1** |
| Undersized-memory restore grows instead of rejecting | **76/78**, two memory-error tests fail | **78/78 feature tests pass** | **0 → 1** |

The original baseline-test phase passes in all four conditions. The API fix adds only the required ErrorCode helper. The memory fix changes only the undersized-target branch to return the existing insufficient_memory error instead of growing the target. These are the same two earlier local ADAPT candidates described in the [code-cause audit](../wazero-gap-causes-2026-11-30-victor-p/README.md), not new model-generated attempts or the separate 81-test regression example.

## Run it yourself

Requirements: Python 3.11+, Docker with linux/amd64 support, the pinned public task image, and the official SWE-Interact checkout. On a Mac, keep the replay work directory in a Docker-shared cache location. The script stages fixture and verifier files there so Docker does not need to bind a protected Documents directory.

From the downloaded reproduction bundle, prepare the benchmark checkout:

    git clone https://github.com/scaleapi/SWE-Interact.git
    git -C SWE-Interact checkout b32f98c3b8f76ca65e84341d1f30e5af7135f85d

Load the recorded immutable image if it is not already cached:

    docker pull --platform linux/amd64 public.ecr.aws/d3j8x8q7/swe-bench-202605@sha256:d9296c52cefa4a91df82d4c283475605822923855a488ef8433bd919a6fe0c68

Then run all four before/after conditions:

    python3 reproduce.py --dataset-dir /path/to/SWE-Interact --work-dir /path/to/docker-shared-cache/wazero-replay-1

The script uses the current Docker endpoint, with two concurrent verifier containers by default. Set DOCKER_HOST or select your Docker context beforehand if needed. It does not change the global Docker context. Its network mode and verifier timeout come from the hash-verified task configuration; the original task allows internet access.

A completed work directory is retained and reported without rerunning it. For another fresh replay, choose a new work directory. Interrupted/incomplete runs are retained rather than silently overwritten. No original benchmark score or source artifact is changed.

## What is pinned and checked

[fixture-manifest.json](fixture-manifest.json) records the four public patch hashes, immutable source URLs, task/base commit, task configuration hash, original verifier-file hashes and the four expected outcomes. The script verifies local fixture, verifier and task-configuration hashes and the recorded base commit, and requires the image to be associated with the recorded immutable registry manifest. Source URLs provide provenance and are not fetched by the replay.

Registry manifest digests and Docker configuration IDs are different identifiers. The older ledgers call the recorded manifest digest image_id; the replay pins the pullable RepoDigest rather than assuming it equals Docker's configuration ID. The public reference resolved successfully during this reproduction; [image-reference-proof.json](image-reference-proof.json) records the inspected configuration digest separately.

Each condition starts from the pinned original task image. It applies the original generated patch, optionally applies exactly one minimal fix, and runs the unchanged benchmark tests/test.sh. That wrapper executes both the original baseline and feature-test phases. It can exit 0 after writing reward 0, so the replay checks the reward file, baseline exit status, feature results and expected failure names rather than treating container exit status alone as success.

The expected missing-API condition is a compilation failure, not 0/78 runtime tests passing. The expected memory failure names are TestCoordinator_RestoreSnapshot_MemorySizeMismatch and TestCoordinator_RestoreSnapshot_InsufficientMemory.

## Evidence and patches

- [Results for all four conditions](results.json), with verifier-log and composed-candidate hashes.
- [Per-condition results](case-results/).
- [Original generated API candidate](fixtures/api-original.patch) and [minimal API fix](fixtures/api-fix.patch).
- [Original generated memory candidate](fixtures/memory-original.patch) and [minimal memory fix](fixtures/memory-fix.patch).
- Full corrected patches that apply directly to the pinned original Wazero base: [API candidate](fixed/api-fixed-full.patch) and [memory candidate](fixed/memory-fixed-full.patch). These are captured before feature tests are injected; the provided feature-test file is not included.
- [Standalone reproduction script](reproduce.py).

The verifier logs contain timing/output variation, so independent replays should compare expected outcomes and input hashes, not require byte-identical log hashes. Our four conditions all matched their declared outcomes. Original coding-model scores remain unchanged, and no private external comparison data is included.

## Scope

This establishes reproducibility of the recorded implementation defects and their minimal code corrections on the pinned verifier. It does not establish that ADAPT causes either defect, improve the ADAPT harness itself, or guarantee that a fresh model generation will produce the same program. Model sampling seeds were not exposed.
