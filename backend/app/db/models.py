"""Core domain mappings; all financial values are integer INR minor units."""
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Index, Integer, JSON, String, Text, UniqueConstraint, event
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
    execution_id: Mapped[str | None] = mapped_column(ForeignKey('workflow_executions.id'), nullable=True, index=True)
    step_id: Mapped[str | None] = mapped_column(ForeignKey('workflow_steps.id'), nullable=True)
    evidence: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class IntentRequest(Record, Base):
    __tablename__ = 'intent_requests'
    actor_id: Mapped[str] = mapped_column(ForeignKey('users.id'), index=True)
    objective: Mapped[str] = mapped_column(Text)
    resolved: Mapped[dict] = mapped_column(JSON)
    source: Mapped[str] = mapped_column(String(20), default='offline')
    status: Mapped[str] = mapped_column(String(30))
    clarification: Mapped[dict] = mapped_column(JSON, default=dict)


class WorkflowExecution(Record, Base):
    __tablename__ = 'workflow_executions'
    actor_id: Mapped[str] = mapped_column(ForeignKey('users.id'), index=True)
    intent_id: Mapped[str | None] = mapped_column(ForeignKey('intent_requests.id'), nullable=True)
    status: Mapped[str] = mapped_column(String(30), index=True)
    business_status: Mapped[str] = mapped_column(String(30), default='pending')
    ui_status: Mapped[str] = mapped_column(String(30), default='pending')
    plan_revision: Mapped[int] = mapped_column(Integer, default=1)
    intent: Mapped[dict] = mapped_column(JSON)
    context: Mapped[dict] = mapped_column(JSON, default=dict)
    snapshot: Mapped[dict] = mapped_column(JSON, default=dict)
    plan: Mapped[dict] = mapped_column(JSON, default=dict)
    metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    result_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    error: Mapped[str | None] = mapped_column(String(300), nullable=True)
    correlation_id: Mapped[str] = mapped_column(String(36))
    __table_args__ = (CheckConstraint("status IN ('planned','clarification_required','awaiting_confirmation','running','succeeded','failed','partially_completed','cancelled','denied')"),)


class WorkflowStep(Record, Base):
    __tablename__ = 'workflow_steps'
    execution_id: Mapped[str] = mapped_column(ForeignKey('workflow_executions.id'), index=True)
    plan_revision: Mapped[int] = mapped_column(Integer)
    ordinal: Mapped[int] = mapped_column(Integer)
    action_id: Mapped[str] = mapped_column(String(60))
    action_version: Mapped[int] = mapped_column(Integer, default=1)
    args: Mapped[dict] = mapped_column(JSON)
    cost: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(30), default='pending')
    output: Mapped[dict] = mapped_column(JSON, default=dict)
    evidence: Mapped[dict] = mapped_column(JSON, default=dict)
    duration_ms: Mapped[float | None] = mapped_column(nullable=True)
    __table_args__ = (UniqueConstraint('execution_id','plan_revision','ordinal'),CheckConstraint('cost >= 0'),
                      CheckConstraint("status IN ('pending','running','awaiting_confirmation','verified','failed','skipped')"))


class StepAttempt(Record, Base):
    __tablename__ = 'step_attempts'
    step_id: Mapped[str] = mapped_column(ForeignKey('workflow_steps.id'), index=True)
    number: Mapped[int] = mapped_column(Integer)
    outcome: Mapped[str] = mapped_column(String(40))
    duration_ms: Mapped[float] = mapped_column(default=0.0)
    error_code: Mapped[str | None] = mapped_column(String(60), nullable=True)
    __table_args__ = (UniqueConstraint('step_id','number'),)


class ApprovalRequest(Record, Base):
    __tablename__ = 'approval_requests'
    actor_id: Mapped[str] = mapped_column(ForeignKey('users.id'), index=True)
    execution_id: Mapped[str] = mapped_column(ForeignKey('workflow_executions.id'), index=True)
    step_id: Mapped[str] = mapped_column(ForeignKey('workflow_steps.id'), unique=True)
    plan_revision: Mapped[int] = mapped_column(Integer)
    action_id: Mapped[str] = mapped_column(String(60))
    action_version: Mapped[int] = mapped_column(Integer)
    digest: Mapped[str] = mapped_column(String(64))
    resource_id: Mapped[str] = mapped_column(String(36))
    resource_version: Mapped[int] = mapped_column(Integer)
    parameters: Mapped[dict] = mapped_column(JSON)
    expires_at: Mapped[datetime] = mapped_column(UTCDateTime())
    decided_at: Mapped[datetime | None] = mapped_column(UTCDateTime(), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default='pending')
    nonce: Mapped[str] = mapped_column(String(64), unique=True)
    __table_args__ = (CheckConstraint("status IN ('pending','approved','rejected','expired','consumed','invalidated')"),)


class IdempotencyRecord(Record, Base):
    __tablename__ = 'idempotency_records'
    actor_id: Mapped[str] = mapped_column(ForeignKey('users.id'))
    key: Mapped[str] = mapped_column(String(120))
    action_id: Mapped[str] = mapped_column(String(60))
    digest: Mapped[str] = mapped_column(String(64))
    step_id: Mapped[str] = mapped_column(ForeignKey('workflow_steps.id'))
    result: Mapped[dict] = mapped_column(JSON)
    __table_args__ = (UniqueConstraint('actor_id','key'),)


class ReportArtifact(Record, Base):
    __tablename__ = 'report_artifacts'
    owner_id: Mapped[str] = mapped_column(ForeignKey('users.id'), index=True)
    execution_id: Mapped[str] = mapped_column(ForeignKey('workflow_executions.id'), index=True)
    step_id: Mapped[str] = mapped_column(ForeignKey('workflow_steps.id'), unique=True)
    kind: Mapped[str] = mapped_column(String(60))
    filters: Mapped[dict] = mapped_column(JSON)
    data: Mapped[dict] = mapped_column(JSON)
    checksum: Mapped[str] = mapped_column(String(64))
    csv_content: Mapped[str | None] = mapped_column(Text, nullable=True)

# Application ORM audit records are append-only. Recognized fixture reset uses
# explicit bulk SQL under its separate development/test guard, not these paths.
@event.listens_for(AuditLog, 'before_update')
@event.listens_for(AuditLog, 'before_delete')
def reject_audit_mutation(mapper, connection, target):
    raise ValueError('Audit events are append-only')
