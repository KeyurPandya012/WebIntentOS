"""Trusted business handlers and fresh-state verification queries."""
import csv
import hashlib
import io
import json
from datetime import datetime
from sqlalchemy import func, select
from fastapi import HTTPException
from app.db.models import Customer, Inventory, Payment, Product, Refund, ReportArtifact, Role, SalesOrder, SupportTicket, User
from app.domain.queries import scoped_query
from app.intent.resolver import versions
from app.auth.policy import allowed


def canonical(value): return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True)
def checksum(value): return hashlib.sha256(canonical(value).encode()).hexdigest()


def resource_scope(db,actor,p):
    for model,ident in [(Payment,p.payment_id),(SalesOrder,p.order_id),(SupportTicket,p.ticket_id),(Customer,p.customer_id)]:
        if ident and not db.scalar(scoped_query(model,actor).where(model.id==ident)): raise HTTPException(403,'Resource is unavailable in your scope')
    for ident in p.product_ids:
        if not db.get(Product,ident): raise HTTPException(404,'Product unavailable')
    if p.assignee_id:
        staff=db.execute(select(User,Role).join(Role,User.role_id==Role.id).where(User.id==p.assignee_id,User.active.is_(True),Role.code=='support_agent')).first()
        if not staff: raise HTTPException(422,'Assignee is not eligible')


def authorize_artifact(db,actor,artifact):
    from app.actions.registry import REGISTRY
    action=REGISTRY.get(artifact.kind)
    if not action or any(not allowed(actor.role.code,permission) for permission in action.permissions): raise HTTPException(403,'Artifact permission revoked')
    model={'tickets.search':SupportTicket,'payments.search':Payment,'payments.explain':Payment,'customers.search':Customer}.get(artifact.kind)
    if model:
        ids=[r['id'] for r in artifact.data.get('rows',[])]
        authorized=set(db.scalars(scoped_query(model,actor).where(model.id.in_(ids)).with_only_columns(model.id)))
        if authorized!=set(ids): raise HTTPException(403,'Artifact contains records outside current scope')


def bounded_dates(p):
    if not p.start or not p.end: return None,None
    try: start,end=datetime.fromisoformat(p.start),datetime.fromisoformat(p.end)
    except ValueError: raise HTTPException(422,'Invalid date interval')
    if not start.tzinfo or not end.tzinfo or not 0<(end-start).total_seconds()<=366*86400: raise HTTPException(422,'Invalid or excessive date interval')
    return start,end


def query_data(action_id,db,actor,intent):
    p=intent.parameters;resource_scope(db,actor,p)
    if action_id in ('products.search','products.compare'):
        rows=db.execute(select(Product,Inventory).join(Inventory,Inventory.product_id==Product.id).where(Product.id.in_(p.product_ids)).order_by(Product.sku)).all()
        if not 2<=len(rows)<=3 or any(not r.Product.active for r in rows): raise HTTPException(422,'Comparison requires two or three active products')
        return {'rows':[{'id':r.Product.id,'sku':r.Product.sku,'name':r.Product.name,'price_minor':r.Product.price_minor,'currency':r.Product.currency,'available_stock':r.Inventory.on_hand-r.Inventory.reserved} for r in rows],'versions':versions(db,intent)}
    if action_id=='inventory.low_stock':
        rows=db.execute(select(Product,Inventory).join(Inventory,Inventory.product_id==Product.id).where(Inventory.on_hand-Inventory.reserved<Inventory.reorder_point).order_by(Product.sku)).all()
        return {'rows':[{'id':r.Product.id,'sku':r.Product.sku,'available_stock':r.Inventory.on_hand-r.Inventory.reserved,'reorder_point':r.Inventory.reorder_point} for r in rows],'low_stock':True}
    if action_id in ('payments.search','payments.explain'):
        query=scoped_query(Payment,actor)
        if p.payment_id: query=query.where(Payment.id==p.payment_id)
        if p.order_id: query=query.where(Payment.order_id==p.order_id)
        if p.status in ('failed','captured','pending'): query=query.where(Payment.status==p.status)
        start,end=bounded_dates(p)
        if start: query=query.where(Payment.attempted_at>=start,Payment.attempted_at<end)
        count=db.scalar(select(func.count()).select_from(query.subquery()))
        rows=list(db.scalars(query.order_by(Payment.attempted_at.desc(),Payment.code).limit(100)))
        if action_id=='payments.explain' and (len(rows)!=1 or rows[0].status!='failed'): raise HTTPException(422,'Select one recorded failed payment')
        return {'rows':[{'id':r.id,'code':r.code,'status':r.status,'amount_minor':r.amount_minor,'currency':r.currency,'recorded_reason':r.failure_code} for r in rows],'total':count,'limit':100,'diagnosis':'Recorded processor code only; no bank diagnosis inferred.'}
    if action_id=='customers.search':
        query=scoped_query(Customer,actor)
        if p.customer_id: query=query.where(Customer.id==p.customer_id)
        return {'rows':[{'id':c.id,'code':c.code,'name':c.name,'region':c.region} for c in db.scalars(query.order_by(Customer.code).limit(100))]}
    if action_id=='tickets.search':
        query=scoped_query(SupportTicket,actor)
        if p.ticket_id: query=query.where(SupportTicket.id==p.ticket_id)
        if p.customer_id: query=query.where(SupportTicket.customer_id==p.customer_id)
        if p.status=='unresolved': query=query.where(SupportTicket.status!='resolved')
        elif p.status in ('open','resolved','in_progress'): query=query.where(SupportTicket.status==p.status)
        return {'rows':[{'id':t.id,'code':t.code,'subject':t.subject,'status':t.status,'assignee_id':t.assignee_id} for t in db.scalars(query.order_by(SupportTicket.code).limit(100))]}
    if action_id in ('reports.aggregate','reports.export'):
        start,end=bounded_dates(p)
        if not start: raise HTTPException(422,'Report date interval required')
        captured=db.scalar(select(func.coalesce(func.sum(Payment.amount_minor),0)).where(Payment.status=='captured',Payment.attempted_at>=start,Payment.attempted_at<end))
        refunded=db.scalar(select(func.coalesce(func.sum(Refund.amount_minor),0)).where(Refund.created_at>=start,Refund.created_at<end))
        return {'start':p.start,'end':p.end,'currency':'INR','captured_minor':captured,'simulated_refunds_minor':refunded,'net_receipts_minor':captured-refunded,'definition':'Captured payments less simulated refunds by event date; end exclusive.'}
    raise HTTPException(422,'No read handler for this action')


