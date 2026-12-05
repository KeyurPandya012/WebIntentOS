"""Read-side domain boundary. Task 02 actions must reuse these scopes."""
from sqlalchemy import select
from app.db.models import Customer, Payment, SalesOrder, SupportTicket


def scoped_query(model, actor):
    query = select(model)
    if actor.role.code != 'support_agent':
        return query
    assigned = select(SupportTicket.id).where(SupportTicket.assignee_id == actor.user.id)
    customers = select(SupportTicket.customer_id).where(SupportTicket.id.in_(assigned))
    orders = select(SupportTicket.order_id).where(SupportTicket.id.in_(assigned), SupportTicket.order_id.is_not(None))
    if model is SupportTicket:
        return query.where(SupportTicket.id.in_(assigned))
    if model is Customer:
        return query.where(Customer.id.in_(customers))
    if model is SalesOrder:
        return query.where(SalesOrder.id.in_(orders))
    if model is Payment:
        return query.where(Payment.order_id.in_(orders))
    return query
