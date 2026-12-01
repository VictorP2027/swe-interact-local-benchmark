"""Task-independent verification and bounded repair. No model SDK is required."""
import argparse,fnmatch,hashlib,json,os,re,shutil,signal,subprocess,tempfile,time
from pathlib import Path

VERSION="1.1"
TOKENS=("{repo}","{probe}","{feedback}","{feedback_file}","{round}")
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,value):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_name(path.name+".tmp")
    temporary.write_text(json.dumps(value,indent=2)+"\n");temporary.replace(path)
def relative_file(root,relative):
    path=(root/relative).resolve()
    if Path(relative).is_absolute() or not path.is_relative_to(root.resolve()):
        raise ValueError("Contract files must remain within their declared directory")
    return path
def fingerprint(repo,patterns):
    h=hashlib.sha256();count=0
    for path in sorted(repo.rglob("*")):
        name=path.relative_to(repo).as_posix()
        if path.is_symlink() or not path.is_file():continue
        if any(part==".git" or part.startswith("contract_gate_probe_") for part in path.relative_to(repo).parts):continue
        if not any(fnmatch.fnmatch(name,p) for p in patterns):continue
        h.update(name.encode()+b"\0"+path.read_bytes()+b"\0");count+=1
    return dict(sha256=h.hexdigest(),files=count,patterns=patterns)
def read_pack(path):
    path=Path(path).resolve();pack=json.loads(path.read_text())
    if pack.get("schema_version")!=1 or not pack.get("checks"):
        raise ValueError("A nonempty version1 contract pack is required")
    ids=set();h=hashlib.sha256(path.read_bytes())
    for check in pack["checks"]:
        name=check.get("id","")
        if not re.fullmatch("[a-z][a-z0-9_-]*",name) or name in ids:raise ValueError("Invalid or duplicate check id")
        ids.add(name)
        if check.get("kind") not in ["go-test-json","json"]:raise ValueError("Check must declare an evidence parser")
        if not check.get("argv") or not all(isinstance(x,str) for x in check["argv"]):raise ValueError("Check argv is required")
        for item in check.get("files",[]):
            source=relative_file(path.parent,item["source"]);h.update(item["source"].encode()+b"\0"+source.read_bytes())
            if "sha256" in item and digest(source)!=item["sha256"]:raise ValueError("Probe hash mismatch")
    return pack,h.hexdigest()
def execute(argv,cwd,env,timeout):
    process=subprocess.Popen(argv,cwd=cwd,env=env,stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,start_new_session=(os.name=="posix"))
    expired=False
    try:
        output,_=process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        expired=True
        if os.name=="posix":os.killpg(process.pid,signal.SIGTERM)
        else:process.terminate()
        try:output,_=process.communicate(timeout=3)
        except subprocess.TimeoutExpired:
            if os.name=="posix":os.killpg(process.pid,signal.SIGKILL)
            else:process.kill()
            output,_=process.communicate()
    except BaseException:
        if process.poll() is None:
            try:
                if os.name=="posix":os.killpg(process.pid,signal.SIGTERM)
                else:process.terminate()
            except ProcessLookupError:pass
            try:process.communicate(timeout=3)
            except subprocess.TimeoutExpired:
                if os.name=="posix":os.killpg(process.pid,signal.SIGKILL)
                else:process.kill()
                process.communicate()
        raise
    return process.returncode,output,expired
def classify(kind,code,output):
    events=[]
    for line in output.splitlines():
        try:
            event=json.loads(line)
            if isinstance(event,dict):events.append(event)
        except ValueError:pass
    if kind=="json":
        result=events[-1] if events else {}
        count=result.get("executed")
        executed=isinstance(count,int) and not isinstance(count,bool) and count>0
        status="pass" if code==0 and executed and result.get("passed") is True else "no_tests" if code==0 and not executed else "fail"
        return dict(status=status,tests_executed=count if executed else 0)
    ran=[e["Test"] for e in events if e.get("Action")=="run" and e.get("Test")]
    passed=[e["Test"] for e in events if e.get("Action")=="pass" and e.get("Test")]
    failed=[e["Test"] for e in events if e.get("Action")=="fail" and e.get("Test")]
    skipped={e["Test"] for e in events if e.get("Action")=="skip" and e.get("Test")}
    executed=[name for name in ran if name not in skipped]
    package_pass=any(e.get("Action")=="pass" and not e.get("Test") for e in events)
    terminal_fail=any(e.get("Action") in ["fail","build-fail"] and not e.get("Test") for e in events)
    if code==0 and executed and passed and package_pass and not failed and not terminal_fail:status="pass"
    elif code==0:status="no_tests"
    elif not ran:status="build_failed"
    else:status="fail"
    return dict(status=status,tests_executed=len(executed),passed_tests=passed,failed_tests=failed,skipped_tests=sorted(skipped))
