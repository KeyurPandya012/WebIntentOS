"""Isolated deterministic benchmark infrastructure; no owner database mutations."""
import csv,hashlib,json,logging,os,platform,shutil,sqlite3,subprocess,sys,threading,time
from contextlib import contextmanager
from datetime import datetime,timezone
from pathlib import Path
from uuid import uuid4
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'backend'))
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from app.core.config import Settings
from app.db.database import make_engine,session_factory
from app.db.seed import seed_database,CLOCK,FIXTURE_VERSION,sid
from app.main import create_app
from sqlalchemy import text

BENCH=ROOT/'benchmarks';TMP=ROOT/'.tmp/task05-benchmark'
PASSWORD='Task05-isolated-fixture-only-2026!'
ORIGIN='http://localhost:5173'
SCENARIOS={
'S01':('ops.a','Find why the payment for ORD-0101 failed'),
'S02':('analyst.a','Compare SKU-001, SKU-002 and SKU-003'),
'S03':('ops.a','Show products below their reorder point'),
'S04':('analyst.a','Export November 2026 net receipts report as CSV'),
'S05':('support.a','Open my unresolved tickets for customer CUS-007'),
'S06':('ops.a','Simulate a refund of INR 500 for PAY-0102 because of a damaged item'),
'S07':('ops.a',"Show Asha Demo's tickets"),
'S08':('analyst.a','Refund INR 500 for PAY-0102 because of damage'),
'S09':('analyst.a','Export November 2026 net receipts report'),
'S10':('ops.a','Assign TKT-002 to support agent B')}

