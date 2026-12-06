"""Render Free simulation: no mounted volume, no known secret literals, no owner data."""
import contextlib,importlib.util,io,json,os,secrets,shutil,sqlite3,subprocess,sys
from datetime import datetime,timezone
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'backend'))
from fastapi.testclient import TestClient
from app.main import create_app
from app.db.seed import sid
spec=importlib.util.spec_from_file_location('free_bootstrap',ROOT/'deploy/bootstrap.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)

def main():
 folder=ROOT/'.tmp/task07b-tests'/uuid4().hex;folder.mkdir(parents=True)
 target=folder/'webintentos.db'
 base={k:v for k,v in os.environ.items() if k in ['PATH','SystemRoot','SYSTEMROOT','TEMP','TMP','WINDIR']}
 env={**base,'DEPLOYMENT_PROFILE':'free-demo','PUBLIC_DATA_DIR':str(folder),'DATABASE_URL':'sqlite:///'+target.as_posix(),'RENDER':'true','RENDER_EXTERNAL_URL':'https://free-fixture.onrender.com','PORT':'10000'}
 checks=[]
 def check(name,ok):assert ok,name;checks.append({'case':name,'passed':True})
 with patch.dict(os.environ,env,clear=True):
  settings,d,p=b.configuration()
  check('render_defaults_production_secure_origin',settings.app_env=='production' and settings.cookie_secure and settings.frontend_origin=='https://free-fixture.onrender.com')
  check('generated_signing_secret',len(settings.session_secret.get_secret_value())>=32)
  credentials=json.loads((folder/'.runtime-secrets.json').read_text())
  check('distinct_generated_judge_passwords',len({credentials[k] for k in ['JUDGE_ANALYST_PASSWORD','JUDGE_OPERATIONS_PASSWORD','JUDGE_SUPPORT_PASSWORD']})==3)
  b.require_linux_mount(d);check('free_profile_no_mount_required',True)
  first=b.initialize(settings,d,p);check('automatic_missing_database_initialization',first['initialized'])
  app=create_app(settings);check('no_fault_injection',not hasattr(app.state,'workflow_fault'))
  origin=settings.frontend_origin
  with TestClient(app,base_url=origin) as c:
   response=c.post('/api/v1/auth/login',headers={'Origin':origin},json={'email':'ops.a@webintent.example','password':credentials['JUDGE_OPERATIONS_PASSWORD']})
   check('generated_operations_login',response.status_code==200)
   check('secure_httponly_cookie',all(x in response.headers['set-cookie'] for x in ['Secure','HttpOnly','SameSite=lax']))
   user=response.json()
   def post(path,body):
    r=c.post('/api/v1/'+path,headers={'Origin':origin,'X-CSRF-Token':user['csrf_token']},json=body);assert r.status_code==200;return r.json()
   w=post('intents',{'text':'Assign TKT-002 to support agent B','context':{}})
   w=post('workflows/'+w['id']+'/execute',{'plan_revision':w['plan_revision']});check('safe_verified_assignment',w['business_status']=='verified')
   post('workflows/'+w['id']+'/execute',{'plan_revision':w['plan_revision']})
   check('csrf_enforced',c.post('/api/v1/intents',headers={'Origin':origin},json={'text':'Show low stock','context':{}}).status_code==403)
   check('private_credentials_not_served',c.get('/.runtime-secrets.json').status_code==404 and c.get('/.env').status_code==404)
   check('dashboard_business_data',c.get('/api/v1/dashboard/summary').status_code==200 and c.get('/api/v1/products').status_code==200)
  with TestClient(app,base_url=origin) as c:
   r=c.post('/api/v1/auth/login',headers={'Origin':origin},json={'email':'analyst.a@webintent.example','password':credentials['JUDGE_ANALYST_PASSWORD']});check('analyst_login',r.status_code==200)
   check('analyst_permissions_restricted',c.get('/api/v1/customers').status_code==403)
  with contextlib.closing(sqlite3.connect(target)) as db:
   check('admin_disabled',db.execute("select active from users where email='admin@webintent.example'").fetchone()==(0,))
   check('assignment_idempotent',db.execute("select assignee_id,version from support_tickets where code='TKT-002'").fetchone()==(sid('user:support.b'),2))
   hashes=db.execute('select email,password_hash from users order by email').fetchall()
  app.state.engine.dispose()
  later=b.initialize(settings,d,p);check('existing_database_not_reset',later['existing_data_preserved'])
  with contextlib.closing(sqlite3.connect(target)) as db:check('existing_passwords_preserved',hashes==db.execute('select email,password_hash from users order by email').fetchall())
 # Same filesystem but fresh environment reloads the same private generated secret.
 with patch.dict(os.environ,env,clear=True):
  settings2,d,p=b.configuration();check('same_filesystem_secret_stable',settings2.session_secret.get_secret_value()==credentials['SESSION_SECRET'])
 # Explicitly disposable unique test fixture: simulate full ephemeral filesystem loss.
 assert folder.resolve().is_relative_to((ROOT/'.tmp/task07b-tests').resolve())
 shutil.rmtree(folder);folder.mkdir()
 with patch.dict(os.environ,env,clear=True):
  reset_settings,d,p=b.configuration();b.initialize(reset_settings,d,p)
  check('filesystem_loss_generates_new_secret',reset_settings.session_secret.get_secret_value()!=credentials['SESSION_SECRET'])
  with contextlib.closing(sqlite3.connect(target)) as db:
   check('filesystem_loss_recreates_pristine_synthetic_data',db.execute("select assignee_id,version from support_tickets where code='TKT-002'").fetchone()==(None,1))
   check('filesystem_loss_clears_history',db.execute('select count(*) from workflow_executions').fetchone()==(0,))
 # Redacted failures for each relevant invalid configuration input.
 tests=[('APP_ENV','wrong'),('COOKIE_SECURE','false'),('SIMULATED_PAYMENTS_ONLY','false'),('SESSION_SECRET','private-short'),('PORT','bad'),('WEB_CONCURRENCY','2'),('PUBLIC_DEMO_DEPLOYMENT','false')]
 for key,value in tests:
  with patch.dict(os.environ,{**env,key:value},clear=True):
   try:b.configuration()
   except SystemExit as exc:
    message=str(exc);check('diagnostic_'+key,key in message or (key=='WEB_CONCURRENCY' and 'worker' in message))
    check('redacted_'+key,value not in message)
   else:raise AssertionError(key+' accepted')
 with patch.dict(os.environ,{**env,'DEPLOYMENT_PROFILE':'persistent'},clear=True):
  with patch.object(sys,'platform','linux'),patch.object(Path,'read_text',return_value='1 0 0:1 / / rw - ext4 /dev/test rw'):
   try:b.require_linux_mount(folder)
   except SystemExit:check('persistent_mount_still_required',True)
   else:raise AssertionError('Persistent mount bypassed')
 # Values from Pydantic inputs cannot appear in diagnostics.
 with patch.dict(os.environ,{**env,'SESSION_SECRET':secrets.token_urlsafe(48),'RENDER':'false','FRONTEND_ORIGIN':'http://invalid-private.example.test'},clear=True):
  try:b.configuration()
  except SystemExit as exc:check('origin_diagnostic_redacted','FRONTEND_ORIGIN' in str(exc) and 'invalid-private' not in str(exc))
  else:raise AssertionError('Insecure origin accepted')
 out={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'scope':'isolated Windows production simulation, no actual cloud reset','checks':checks,'passed':len(checks),'owner_data_used':False,'persistent_profile_mount_guard_preserved':True,'durability':'free database lifetime only'}
 dest=ROOT/'deploy/evidence/task07b';dest.mkdir(exist_ok=True);(dest/'free-profile-tests.json').write_text(json.dumps(out,indent=2)+'\n')
 print(f'{len(checks)} free-profile checks passed; secrets never printed, owner data untouched.')
if __name__=='__main__':main()
