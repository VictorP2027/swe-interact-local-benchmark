"""Replay public frozen candidates and minimal fixes with the original verifier.

Requires Python 3.11+, Docker, the pinned task image and a SWE-Interact checkout.
No ADAPT executable, model service, or API key is used.
"""
import argparse,concurrent.futures,fcntl,hashlib,json,os,re,shutil,subprocess,tomllib
from pathlib import Path
from datetime import datetime,timezone

HERE=Path(__file__).resolve().parent
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,value):
    tmp=path.with_name(path.name+'.tmp');tmp.write_text(json.dumps(value,indent=2)+"\n");tmp.replace(path)
def now():return datetime.now(timezone.utc).isoformat()
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--dataset-dir",type=Path,required=True)
    parser.add_argument("--work-dir",type=Path,required=True,help="Writable Docker-shared cache directory; use a new directory for a fresh replay.")
    parser.add_argument("--image",help="Override the recorded image reference; its image ID must still match.")
    parser.add_argument("--workers",type=int,default=2,choices=[1,2])
    args=parser.parse_args()
    manifest=json.loads((HERE/"fixture-manifest.json").read_text())
    for item in manifest["files"]:
        assert sha(HERE/item["file"])==item["sha256"],item["file"]
    task=args.dataset_dir.resolve()/"data/singleturn"/manifest["task"]
    for name,digest in manifest["tests_sha256"].items():
        assert sha(task/name)==digest,"Task verifier differs from the pinned experiment: "+name
    assert sha(task/"task.toml")==manifest["task_toml_sha256"],"Task configuration differs."
    settings=tomllib.loads((task/"task.toml").read_text())
    assert settings["metadata"]["base_commit_hash"]==manifest["base_commit"]
    image=args.image or manifest["image_reference"]
    information=json.loads(subprocess.check_output(["docker","image","inspect",image],text=True))[0]
    actual=information["Id"]
    # RepoDigest identifies the registry manifest; .Id can instead be its config
    # digest. Pin the pullable manifest rather than conflating the two hashes.
    assert manifest["image_reference"] in information.get("RepoDigests",[]),"Image is not associated with the pinned registry manifest."
    work=args.work_dir.expanduser().resolve();work.mkdir(parents=True,exist_ok=True)
    with (work/"replay.lock").open("a+") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        summary_file=work/"summary.json"
        if summary_file.exists():
            previous=json.loads(summary_file.read_text())
            if previous.get("all_expected_outcomes_reproduced"):
                assert previous["fixture_manifest_sha256"]==sha(HERE/"fixture-manifest.json")
                print("This work directory already contains a complete replay. Use a new --work-dir to repeat it.")
                print(json.dumps(previous,indent=2));return
            raise RuntimeError("An incomplete replay is retained here; use a new --work-dir for a retry.")
        if (work/"progress.json").exists():
            raise RuntimeError("Interrupted replay retained; use a new --work-dir instead of overwriting it.")
        inputs=work/"inputs";inputs.mkdir(exist_ok=True)
        for item in manifest["files"]:
            destination=inputs/item["file"];destination.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(HERE/item["file"],destination);assert sha(destination)==item["sha256"]
        staged_task=inputs/"task"
        for name,digest in manifest["tests_sha256"].items():
            destination=staged_task/name;destination.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(task/name,destination);assert sha(destination)==digest
        network="bridge" if settings["environment"].get("allow_internet",True) else "none"
        timeout=int(settings["verifier"]["timeout_sec"])
        state=dict(status="running",started_utc=now(),new_coding_model_calls=0,original_scores_changed=False,
                   platform="linux/amd64",image_id=manifest["image_id"],docker_reported_image_id=actual,network=network,
                   fixture_manifest_sha256=sha(HERE/"fixture-manifest.json"),cases=[])
        save(work/"progress.json",state)
        def replay(case):
            folder=work/case["id"];folder.mkdir(exist_ok=True)
            name="wazero-frozen-replay-"+hashlib.sha256(str(folder).encode()).hexdigest()[:16]
            command=["docker","run","--rm","--name",name,"--label","cs224v.role=wazero-frozen-replay",
                "--platform","linux/amd64","--network",network,
                "--mount",f"type=bind,source={staged_task/'tests'},target=/tests,readonly",
                "--mount",f"type=bind,source={inputs/case['original']},target=/original.patch,readonly",
                "--mount",f"type=bind,source={folder},target=/logs",
                "--workdir","/app","--entrypoint","bash"]
            body="set -e; git apply --binary --whitespace=nowarn /original.patch; "
            if case.get("fix"):
                command+=["--mount",f"type=bind,source={inputs/case['fix']},target=/fix.patch,readonly"]
                body+="git apply --binary --whitespace=nowarn /fix.patch; "
            command += [image,"-c",body+"mkdir -p /logs/verifier /logs/artifacts; bash /tests/test.sh"]
            log=folder/"verifier.log"
            try:
                with log.open("w") as stream:
                    result=subprocess.run(command,stdout=stream,stderr=subprocess.STDOUT,timeout=timeout)
            finally:
                subprocess.run(["docker","rm","--force",name],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            rewardfile=folder/"verifier/reward.txt"
            if not rewardfile.exists():raise RuntimeError(case["id"]+": no verifier reward; inspect the retained log.")
            reward=float(rewardfile.read_text())
            text=log.read_text(errors="replace")
            marker="[verifier] --- Step 4: Running new tests ---"
            assert marker in text,"Missing canonical feature-test phase"
            feature=text.split(marker,1)[1].split("[verifier] New tests exit code:",1)[0]
            passed=re.findall(r"^--- PASS: (\S+)",feature,re.M)
            failed=re.findall(r"^--- FAIL: (\S+)",feature,re.M)
            baseline=re.findall(r"\[verifier\] Baseline exit code: (-?\d+)",text)
            feature_exit=re.findall(r"\[verifier\] New tests exit code: (-?\d+)",text)
            missing="undefined: snapshot.ErrorCode" in feature
            expected=(reward==case["expected_reward"] and result.returncode==0
                and len(passed)==case["expected_feature_passes"]
                and set(failed)==set(case["expected_failed_feature_tests"])
                and missing==case["expected_missing_error_code"] and baseline==["0"])
            patch=folder/"artifacts/model.patch"
            row=dict(case=case["id"],reward=reward,verifier_exit_code=result.returncode,
                baseline_exit_codes=baseline,feature_exit_codes=feature_exit,
                feature_passes=len(passed),failed_feature_tests=failed,missing_error_code=missing,
                expected_outcome_reproduced=expected,verifier_log_sha256=sha(log),
                composed_candidate_patch_sha256=sha(patch) if patch.exists() else None)
            save(folder/"result.json",row)
            return row
        errors=[]
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
            futures={pool.submit(replay,case):case["id"] for case in manifest["cases"]}
            for future in concurrent.futures.as_completed(futures):
                try:
                    row=future.result();state["cases"].append(row);print(json.dumps(row),flush=True)
                except Exception as exc:
                    errors.append(dict(case=futures[future],error_type=type(exc).__name__,message=str(exc)))
                save(work/"progress.json",state)
        state["cases"].sort(key=lambda row:row["case"])
        state.update(status="complete" if not errors else "incomplete",finished_utc=now(),errors=errors,
            all_expected_outcomes_reproduced=not errors and len(state["cases"])==4 and all(r["expected_outcome_reproduced"] for r in state["cases"]))
        save(summary_file,state);save(work/"progress.json",state)
        print(json.dumps(dict(status=state["status"],all_expected_outcomes_reproduced=state["all_expected_outcomes_reproduced"])),flush=True)
        if not state["all_expected_outcomes_reproduced"]:raise SystemExit(1)

if __name__=="__main__":main()
