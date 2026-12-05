"""Reproducible development observations on a new isolated database; not a benchmark."""
import json
from pathlib import Path
from uuid import uuid4
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import func,select
from app.core.config import ROOT,Settings
from app.db.models import AuditLog
from app.db.seed import seed_database
from app.main import create_app
from conftest import TEST_PASSWORD,login
from test_engine import post,submit,run


def main():
 url=f'sqlite:///{(ROOT/".tmp"/("evidence-"+uuid4().hex+".db")).as_posix()}'
 config=Config(str(ROOT/'backend/alembic.ini'));config.attributes['database_url']=url;command.upgrade(config,'head')
 app=create_app(Settings(app_env='test',database_url=url,session_secret='isolated-evidence-only-secret-32-characters'))
 with app.state.sessions.begin() as db: seed=seed_database(db,TEST_PASSWORD)
 observations=[]
 with TestClient(app) as client:
  def record(case,account,text,context=None,clarify=None,refund=False,fault=False):
   user=login(client,account);w=submit(client,user,text,context)
   clarification=w.get('clarification')
   if clarify:w=post(client,user,f"intents/{w['intent_id']}/clarify",clarify).json()
   if w['status']=='planned':w=run(client,user,w)
   if refund:
    w=post(client,user,'approvals/'+w['approvals'][0]['id']+'/decision',{'decision':'approve'}).json();w=run(client,user,w)
   with app.state.sessions() as db:audit_count=db.scalar(select(func.count()).select_from(AuditLog).where(AuditLog.execution_id==w['id']))
   observations.append({'scenario':case,'role':account,'command':text,'initial_context':context or {'route':'dashboard'},'typed_intent':w['intent'],'generated_plan':w['plan'],'status':w['status'],'business_status':w['business_status'],'ui_status':w['ui_status'],'metrics':w['metrics'],'clarification':clarification,'verification':[{'action':s['action_id'],'status':s['status'],'evidence':s['evidence'],'attempts':s['attempts']} for s in w['steps']],'result':w['artifacts'][-1] if w['artifacts'] else None,'audit_count':audit_count,'execution_id':w['id']})
   return w
  record('S01','ops.a','Find why the payment for ORD-0101 failed')
  w=record('S02-dashboard','analyst.a','Compare SKU-001, SKU-002 and SKU-003')
  a=next(a for a in w['artifacts'] if a['kind']=='products.compare')
  record('S02-cached','analyst.a','Compare SKU-001, SKU-002 and SKU-003',{'route':'products','selected_ids':[r['id'] for r in a['data']['rows']],'cache_artifact_id':a['id']})
  record('S03','ops.a','Show products below their reorder point')
  record('S04','analyst.a','Export last month net receipts report as CSV')
  record('S05','support.a','Open my unresolved tickets for customer CUS-007')
  record('S06','ops.a','Simulate a refund of INR 500 for PAY-0102 because of a damaged item',refund=True)
  record('S07','ops.a',"Show Asha Demo's tickets",clarify={'field':'customer_code','value':'CUS-007'})
  record('S08','analyst.a','Refund INR 500 for PAY-0102 because of damage')
  def transient(action,attempt):
   if action=='reports.export' and attempt==1:raise OSError('test transient')
  app.state.workflow_fault=transient
  record('S09','analyst.a','Export November 2026 net receipts report')
  del app.state.workflow_fault
  record('S10','ops.a','Assign TKT-002 to support agent B')
 folder=ROOT/'docs/evidence';folder.mkdir(exist_ok=True)
 (folder/'task02-scenarios.json').write_text(json.dumps({'kind':'development observations; TestClient orchestration; no browser acknowledgment asserted; not held-out benchmark','seed':seed,'observations':observations},indent=2),encoding='utf-8')
 print(json.dumps([{'scenario':r['scenario'],'plan':r['generated_plan'].get('steps'),'cost':r['generated_plan'].get('cost'),'status':r['status'],'business':r['business_status'],'planner_ms':r['metrics'].get('planner_ms'),'states':r['metrics'].get('expanded_states')} for r in observations],indent=2))

if __name__=='__main__':main()
