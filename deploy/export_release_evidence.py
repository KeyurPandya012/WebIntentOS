"""Export measured Task 07 regression and preservation observations."""
import json,re,sys,xml.etree.ElementTree as ET
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'backend'))
from app.core.config import Settings
def log(n):
 b=(ROOT/'.tmp'/n).read_bytes();return b.decode('utf-16' if b.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig')
def main():
 root=ET.parse(ROOT/'.tmp/task07-final.xml').getroot();cases=list(root.iter('testcase'))
 failures=sum(c.find('failure') is not None or c.find('error') is not None for c in cases)
 skipped=sum(c.find('skipped') is not None for c in cases)
 assert len(cases)==199 and failures==skipped==0
 frontend=log('task07-final-frontend.txt');browser=log('task07-final-browser.txt');build=log('task07-final-build.txt')
 assert re.search(r'Tests\s+22 passed',frontend) and re.search(r'10 passed \(',browser) and 'built in' in build
 before=json.loads(log('task07-owner-before.json'));after=json.loads(log('task07-owner-after.json'))
 assert before['business_hash']==after['business_hash']=='129eaeab0a65a416d9cd6b621d1ddd441ad6c57c9e44cc3b04bf092abbefbcd4'
 assert before['counts']==after['counts']
 settings=Settings()
 result={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'baseline':'b1f590c','application_source':'57364f1','regression':{'backend_passed':len(cases),'backend_failed':failures,'backend_skipped':skipped,'backend_seconds':sum(float(s.attrib.get('time',0)) for s in root.iter('testsuite')),'frontend_passed':22,'frontend_duration':re.search(r'Duration\s+([^\r\n]+)',frontend)[1],'browser_passed':10,'browser_duration':re.search(r'10 passed \(([^)]+)',browser)[1],'total_passed':231,'typescript':'passed via tsc --noEmit','vite_build':re.search(r'built in ([^\r\n]+)',build)[1],'warnings':'two existing upstream deprecations'},'owner_preservation':after,'inspected_owner_configuration':{'app_env':settings.app_env,'cookie_secure':settings.cookie_secure,'serve_frontend':settings.serve_frontend,'frontend_origin':settings.frontend_origin,'signing_secret':'validated length; value withheld','status':'local owner environment, not cloud configuration'},'public_deployment':{'status':'not provisioned; destination/account/cost approval required','public_url':None,'github_remote':None,'independent_public_browser_verified':False,'cloud_restart_verified':False,'screenshots':'none; no local screenshot relabeled as deployed'},'commands':{'backend':'PYTHONPATH=backend; backend/.venv/Scripts/python.exe -m pytest backend/tests -q --basetemp=.tmp/task07-final --tb=short -o junit_family=xunit1 --junitxml=.tmp/task07-final.xml','frontend':'npm test (frontend)','build':'npm run build (frontend)','browser':'npm run smoke (frontend)','deployment_smoke':'backend/.venv/Scripts/python.exe deploy/verify_preparation.py','configuration':'python deploy/check_configuration.py','repository':'backend/.venv/Scripts/python.exe deploy/audit_repository.py'}}
 (ROOT/'deploy/evidence/release-regression.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
 print('Exported actual 231 passing tests, build durations, owner hash and explicit no-public-deployment status.')
if __name__=='__main__':main()
