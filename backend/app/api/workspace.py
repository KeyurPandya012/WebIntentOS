"""Scoped UI read models and a structured adapter to the existing workflow engine."""
from datetime import datetime
from types import SimpleNamespace
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import Field
from sqlalchemy import func, select

from app.auth.dependencies import current_actor, database, require, require_csrf
from app.auth.policy import allowed
from app.db.models import Customer, Inventory, OrderItem, Payment, Product, Refund, ReportArtifact, Role, SalesOrder, SupportTicket, User, WorkflowExecution
from app.domain.queries import scoped_query
from app.execution import service
from app.intent.contracts import Context, Intent, Parameters
from app.intent.interpreter import business_dates
from app.schemas.contracts import StrictModel

router=APIRouter(tags=['Workspace interfaces'])


@router.post('/payments/refund',include_in_schema=False)
def no_legacy_refund_bypass():
    # Preserve the explicitly absent Task 01 direct-mutation contract even
    # though the new GET /payments/{ident} route would otherwise yield 405.
    raise HTTPException(404,'No direct refund mutation endpoint')


class ManualInput(StrictModel):
    goal: Literal['investigate_payment','search_payments','compare_products','low_stock','monthly_report','export_report','search_customers','search_tickets','assign_ticket','simulate_refund']
    parameters: Parameters
    context: Context=Field(default_factory=Context)


@router.post('/manual-workflows')
def manual(body:ManualInput,request:Request,actor=Depends(require_csrf),db=Depends(database)):
    p=body.parameters
    if any([p.product_ids,p.payment_id,p.order_id,p.customer_id,p.ticket_id,p.assignee_id]): raise HTTPException(422,'Use business codes or eligible staff identifiers, not resolved internal facts')
    if body.goal=='simulate_refund' and (not p.payment_code or p.amount_minor is None or not p.reason.strip()): raise HTTPException(422,'Payment, amount and reason are required')
    if body.goal=='assign_ticket' and (not p.ticket_code or not p.staff_name): raise HTTPException(422,'Ticket and eligible assignee are required')
    if body.goal in ('monthly_report','export_report'):
        if not p.start or not p.end: raise HTTPException(422,'Report start/end dates required')
        if len(p.start)==10 and len(p.end)==10:p.start,p.end=business_dates(p.start+' to '+p.end)
        from app.actions.handlers import bounded_dates
        bounded_dates(p)
    intent=Intent(goal=body.goal,parameters=p,source='manual')
    label=body.goal.replace('_',' ').title()
    code=p.payment_code or p.ticket_code or ', '.join(p.product_codes) or p.customer_code or ''
    wrapper=SimpleNamespace(text=f'Manual / {label} / {code}',context=body.context)
    execution_id=service.create_intent(db,actor,wrapper,request.state.correlation_id,structured=intent)
    return service.view(db,actor,execution_id)


def scoped_record(db,model,ident,actor):
    row=db.scalar(scoped_query(model,actor).where(model.id==ident))
    if not row:raise HTTPException(404,'Record unavailable')
    return row


def customer_context(customer,actor):
    if actor.role.code=='analyst':return {'name':'Customer •••','code':'Masked'}
    data={'id':customer.id,'code':customer.code,'name':customer.name,'region':customer.region}
    if actor.role.code!='support_agent':data['email']=customer.email
    return data


@router.get('/orders/{ident}')
def order_details(ident:str,actor=Depends(require('orders.read')),db=Depends(database)):
    row=scoped_record(db,SalesOrder,ident,actor)
    items=db.execute(select(OrderItem,Product).join(Product,Product.id==OrderItem.product_id).where(OrderItem.order_id==row.id)).all()
    payments=list(db.scalars(scoped_query(Payment,actor).where(Payment.order_id==row.id).order_by(Payment.attempted_at)))
    return {'id':row.id,'code':row.code,'status':row.status,'total_minor':row.total_minor,'placed_at':row.placed_at.isoformat(),'version':row.version,
            'customer':customer_context(db.get(Customer,row.customer_id),actor),
            'items':[{'sku':p.sku,'name':p.name,'quantity':i.quantity,'unit_price_minor':i.unit_price_minor,'line_total_minor':i.quantity*i.unit_price_minor} for i,p in items],
            'payments':[{'id':p.id,'code':p.code,'status':p.status,'amount_minor':p.amount_minor,'failure_code':p.failure_code} for p in payments]}


