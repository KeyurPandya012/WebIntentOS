"""Final read-only HTTPS acceptance after leaving the Free fixture pristine."""
import json
from datetime import datetime,timezone
from pathlib import Path
import httpx
ROOT=Path(__file__).resolve().parents[1];URL='https://webintentos-klb6.onrender.com'
def main():
 private=json.loads((ROOT/'.tmp/task07b-private/judge-access.json').read_text());assert private['url']==URL
 result={'url':URL,'source_commit':'c1066b1','timestamp_utc':datetime.now(timezone.utc).isoformat(),'certificate_verification':True,'public_http':{},'judge_logins':[]}
 with httpx.Client(base_url=URL,verify=True,timeout=60) as c:
  for path in ['/','/health','/ready']:
   r=c.get(path);assert r.status_code==200;result['public_http'][path]=200
 for email,account in private['accounts'].items():
  with httpx.Client(base_url=URL,verify=True,timeout=60) as c:
   r=c.post('/api/v1/auth/login',headers={'Origin':URL},json={'email':email,'password':account['password']});assert r.status_code==200
   result['judge_logins'].append({'email':email,'status':200})
   if email.startswith('ops.'):
    rows=c.get('/api/v1/tickets',params={'q':'TKT-002'}).json();t=c.get('/api/v1/tickets/'+rows['items'][0]['id']).json()
    rows=c.get('/api/v1/payments',params={'q':'PAY-0102'}).json();p=c.get('/api/v1/payments/'+rows['items'][0]['id']).json()
    history=c.get('/api/v1/workflows').json()
    result['pristine_business_fixture']={'ticket_version':t['version'],'ticket_assignee':t['assignee'],'refund_count':len(p['refunds']),'remaining_minor':p['remaining_minor'],'workflow_history_total':history['total']}
    assert t['version']==1 and t['assignee']=='Unassigned' and not p['refunds'] and p['remaining_minor']==500000 and history['total']==0
    no_csrf=c.post('/api/v1/intents',headers={'Origin':URL},json={'text':'Show low stock','context':{}});assert no_csrf.status_code==403;result['live_csrf_rejection']=403
 result['status']='passed';(ROOT/'deploy/evidence/task07b/final-live-ready.json').write_text(json.dumps(result,indent=2)+'\n')
 print('Final public HTTPS ready: homepage/health/readiness 200, three judge logins 200, CSRF 403, pristine canonical fixture; no business mutation.')
if __name__=='__main__':main()
