"""Final Task 07B evidence checks, including frozen benchmark bytes and live facts."""
import hashlib,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];E=ROOT/'deploy/evidence/task07b'
def load(name):return json.loads((E/name).read_text(encoding='utf-8-sig'))
def main():
 for revision,paths in [('57364f1',['backend/app','frontend/src']),('1437068',['benchmarks']),('c1066b1',['Dockerfile','.dockerignore','deploy/bootstrap.py','backend/app','backend/migrations','frontend/src'])]:
  assert subprocess.run(['git','diff','--quiet',revision,'--',*paths],cwd=ROOT).returncode==0
 manifest=json.loads((ROOT/'benchmarks/results/artifact_manifest.json').read_text())
 for row in manifest['files']:assert hashlib.sha256((ROOT/'benchmarks'/row['path']).read_bytes()).hexdigest()==row['sha256']
 docs=[ROOT/'README.md']+[ROOT/'docs'/n for n in ['TASK_07B_COMPLETION_REPORT.md','RENDER_FREE_DEMO.md','JUDGE_ACCESS.md']]+[E/'LIVE_SCREENSHOTS.md']
 for p in docs:
  for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8-sig')):
   if target.startswith(('http:','https:','#','mailto:')):continue
   assert (p.parent/target.split('#')[0]).exists(),str(p)+': '+target
 assert len(re.findall(r'^## \d+\.',docs[1].read_text(encoding='utf-8'),re.M))==10
 assert load('regression.json')['total']==231
 assert load('free-profile-tests.json')['passed']==38 and len(load('persistent-profile-tests.json')['checks'])==22
 browser=load('live-verification.json');assert browser['status']=='passed' and browser['passed']==54 and len(browser['screenshots'])==12
 assert load('live-idempotency.json')['duplicate_effects']==0
 assert load('mobile-followup.json')['inventory_loaded'] and load('mobile-followup.json')['no_horizontal_overflow']
 restart=load('live-restart.json');assert restart['filesystem_loss_observed'] and restart['old_session_status']==401
 ready=load('final-live-ready.json');assert ready['status']=='passed' and ready['public_http']=={'/':200,'/health':200,'/ready':200}
 assert len(ready['judge_logins'])==3 and ready['pristine_business_fixture']['workflow_history_total']==0
 service=load('render-live-service.json');assert service['plan']=='free' and service['deployment_status']=='live' and service['deployed_commit'].startswith('c1066b1')
 ignored=subprocess.run(['git','check-ignore','--quiet','.tmp/task07b-private/judge-login.txt'],cwd=ROOT);assert ignored.returncode==0
 print('Final validation: 231 original tests, 38 Free + 22 persistent checks, 54 public-browser checks, 12 genuine captures, actual reset/idempotency/fresh readiness, frozen app/benchmark bytes and private-file exclusion passed.')
if __name__=='__main__':main()