def safe_csv(data):
    def escape(value):
        text=str(value)
        return "'"+text if text.lstrip().startswith(('=','+','-','@','\t','\r','\n')) else text
    out=io.StringIO(newline='');writer=csv.writer(out);writer.writerow(['metric','value'])
    for key,value in data.items(): writer.writerow([escape(key),escape(value)])
    return out.getvalue()


def execute_business(action,db,actor,intent,execution,step):
    p=intent.parameters
    if not action.write: return query_data(action.id,db,actor,intent)
    if action.id=='tickets.assign':
        ticket=db.get(SupportTicket,p.ticket_id)
        if ticket.version!=p.expected_version: raise HTTPException(409,'stale_resource')
        if ticket.status=='resolved': raise HTTPException(422,'Resolved tickets cannot be reassigned')
        before=ticket.assignee_id;ticket.assignee_id=p.assignee_id;db.flush()
        return {'ticket_id':ticket.id,'ticket_code':ticket.code,'before_assignee_id':before,'assignee_id':ticket.assignee_id,'version':ticket.version}
    if action.id=='payments.refund_simulate':
        payment=db.get(Payment,p.payment_id)
        if payment.version!=p.expected_version: raise HTTPException(409,'stale_resource')
        refunded=db.scalar(select(func.coalesce(func.sum(Refund.amount_minor),0)).where(Refund.payment_id==payment.id))
        if payment.status!='captured' or not p.amount_minor or p.amount_minor>payment.amount_minor-refunded or not p.reason: raise HTTPException(422,'Invalid captured balance or refund parameters')
        refund=Refund(payment_id=payment.id,amount_minor=p.amount_minor,currency='INR',status='simulated',reason=p.reason)
        # Simulation event is real execution time; seed business clock governs queries only.
        db.add(refund);payment.version+=1;db.flush()
        return {'refund_id':refund.id,'payment_id':payment.id,'amount_minor':refund.amount_minor,'currency':'INR','remaining_minor':payment.amount_minor-refunded-refund.amount_minor,'simulation':True,'payment_version':payment.version}
    raise HTTPException(422,'Unregistered write handler')


def verify_business(action,db,actor,intent,data):
    """Queries persisted rows rather than trusting the handler's success return."""
    if action.id=='tickets.assign':
        row=db.get(SupportTicket,intent.parameters.ticket_id)
        return bool(row and row.assignee_id==intent.parameters.assignee_id and
                    data.get('ticket_id')==row.id and data.get('ticket_code')==row.code and
                    data.get('assignee_id')==row.assignee_id and data.get('version')==row.version)
    if action.id=='payments.refund_simulate':
        row=db.get(Refund,data.get('refund_id'));payment=db.get(Payment,intent.parameters.payment_id)
        total=db.scalar(select(func.coalesce(func.sum(Refund.amount_minor),0)).where(Refund.payment_id==payment.id))
        return bool(row and row.payment_id==payment.id and row.amount_minor==intent.parameters.amount_minor and row.currency=='INR' and row.status=='simulated' and payment.status=='captured' and total<=payment.amount_minor and
                    data=={'refund_id':row.id,'payment_id':payment.id,'amount_minor':row.amount_minor,'currency':row.currency,'remaining_minor':payment.amount_minor-total,'simulation':True,'payment_version':payment.version})
    return action.postcondition(query_data(action.id,db,actor,intent),data)
