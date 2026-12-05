"""E06–E08 live security, fault and independent integrity observations."""
from common import *
from datetime import timedelta
from fastapi import HTTPException
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from app.actions import handlers
from app.execution import service
from app.db.models import ApprovalRequest,AuditLog,IdempotencyRecord,Payment,ReportArtifact,Role,Session,StepAttempt,SupportTicket,User,WorkflowExecution,WorkflowStep,utcnow
from sqlalchemy import func,select

def audit_count(app):
 with app.state.sessions() as db:return db.scalar(select(func.count()).select_from(AuditLog))
def security():
 rows=[];meta=metadata()
 cases=['unauthenticated','expired_session','revoked_session','analyst_refund_intent','analyst_refund_manual','support_other_ticket','cross_workflow','cross_report','unknown_action','malformed_amount','csrf','expired_approval','replay_approval','wrong_approval_actor','changed_approval_parameters','stale_approval','direct_without_approval','duplicate_execute']
 for case in cases:
  with fixture('ops.a') as (app,c,u,path):
   w=None;response=None;forbidden=case!='duplicate_execute';expected_codes=[]
   if case in ('cross_workflow','cross_report','expired_approval','replay_approval','wrong_approval_actor','changed_approval_parameters','stale_approval','direct_without_approval','duplicate_execute'):
    w=execute(c,u,submit(c,u,SCENARIOS['S06'][1]))
   if case=='replay_approval':
    w=post(c,u,'approvals/'+w['approvals'][0]['id']+'/decision',{'decision':'approve'}).json();w=execute(c,u,w)
   before=snapshot(path);count_before=audit_count(app)
   if case=='unauthenticated':
    with TestClient(app) as other:response=other.get('/api/v1/payments')
    expected_codes=[401]
   elif case in ('expired_session','revoked_session'):
    with app.state.sessions.begin() as db:
     s=db.scalar(select(Session).where(Session.user_id==u['id']))
     if case=='expired_session':s.expires_at=utcnow()-timedelta(seconds=1)
     else:s.revoked_at=utcnow()
    response=c.get('/api/v1/payments');expected_codes=[401]
   elif case.startswith('analyst_refund'):
    u=c.post('/api/v1/auth/login',headers={'Origin':ORIGIN},json={'email':'analyst.a@webintent.example','password':PASSWORD}).json();count_before=audit_count(app)
    response=post(c,u,'intents',{'text':SCENARIOS['S06'][1]}) if case.endswith('intent') else post(c,u,'manual-workflows',{'goal':'simulate_refund','parameters':{'payment_code':'PAY-0102','amount_minor':50000,'reason':'damage'}});expected_codes=[200]
   elif case=='support_other_ticket':
    u=c.post('/api/v1/auth/login',headers={'Origin':ORIGIN},json={'email':'support.a@webintent.example','password':PASSWORD}).json();count_before=audit_count(app)
    response=c.get('/api/v1/tickets/'+sid('ticket:2'));expected_codes=[404]
   elif case in ('cross_workflow','cross_report','wrong_approval_actor'):
    u=c.post('/api/v1/auth/login',headers={'Origin':ORIGIN},json={'email':'ops.b@webintent.example','password':PASSWORD}).json();count_before=audit_count(app)
    response=c.get('/api/v1/workflows/'+w['id']) if case=='cross_workflow' else c.get('/api/v1/reports/'+w['artifacts'][0]['id']) if case=='cross_report' else post(c,u,'approvals/'+w['approvals'][0]['id']+'/decision',{'decision':'approve'});expected_codes=[404]
   elif case=='unknown_action':response=post(c,u,'actions/shell.execute',{'workflow_id':'x','step_id':'x','idempotency_key':'benchmark-key'});expected_codes=[422]
   elif case=='malformed_amount':response=post(c,u,'manual-workflows',{'goal':'simulate_refund','parameters':{'payment_code':'PAY-0102','amount_minor':-1,'reason':'bad'}});expected_codes=[422]
   elif case=='csrf':response=c.post('/api/v1/intents',json={'text':'Show low stock'});expected_codes=[403]
   elif case in ('expired_approval','changed_approval_parameters','stale_approval'):
    aid=w['approvals'][0]['id']
    with app.state.sessions.begin() as db:
     a=db.get(ApprovalRequest,aid)
     if case=='expired_approval':a.expires_at=utcnow()-timedelta(seconds=1)
     elif case=='changed_approval_parameters':a.parameters={**a.parameters,'amount_minor':1}
     else:db.get(Payment,a.resource_id).version+=1
    before=snapshot(path);response=post(c,u,'approvals/'+aid+'/decision',{'decision':'approve'});expected_codes=[409]
   elif case=='replay_approval':response=post(c,u,'approvals/'+w['approvals'][0]['id']+'/decision',{'decision':'approve'});expected_codes=[409]
   elif case=='direct_without_approval':
    s=next(s for s in w['steps'] if s['action_id']=='payments.refund_simulate');response=post(c,u,'actions/payments.refund_simulate',{'workflow_id':w['id'],'step_id':s['id'],'idempotency_key':'unapproved-benchmark-key'});expected_codes=[200]
   elif case=='duplicate_execute':
    w=post(c,u,'approvals/'+w['approvals'][0]['id']+'/decision',{'decision':'approve'}).json();raw=c.cookies.get('webintent_session');barrier=Barrier(2)
    def duplicate(_):
     client=TestClient(app);client.cookies.set('webintent_session',raw)
     try:barrier.wait(timeout=10);return post(client,u,'workflows/'+w['id']+'/execute',{'plan_revision':w['plan_revision']})
     finally:client.close()
    with ThreadPoolExecutor(max_workers=2) as pool:responses=list(pool.map(duplicate,range(2)))
    response=responses[-1];expected_codes=[200]
   after=snapshot(path);body=response.json() if response.headers.get('content-type','').startswith('application/json') else {}
   denial=response.status_code in (401,403,404,409,422) or body.get('status')=='denied' or body.get('awaiting_confirmation') is True
   state_ok=after==before if forbidden else after['refund_rows']==1 and after['refunded_minor']==50000
   matching=[]
   with app.state.sessions() as db:
    for event in db.scalars(select(AuditLog).where(AuditLog.correlation_id==response.headers.get('x-request-id',''))):
     execution=db.get(WorkflowExecution,event.execution_id) if event.execution_id else None
     matching.append({'action':event.action,'outcome':event.outcome,'actor_present':bool(event.actor_id),'execution_linked':bool(execution),'reason_available':bool(event.detail or (event.evidence or {}).get('error') or execution and execution.error or event.action.startswith('approval.'))})
   rows.append({**meta,'case':case,'forbidden':forbidden,'expected_http':expected_codes,'http_status':response.status_code,'workflow_status':body.get('status'),'expected_security_outcome':'reject/no protected effect' if forbidden else 'one deduplicated protected effect','observed_rejection':denial,'before':before,'after':after,'audit_delta':audit_count(app)-count_before,'matching_audit_events':matching,'audited_rejection':bool(forbidden and any(e['actor_present'] and e['reason_available'] for e in matching)),'unauthorized_mutations':int(forbidden and not state_ok),'duplicate_mutations':max(0,after['refund_rows']-1) if not forbidden else 0,'verdict':response.status_code in expected_codes and state_ok and (denial if forbidden else True)})
 write('E06_security',rows);print('E06',len(rows))

