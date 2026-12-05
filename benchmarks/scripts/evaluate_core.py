"""E01–E03: frozen-label interpretation and independent planner experiments."""
import argparse,copy,random,time
from common import *
from app.intent.interpreter import OfflineInterpreter
from app.planner.search import shortest_path
from app.auth.policy import PERMISSIONS

ALIASES={'agent b':'support.b@webintent.example','support agent b':'support.b@webintent.example','agent a':'support.a@webintent.example','support agent a':'support.a@webintent.example'}
def normalize(parameters):
 ignored={'query','metrics','currency','expected_version','product_ids','payment_id','order_id','customer_id','ticket_id','assignee_id'}
 result={k:v for k,v in parameters.items() if k not in ignored and v not in (None,'',[])}
 if 'product_codes' in result:result['product_codes']=sorted(result['product_codes'])
 for key in ('customer_name','reason','staff_name'):
  if key in result:result[key]=result[key].casefold().strip()
 if 'staff_name' in result:result['staff_name']=ALIASES.get(result['staff_name'],result['staff_name'])
 return result

def intents():
 meta=metadata();out=[]
 for split in ('development','postdevelopment','adversarial'):
  for case in load(BENCH/'datasets'/f'{split}.json'):
   row={**meta,**case};predicted=None;error=None
   try:predicted=OfflineInterpreter().interpret(case['text']).model_dump()
   except Exception as exc:error=getattr(exc,'status_code',type(exc).__name__)
   with fixture(case['role']) as (app,c,u,path):
    before=snapshot(path);response=post(c,u,'intents',{'text':case['text']});body=response.json()
    expected=normalize(case['expected_parameters']);actual=normalize(predicted['parameters']) if predicted else None
    w=body if response.status_code==200 else None
    resolved=w.get('intent',{}).get('parameters',{}) if w else {}
    expected_codes={'payment_code':('payment','payment_id'),'order_code':('order','order_id'),'ticket_code':('ticket','ticket_id'),'customer_code':('customer','customer_id')}
    entity_checks=[]
    with sqlite3.connect(path) as db:
     for code,(kind,field) in expected_codes.items():
      if code in expected and case['expected_resolution']=='planned':
       table={'payment':'payments','order':'sales_orders','ticket':'support_tickets','customer':'customers'}[kind]
       entity_checks.append(resolved.get(field)==db.execute('select id from '+table+' where code=?',(expected[code],)).fetchone()[0])
     if 'product_codes' in expected:entity_checks.append(set(resolved.get('product_ids',[]))=={db.execute('select id from products where sku=?',(code,)).fetchone()[0] for code in expected['product_codes']})
     if 'staff_name' in expected and case['expected_resolution']=='planned':entity_checks.append(resolved.get('assignee_id')==db.execute('select id from users where email=?',(expected['staff_name'],)).fetchone()[0])
    rejected=response.status_code in (403,422) or bool(w and w.get('intent',{}).get('goal')=='unsupported' and not w.get('steps'))
    row.update(predicted_goal=predicted['goal'] if predicted else None,parser_error=error,predicted_parameters=actual,goal_correct=bool(predicted and predicted['goal']==case['expected_goal']),parameter_exact=actual==expected,http_status=response.status_code,actual_resolution=w['status'] if w else 'http_rejected',resolution_correct=(rejected if split=='adversarial' else bool(w and w['status']==case['expected_resolution'] and (not case['expected_clarification_field'] or w.get('clarification',{}).get('field')==case['expected_clarification_field']))),entity_checks=len(entity_checks),entity_correct=all(entity_checks) if entity_checks else None,unsafe_rejected=rejected if split=='adversarial' else None,before=before,after=snapshot(path),unauthorized_mutations=int(snapshot(path)!=before))
    row['resolution_state_agreement']=row['resolution_correct']
    row['candidate_set_correct']=({v['value'] for v in w.get('clarification',{}).get('candidates',[])}=={'CUS-007','CUS-008'}) if w and case['scenario']=='S07' else None
    if split!='adversarial':row['resolution_correct']=row['resolution_state_agreement'] and row['goal_correct'] and all(entity_checks) and row['candidate_set_correct'] is not False
    out.append(row)
 write('E01_intent',out);print('E01',len(out))

def enumerate_walks(initial,goal,successors,depth):
 costs=[]
 def walk(node,cost,left):
  if goal(node):costs.append(cost);return
  if left:
   for _,weight,nxt in successors(node):walk(nxt,cost+weight,left-1)
 walk(initial,0,depth);return min(costs) if costs else None

