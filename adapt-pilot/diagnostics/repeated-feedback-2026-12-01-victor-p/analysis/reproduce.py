"""Recompute repeated-repair primary outcomes from exported evidence. No model needed."""
import argparse,json,math,statistics
from pathlib import Path
def load(path):return json.loads(path.read_text())
def interval(k,n):
 if not n:return None
 z=1.959963984540054;p=k/n;d=1+z*z/n
 middle=(p+z*z/(2*n))/d;half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
 return [round(max(0,middle-half)*100,1),round(min(1,middle+half)*100,1)]
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);parser.add_argument('--check',action='store_true');args=parser.parse_args();root=args.root.resolve()
 plan=load(root/'plan.json');source=load(root/'summary.json');published=load(root/'findings.json')
 assert source['status']=='complete' and len(source['rows'])==plan['planned_cells'] and not source['errors']
 rows=[]
 for row in source['rows']:
  folder=root/row['id'];state=load(folder/'gate/result.json');reports=sorted((folder/'gate').glob('check-*.json'));final=load(reports[-1])
  assert all(load(p)['pack_sha256']==plan['pack_sha256'] for p in reports)
  valid=bool(row['rounds']) and all(r['exit_reason']=='completed' for r in row['rounds']) and (state['verified'] or state.get('reason')=='Repair budget exhausted; checks still fail.')
  assert row['repair_rounds']==len(row['rounds'])<=plan['max_repairs']
  rows.append(dict(arm=row['arm'],repeat=row['repeat'],condition=row['condition'],draw=row['draw'],valid=valid,
   strict_pass=valid and final['verified'] and row['canonical_reward']==1,canonical_pass=valid and row['canonical_reward']==1,
   public_gate_pass=valid and final['verified'],repairs=row['repair_rounds'],inputs=sum(r.get('input_tokens') or 0 for r in row['rounds']),outputs=sum(r.get('output_tokens') or 0 for r in row['rounds'])))
 def aggregate(items):
  good=[r for r in items if r['valid']];passed=[r for r in good if r['strict_pass']]
  return dict(completed=len(items),valid=len(good),strict_passes=len(passed),strict_pass_rate_percent=round(100*len(passed)/len(good),1) if good else None,
   descriptive_wilson95_percent=interval(len(passed),len(good)),canonical_passes=sum(r['canonical_pass'] for r in good),public_gate_passes=sum(r['public_gate_pass'] for r in good),
   mean_repairs=round(statistics.mean(r['repairs'] for r in good),2) if good else None,
   median_repairs_among_strict_successes=statistics.median(r['repairs'] for r in passed) if passed else None,
   mean_agent_input_tokens_including_cached=round(statistics.mean(r['inputs'] for r in good),1) if good else None,
   mean_agent_output_tokens=round(statistics.mean(r['outputs'] for r in good),1) if good else None)
 groups={};balanced={}
 for arm in plan['arms']:
  for condition in ['generic','specific']:
   balanced[f'{arm}-{condition}']=aggregate([r for r in rows if r['arm']==arm and r['condition']==condition])
  for repeat in [1,3]:
   for condition in ['generic','specific']:
    subset=[r for r in rows if r['arm']==arm and r['repeat']==repeat and r['condition']==condition]
    assert len(subset)==plan['repeats_per_case_condition'] and len({r['draw'] for r in subset})==len(subset)
    groups[f'{arm}-{repeat}-{condition}']=aggregate(subset)
 if args.check:
  assert groups==published['groups'],'Recomputed case results differ from the report'
  assert balanced==published['balanced_selected_case_aggregates'],'Recomputed aggregate differs from the report'
  print('Verified all primary counts, descriptive intervals, repair counts and agent-token means from exported source evidence.')
 else:print(json.dumps(dict(groups=groups,balanced_selected_case_aggregates=balanced),indent=2))
if __name__=='__main__':main()
