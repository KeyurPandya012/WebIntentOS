"""Isolated deployment checks; outputs distinguish local evidence from public tests."""
import importlib.util,json,os,secrets,shutil,sqlite3,subprocess,sys,time,urllib.request
from datetime import datetime,timezone
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'backend'))
from fastapi.testclient import TestClient
from app.main import create_app
from app.db.seed import sid
spec=importlib.util.spec_from_file_location('cloud_bootstrap',ROOT/'deploy/bootstrap.py');bootstrap=importlib.util.module_from_spec(spec);spec.loader.exec_module(bootstrap)

def main():
 folder=ROOT/'.tmp/task07-deploy'/uuid4().hex;folder.mkdir(parents=True)
 target=folder/'public.db';origin='https://deployment.example.test'
 passwords={name:secrets.token_urlsafe(24) for name in ['analyst','operations','support']}
 env={'APP_ENV':'production','SESSION_SECRET':secrets.token_urlsafe(48),'COOKIE_SECURE':'true','SERVE_FRONTEND':'true','SIMULATED_PAYMENTS_ONLY':'true','FRONTEND_ORIGIN':origin,'PUBLIC_DEMO_DEPLOYMENT':'true','INITIALIZE_PUBLIC_DEMO':'true','PUBLIC_DATA_DIR':str(folder),'DATABASE_URL':'sqlite:///'+target.as_posix(),'WEB_CONCURRENCY':'1',**{'JUDGE_'+k.upper()+'_PASSWORD':v for k,v in passwords.items()}}
 checks=[]
 def reject(name,changes):
  with patch.dict(os.environ,{**env,**changes}):
   try:
    s,d,p=bootstrap.configuration();bootstrap.initialize(s,d,p)
   except SystemExit:checks.append({'case':name,'passed':True});return
   raise AssertionError(name+' unexpectedly accepted')
 reject('explicit_deployment_gate',{'PUBLIC_DEMO_DEPLOYMENT':'false'})
 reject('first_boot_opt_in',{'INITIALIZE_PUBLIC_DEMO':'false'})
 reject('missing_password',{'JUDGE_ANALYST_PASSWORD':''})
 reject('distinct_passwords',{'JUDGE_OPERATIONS_PASSWORD':passwords['analyst']})
 reject('insecure_origin',{'FRONTEND_ORIGIN':'http://deployment.example.test'})
 reject('multi_worker',{'WEB_CONCURRENCY':'2'})
 reject('owner_data_path',{'PUBLIC_DATA_DIR':str(ROOT/'data'),'DATABASE_URL':'sqlite:///'+(ROOT/'data/webintentos.db').as_posix()})
 assert not target.exists()
 with patch.object(sys,'platform','linux'),patch.object(Path,'read_text',return_value='1 0 0:1 / / rw - ext4 /dev/test rw'):
  try:bootstrap.require_linux_mount(folder)
  except SystemExit:checks.append({'case':'linux_missing_mount_refused','passed':True})
  else:raise AssertionError('Unattached data directory accepted')
 with patch.dict(os.environ,{**env,'FRONTEND_ORIGIN':'','RENDER':'true','RENDER_EXTERNAL_URL':'https://fixture-only.onrender.com'}):
  s,d,p=bootstrap.configuration();assert s.frontend_origin=='https://fixture-only.onrender.com'
  checks.append({'case':'render_assigned_origin_resolution','passed':True})
 unknown=folder/'unknown.db';unknown.write_bytes(b'not a database');before=unknown.read_bytes()
 reject('unknown_database_preserved',{'DATABASE_URL':'sqlite:///'+unknown.as_posix()});assert unknown.read_bytes()==before
 with patch.dict(os.environ,env):
  settings,data_dir,path=bootstrap.configuration();first=bootstrap.initialize(settings,data_dir,path);assert first['initialized']
  ordinary=folder/'ordinary-demo.db';shutil.copyfile(target,ordinary)
  with sqlite3.connect(ordinary) as db:db.execute("delete from demo_metadata where key='public_demo_profile'")
  reject('ordinary_local_fixture_copy_refused',{'DATABASE_URL':'sqlite:///'+ordinary.as_posix()})
  app=create_app(settings)
  assert not hasattr(app.state,'workflow_fault')
  def login(c,account,kind):
   response=c.post('/api/v1/auth/login',headers={'Origin':origin},json={'email':account+'@webintent.example','password':passwords[kind]})
   assert response.status_code==200
   assert all(v in response.headers['set-cookie'] for v in ['Secure','HttpOnly','SameSite=lax'])
   return response.json()
  def post(c,u,path,body):
   response=c.post('/api/v1/'+path,headers={'Origin':origin,'X-CSRF-Token':u['csrf_token']},json=body)
   assert response.status_code==200
   return response.json()
  with TestClient(app,base_url=origin) as c:
   u=login(c,'ops.a','operations');assert c.get('/api/v1/dashboard/summary').status_code==200
   assert c.get('/.env').status_code==c.get('/backend/app/main.py').status_code==404
   assert c.get('/docs').status_code==404
   blocked=c.post('/api/v1/intents',headers={'Origin':origin},json={'text':'Show low stock','context':{}});assert blocked.status_code==403
   w=post(c,u,'intents',{'text':'Assign TKT-002 to support agent B','context':{}})
   w=post(c,u,'workflows/'+w['id']+'/execute',{'plan_revision':w['plan_revision']});assert w['business_status']=='verified'
   assignment_id=w['id']
   post(c,u,'workflows/'+w['id']+'/execute',{'plan_revision':w['plan_revision']})
   report=post(c,u,'intents',{'text':'Export November 2026 net receipts report as CSV','context':{}})
   report=post(c,u,'workflows/'+report['id']+'/execute',{'plan_revision':report['plan_revision']});assert report['business_status']=='verified'
   report_id=next(a['id'] for a in report['artifacts'] if a['kind']=='reports.export')
   assert c.get('/api/v1/reports/'+report_id+'/download').status_code==200
   refund=post(c,u,'intents',{'text':'Simulate a refund of INR 500 for PAY-0102 because of a damaged item','context':{}})
   refund=post(c,u,'workflows/'+refund['id']+'/execute',{'plan_revision':refund['plan_revision']});assert refund['status']=='awaiting_confirmation'
   with sqlite3.connect(target) as db:assert db.execute('select count(*) from refunds where payment_id=?',(sid('payment:102'),)).fetchone()[0]==0
   approval=next(a['id'] for a in refund['approvals'] if a['status']=='pending')
   refund=post(c,u,'approvals/'+approval+'/decision',{'decision':'approve'})
   refund=post(c,u,'workflows/'+refund['id']+'/execute',{'plan_revision':refund['plan_revision']});assert refund['business_status']=='verified'
   post(c,u,'workflows/'+refund['id']+'/execute',{'plan_revision':refund['plan_revision']})
  with TestClient(app,base_url=origin) as c:
   a=login(c,'analyst.a','analyst');assert c.get('/api/v1/customers').status_code==403
   denial=post(c,a,'intents',{'text':'Refund INR 500 for PAY-0102 because of damage','context':{}});assert denial['status']=='denied'
  with TestClient(app,base_url=origin) as c:
   login(c,'support.a','support');assert c.get('/api/v1/tickets').status_code==200
   assert c.get('/api/v1/tickets/'+sid('ticket:2')).status_code in (403,404)
  with sqlite3.connect(target) as db:
   assert db.execute("select active from users where email='admin@webintent.example'").fetchone()==(0,)
   assert db.execute("select active from users where email='support.b@webintent.example'").fetchone()==(1,)
   assignment=db.execute("select assignee_id,version from support_tickets where code='TKT-002'").fetchone()
   assert assignment==(sid('user:support.b'),2)
   assert db.execute('select count(*),sum(amount_minor) from refunds where payment_id=?',(sid('payment:102'),)).fetchone()==(1,50000)
   hash_before=db.execute('select email,password_hash,active from users order by email').fetchall()
  app.state.engine.dispose()
  # Re-run the real bootstrap CLI without passwords/first-init permission; no reseed.
  restarted_env={**os.environ,'INITIALIZE_PUBLIC_DEMO':'false','JUDGE_ANALYST_PASSWORD':'','JUDGE_OPERATIONS_PASSWORD':'','JUDGE_SUPPORT_PASSWORD':''}
  result=subprocess.run([sys.executable,str(ROOT/'deploy/bootstrap.py'),'--prepare-only'],env=restarted_env,cwd=ROOT,capture_output=True,text=True,timeout=30)
  assert result.returncode==0,'Restart bootstrap failed; private logs withheld'
  restarted=create_app(settings)
  with TestClient(restarted,base_url=origin) as c:
   u=login(c,'ops.a','operations')
   assert c.get('/api/v1/workflows/'+assignment_id).status_code==200
   assert c.get('/api/v1/reports/'+report_id+'/download').status_code==200
  restarted.state.engine.dispose()
  with sqlite3.connect(target) as db:
   assert db.execute('select email,password_hash,active from users order by email').fetchall()==hash_before
   assert db.execute("select assignee_id,version from support_tickets where code='TKT-002'").fetchone()==assignment
   assert db.execute('select count(*),sum(amount_minor) from refunds where payment_id=?',(sid('payment:102'),)).fetchone()==(1,50000)
  checks.extend({'case':n,'passed':True} for n in ['synthetic_initialization','admin_disabled_assignment_target_active','three_distinct_judge_accounts','secure_cookie_csrf_rbac','private_paths_absent','safe_assignment_idempotency','exact_refund_approval_idempotency_persistence','support_scope','report_persistence','restart_preserves_passwords_assignment_history'])
  # Actual production-mode Uvicorn process over local HTTP; TLS remains unverified.
  import socket
  with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
  with (folder/'server.log').open('w') as output:
   proc=subprocess.Popen([sys.executable,'-m','uvicorn','app.main:create_app','--factory','--app-dir','backend','--host','127.0.0.1','--port',str(port),'--no-access-log','--no-proxy-headers'],env=restarted_env,cwd=ROOT,stdout=output,stderr=output)
   try:
    deadline=time.monotonic()+20
    while True:
     try:
      req=urllib.request.Request(f'http://127.0.0.1:{port}/ready',headers={'Host':'deployment.example.test'})
      assert urllib.request.urlopen(req,timeout=1).status==200;break
     except OSError:
      if time.monotonic()>deadline:raise
      time.sleep(.2)
    for route in ['/','/health','/ready']:
     req=urllib.request.Request(f'http://127.0.0.1:{port}'+route,headers={'Host':'deployment.example.test'})
     assert urllib.request.urlopen(req,timeout=2).status==200
   finally:proc.terminate();proc.wait(timeout=10)
  checks.append({'case':'actual_production_process_local_http','passed':True})
 evidence={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'application_source':'57364f1','baseline':'b1f590c','scope':'Local isolated production settings / TestClient HTTPS simulation plus real local HTTP Uvicorn; NOT a public cloud test','checks':checks,'passed':sum(c['passed'] for c in checks),'public_url':None,'cloud_restart_verified':False,'local_restart_preservation_verified':True,'docker_build':'not run: Docker Linux engine unavailable'}
 dest=ROOT/'deploy/evidence';dest.mkdir(exist_ok=True);(dest/'local-production-smoke.json').write_text(json.dumps(evidence,indent=2)+'\n',encoding='utf-8')
 print(f"{len(checks)} isolated deployment checks passed. No public deployment or HTTPS cloud verification claimed.")
if __name__=='__main__':main()
