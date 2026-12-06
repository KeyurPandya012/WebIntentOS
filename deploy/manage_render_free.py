"""Owner-authorized repair of ONE existing Free service using official Render REST API.

Run with the existing global tooling Python (PyYAML), after official `render login`.
No tokens/passwords are printed, committed or accepted as CLI arguments.
"""
import argparse,json,os,secrets,urllib.request,urllib.error
from datetime import datetime,timezone
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]
SERVICE='srv-dcafm2lg1s2s73autbgg'
REPOSITORY='https://github.com/KeyurPandya012/WebIntentOS'

def private_write(path,data):
 path.parent.mkdir(parents=True,exist_ok=True)
 with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600),'w',encoding='utf-8') as stream:json.dump(data,stream,indent=2)

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--configure',action='store_true');parser.add_argument('--final-state',action='store_true');args=parser.parse_args()
 config=yaml.safe_load((Path.home()/'.render/cli.yaml').read_text())
 token=config['api']['key']
 def api(method,path,data=None):
  request=urllib.request.Request('https://api.render.com/v1/'+path,data=json.dumps(data).encode() if data is not None else None,method=method,headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','Accept':'application/json'})
  try:
   with urllib.request.urlopen(request,timeout=30) as response:
    body=response.read();return json.loads(body) if body else None
  except urllib.error.HTTPError as exc:raise SystemExit(f'Render API HTTP {exc.code}; response withheld to protect environment values.') from None
 service=api('GET','services/'+SERVICE)
 assert service['id']==SERVICE and service['repo'].rstrip('/')==REPOSITORY
 assert service['ownerId']==config['workspace'] and service['serviceDetails']['plan']=='free'
 assert service['branch']=='main' and service['serviceDetails']['runtime']=='docker'
 url=service['serviceDetails']['url'].rstrip('/');assert url.startswith('https://') and url.endswith('.onrender.com')
 if args.final_state:
  rows=api('GET','services/'+SERVICE+'/deploys?limit=1');latest=rows[0].get('deploy',rows[0])
  result={'service_id':SERVICE,'url':url,'plan':service['serviceDetails']['plan'],'health_check_path':service['serviceDetails']['healthCheckPath'],'auto_deploy':service.get('autoDeploy'),'auto_deploy_trigger':service.get('autoDeployTrigger'),'deployment_id':latest['id'],'deployment_status':latest['status'],'deployed_commit':latest.get('commit',{}).get('id'),'observed_utc':datetime.now(timezone.utc).isoformat(),'auto_deploy_note':'Paused after live verification so evidence-only pushes do not reset the ephemeral demo. Runtime source remains the tested fix commit.'}
  assert result['deployment_status']=='live' and result['health_check_path']=='/ready'
  assert result['auto_deploy']=='no' or result['auto_deploy_trigger']=='off'
  dest=ROOT/'deploy/evidence/task07b';dest.mkdir(exist_ok=True);(dest/'render-live-service.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result));return
 env={};cursor=None
 while True:
  query='?limit=100'+('&cursor='+cursor if cursor else '')
  rows=api('GET','services/'+SERVICE+'/env-vars'+query)
  for row in rows:
   item=row.get('envVar',row);env[item['key']]=item['value']
  if len(rows)<100:break
  cursor=rows[-1].get('cursor');assert cursor
 initial_keys=sorted(env)
 summary={'timestamp_utc':datetime.now(timezone.utc).isoformat(),'service_id':SERVICE,'owner_workspace_verified':True,'repo':REPOSITORY,'branch':'main','runtime':'docker','plan':'free','url':url,'initial_environment_keys':initial_keys,'initial_session_secret_status':'missing' if not env.get('SESSION_SECRET') else ('short' if len(env['SESSION_SECRET'])<32 else 'configured'),'configured_this_run':False}
 if args.configure:
  private=ROOT/'.tmp/task07b-private';credentials_path=private/'judge-access.json'
  if credentials_path.exists():credentials=json.loads(credentials_path.read_text())
  else:
   credentials={'url':url,'SESSION_SECRET':secrets.token_urlsafe(48),'accounts':{email:{'role':role,'password':secrets.token_urlsafe(24),'environment_key':key} for email,role,key in [('analyst.a@webintent.example','Analyst','JUDGE_ANALYST_PASSWORD'),('ops.a@webintent.example','Operations Manager','JUDGE_OPERATIONS_PASSWORD'),('support.a@webintent.example','Support Agent','JUDGE_SUPPORT_PASSWORD')]}}
   private_write(credentials_path,credentials)
  private_write(private/'render-env-before.json',env)
  desired={'DEPLOYMENT_PROFILE':'free-demo','APP_ENV':'production','SESSION_SECRET':credentials['SESSION_SECRET'],'COOKIE_SECURE':'true','FRONTEND_ORIGIN':url,'SERVE_FRONTEND':'true','DATABASE_URL':'sqlite:////tmp/webintentos-demo/webintentos.db','PUBLIC_DATA_DIR':'/tmp/webintentos-demo','PUBLIC_DEMO_DEPLOYMENT':'true','INITIALIZE_PUBLIC_DEMO':'false','SIMULATED_PAYMENTS_ONLY':'true','WEB_CONCURRENCY':'1',**{v['environment_key']:v['password'] for v in credentials['accounts'].values()}}
  merged={**env,**desired}
  api('PUT','services/'+SERVICE+'/env-vars',[{'key':k,'value':v} for k,v in merged.items()])
  # Keep the same existing Free service and configure readiness; no new service/plan.
  api('PATCH','services/'+SERVICE,{'serviceDetails':{'healthCheckPath':'/ready'}})
  current=api('GET','services/'+SERVICE);assert current['serviceDetails']['plan']=='free'
  summary.update(configured_this_run=True,configured_environment_keys=sorted(desired),health_check_path=current['serviceDetails'].get('healthCheckPath'),credentials_location='.tmp/task07b-private/judge-access.json',expenditure='no purchase or plan upgrade; existing Free service only')
 dest=ROOT/'deploy/evidence/task07b';dest.mkdir(exist_ok=True)
 (dest/'render-configuration.json').write_text(json.dumps(summary,indent=2)+'\n')
 print(json.dumps(summary))
if __name__=='__main__':main()
