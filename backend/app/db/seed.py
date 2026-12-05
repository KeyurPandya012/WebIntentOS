"""Deterministic synthetic business fixture v1.1 (expanded Task 01 scale)."""
import argparse
import getpass
import hashlib
import json
import os
import random
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid5

from sqlalchemy import delete, func, inspect, select, text

from app.auth.security import password_hasher
from app.core.config import Settings
from app.db.database import make_engine, session_factory
from app.db.models import Base, Customer, DemoMetadata, Inventory, OrderItem, Payment, Product, Refund, Role, SalesOrder, SupportTicket, User

NAMESPACE = UUID('c062498a-548c-4942-98d7-4154a7d218a0')
FIXTURE_VERSION = 'webintentos-demo-v1.1'
CLOCK = datetime(2026, 12, 5, 6, 30, tzinfo=timezone.utc)
ACCOUNTS = [
    ('admin', 'administrator', 'Alex Morgan'),
    ('ops.a', 'operations_manager', 'Jordan Lee'), ('ops.b', 'operations_manager', 'Mira Shah'),
    ('support.a', 'support_agent', 'Support Agent A'), ('support.b', 'support_agent', 'Support Agent B'),
    ('analyst.a', 'analyst', 'Sam Rivera'), ('analyst.b', 'analyst', 'Noor Patel'),
]


def sid(key):
    return str(uuid5(NAMESPACE, key))


def record(model, key, **values):
    return model(id=sid(key), created_at=CLOCK, updated_at=CLOCK, version=1, **values)


