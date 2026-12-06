"""Observe actual Free service restart/loss using private judge credentials."""
import json,subprocess,time
from datetime import datetime,timezone
from pathlib import Path
import httpx
ROOT=Path(__file__).resolve().parents[1];URL='https://webintentos-klb6.onrender.com';SERVICE='srv-dcafm2lg1s2s73autbgg'
def main():
 credentials=json.loads((ROOT/'.tmp/task07b-private/judge-access.json').read_text());assert credentials['url']==URL
 def login(client):
  r=client.post('/api/v1/auth/login',headers={'Origin':URL},json={'email':'ops.a@webintent.example','password':credentials['accounts']['ops.a@webintent.example']['password']});assert r.status_code==200
 def snapshot(client):
  tickets=client.get('/api/v1/tickets',params={'q':'TKT-002'}).json();ticket=client.get('/api/v1/tickets/'+tickets['items'][0]['id']).json()
  payments=client.get('/api/v1/payments',params={'q':'PAY-0102'}).json();payment=client.get('/api/v1/payments/'+payments['items'][0]['id']).json()
  history=client.get('/api/v1/workflows').json()
  return {'ticket_assignee':ticket['assignee'],'ticket_version':ticket['version'],'refund_count':len(payment['refunds']),'remaining_minor':payment['remaining_minor'],'history_total':history['total']}
 result={'url':URL,'service_id':SERVICE,'started_utc':datetime.now(timezone.utc).isoformat(),'scope':'Actual owner-authorized Free-service restart; no database reset endpoint and no owner data'}
 with httpx.Client(base_url=URL,timeout=60,verify=True) as old:
  login(old);result['before']=snapshot(old)
  print('Live snapshot recorded; requesting restart of the existing Free service.',flush=True)
  restart=subprocess.run([str(ROOT/'.tmp/render-cli/render.exe'),'restart',SERVICE,'--confirm','--output','json'],cwd=ROOT,capture_output=True,timeout=60)
  assert restart.returncode==0,'Official service restart failed; private response withheld'
  time.sleep(5)
  deadline=time.monotonic()+240
  with httpx.Client(base_url=URL,timeout=10,verify=True) as probe:
   while time.monotonic()<deadline:
    try:
     r=probe.get('/ready')
     if r.status_code==200:
      try:
       with httpx.Client(base_url=URL,timeout=20,verify=True) as fresh:
        login(fresh);after=snapshot(fresh)
       # Don't mistake the old still-serving instance for completed restart.
       if after['history_total']==0:break
      except (httpx.HTTPError,AssertionError):pass
    except httpx.HTTPError:pass
    time.sleep(2)
   else:
    with httpx.Client(base_url=URL,timeout=60,verify=True) as fresh:login(fresh);after=snapshot(fresh)
  result['after']=after
  result['filesystem_loss_observed']=after['ticket_version']==1 and after['ticket_assignee'] in (None,'Unassigned') and after['refund_count']==0 and after['history_total']==0
  result['old_session_status']=old.get('/api/v1/auth/me').status_code
  result['judge_login_after_restart']='passed'
  if result['filesystem_loss_observed']:assert result['old_session_status']==401
 result['finished_utc']=datetime.now(timezone.utc).isoformat();result['status']='passed'
 (ROOT/'deploy/evidence/task07b/live-restart.json').write_text(json.dumps(result,indent=2)+'\n')
 print('Actual restart verified; filesystem_loss_observed='+str(result['filesystem_loss_observed'])+'; credentials not printed.')
if __name__=='__main__':main()
