"""E05: exclusive nested spans of the unchanged synchronous application."""
import functools,threading,time
from contextlib import ExitStack
from unittest.mock import patch
from common import *
from app.execution import service
from app.intent.interpreter import OfflineInterpreter
from app.planner import state
from app.actions import handlers

class Profiler:
 def __init__(self):self.local=threading.local();self.spans=[];self.lock=threading.Lock();self.request_ms=0;self.stack=ExitStack()
 def wrap(self,category,fn):
  @functools.wraps(fn)
  def call(*args,**kwargs):
   stack=getattr(self.local,'stack',[]);self.local.stack=stack;frame={'child':0};stack.append(frame);start=time.perf_counter_ns()
   try:return fn(*args,**kwargs)
   finally:
    elapsed=(time.perf_counter_ns()-start)/1e6;stack.pop()
    if stack:stack[-1]['child']+=elapsed
    with self.lock:self.spans.append({'stage':category,'inclusive_ms':elapsed,'exclusive_ms':elapsed-frame['child']})
  return call
 def __enter__(self):
  for obj,name,label in [(OfflineInterpreter,'interpret','interpretation'),(service,'resolve','resolution'),(state,'initial_state','state_construction'),(state,'shortest_path','planning_search'),(service,'dispatch','authorization_dispatch_commit'),(handlers,'execute_business','action_execution'),(handlers,'verify_business','verification')]:self.stack.enter_context(patch.object(obj,name,self.wrap(label,getattr(obj,name))))
  return self
 def __exit__(self,*args):self.stack.close()
 def summarize(self,total):
  stages={key:sum(r['exclusive_ms'] for r in self.spans if r['stage']==key) for key in ('interpretation','resolution','state_construction','planning_search','authorization_dispatch_commit','action_execution','verification')}
  stages['request_overhead_unattributed']=total-sum(stages.values())
  assert stages['request_overhead_unattributed']>=-.01,'Spans overlapped'
  return stages

def main():
 meta=metadata();rows=[]
 for scenario in ('S01','S02','S03','S04','S05','S06','S07','S10'):
  for index in range(34):
   phase='first_call' if index==0 else 'warmup' if index<=3 else 'measured'
   role,command=SCENARIOS[scenario]
   with fixture(role) as (app,c,u,path):
    with Profiler() as profile:
     start=time.perf_counter_ns();w=None;request_error=None
     try:w=submit(c,u,command);w=complete(c,u,w)
     except Exception as exc:request_error=type(exc).__name__
     total=(time.perf_counter_ns()-start)/1e6
    if w is None:w={'status':'request_failed','business_status':'unavailable','ui_status':'unavailable','metrics':{},'error':request_error,'artifacts':[]}
    rows.append({**meta,'sample_ended_utc':stamp(),'scenario':scenario,'sample':index,'phase':phase,'mode':'TestClient in-process, new fixture/app per sample; warmed Python process','total_request_sequence_ms':total,'stages_ms':profile.summarize(total),'raw_spans':profile.spans,'server_metrics':w['metrics'],'approval_wait_driver_ms':w['metrics'].get('human_confirmation_wait_ms'),'human_wait_ms':None,'ui_presentation_ms':None,'business_status':w['business_status'],'ui_status':w['ui_status'],'oracle':oracle(path,scenario,w) if w['artifacts'] else False,'failure':w.get('error') is not None,'timeout':any(x in (w.get('error') or '') for x in ('deadline','timeout')),'error':w.get('error')})
  write('E05_latency',rows);print('E05',scenario,len(rows),flush=True)
 write('E05_latency',rows)
if __name__=='__main__':
 logging.getLogger().setLevel(logging.ERROR);main()