@router.get('/payments/{ident}')
def payment_details(ident:str,actor=Depends(require('payments.read')),db=Depends(database)):
    p=scoped_record(db,Payment,ident,actor);can_refund=allowed(actor.role.code,'payments.refund')
    refunds=list(db.scalars(select(Refund).where(Refund.payment_id==p.id).order_by(Refund.created_at))) if can_refund else []
    total=sum(r.amount_minor for r in refunds)
    return {'id':p.id,'code':p.code,'order_code':db.get(SalesOrder,p.order_id).code,'status':p.status,'amount_minor':p.amount_minor,'currency':p.currency,'failure_code':p.failure_code,'version':p.version,'attempted_at':p.attempted_at.isoformat(),
            'can_refund':can_refund and p.status=='captured','remaining_minor':p.amount_minor-total if can_refund and p.status=='captured' else None,
            'refunds':[{'id':r.id,'amount_minor':r.amount_minor,'reason':r.reason,'status':r.status,'created_at':r.created_at.isoformat()} for r in refunds]}


@router.get('/products/{ident}')
def product_details(ident:str,actor=Depends(require('products.read')),db=Depends(database)):
    p=scoped_record(db,Product,ident,actor);i=db.scalar(select(Inventory).where(Inventory.product_id==p.id))
    return {'id':p.id,'sku':p.sku,'name':p.name,'category':p.category,'price_minor':p.price_minor,'currency':p.currency,'version':p.version,
            'inventory':{'on_hand':i.on_hand,'reserved':i.reserved,'available':i.on_hand-i.reserved,'reorder_point':i.reorder_point,'version':i.version} if allowed(actor.role.code,'inventory.read') else None}


@router.get('/customers/{ident}')
def customer_details(ident:str,actor=Depends(require('customers.read')),db=Depends(database)):
    c=scoped_record(db,Customer,ident,actor)
    orders=list(db.scalars(scoped_query(SalesOrder,actor).where(SalesOrder.customer_id==c.id).order_by(SalesOrder.placed_at.desc()).limit(30)))
    tickets=list(db.scalars(scoped_query(SupportTicket,actor).where(SupportTicket.customer_id==c.id).order_by(SupportTicket.code).limit(30)))
    return {**customer_context(c,actor),'orders':[{'code':o.code,'status':o.status,'total_minor':o.total_minor} for o in orders],
            'tickets':[{'code':t.code,'subject':t.subject,'status':t.status} for t in tickets]}


@router.get('/tickets/{ident}')
def ticket_details(ident:str,actor=Depends(require('tickets.read')),db=Depends(database)):
    t=scoped_record(db,SupportTicket,ident,actor);staff=db.get(User,t.assignee_id) if t.assignee_id else None
    return {'id':t.id,'code':t.code,'subject':t.subject,'status':t.status,'priority':t.priority,'version':t.version,'customer':customer_context(db.get(Customer,t.customer_id),actor),'assignee':staff.name if staff else 'Unassigned','can_assign':allowed(actor.role.code,'tickets.assign') and t.status!='resolved'}


@router.get('/eligible-agents')
def eligible_agents(actor=Depends(require('tickets.assign')),db=Depends(database)):
    return {'items':[{'id':u.id,'name':u.name,'email':u.email} for u in db.scalars(select(User).join(Role,User.role_id==Role.id).where(Role.code=='support_agent',User.active.is_(True)).order_by(User.name))]}


@router.get('/report-artifacts')
def report_history(actor=Depends(require('reports.read')),db=Depends(database)):
    rows=list(db.scalars(select(ReportArtifact).where(ReportArtifact.owner_id==actor.user.id,ReportArtifact.kind.in_(['reports.aggregate','reports.export'])).order_by(ReportArtifact.created_at.desc()).limit(50)))
    from app.api.workflows import artifact_access
    for row in rows:artifact_access(db,actor,row.id)
    return {'items':[{'id':r.id,'execution_id':r.execution_id,'kind':r.kind,'created_at':r.created_at.isoformat(),'data':r.data,'checksum':r.checksum,'download':r.csv_content is not None} for r in rows]}


@router.get('/dashboard/analytics')
def analytics(actor=Depends(require('dashboard.read')),db=Depends(database)):
    def distribution(model,column):
        q=scoped_query(model,actor).subquery();return [{'status':s,'count':c} for s,c in db.execute(select(q.c[column],func.count()).group_by(q.c[column]))]
    can_finance=actor.role.code!='support_agent'
    captured=db.scalar(select(func.coalesce(func.sum(Payment.amount_minor),0)).where(Payment.status=='captured')) if can_finance else None
    refunds=db.scalar(select(func.coalesce(func.sum(Refund.amount_minor),0))) if can_finance else None
    return {'captured_minor':captured,'simulated_refunds_minor':refunds,'net_receipts_minor':captured-refunds if can_finance else None,
            'payment_status':distribution(Payment,'status') if can_finance else [],'order_status':distribution(SalesOrder,'status') if can_finance else [],
            'workflow_status':[{'status':s,'count':c} for s,c in db.execute(select(WorkflowExecution.status,func.count()).where(WorkflowExecution.actor_id==actor.user.id).group_by(WorkflowExecution.status))]}
