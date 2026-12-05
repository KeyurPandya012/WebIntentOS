from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select

from app.auth.dependencies import database, require
from app.auth.policy import allowed
from app.db.models import Customer, Inventory, Payment, Product, SalesOrder, SupportTicket, User
from app.domain.queries import scoped_query
from app.schemas.contracts import CustomerRow, DashboardOutput, InventoryRow, OrderRow, PageOutput, PaymentRow, ProductRow, TicketRow

router = APIRouter(tags=['Business data'])
Page = Annotated[int, Query(ge=1, le=100000)]
Size = Annotated[int, Query(ge=1, le=100)]
Search = Annotated[str, Query(max_length=100)]


def page_result(db, query, page, page_size, convert):
    total = db.scalar(select(func.count()).select_from(query.order_by(None).subquery()))
    rows = db.execute(query.offset((page - 1) * page_size).limit(page_size)).all()
    return {'items': [convert(row) for row in rows], 'total': total, 'page': page, 'page_size': page_size}


def date_text(value):
    return value.isoformat()


@router.get('/products', response_model=PageOutput[ProductRow])
def products(page: Page = 1, page_size: Size = 20, q: Search = '', category: Search = '', actor=Depends(require('products.read')), db=Depends(database)):
    query = select(Product,Inventory).join(Inventory,Inventory.product_id==Product.id).where(Product.name.contains(q, autoescape=True) | Product.sku.contains(q, autoescape=True)).order_by(Product.sku)
    if category:query=query.where(Product.category==category)
    return page_result(db, query, page, page_size, lambda r: {
        'id': r.Product.id, 'sku': r.Product.sku, 'name': r.Product.name, 'category': r.Product.category,
        'price_minor': r.Product.price_minor, 'currency': r.Product.currency, 'status': 'active' if r.Product.active else 'inactive','available_stock':r.Inventory.on_hand-r.Inventory.reserved if allowed(actor.role.code,'inventory.read') else None})


@router.get('/inventory', response_model=PageOutput[InventoryRow])
def inventory(page: Page = 1, page_size: Size = 20, q: Search = '', low_stock: bool = False,
              actor=Depends(require('inventory.read')), db=Depends(database)):
    query = select(Inventory, Product).join(Product).where(Product.sku.contains(q, autoescape=True) | Product.name.contains(q, autoescape=True))
    if low_stock:
        query = query.where(Inventory.on_hand - Inventory.reserved < Inventory.reorder_point)
    query = query.order_by(Product.sku)
    return page_result(db, query, page, page_size, lambda r: {
        'id': r.Inventory.id, 'sku': r.Product.sku, 'name': r.Product.name, 'on_hand': r.Inventory.on_hand,
        'reserved': r.Inventory.reserved, 'available': r.Inventory.on_hand - r.Inventory.reserved,
        'reorder_point': r.Inventory.reorder_point,
        'status': 'low_stock' if r.Inventory.on_hand - r.Inventory.reserved < r.Inventory.reorder_point else 'healthy'})


@router.get('/customers', response_model=PageOutput[CustomerRow], response_model_exclude_none=True)
def customers(page: Page = 1, page_size: Size = 20, q: Search = '', actor=Depends(require('customers.read')), db=Depends(database)):
    query = scoped_query(Customer, actor).where(Customer.name.contains(q, autoescape=True) | Customer.code.contains(q, autoescape=True)).order_by(Customer.code)
    def convert(r):
        result = {'id': r.Customer.id, 'code': r.Customer.code, 'name': r.Customer.name, 'region': r.Customer.region}
        if actor.role.code != 'support_agent':
            result['email'] = r.Customer.email
        return result
    return page_result(db, query, page, page_size, convert)


@router.get('/orders', response_model=PageOutput[OrderRow])
def orders(page: Page = 1, page_size: Size = 20, q: Search = '', status: Search = '', start: Search = '', end: Search = '',
           actor=Depends(require('orders.read')), db=Depends(database)):
    query = scoped_query(SalesOrder, actor).join(Customer).add_columns(Customer.code, Customer.name)
    query = query.where(SalesOrder.code.contains(q, autoescape=True))
    if start or end:
        from app.intent.interpreter import business_dates
        if not start or not end:raise HTTPException(422,'Both start and end dates are required')
        a,b=business_dates(start+' to '+end)
        if not a or not b:raise HTTPException(422,'Use ISO date boundaries')
        query=query.where(SalesOrder.placed_at>=datetime.fromisoformat(a),SalesOrder.placed_at<datetime.fromisoformat(b))
    if status:
        if status not in {'pending', 'processing', 'fulfilled', 'cancelled'}:
            raise HTTPException(422, 'Invalid order status')
        query = query.where(SalesOrder.status == status)
    query = query.order_by(SalesOrder.placed_at.desc(), SalesOrder.code)
    def convert(r):
        o = r.SalesOrder
        return {'id': o.id, 'code': o.code, 'customer': 'Customer •••' if actor.role.code == 'analyst' else r.name,
                'customer_code': 'Masked' if actor.role.code == 'analyst' else r.code,
                'status': o.status, 'total_minor': o.total_minor, 'currency': o.currency, 'placed_at': date_text(o.placed_at)}
    return page_result(db, query, page, page_size, convert)


