"""Core domain mappings; all financial values are integer INR minor units."""
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, declared_attr, mapped_column
from sqlalchemy.types import TypeDecorator


def utcnow():
    return datetime.now(timezone.utc)


class UTCDateTime(TypeDecorator):
    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError('Timezone-aware timestamp required')
        return value.astimezone(timezone.utc).replace(tzinfo=None)

    def process_result_value(self, value, dialect):
        return value.replace(tzinfo=timezone.utc) if value else None


class Base(DeclarativeBase):
    pass


class Record:
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    created_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(UTCDateTime(), default=utcnow, onupdate=utcnow)
    version: Mapped[int] = mapped_column(Integer, default=1)

    @declared_attr.directive
    def __mapper_args__(cls):
        return {'version_id_col': cls.version}


class DemoMetadata(Base):
    __tablename__ = 'demo_metadata'
    key: Mapped[str] = mapped_column(String(40), primary_key=True)
    value: Mapped[str] = mapped_column(String(100))


class Role(Record, Base):
    __tablename__ = 'roles'
    code: Mapped[str] = mapped_column(String(30), unique=True)
    display_name: Mapped[str] = mapped_column(String(60))
    __table_args__ = (CheckConstraint("code IN ('administrator','operations_manager','support_agent','analyst')"),)


class User(Record, Base):
    __tablename__ = 'users'
    role_id: Mapped[str] = mapped_column(ForeignKey('roles.id'), index=True)
    email: Mapped[str] = mapped_column(String(150), unique=True)
    name: Mapped[str] = mapped_column(String(80))
    password_hash: Mapped[str] = mapped_column(String(255))
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class Session(Record, Base):
    __tablename__ = 'sessions'
    user_id: Mapped[str] = mapped_column(ForeignKey('users.id'), index=True)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    expires_at: Mapped[datetime] = mapped_column(UTCDateTime(), index=True)
    revoked_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)


class Customer(Record, Base):
    __tablename__ = 'customers'
    code: Mapped[str] = mapped_column(String(20), unique=True)
    name: Mapped[str] = mapped_column(String(80), index=True)
    email: Mapped[str] = mapped_column(String(150), unique=True)
    region: Mapped[str] = mapped_column(String(40))


class Product(Record, Base):
    __tablename__ = 'products'
    sku: Mapped[str] = mapped_column(String(20), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    category: Mapped[str] = mapped_column(String(60), index=True)
    price_minor: Mapped[int] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(3), default='INR')
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    __table_args__ = (CheckConstraint('price_minor >= 0'), CheckConstraint("currency = 'INR'"))


class Inventory(Record, Base):
    __tablename__ = 'inventory'
    product_id: Mapped[str] = mapped_column(ForeignKey('products.id'), unique=True)
    on_hand: Mapped[int] = mapped_column(Integer)
    reserved: Mapped[int] = mapped_column(Integer)
    reorder_point: Mapped[int] = mapped_column(Integer)
    __table_args__ = (CheckConstraint('on_hand >= reserved AND reserved >= 0 AND reorder_point >= 0'),)


class SalesOrder(Record, Base):
    __tablename__ = 'sales_orders'
    code: Mapped[str] = mapped_column(String(20), unique=True)
    customer_id: Mapped[str] = mapped_column(ForeignKey('customers.id'), index=True)
    status: Mapped[str] = mapped_column(String(20))
    total_minor: Mapped[int] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(3), default='INR')
    placed_at: Mapped[datetime] = mapped_column(UTCDateTime())
    __table_args__ = (CheckConstraint('total_minor >= 0'), CheckConstraint("currency = 'INR'"),
                      CheckConstraint("status IN ('pending','processing','fulfilled','cancelled')"),
                      Index('ix_orders_date_status', 'placed_at', 'status'))


class OrderItem(Record, Base):
    __tablename__ = 'order_items'
    order_id: Mapped[str] = mapped_column(ForeignKey('sales_orders.id'), index=True)
    product_id: Mapped[str] = mapped_column(ForeignKey('products.id'), index=True)
    quantity: Mapped[int] = mapped_column(Integer)
    unit_price_minor: Mapped[int] = mapped_column(Integer)
    __table_args__ = (UniqueConstraint('order_id', 'product_id'), CheckConstraint('quantity > 0 AND unit_price_minor >= 0'))


class Payment(Record, Base):
    __tablename__ = 'payments'
    code: Mapped[str] = mapped_column(String(20), unique=True)
    order_id: Mapped[str] = mapped_column(ForeignKey('sales_orders.id'), index=True)
    status: Mapped[str] = mapped_column(String(20))
    amount_minor: Mapped[int] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(3), default='INR')
    failure_code: Mapped[str | None] = mapped_column(String(60), nullable=True)
    attempted_at: Mapped[datetime] = mapped_column(UTCDateTime())
    __table_args__ = (CheckConstraint('amount_minor > 0'), CheckConstraint("currency = 'INR'"),
                      CheckConstraint("status IN ('pending','failed','captured')"),
                      CheckConstraint("(status = 'failed' AND failure_code IS NOT NULL) OR (status != 'failed' AND failure_code IS NULL)"),
                      Index('ix_payments_status_date', 'status', 'attempted_at'))


class Refund(Record, Base):
    __tablename__ = 'refunds'
    payment_id: Mapped[str] = mapped_column(ForeignKey('payments.id'), index=True)
    amount_minor: Mapped[int] = mapped_column(Integer)
    currency: Mapped[str] = mapped_column(String(3), default='INR')
    status: Mapped[str] = mapped_column(String(20), default='simulated')
    reason: Mapped[str] = mapped_column(String(250))
    __table_args__ = (CheckConstraint('amount_minor > 0'), CheckConstraint("currency = 'INR' AND status = 'simulated'"))


class SupportTicket(Record, Base):
    __tablename__ = 'support_tickets'
    code: Mapped[str] = mapped_column(String(20), unique=True)
    customer_id: Mapped[str] = mapped_column(ForeignKey('customers.id'), index=True)
    order_id: Mapped[str | None] = mapped_column(ForeignKey('sales_orders.id'), nullable=True)
    assignee_id: Mapped[str | None] = mapped_column(ForeignKey('users.id'), nullable=True)
    status: Mapped[str] = mapped_column(String(20))
    priority: Mapped[str] = mapped_column(String(20))
    subject: Mapped[str] = mapped_column(String(150))
    __table_args__ = (CheckConstraint("status IN ('open','in_progress','resolved')"),
                      CheckConstraint("priority IN ('low','medium','high','urgent')"),
                      Index('ix_ticket_assignee_status', 'assignee_id', 'status'))


class AuditLog(Record, Base):
    __tablename__ = 'action_audit_logs'
    actor_id: Mapped[str | None] = mapped_column(ForeignKey('users.id'), nullable=True, index=True)
    action: Mapped[str] = mapped_column(String(80))
    outcome: Mapped[str] = mapped_column(String(30))
    correlation_id: Mapped[str] = mapped_column(String(36), index=True)
    detail: Mapped[str] = mapped_column(Text, default='')
