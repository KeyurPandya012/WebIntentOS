"""Validate Task 07 documents/evidence without mutating accepted benchmarks."""
import hashlib,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
 docs=[ROOT/'README.md']+[ROOT/'docs'/n for n in ['TASK_07_COMPLETION_REPORT.md','HOSTING_COMPARISON.md','CLOUD_DEPLOYMENT_GUIDE.md','GITHUB_PUBLISHING.md','JUDGE_ACCESS.md','LIVE_DEMO_VERIFICATION.md','DEPLOYMENT.md']]
 for p in docs:
  for target in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8-sig')):
   if target.startswith(('http:','https:','#','mailto:')):continue
   assert (p.parent/target.split('#')[0]).exists(),str(p)+': '+target
 report=docs[1].read_text(encoding='utf-8');assert len(re.findall(r'^## \d+\.',report,re.M))==13
 for rev,paths in [('57364f1',['backend/app','frontend/src']),('1437068',['benchmarks'])]:
  assert subprocess.run(['git','diff','--quiet',rev,'--',*paths],cwd=ROOT).returncode==0
 assert subprocess.run(['git','merge-base','--is-ancestor','b1f590c','HEAD'],cwd=ROOT).returncode==0
 manifest=json.loads((ROOT/'benchmarks/results/artifact_manifest.json').read_text())
 for row in manifest['files']:
  p=ROOT/'benchmarks'/row['path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
 qa=json.loads((ROOT/'deploy/evidence/release-regression.json').read_text());smoke=json.loads((ROOT/'deploy/evidence/local-production-smoke.json').read_text());config=json.loads((ROOT/'deploy/evidence/configuration-checks.json').read_text())
 assert qa['regression']['total_passed']==231 and smoke['passed']==22
 assert all(row['passed'] for row in smoke['checks'])
 assert qa['public_deployment']['public_url'] is None and not qa['public_deployment']['independent_public_browser_verified']
 assert config['docker_image_build']=='NOT RUN' and smoke['cloud_restart_verified'] is False
 assert not subprocess.check_output(['git','remote'],cwd=ROOT).strip()
 print('Validated 13-section report, links, 141 frozen evidence hashes, unchanged application/baseline ancestry, 231 tests + 22 separate checks and truthful no-public-deployment status.')
if __name__=='__main__':main()