@router.get('/payments', response_model=PageOutput[PaymentRow])
def payments(page: Page = 1, page_size: Size = 20, q: Search = '', status: Search = '', start: Search = '', end: Search = '',
             actor=Depends(require('payments.read')), db=Depends(database)):
    query = scoped_query(Payment, actor).join(SalesOrder).add_columns(SalesOrder.code)
    query = query.where(Payment.code.contains(q, autoescape=True) | SalesOrder.code.contains(q, autoescape=True))
    if start or end:
        from app.intent.interpreter import business_dates
        if not start or not end:raise HTTPException(422,'Both start and end dates are required')
        a,b=business_dates(start+' to '+end)
        if not a or not b:raise HTTPException(422,'Use ISO date boundaries')
        query=query.where(Payment.attempted_at>=datetime.fromisoformat(a),Payment.attempted_at<datetime.fromisoformat(b))
    if status:
        if status not in {'pending', 'failed', 'captured'}:
            raise HTTPException(422, 'Invalid payment status')
        query = query.where(Payment.status == status)
    query = query.order_by(Payment.attempted_at.desc(), Payment.code)
    return page_result(db, query, page, page_size, lambda r: {
        'id': r.Payment.id, 'code': r.Payment.code, 'order_code': r.code, 'status': r.Payment.status,
        'amount_minor': r.Payment.amount_minor, 'currency': r.Payment.currency,
        'failure_code': r.Payment.failure_code, 'attempted_at': date_text(r.Payment.attempted_at)})


@router.get('/tickets', response_model=PageOutput[TicketRow])
def tickets(page: Page = 1, page_size: Size = 20, q: Search = '', status: Search = '', priority: Search = '',
            actor=Depends(require('tickets.read')), db=Depends(database)):
    query = scoped_query(SupportTicket, actor).join(Customer).outerjoin(User, SupportTicket.assignee_id == User.id).add_columns(Customer.code, Customer.name, User.name.label('assignee'))
    query = query.where(SupportTicket.code.contains(q, autoescape=True) | SupportTicket.subject.contains(q, autoescape=True) | Customer.code.contains(q, autoescape=True))
    if priority:
        if priority not in {'low','medium','high','urgent'}:raise HTTPException(422,'Invalid priority')
        query=query.where(SupportTicket.priority==priority)
    if status:
        if status not in {'open', 'in_progress', 'resolved'}:
            raise HTTPException(422, 'Invalid ticket status')
        query = query.where(SupportTicket.status == status)
    query = query.order_by(SupportTicket.code)
    return page_result(db, query, page, page_size, lambda r: {
        'id': r.SupportTicket.id, 'code': r.SupportTicket.code, 'subject': r.SupportTicket.subject,
        'customer': r.name, 'customer_code': r.code, 'assignee': r.assignee or 'Unassigned',
        'status': r.SupportTicket.status, 'priority': r.SupportTicket.priority})


@router.get('/dashboard/summary', response_model=DashboardOutput)
def dashboard(actor=Depends(require('dashboard.read')), db=Depends(database)):
    tickets_q = scoped_query(SupportTicket, actor).subquery()
    open_tickets = db.scalar(select(func.count()).select_from(tickets_q).where(tickets_q.c.status != 'resolved')) if actor.role.code != 'analyst' else None
    low = db.scalar(select(func.count()).select_from(Inventory).where(Inventory.on_hand - Inventory.reserved < Inventory.reorder_point))
    if actor.role.code == 'support_agent':
        recent = db.execute(scoped_query(SupportTicket, actor).order_by(SupportTicket.created_at.desc()).limit(5)).scalars()
        return {'scope': 'Your assigned tickets', 'total_orders': None, 'captured_minor': None, 'failed_payments': None,
                'open_tickets': open_tickets, 'low_stock': low, 'monthly': [],
                'recent': [{'code': t.code, 'label': t.subject, 'status': t.status, 'date': date_text(t.created_at)} for t in recent]}
    captured = db.scalar(select(func.coalesce(func.sum(Payment.amount_minor), 0)).where(Payment.status == 'captured'))
    rows = db.execute(select(Payment.attempted_at, Payment.amount_minor).where(Payment.status == 'captured')).all()
    monthly = {}
    for when, amount in rows:
        # Business calendar is fixed at UTC+05:30, distinct from real session time.
        from datetime import timedelta, timezone
        month = when.astimezone(timezone(timedelta(hours=5, minutes=30))).strftime('%Y-%m')
        monthly[month] = monthly.get(month, 0) + amount
    recent = db.scalars(select(SalesOrder).order_by(SalesOrder.placed_at.desc(), SalesOrder.code).limit(5))
    return {'scope': 'Organization · synthetic data', 'total_orders': db.scalar(select(func.count()).select_from(SalesOrder)),
            'captured_minor': captured, 'failed_payments': db.scalar(select(func.count()).select_from(Payment).where(Payment.status == 'failed')),
            'open_tickets': open_tickets, 'low_stock': low,
            'monthly': [{'month': m, 'amount_minor': a} for m, a in sorted(monthly.items())],
            'recent': [{'code': o.code, 'label': 'Order activity', 'status': o.status, 'date': date_text(o.placed_at)} for o in recent]}
