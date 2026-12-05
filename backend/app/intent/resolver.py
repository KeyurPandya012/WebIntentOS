from time import perf_counter
from fastapi import HTTPException
from sqlalchemy import select
from app.auth.policy import allowed
from app.db.models import Customer, Inventory, Payment, Product, Role, SalesOrder, SupportTicket, User
from app.domain.queries import scoped_query

GOAL_PERMISSION={'investigate_payment':'payments.read','search_payments':'payments.read','compare_products':'products.read','low_stock':'inventory.read','monthly_report':'reports.read','export_report':'reports.export','search_customers':'customers.read','search_tickets':'tickets.read','assign_ticket':'tickets.assign','simulate_refund':'payments.refund'}


def resolve(db,actor,intent,context=None):
    if intent.goal=='unsupported': return {'field':'objective','message':'Unsupported objective. Try one of the supported examples.','candidates':[]}
    if not allowed(actor.role.code,GOAL_PERMISSION[intent.goal]): raise HTTPException(403,'Permission denied for this objective')
    p=intent.parameters
    if context and intent.goal=='investigate_payment' and not (p.payment_code or p.order_code):
        if context.selected_entity_type=='payments':p.payment_code=context.selected_entity_code
        elif context.selected_entity_type=='orders':p.order_code=context.selected_entity_code
    if context and intent.goal=='assign_ticket' and not p.ticket_code and context.selected_entity_type=='tickets':
        p.ticket_code=context.selected_entity_code;intent.missing=[m for m in intent.missing if m!='ticket_code']
    if intent.missing:
        return {'field':intent.missing[0],'message':f'Please provide {intent.missing[0].replace("_"," ")}.','candidates':[]}
    def match(model,field,value):
        row=db.scalar(scoped_query(model,actor).where(field==value))
        if not row: raise HTTPException(404,'No authorized matching record')
        return row
    if p.order_code: p.order_id=match(SalesOrder,SalesOrder.code,p.order_code).id
    if p.payment_code: p.payment_id=match(Payment,Payment.code,p.payment_code).id
    if p.order_id and intent.goal in ('investigate_payment','simulate_refund') and not p.payment_id:
        query=scoped_query(Payment,actor).where(Payment.order_id==p.order_id,Payment.status==('captured' if intent.goal=='simulate_refund' else 'failed'))
        rows=list(db.scalars(query))
        if len(rows)!=1:
            return {'field':'payment_code','message':'Select the payment attempt.','candidates':[{'value':r.code,'label':r.code+' · '+r.status} for r in rows]}
        p.payment_id,p.payment_code=rows[0].id,rows[0].code
    if p.ticket_code:
        ticket=match(SupportTicket,SupportTicket.code,p.ticket_code);p.ticket_id=ticket.id;p.expected_version=ticket.version
    if p.customer_code: p.customer_id=match(Customer,Customer.code,p.customer_code).id
    elif p.customer_name:
        candidates=list(db.scalars(scoped_query(Customer,actor).where(Customer.name.ilike(p.customer_name)).limit(11)))
        if len(candidates)!=1:
            return {'field':'customer_code','message':'Choose an authorized customer; names can be ambiguous.','candidates':[{'value':c.code,'label':f'{c.code} · {c.name} · {c.region}'} for c in candidates[:10]]}
        p.customer_id,p.customer_code=candidates[0].id,candidates[0].code
    if intent.goal=='compare_products':
        products=[]
        if p.product_codes:
            products=[match(Product,Product.sku,code) for code in p.product_codes]
        else:
            products=[r for r in db.scalars(select(Product).where(Product.active.is_(True))) if r.name.lower() in p.query.lower()]
            if not products and context and 2<=len(context.selected_ids)<=3:
                products=list(db.scalars(select(Product).where(Product.id.in_(context.selected_ids))))
                if len(products)!=len(set(context.selected_ids)): raise HTTPException(404,'Selected products unavailable')
        if not 2<=len(products)<=3:
            return {'field':'product_codes','message':'Choose two or three products by SKU or full product name.','candidates':[]}
        p.product_ids=[r.id for r in products];p.product_codes=[r.sku for r in products]
    if intent.goal=='assign_ticket':
        staff=(p.staff_name or '').lower().strip()
        aliases={'support agent a':'support.a@webintent.example','agent a':'support.a@webintent.example','support agent b':'support.b@webintent.example','agent b':'support.b@webintent.example'}
        staff=aliases.get(staff,staff)
        rows=list(db.scalars(select(User).join(Role,User.role_id==Role.id).where(Role.code=='support_agent',User.active.is_(True),(User.email==staff)|(User.name.ilike(staff))|(User.id==staff))))
        if len(rows)!=1: return {'field':'staff_name','message':'Choose an eligible support agent.','candidates':[{'value':u.email,'label':u.name} for u in db.scalars(select(User).join(Role,User.role_id==Role.id).where(Role.code=='support_agent',User.active.is_(True)))]}
        p.assignee_id=rows[0].id
    if intent.goal in ('simulate_refund','investigate_payment') and not p.payment_id:
        return {'field':'payment_code','message':'Provide a payment or order code.','candidates':[]}
    if intent.goal=='simulate_refund': p.expected_version=db.get(Payment,p.payment_id).version
    return None


def versions(db,intent):
    p=intent.parameters;result={}
    for model,ids in [(Product,p.product_ids),(Inventory,[]),(Payment,[p.payment_id] if p.payment_id else []),(SupportTicket,[p.ticket_id] if p.ticket_id else [])]:
        for entity_id in ids:
            row=db.get(model,entity_id)
            if row: result[f'{model.__name__}:{entity_id}']=row.version
    for product_id in p.product_ids:
        row=db.scalar(select(Inventory).where(Inventory.product_id==product_id))
        if row: result[f'Inventory:{row.id}']=row.version
    return result