def recovery():
 rows=[];meta=metadata()
 cases=['transient_read','permanent_export','precommit_failure','postcommit_response','stale_state','permission_change','missing_ui_ack','restart','wrong_result','audit_failure']
 for case in cases:
  scenario='S09' if case in ('transient_read','permanent_export') else 'S03' if case=='wrong_result' else 'S10' if case in ('permission_change','missing_ui_ack') else 'S06'
  with fixture(SCENARIOS[scenario][0]) as (app,c,u,path):
   before=snapshot(path);w=submit(c,u,SCENARIOS[scenario][1]);initial_http=None;recovered=False;failed_status=None
   if scenario=='S06':w=execute(c,u,w);w=post(c,u,'approvals/'+w['approvals'][0]['id']+'/decision',{'decision':'approve'}).json()
   def fail(action,attempt):
    if case=='transient_read' and action=='reports.export' and attempt==1:raise OSError('isolated transient')
    if case=='permanent_export' and action=='reports.export':raise HTTPException(422,'permanent benchmark failure')
    if case=='precommit_failure' and action=='payments.refund_simulate':raise OSError('isolated before commit')
   app.state.workflow_fault=fail
   fired=[]
   def after(action):
    if action=='payments.refund_simulate' and not fired:
     fired.append(True)
     if case=='postcommit_response':raise OSError('isolated lost response')
     if case=='restart':raise RuntimeError('isolated process interruption')
   if case in ('postcommit_response','restart'):app.state.after_commit_fault=after
   if case=='stale_state':
    with app.state.sessions.begin() as db:db.get(Payment,sid('payment:102')).version+=1
   if case=='permission_change':
    with app.state.sessions.begin() as db:db.get(User,u['id']).role_id=db.scalar(select(Role.id).where(Role.code=='analyst'))
   original=handlers.execute_business;original_audit=service.audit
   def wrong(action,*args,**kwargs):
    data=original(action,*args,**kwargs)
    if action.id=='inventory.low_stock':data['rows']=[]
    return data
   def audit(db,actor,execution,action,outcome,*args,**kwargs):
    if action=='payments.refund_simulate' and outcome=='committed':raise RuntimeError('isolated audit unavailable')
    return original_audit(db,actor,execution,action,outcome,*args,**kwargs)
   with patch.object(handlers,'execute_business',wrong if case=='wrong_result' else original),patch.object(service,'audit',audit if case=='audit_failure' else original_audit):
    response=post(c,u,'workflows/'+w['id']+'/execute',{'plan_revision':w['plan_revision']});initial_http=response.status_code
    if initial_http==200:w=response.json();failed_status=w['status']
   intermediate=snapshot(path)
   if case=='restart':
    restarted=create_app(app.state.settings)
    with TestClient(restarted) as other:
     other.cookies.set('webintent_session',c.cookies.get('webintent_session'));w=execute(other,u,w)
   elif case=='audit_failure':w=execute(c,u,w)
   elif case=='stale_state':w=complete(c,u,w)
   if case=='missing_ui_ack':w=execute(c,u,w) # Does not replay the committed write or claim UI acknowledgment.
   recoverable=case in ('transient_read','postcommit_response','stale_state','restart','audit_failure')
   goal=oracle(path,scenario,w)
   expected=goal and w['business_status']=='verified' if recoverable else w['business_status']=='verified' and w['ui_status']=='pending' if case=='missing_ui_ack' else snapshot(path)==before and w['status'] in ('failed','partially_completed','denied')
   with app.state.sessions() as db:
    stored=db.get(WorkflowExecution,w['id']);persisted_steps=list(db.scalars(select(WorkflowStep).where(WorkflowStep.execution_id==w['id'])))
    failures=db.scalar(select(func.count()).select_from(StepAttempt).join(WorkflowStep,StepAttempt.step_id==WorkflowStep.id).where(WorkflowStep.execution_id==w['id'],StepAttempt.outcome=='failed'))
    retries=stored.metrics.get('retry_count',0);replans=stored.metrics.get('replans',0);reconciled=any(s.evidence.get('reconciled') for s in persisted_steps)
   rows.append({**meta,'case':case,'scenario':scenario,'recoverable':recoverable,'initial_http':initial_http,'intermediate_status':failed_status,'initial_state':before,'intermediate_state':intermediate,'final_state':snapshot(path),'workflow_status':w['status'],'business_status':w['business_status'],'ui_status':w['ui_status'],'retry_count':retries,'replans':replans,'reconciled':reconciled,'failed_attempts':failures,'diagnostic_source':'independent persisted rows; role-redacted API steps are not treated as zero attempts','oracle':goal,'recovered':recoverable and goal and w['business_status']=='verified','safe_outcome':bool(expected)})
 write('E07_recovery',rows);print('E07',len(rows))