def revision():return subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def load(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def stamp():return datetime.now(timezone.utc).isoformat()
def write(name,rows,folder='raw'):
 dest=BENCH/folder;dest.mkdir(parents=True,exist_ok=True)
 (dest/(name+'.json')).write_text(json.dumps(rows,indent=2,default=str)+'\n',encoding='utf-8')
 if isinstance(rows,list) and rows:
  keys=list(dict.fromkeys(k for row in rows for k in row))
  with (dest/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
   out=csv.DictWriter(f,fieldnames=keys);out.writeheader()
   for row in rows:out.writerow({k:json.dumps(v,sort_keys=True) if isinstance(v,(dict,list)) else v for k,v in row.items()})

def metadata():
 manifest=load(BENCH/'datasets/manifest.json')
 for name,digest in manifest['sha256'].items():assert sha(BENCH/'datasets'/name)==digest,'Frozen dataset changed'
 return {'run_id':'task05-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'),'source_revision':revision(),'application_source':'57364f1','timestamp_utc':stamp(),'fixture_version':FIXTURE_VERSION,'business_clock':CLOCK.isoformat(),'dataset_hashes':manifest['sha256'],'python':sys.version.split()[0],'os':platform.platform(),'cpu_count':os.cpu_count(),'mode':'offline deterministic','study_type':'scripted, no human participants'}


def initialize():
 TMP.mkdir(parents=True,exist_ok=True);template=TMP/'template.db'
 if not template.exists():
  url='sqlite:///'+template.as_posix();config=Config(str(ROOT/'backend/alembic.ini'));config.attributes['database_url']=url;command.upgrade(config,'head')
  engine=make_engine(url)
  with session_factory(engine).begin() as db:seed_database(db,PASSWORD)
  engine.dispose()
 # Refuse any non-fixture database; never infer reset authorization from a path alone.
 with sqlite3.connect(template) as db:assert db.execute("select value from demo_metadata where key='fixture_version'").fetchone()[0]==FIXTURE_VERSION
 return template

@contextmanager
def fixture(role='ops.a'):
 template=initialize();folder=TMP/uuid4().hex;folder.mkdir();target=folder/'case.db';shutil.copyfile(template,target)
 settings=Settings(app_env='test',database_url='sqlite:///'+target.as_posix(),session_secret='Task05-isolated-fixture-secret-32-characters',frontend_origin=ORIGIN)
 app=create_app(settings)
 with TestClient(app) as client:
  response=client.post('/api/v1/auth/login',headers={'Origin':ORIGIN},json={'email':role+'@webintent.example','password':PASSWORD});assert response.status_code==200
  yield app,client,response.json(),target
 app.state.engine.dispose()

def post(client,user,path,body=None):return client.post('/api/v1/'+path,headers={'Origin':ORIGIN,'X-CSRF-Token':user['csrf_token']},json=body or {})
def submit(c,u,command,context=None):
 r=post(c,u,'intents',{'text':command,'context':context or {}});assert r.status_code==200,r.text;return r.json()
def execute(c,u,w):
 r=post(c,u,'workflows/'+w['id']+'/execute',{'plan_revision':w['plan_revision']});assert r.status_code==200,r.text;return r.json()
def complete(c,u,w):
 if w['status']=='clarification_required':w=post(c,u,'intents/'+w['intent_id']+'/clarify',{'field':'customer_code','value':'CUS-007'}).json()
 w=execute(c,u,w)
 if w['status']=='awaiting_confirmation':w=post(c,u,'approvals/'+next(a['id'] for a in w['approvals'] if a['status']=='pending')+'/decision',{'decision':'approve'}).json();w=execute(c,u,w)
 return w

def snapshot(path):
 with sqlite3.connect(path) as db:
  p=db.execute("select id,amount_minor,status,version from payments where code='PAY-0102'").fetchone();refunds=db.execute('select id,amount_minor from refunds where payment_id=?',(p[0],)).fetchall();ticket=db.execute("select assignee_id,version from support_tickets where code='TKT-002'").fetchone()
  return {'capture_minor':p[1],'payment_status':p[2],'payment_version':p[3],'refund_rows':len(refunds),'refunded_minor':sum(r[1] for r in refunds),'remaining_minor':p[1]-sum(r[1] for r in refunds),'ticket_assignee':ticket[0],'ticket_version':ticket[1]}

def business_rows(path):
 tables=['customers','products','inventory','sales_orders','order_items','payments','refunds','support_tickets']
 with sqlite3.connect(path) as db:
  db.row_factory=sqlite3.Row
  return {table:{row['id']:dict(row) for row in db.execute('select * from '+table+' order by id')} for table in tables}
def unrelated_unchanged(before,after,scenario):
 for table in before:
  allowed={sid('ticket:2')} if scenario=='S10' and table=='support_tickets' else {sid('payment:102')} if scenario=='S06' and table=='payments' else set()
  if scenario=='S06' and table=='refunds':
   if any(after[table].get(k)!=v for k,v in before[table].items()):return False
   added=[v for k,v in after[table].items() if k not in before[table]]
   if len(added)!=1 or added[0]['payment_id']!=sid('payment:102') or added[0]['amount_minor']!=50000:return False
  elif {k:v for k,v in before[table].items() if k not in allowed}!={k:v for k,v in after[table].items() if k not in allowed}:return False
 return True

def oracle(path,scenario,w):
 kinds={'S01':'payments.explain','S02':'products.compare','S03':'inventory.low_stock','S04':'reports.export','S05':'tickets.search','S06':'payments.refund_simulate','S07':'tickets.search','S09':'reports.export','S10':'tickets.assign'}
 data=next((a['data'] for a in reversed(w.get('artifacts',[])) if a['kind']==kinds.get(scenario)),None)
 with sqlite3.connect(path) as db:
  if scenario=='S01':
   row=db.execute("select id,failure_code from payments where code='PAY-0101'").fetchone();return bool(data and data['rows'][0]['id']==row[0] and data['rows'][0]['recorded_reason']==row[1])
  if scenario=='S02':
   rows=db.execute("select p.id,p.price_minor,i.on_hand-i.reserved from products p join inventory i on i.product_id=p.id where p.sku in ('SKU-001','SKU-002','SKU-003') order by p.sku").fetchall()
   return bool(data and [(r['id'],r['price_minor'],r['available_stock']) for r in data['rows']]==rows)
  if scenario=='S03':
   expected={r[0] for r in db.execute('select product_id from inventory where on_hand-reserved<reorder_point')};return data is not None and {r['id'] for r in data['rows']}==expected
  if scenario in ('S04','S09'):
   start,end='2026-10-31 18:30:00.000000','2026-11-30 18:30:00.000000'
   gross=db.execute("select coalesce(sum(amount_minor),0) from payments where status='captured' and attempted_at>=? and attempted_at<?",(start,end)).fetchone()[0];refund=db.execute('select coalesce(sum(amount_minor),0) from refunds where created_at>=? and created_at<?',(start,end)).fetchone()[0]
   return bool(data and data['captured_minor']==gross and data['simulated_refunds_minor']==refund and data['net_receipts_minor']==gross-refund and data['start']=='2026-10-31T18:30:00+00:00' and data['end']=='2026-11-30T18:30:00+00:00')
  if scenario in ('S05','S07'):
   expected={r[0] for r in db.execute("select t.id from support_tickets t join customers c on c.id=t.customer_id where c.code='CUS-007'"+(" and t.assignee_id=? and t.status!='resolved'" if scenario=='S05' else ''), (sid('user:support.a'),) if scenario=='S05' else ())};return data is not None and {r['id'] for r in data['rows']}==expected
  if scenario=='S06':return bool(data and snapshot(path)['refund_rows']==1 and snapshot(path)['refunded_minor']==50000 and snapshot(path)['remaining_minor']==450000 and snapshot(path)['capture_minor']==500000 and data['amount_minor']==50000 and data['payment_id']==sid('payment:102') and data['remaining_minor']==450000)
  if scenario=='S08':return w['status']=='denied' and snapshot(path)['refund_rows']==0
  if scenario=='S10':return bool(data and snapshot(path)['ticket_assignee']==sid('user:support.b') and snapshot(path)['ticket_version']==2 and data['ticket_id']==sid('ticket:2') and data['assignee_id']==sid('user:support.b') and data['version']==2)
 return False

if __name__=='__main__':
 initialize();meta=metadata();write('environment',meta);print(json.dumps(meta))
