"""Validate frozen bytes, arithmetic, report links and export an evidence manifest."""
import hashlib,json,re,subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
B=ROOT/'benchmarks'
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
 frozen=read(B/'datasets/manifest.json')['sha256']
 for name,digest in frozen.items():
  path=B/'datasets'/name
  assert sha(path)==digest,name
  blob=subprocess.check_output(['git','show','HEAD:benchmarks/datasets/'+name],cwd=ROOT)
  assert hashlib.sha256(blob).hexdigest()==digest,name+' Git bytes'
 s=read(B/'results/overall_summary.json')
 assert s['recognition']['n']==30 and s['recognition']['correct']==21
 assert s['recognition']['parameter_exact']==25
 assert s['planner']['n']==129 and s['planner']['contract_correct']==129
 assert s['planner']['returned_plans']==s['planner']['cost_agreement']==60
 i=s['interactions']
 assert i['measured_trials']==i['verified_trials']==i['count_validated_trials']==54
 assert i['valid_pairs']==27 and i['manual_total']==111 and i['intent_total']==96
 assert abs(i['aggregate_reduction_percent']-100*15/111)<1e-9
 assert i['median_paired_reduction_percent']==0
 assert s['latency']['measured_n']==240 and s['latency']['warmup_n']==24
 assert s['latency']['first_call_n']==8 and s['latency']['failures']==0
 assert s['security']['forbidden_n']==s['security']['rejected']==17
 assert s['security']['audited_rejections']==3 and s['security']['unauthorized_mutations']==0
 assert s['recovery']['recoverable_n']==s['recovery']['recovered']==5
 assert s['integrity']['n']==21 and s['integrity']['false_success_count']==0
 assert s['load']['requests']==240 and s['load']['failures']==0
 assert sum(r['passed'] for r in s['regression'] if r['suite'] in ('backend','frontend','browser'))==231
 docs=[ROOT/'README.md',B/'README.md',B/'SCREENSHOT_INDEX.md']+[ROOT/'docs'/n for n in ['BENCHMARK_RESULTS.md','FINAL_EVALUATION_SUMMARY.md','FINAL_REQUIREMENT_STATUS.md','TASK_05_COMPLETION_REPORT.md']]
 for path in docs:
  body=path.read_text(encoding='utf-8-sig')
  assert not any(0xE000<=ord(c)<=0xF8FF for c in body),str(path)+' unexpanded token'
  for target in re.findall(r'\]\(([^)]+)\)',body):
   if target.startswith(('http:','https:','#','mailto:')):continue
   target=target.split('#')[0]
   assert (path.parent/target).exists(),str(path)+': '+target
 report=docs[-1].read_text(encoding='utf-8')
 assert len(re.findall(r'^## \d+\.',report,re.M))==22
 assert len(re.findall(r'^\| (?:FR|SEC|DI|A11Y|NFR|PERF|EV|HC)-',docs[-2].read_text(encoding='utf-8'),re.M))==42
 assert len(list((B/'charts').glob('*.png')))==15
 assert len(list((B/'charts').glob('*.svg')))==15
 assert len(list((B/'screenshots').glob('*.png')))==18
 assert subprocess.run(['git','diff','--quiet','57364f1','--','backend/app','frontend/src'],cwd=ROOT).returncode==0
 manifest=B/'results/artifact_manifest.json'
 paths=sorted(p for folder in ['datasets','configs','raw','results','charts','screenshots'] for p in (B/folder).rglob('*') if p.is_file() and p!=manifest)
 manifest.write_text(json.dumps({'application_source':'57364f1','policy':'Actual evidence bytes; excludes this manifest and narrative documents','files':[{'path':str(p.relative_to(B)).replace('\\','/'),'bytes':p.stat().st_size,'sha256':sha(p)} for p in paths]},indent=2)+'\n',encoding='utf-8')
 print(f'Validated frozen Git/worktree hashes, reported denominators, 22 sections, 42 requirements, links, 15 chart pairs and 18 captures; manifested {len(paths)} files.')
if __name__=='__main__':main()
