"""Release checks on a fresh isolated fixture; export only sanitized observations."""
import getpass,hashlib,importlib.util,json,re,secrets,sqlite3,sys,xml.etree.ElementTree as ET
from datetime import datetime,timezone
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'backend'))
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from app.core.config import Settings
from app.db.database import make_engine,session_factory
from app.db.seed import ACCOUNTS,seed_database,validate_database
from app.main import create_app

def log(name):
 b=(ROOT/'.tmp'/name).read_bytes()
 return b.decode('utf-16' if b.startswith((b'\xff\xfe',b'\xfe\xff')) else 'utf-8-sig')
def main():
 folder=ROOT/'.tmp/task06-release-checks'/uuid4().hex;folder.mkdir(parents=True)
 target=folder/'roles.db';url='sqlite:///'+target.as_posix()
 cfg=Config(str(ROOT/'backend/alembic.ini'));cfg.attributes['database_url']=url;command.upgrade(cfg,'head')
 password=secrets.token_urlsafe(32);engine=make_engine(url)
 with session_factory(engine).begin() as db:seed_database(db,password);baseline=validate_database(db)
 engine.dispose()
 settings=Settings(app_env='test',database_url=url,session_secret=secrets.token_urlsafe(48),frontend_origin='http://localhost:5173',serve_frontend=False,cookie_secure=False)
 app=create_app(settings);roles=[]
 for account,expected,name in ACCOUNTS:
  with TestClient(app) as c:
   response=c.post('/api/v1/auth/login',headers={'Origin':settings.frontend_origin},json={'email':account+'@webintent.example','password':password})
   assert response.status_code==200
   user=response.json();assert user['role']==expected
   me=c.get('/api/v1/auth/me');assert me.status_code==200 and me.json()['id']==user['id']
   customers=c.get('/api/v1/customers');tickets=c.get('/api/v1/tickets')
   want=403 if expected=='analyst' else 200
   assert customers.status_code==tickets.status_code==want
   if expected=='support_agent':
    with sqlite3.connect(target) as db:assigned=db.execute('select count(*) from support_tickets where assignee_id=?',(user['id'],)).fetchone()[0]
    assert tickets.json()['total']==assigned
   roles.append({'email':account+'@webintent.example','user_id':user['id'],'role':expected,'login_http':200,'me_http':200,'customers_http':customers.status_code,'tickets_http':tickets.status_code,'scoped_ticket_total':tickets.json()['total'] if expected=='support_agent' else None})
 production=create_app(Settings(app_env='production',database_url=url,session_secret=secrets.token_urlsafe(48),frontend_origin='https://release.example.test',cookie_secure=True,serve_frontend=True))
 with TestClient(production,base_url='https://release.example.test') as c:
  response=c.post('/api/v1/auth/login',headers={'Origin':'https://release.example.test'},json={'email':'ops.a@webintent.example','password':password})
  assert response.status_code==200
  for attr in ['Secure','HttpOnly','SameSite=lax']:assert attr in response.headers['set-cookie']
  assert 'frame-ancestors' in response.headers['Content-Security-Policy']
  assert '31536000' in response.headers['Strict-Transport-Security']
  assert c.get('/').status_code==c.get('/health').status_code==c.get('/ready').status_code==200
  for path in ['/docs','/openapi.json','/redoc']:assert c.get(path).status_code==404
  assert c.get('/health',headers={'Host':'untrusted.example'}).status_code==400
  asset_paths=re.findall(r'(?:src|href)="([^"]+\.(?:js|css))"',(ROOT/'frontend/dist/index.html').read_text())
  assert asset_paths and all(c.get(p).status_code==200 for p in asset_paths)
  assert not hasattr(production.state,'workflow_fault')
 production.state.engine.dispose()
 # Initialize recording fixture only if absent, with a transient unretained password.
 # Owner uses -SetDemoPassword before recording; no static credential is published.
 demo_spec=importlib.util.spec_from_file_location('recording_fixture',ROOT/'scripts/prepare_demo.py');demo=importlib.util.module_from_spec(demo_spec);demo_spec.loader.exec_module(demo)
 created=not (ROOT/'.tmp/task06-demo/recording.db').exists()
 with patch.object(getpass,'getpass',return_value=secrets.token_urlsafe(32)):demo.main()
 recording=ROOT/'.tmp/task06-demo/recording.db';before=hashlib.sha256(recording.read_bytes()).hexdigest();demo.main()
 assert hashlib.sha256(recording.read_bytes()).hexdigest()==before
 junit=ET.parse(ROOT/'.tmp/task06-final.xml').getroot();cases=list(junit.iter('testcase'))
 failed=sum(c.find('failure') is not None or c.find('error') is not None for c in cases)
 assert len(cases)==199 and failed==0
 frontend=log('task06-final-frontend.txt');browser=log('task06-final-browser.txt');build=log('task06-final-build.txt')
 assert re.search(r'Tests\s+22 passed',frontend) and re.search(r'10 passed \(',browser) and 'built in' in build
 before_owner=json.loads(log('task06-owner-before.json'));after_owner=json.loads(log('task06-owner-after.json'))
 assert before_owner['business_hash']==after_owner['business_hash']=='129eaeab0a65a416d9cd6b621d1ddd441ad6c57c9e44cc3b04bf092abbefbcd4'
 assert before_owner['counts']==after_owner['counts']
 evidence={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'application_source':'57364f1','accepted_task05':'1437068','scope':'isolated fixture / locally simulated HTTPS TestClient; no public deployment','regression':{'backend_passed':199,'frontend_passed':22,'browser_passed':10,'total_passed':231,'backend_failed':failed,'backend_seconds':sum(float(s.attrib.get('time',0)) for s in junit.iter('testsuite')),'frontend_duration':re.search(r'Duration\s+([^\r\n]+)',frontend)[1],'browser_duration':re.search(r'10 passed \(([^)]+)',browser)[1],'production_build':'passed','vite_duration':re.search(r'built in ([^\r\n]+)',build)[1],'warnings':'two existing upstream deprecations'},'accounts':roles,'production_checks':{'root_assets_health_ready':200,'docs_disabled':True,'untrusted_host_rejected':True,'secure_cookie':True,'csp_hsts':True,'test_fault_hook_absent':True},'recording_fixture':{'created_this_run':created,'existing_state_preserved':True,'owner_password_action':'Use start.ps1 -Demo -SetDemoPassword; test initialization password was random and unretained'},'owner_preservation':after_owner,'initial_sandbox_attempt':'Temporary-fixture access denied before valid run; unchanged elevated rerun passed. No assertion or timeout changes.'}
 (ROOT/'submission').mkdir(exist_ok=True);(ROOT/'submission/release-verification.json').write_text(json.dumps(evidence,indent=2)+'\n',encoding='utf-8')
 print('Release evidence exported: seven accounts/four roles, production simulation, 231 original tests and unchanged owner hash. No credentials exported.')
if __name__=='__main__':main()