def check_repository(repo,pack_path):
    repo=Path(repo).resolve();pack_path=Path(pack_path).resolve()
    if not repo.is_dir():raise ValueError("Candidate repository is missing")
    pack,pack_hash=read_pack(pack_path)
    patterns=pack.get("fingerprint",["*"]);before=fingerprint(repo,patterns)
    if before["files"]==0:raise ValueError("Fingerprint patterns matched no candidate files")
    rows=[]
    with tempfile.TemporaryDirectory(prefix="contract_gate_probe_",dir=repo) as directory:
        root=Path(directory);(root/".contract-guard-owned").write_text(pack_hash)
        for spec in pack["checks"]:
            probe=root/spec["id"];probe.mkdir()
            for item in spec.get("files",[]):
                source=relative_file(pack_path.parent,item["source"]);target=relative_file(probe,item["target"])
                target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
            values={"{repo}":str(repo),"{probe}":"./"+str(probe.relative_to(repo))}
            argv=[]
            for value in spec["argv"]:
                for token,replacement in values.items():value=value.replace(token,replacement)
                argv.append(value)
            env=dict(os.environ,**pack.get("environment",{}),**spec.get("environment",{}))
            started=time.monotonic()
            try:
                code,output,expired=execute(argv,repo,env,float(spec.get("timeout_seconds",90)))
                details=classify(spec["kind"],code,output)
                if expired:details["status"]="timeout"
            except OSError as error:
                code=None;output=str(error);details=dict(status="error",tests_executed=0)
            output=output.replace(str(repo),"<REPO>").replace(str(pack_path.parent),"<PACK>")
            rows.append(dict(id=spec["id"],description=spec.get("description",""),
                **details,exit_code=code,elapsed_seconds=round(time.monotonic()-started,3),
                output_sha256=hashlib.sha256(output.encode()).hexdigest(),output_excerpt=output[-6000:]))
    after=fingerprint(repo,patterns)
    changed=before!=after
    verified=bool(rows) and not changed and all(r["status"]=="pass" for r in rows)
    errors=changed or any(r["status"] in ["error","timeout","no_tests"] for r in rows)
    return dict(schema_version=1,tool_version=VERSION,pack_id=pack.get("id"),pack_sha256=pack_hash,
        verified=verified,status="verified" if verified else "verification_error" if errors else "contracts_failed",
        source_changed_during_check=changed,candidate_fingerprint=after,checks=rows,
        scope=pack.get("scope","Only the declared finite checks; not a correctness proof."))
def feedback(report):
    lines=["Public-contract verification failed. Repair the implementation according to the original task requirements.",
           "You may write and run focused tests. Do not weaken or modify the contract pack. No hidden grader tests are supplied."]
    for row in report["checks"]:
        if row["status"]!="pass":
            lines+=["",row["id"]+": "+row["status"],row["description"],row["output_excerpt"][-2500:]]
    lines+=["","After repairs, the harness will run every check again before accepting verified completion."]
    return "\n".join(lines)[:18000]
def repair_loop(evaluate,repair,report_dir,max_repairs=2):
    report_dir=Path(report_dir);report_dir.mkdir(parents=True,exist_ok=True)
    if max_repairs<0:raise ValueError("Repair budget cannot be negative")
    history=[];repairs=[];state=dict(status="checking",verified=False,checks=history,repairs=repairs,max_repairs=max_repairs)
    for iteration in range(max_repairs+1):
        try:report=evaluate(iteration)
        except Exception as error:
            state.update(status="blocked",reason="Verifier failed to produce a result.",error_type=type(error).__name__);break
        history.append(report);save(report_dir/f"check-{iteration:02d}.json",report)
        if report["verified"]:
            state.update(status="verified",verified=True);break
        if report["status"]=="verification_error":
            state.update(status="blocked",reason="Verifier could not establish a valid result.");break
        if iteration==max_repairs:
            state.update(status="blocked",reason="Repair budget exhausted; checks still fail.");break
        message=feedback(report);(report_dir/f"feedback-{iteration+1:02d}.txt").write_text(message)
        state["status"]="repairing";save(report_dir/"result.json",state)
        try:result=repair(message,iteration+1)
        except Exception as error:
            state.update(status="blocked",reason="Repair callback failed.",error_type=type(error).__name__);break
        repairs.append(result)
        if result.get("exit_code")!=0:
            state.update(status="blocked",reason="Repair command did not complete successfully.");break
    save(report_dir/"result.json",state);return state
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("command",choices=["check","repair"])
    parser.add_argument("--repo",type=Path,required=True)
    parser.add_argument("--pack",type=Path,required=True)
    parser.add_argument("--report-dir",type=Path,required=True)
    parser.add_argument("--repair-command",type=Path,help="Trusted JSON argv array; tokens {feedback}, {feedback_file}, {repo}, {round}.")
    parser.add_argument("--max-repairs",type=int,default=2)
    parser.add_argument("--repair-timeout",type=float,default=900)
    args=parser.parse_args();repo=args.repo.resolve();destination=args.report_dir.resolve()
    if destination.is_relative_to(repo):raise ValueError("Store verification reports outside the candidate repository")
    destination.mkdir(parents=True,exist_ok=True)
    evaluate=lambda _:check_repository(repo,args.pack)
    if args.command=="check":
        result=evaluate(0);save(destination/"result.json",result)
    else:
        if args.repair_command is None:parser.error("repair requires --repair-command")
        command=json.loads(args.repair_command.read_text())
        if not isinstance(command,list) or not command or not all(isinstance(x,str) for x in command):raise ValueError("Repair command must be a JSON argv array")
        def repair(message,iteration):
            path=destination/f"feedback-{iteration:02d}.txt"
            replacements={"{feedback}":message,"{feedback_file}":str(path),"{repo}":str(repo),"{round}":str(iteration)}
            argv=[]
            for value in command:
                for token,replacement in replacements.items():value=value.replace(token,replacement)
                argv.append(value)
            code,output,expired=execute(argv,repo,dict(os.environ),args.repair_timeout)
            log=destination/f"repair-{iteration:02d}.log";log.write_text(output)
            return dict(exit_code=code,timed_out=expired,log_sha256=digest(log))
        result=repair_loop(evaluate,repair,destination,args.max_repairs)
    print(json.dumps(dict(status=result["status"],verified=result["verified"])))
    raise SystemExit(0 if result["verified"] else 3)
if __name__=="__main__":main()