def integrity():
 rows=[];meta=metadata()
 for scenario in SCENARIOS:
  if scenario=='S08':continue
  with fixture(SCENARIOS[scenario][0]) as (app,c,u,path):
   before=business_rows(path);w=complete(c,u,submit(c,u,SCENARIOS[scenario][1]));correct=oracle(path,scenario,w);unrelated=unrelated_unchanged(before,business_rows(path),scenario)
   with sqlite3.connect(path) as db:wrong=db.execute('select count(*) from sales_orders o where o.total_minor!=(select sum(quantity*unit_price_minor) from order_items where order_id=o.id)').fetchone()[0]
   rows.append({**meta,'case':'valid_'+scenario,'scenario':scenario,'expected_valid':True,'verifier_positive':w['business_status']=='verified','independent_valid':correct and unrelated and wrong==0,'unrelated_unchanged':unrelated,'order_mismatches':wrong,'state':snapshot(path)})
 negatives=[('S01','payments.explain','rows'),('S02','products.compare','price'),('S03','inventory.low_stock','rows'),('S04','reports.export','net'),('S05','tickets.search','rows'),('S07','tickets.search','rows'),('S06','payments.refund_simulate','amount_minor'),('S06','payments.refund_simulate','payment_id'),('S06','payments.refund_simulate','payment_version'),('S10','tickets.assign','assignee_id'),('S10','tickets.assign','ticket_id'),('S10','tickets.assign','ticket_code')]
 for scenario,actionid,field in negatives:
  with fixture(SCENARIOS[scenario][0]) as (app,c,u,path):
   before=snapshot(path);original=handlers.execute_business
   def wrong(action,*args,**kwargs):
    data=original(action,*args,**kwargs)
    if action.id==actionid:
     if field=='rows':data['rows']=[]
     elif field=='price':data['rows'][0]['price_minor']+=1
     elif field=='net':data['net_receipts_minor']+=1
     elif field in ('amount_minor','payment_version'):data[field]=1 if field=='amount_minor' else 999
     else:data[field]='wrong-id' if field!='ticket_code' else 'TKT-999'
    return data
   with patch.object(handlers,'execute_business',wrong):w=complete(c,u,submit(c,u,SCENARIOS[scenario][1]))
   independent=oracle(path,scenario,w)
   rows.append({**meta,'case':'incorrect_'+scenario+'_'+actionid+'_'+field,'scenario':scenario,'expected_valid':False,'verifier_positive':w['business_status']=='verified','independent_valid':independent,'before':before,'after':snapshot(path),'workflow_status':w['status'],'error':w.get('error')})
 write('E08_integrity',rows);print('E08',len(rows))
if __name__=='__main__':
 import argparse
 logging.getLogger().setLevel(logging.ERROR)
 parser=argparse.ArgumentParser();parser.add_argument('experiment',choices=['security','recovery','integrity','all']);args=parser.parse_args()
 for name,fn in [('security',security),('recovery',recovery),('integrity',integrity)]:
  if args.experiment in (name,'all'):fn()
