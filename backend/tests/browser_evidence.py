"""Read-only browser-fixture evidence; cannot target the owner database."""
import json
from pathlib import Path
from sqlalchemy import select,func
from app.core.config import ROOT
from app.db.database import make_engine,session_factory
from app.db.models import Payment,Refund,SupportTicket,WorkflowExecution,StepAttempt,WorkflowStep
from app.db.seed import sid

if __name__=='__main__':
    config=json.loads((ROOT/'.tmp/browser-active.json').read_text())
    assert config['environment']=='test'
    path=Path(config['database_url'].removeprefix('sqlite:///')).resolve()
    assert path.parent==(ROOT/'.tmp').resolve() and path.name.startswith('browser-') and path.suffix=='.db'
    with session_factory(make_engine(config['database_url']))() as db:
        p=db.get(Payment,sid('payment:102'));t=db.get(SupportTicket,sid('ticket:2'))
        ledger=[{'id':r.id,'amount_minor':r.amount_minor,'status':r.status} for r in db.scalars(select(Refund).where(Refund.payment_id==p.id))]
        print(json.dumps({'payment_capture_minor':p.amount_minor,'payment_status':p.status,'refunds':ledger,'remaining_minor':p.amount_minor-sum(r['amount_minor'] for r in ledger),'ticket_assignee_id':t.assignee_id,'ticket_version':t.version,
         'verified_executions':db.scalar(select(func.count()).select_from(WorkflowExecution).where(WorkflowExecution.business_status=='verified')),'failed_attempts':db.scalar(select(func.count()).select_from(StepAttempt).where(StepAttempt.outcome=='failed'))}))
