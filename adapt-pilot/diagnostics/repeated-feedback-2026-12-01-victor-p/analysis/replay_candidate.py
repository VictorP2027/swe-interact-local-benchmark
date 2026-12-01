"""Regrade exported frozen candidates with the original task verifier; no model required."""
import argparse,concurrent.futures,fcntl,hashlib,json,re,shutil,subprocess,tomllib
from pathlib import Path
def load(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--study-root',type=Path,default=Path(__file__).resolve().parents[1]);parser.add_argument('--dataset-root',type=Path,required=True);parser.add_argument('--work-dir',type=Path,required=True);parser.add_argument('--cell',action='append',help='Repeat for multiple draw IDs; omit to replay all candidates.');parser.add_argument('--workers',type=int,default=2,choices=[1,2,4]);args=parser.parse_args()
 root=args.study_root.resolve();config=load(root/'configuration.json');source=load(root/'summary.json');manifest=load(root/'frozen-manifest.json')
 task=args.dataset_root.resolve()/'data/singleturn'/config['task'];assert sha(task/'task.toml')==config['task_toml_sha256']
 for name,expected in config['tests_sha256'].items():assert sha(task/name)==expected,'Verifier source differs: '+name
 settings=tomllib.loads((task/'task.toml').read_text());image=config['image_reference']
 info=json.loads(subprocess.check_output(['docker','image','inspect',image],text=True))[0]
 assert image in info.get('RepoDigests',[]),'The image is not associated with the pinned registry manifest'
 rows=source['rows'];wanted=set(args.cell or [r['id'] for r in rows]);assert wanted<={r['id'] for r in rows}
 selected=[r for r in rows if r['id'] in wanted];frozen={r['id']:r for r in manifest['candidates']}
 for row in selected:assert sha(root/row['id']/'final.patch')==frozen[row['id']]['patch_sha256']
 work=args.work_dir.expanduser().resolve();work.mkdir(parents=True,exist_ok=True)
 with (work/'replay.lock').open('a+') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
  if (work/'started.json').exists():raise RuntimeError('Replay retained here; use a new work directory for a fresh replay')
  save(work/'started.json',dict(cells=sorted(wanted),models_invoked=0,original_scores_changed=False))
  inputs=work/'inputs';(inputs/'tests').mkdir(parents=True)
  for name in ['test.sh','test.patch']:shutil.copyfile(task/'tests'/name,inputs/'tests'/name)
  network='bridge' if settings['environment'].get('allow_internet',True) else 'none'
  timeout=settings['verifier']['timeout_sec']
  def grade(row):
   cell=row['id'];folder=work/cell;folder.mkdir();patch=inputs/(cell+'.patch');shutil.copyfile(root/cell/'final.patch',patch)
   name='wazero-exported-replay-'+hashlib.sha256(str(folder).encode()).hexdigest()[:16]
   argv=['docker','run','--rm','--name',name,'--label','cs224v.role=frozen-replay','--platform','linux/amd64','--network',network,
    '--mount',f'type=bind,source={inputs/"tests"},target=/tests,readonly',
    '--mount',f'type=bind,source={patch},target=/candidate.patch,readonly',
    '--mount',f'type=bind,source={folder},target=/logs','--workdir','/app','--entrypoint','bash',image,'-c',
    'set -e; git apply --whitespace=nowarn /candidate.patch; mkdir -p /logs/verifier /logs/artifacts; bash /tests/test.sh']
   log=folder/'verifier.log'
   try:
    with log.open('w') as stream:process=subprocess.run(argv,stdout=stream,stderr=subprocess.STDOUT,timeout=timeout)
   finally:subprocess.run(['docker','rm','--force',name],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
   rewardfile=folder/'verifier/reward.txt'
   if not rewardfile.exists():raise RuntimeError(cell+': no reward; inspect retained infrastructure log')
   reward=float(rewardfile.read_text());text=log.read_text(errors='replace');marker='[verifier] --- Step 4: Running new tests ---'
   assert marker in text,cell+': canonical feature phase absent'
   feature=text.split(marker,1)[1].split('[verifier] New tests exit code:',1)[0]
   result=dict(id=cell,expected_canonical_reward=row['canonical_reward'],canonical_reward=reward,matches_recorded_reward=reward==row['canonical_reward'],
    process_exit_code=process.returncode,feature_passes=len(re.findall(r'^--- PASS:',feature,re.M)),feature_failures=re.findall(r'^--- FAIL: (\S+)',feature,re.M),
    feature_compilation_blocked='[build failed]' in feature,patch_sha256=sha(patch),models_invoked=0)
   save(folder/'result.json',result);return result
  with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:results=list(pool.map(grade,selected))
  report=dict(status='complete',cases=results,all_recorded_rewards_reproduced=all(r['matches_recorded_reward'] for r in results),models_invoked=0,original_scores_changed=False,
   note='A mismatch is retained as a replay finding; this script does not overwrite original scores or reroll implementations.')
  save(work/'summary.json',report);print(json.dumps(report,indent=2))
if __name__=='__main__':main()