def seed_database(db, password: str, reset=False):
    if len(password) < 12:
        raise ValueError('Demo password must contain at least 12 characters')
    marker = db.get(DemoMetadata, 'fixture_version')
    business_tables = [t for t in Base.metadata.sorted_tables if t.name != 'demo_metadata']
    populated = any(db.scalar(select(func.count()).select_from(t)) for t in business_tables)
    if marker and marker.value != FIXTURE_VERSION:
        raise ValueError('Unrecognized demo database; refusing modification')
    if populated and (not reset or not marker):
        raise ValueError('Database is populated; reset requires a recognized demo marker and --reset-demo')
    if reset and not marker:
        raise ValueError('Reset requires a recognized demo database')
    if reset:
        for table in reversed(Base.metadata.sorted_tables):
            db.execute(delete(table))
        db.expunge(marker)
    elif marker:
        raise ValueError('Fixture already initialized; use guarded reset')
    rng = random.Random(20261205)
    roles = [('administrator', 'Administrator'), ('operations_manager', 'Operations Manager'), ('support_agent', 'Support Agent'), ('analyst', 'Analyst')]
    for code, label in roles:
        db.add(record(Role, 'role:' + code, code=code, display_name=label))
    db.flush()
    for username, role, name in ACCOUNTS:
        db.add(record(User, 'user:' + username, name=name, role_id=sid('role:' + role),
                      email=username + '@webintent.example', password_hash=password_hasher.hash(password), active=True))
    for i in range(1, 121):
        name = 'Asha Demo' if i in (7, 8) else f'{["Aarav", "Meera", "Rohan", "Isha", "Kabir", "Anika"][i % 6]} Demo {i:03d}'
        db.add(record(Customer, f'customer:{i}', code=f'CUS-{i:03d}', name=name,
                      email=f'customer{i:03d}@business.example', region=['West', 'North', 'South', 'East'][i % 4]))
    category_names = [('Computing', 'Workstation'), ('Accessories', 'Desk accessory'), ('Networking', 'Network switch'), ('Office', 'Office supply'), ('Storage', 'Storage drive')]
    prices = {}
    for i in range(1, 61):
        category, noun = category_names[((i - 1) // 12) % 5]
        prices[i] = 250000 if i in (1, 2) else rng.randrange(500, 25000) * 100
        db.add(record(Product, f'product:{i}', sku=f'SKU-{i:03d}', name=f'{noun} {i:02d}', category=category,
                      price_minor=prices[i], currency='INR', active=True))
    db.flush()
    for i in range(1, 61):
        on_hand = rng.randrange(10, 220)
        reserved = rng.randrange(0, min(10, on_hand))
        db.add(record(Inventory, f'inventory:{i}', product_id=sid(f'product:{i}'),
                      on_hand=3 if i == 4 else on_hand, reserved=1 if i == 4 else reserved, reorder_point=5 if i == 4 else 25))
    totals, dates, customers, item_plans = {}, {}, {}, {}
    for i in range(1, 601):
        first, second = rng.sample(range(1, 61), 2)
        qty1, qty2 = rng.randint(1, 3), rng.randint(1, 3)
        if i == 102:
            first, second, qty1, qty2 = 1, 2, 1, 1
        total = prices[first] * qty1 + prices[second] * qty2
        when = CLOCK - timedelta(days=rng.randrange(0, 365), hours=rng.randrange(0, 12))
        if i in (101, 102):
            when = datetime(2026, 11, 15, 8, i - 100, tzinfo=timezone.utc)
        customer = 7 if i == 101 else (8 if i == 102 else rng.randint(1, 120))
        status = 'pending' if i == 101 or i % 7 == 0 else ('processing' if i % 4 == 0 else 'fulfilled')
        totals[i], dates[i], customers[i] = total, when, customer
        item_plans[i] = [(1, first, qty1), (2, second, qty2)]
        db.add(record(SalesOrder, f'order:{i}', code=f'ORD-{i:04d}', customer_id=sid(f'customer:{customer}'),
                      status=status, total_minor=total, currency='INR', placed_at=when))
        # Explicit parent flush maintains FK insertion order without ORM relationships.
    db.flush()
    for i in range(1, 601):
        for slot, product, qty in item_plans[i]:
            db.add(record(OrderItem, f'item:{i}:{slot}', order_id=sid(f'order:{i}'), product_id=sid(f'product:{product}'), quantity=qty, unit_price_minor=prices[product]))
        status = 'failed' if i == 101 or i % 7 == 0 else 'captured'
        db.add(record(Payment, f'payment:{i}', code=f'PAY-{i:04d}', order_id=sid(f'order:{i}'), status=status,
                      amount_minor=totals[i], currency='INR', failure_code='insufficient_funds' if status == 'failed' else None,
                      attempted_at=dates[i] + timedelta(minutes=2)))
    # 100 earlier failed attempts; one capture maximum per order.
    for j in range(1, 101):
        order = j
        db.add(record(Payment, f'payment:{600+j}', code=f'PAY-{600+j:04d}', order_id=sid(f'order:{order}'), status='failed',
                      amount_minor=totals[order], currency='INR', failure_code='gateway_timeout', attempted_at=dates[order] + timedelta(minutes=1)))
    db.flush()
    for j, payment in enumerate((103, 104, 106), 1):
        refund = record(Refund, f'refund:{j}', payment_id=sid(f'payment:{payment}'), amount_minor=10000,
                        currency='INR', status='simulated', reason='Synthetic historical return')
        refund.created_at = dates[payment] + timedelta(days=1)
        db.add(refund)
    for i in range(1, 101):
        order = 101 if i == 1 else (102 if i in (2, 3) else i)
        assignee = None if i == 2 else sid('user:support.a' if i % 2 else 'user:support.b')
        ticket = record(SupportTicket, f'ticket:{i}', code=f'TKT-{i:03d}', customer_id=sid(f'customer:{customers[order]}'),
                        order_id=sid(f'order:{order}'), assignee_id=assignee,
                        status='open' if i <= 3 else ['open', 'in_progress', 'resolved'][i % 3],
                        priority=['low', 'medium', 'high', 'urgent'][i % 4],
                        subject=['Payment investigation', 'Delivery update', 'Product assistance', 'Invoice question'][i % 4])
        ticket.created_at = dates[order] + timedelta(hours=2)
        db.add(ticket)
    db.add(DemoMetadata(key='fixture_version', value=FIXTURE_VERSION))
    db.add(DemoMetadata(key='business_clock', value=CLOCK.isoformat()))
    db.flush()
    return validate_database(db)


def validate_database(db):
    if db.execute(text('PRAGMA foreign_key_check')).all():
        raise ValueError('Foreign key violations')
    totals = dict(db.execute(select(OrderItem.order_id, func.sum(OrderItem.quantity * OrderItem.unit_price_minor)).group_by(OrderItem.order_id)).all())
    for order in db.scalars(select(SalesOrder)):
        assert totals[order.id] == order.total_minor, order.code
    assert not db.scalar(select(func.count()).select_from(Inventory).where(Inventory.on_hand < Inventory.reserved))
    for payment in db.scalars(select(Payment)):
        if payment.status == 'captured':
            assert payment.amount_minor == db.get(SalesOrder, payment.order_id).total_minor
        refunded = db.scalar(select(func.coalesce(func.sum(Refund.amount_minor), 0)).where(Refund.payment_id == payment.id))
        assert refunded <= (payment.amount_minor if payment.status == 'captured' else 0)
    assert not db.execute(select(Payment.order_id).where(Payment.status == 'captured').group_by(Payment.order_id).having(func.count() > 1)).all()
    for ticket in db.scalars(select(SupportTicket)):
        assert not ticket.order_id or db.get(SalesOrder, ticket.order_id).customer_id == ticket.customer_id
    p101, p102 = db.get(Payment, sid('payment:101')), db.get(Payment, sid('payment:102'))
    assert p101.failure_code == 'insufficient_funds' and p101.order_id == sid('order:101')
    assert p102.status == 'captured' and p102.amount_minor == 500000
    assert not db.scalar(select(func.count()).select_from(Refund).where(Refund.payment_id == p102.id))
    stock = db.get(Inventory, sid('inventory:4'))
    assert (stock.on_hand, stock.reserved, stock.reorder_point) == (3, 1, 5)
    assert db.get(Customer, sid('customer:7')).name == db.get(Customer, sid('customer:8')).name == 'Asha Demo'
    assert db.get(SupportTicket, sid('ticket:1')).assignee_id == sid('user:support.a')
    assert db.get(SupportTicket, sid('ticket:2')).assignee_id is None
    assert db.get(User, sid('user:support.b')).active
    assert db.scalar(select(func.count()).select_from(SalesOrder).where(SalesOrder.placed_at >= datetime(2026, 11, 1, tzinfo=timezone.utc), SalesOrder.placed_at < datetime(2026, 12, 1, tzinfo=timezone.utc)))
    for i in (1, 2, 3):
        assert db.get(Product, sid(f'product:{i}')).category == 'Computing'
    counts = {m.__tablename__: db.scalar(select(func.count()).select_from(m)) for m in [Role, User, Customer, Product, Inventory, SalesOrder, OrderItem, Payment, Refund, SupportTicket]}
    return {'fixture_version': FIXTURE_VERSION, 'counts': counts, 'business_hash': business_hash(db), 'integrity': 'passed'}


def business_hash(db):
    rows = {}
    for model in [Role, Customer, Product, Inventory, SalesOrder, OrderItem, Payment, Refund, SupportTicket]:
        rows[model.__tablename__] = [
            {c.name: getattr(row, c.name) for c in model.__table__.columns}
            for row in db.scalars(select(model).order_by(model.id))]
    return hashlib.sha256(json.dumps(rows, default=str, sort_keys=True).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--reset-demo', action='store_true')
    parser.add_argument('--validate-only', action='store_true')
    args = parser.parse_args()
    settings = Settings()
    if settings.app_env not in ('development', 'test'):
        raise SystemExit('Seed/reset is forbidden outside development/test')
    engine = make_engine(settings.database_url)
    if 'alembic_version' not in inspect(engine).get_table_names():
        raise SystemExit('Run Alembic upgrade head before seeding')
    with session_factory(engine).begin() as db:
        if args.validate_only:
            result = validate_database(db)
        else:
            password = os.environ.get('DEMO_PASSWORD') or getpass.getpass('Set local demo password (12+ characters, all 7 accounts): ')
            result = seed_database(db, password, args.reset_demo)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