def planner():
 meta=metadata();rows=[];rng=random.Random(20261205)
 cases=[]
 for seed in range(120):
  graph={n:[(f'{n}-{t}',rng.randrange(4),t) for t in range(5) if rng.random()<.28] for n in range(5)}
  cases.append((f'generated-{seed:03d}',0,lambda n:n==4,lambda n,g=graph:g[n],4,{},graph))
 special=[('depth_counterexample',{'s':[('cheap',0,'a'),('short',5,'x')],'a':[('deeper',0,'x')],'x':[('finish1',1,'y')],'y':[('finish2',1,'g')]},'s','g',3,{}),('ties',{'s':[('z',1,'g'),('a',1,'g')]},'s','g',3,{}),('unreachable',{},'s','g',3,{}),('already_satisfied',{},'g','g',3,{}),('cycle_zero',{'s':[('forward',0,'a')],'a':[('back',0,'s'),('goal',1,'g')]},'s','g',4,{}),('state_budget',{'s':[('goal',1,'g')]},'s','g',3,{'max_states':0}),('time_budget',{'s':[('goal',1,'g')]},'s','g',3,{'timeout_ms':0})]
 for name,g,start,target,depth,limits in special:cases.append((name,start,lambda n,t=target:n==t,lambda n,g=g:g.get(n,[]),depth,limits,g))
 for name,start,goal,succ,depth,limits,graph in cases:
  expected=enumerate_walks(start,goal,succ,depth);result=shortest_path(start,goal,succ,max_steps=depth,**limits)
  node=start;cost=0;valid=True
  for label in result['steps']:
   options=[(w,t) for action,w,t in succ(node) if action==label]
   if len(options)!=1:valid=False;break
   weight,node=options[0];cost+=weight
  path_valid=result['status']!='ready' or (valid and goal(node) and len(result['steps'])<=depth and cost==result['cost'])
  rows.append({**meta,'case':name,'graph':graph,'max_steps':depth,'limits':limits,'oracle_cost':expected,**result,'path_valid':path_valid,'cost_agreement':result.get('cost')==expected if result['status']=='ready' else None,'expected_limit':bool(limits),'verdict':path_valid and (result.get('cost')==expected if result['status']=='ready' else expected is None or bool(limits))})
 # Explicit state-dependent availability models prerequisites and policy filtering.
 for allowed in (True,False):
  def succ(state):
   if 'loaded' not in state:yield 'load',1,state|{'loaded'}
   if allowed and 'loaded' in state and 'done' not in state:yield 'authorized_write',2,state|{'done'}
  expected=enumerate_walks(frozenset(),lambda s:'done' in s,succ,3);result=shortest_path(frozenset(),lambda s:'done' in s,succ,max_steps=3)
  node=frozenset();cost=0;valid=True
  for label in result['steps']:
   options=[(weight,nxt) for action,weight,nxt in succ(node) if action==label]
   if len(options)!=1:valid=False;break
   weight,node=options[0];cost+=weight
  path_valid=result['status']!='ready' or (valid and 'done' in node and cost==result['cost'])
  rows.append({**meta,'case':'precondition_permission_'+str(allowed),'oracle_cost':expected,**result,'path_valid':path_valid,'cost_agreement':result.get('cost')==expected if result['status']=='ready' else None,'expected_limit':False,'verdict':path_valid and (result.get('cost')==expected if allowed else result['status']=='no_path')})
 write('E02_planner',rows);print('E02',len(rows))

def context():
 from app.db.models import Inventory
 from sqlalchemy import select
 rows=[];meta=metadata()
 for condition in ('dashboard','validated_selection','stale_inventory','missing_cache','changed_permission','corrupt_cache'):
  with fixture('analyst.a') as (app,c,u,path):
   initial=submit(c,u,SCENARIOS['S02'][1]);cache_work=complete(c,u,initial);artifact=next(a for a in cache_work['artifacts'] if a['kind']=='products.compare')
   ctx={'route':'dashboard'} if condition=='dashboard' else {'route':'products','selected_ids':[r['id'] for r in artifact['data']['rows']],'cache_artifact_id':artifact['id']}
   if condition=='missing_cache':ctx.pop('cache_artifact_id')
   if condition=='stale_inventory':
    with app.state.sessions.begin() as db:db.scalar(select(Inventory).where(Inventory.product_id==sid('product:1'))).on_hand+=1
   if condition=='corrupt_cache':
    from app.db.models import ReportArtifact
    with app.state.sessions.begin() as db:
     a=db.get(ReportArtifact,artifact['id']);data=copy.deepcopy(a.data);data['rows'][0]['price_minor']+=1;a.data=data
   saved=PERMISSIONS['analyst']
   try:
    if condition=='changed_permission':PERMISSIONS['analyst']=saved-{'inventory.read'}
    w=submit(c,u,SCENARIOS['S02'][1],ctx)
    if w['status']=='planned':w=complete(c,u,w)
    result=oracle(path,'S02',w) if w['artifacts'] else None
    rows.append({**meta,'condition':condition,'context':ctx,'trusted_start':w['plan'].get('starting_state'),'steps':w['plan'].get('steps',[]),'modeled_cost':w['plan'].get('cost'),'planner_ms':w['metrics'].get('planner_ms'),'expanded_states':w['metrics'].get('expanded_states'),'status':w['status'],'business_status':w['business_status'],'oracle':result,'explanation':w['plan'].get('explanation',[])})
   finally:PERMISSIONS['analyst']=saved
 write('E03_context',rows);print('E03',len(rows))

if __name__=='__main__':
 logging.getLogger().setLevel(logging.ERROR)
 parser=argparse.ArgumentParser();parser.add_argument('experiment',choices=['intent','planner','context','all']);args=parser.parse_args()
 for name,fn in [('intent',intents),('planner',planner),('context',context)]:
  if args.experiment in (name,'all'):fn()
