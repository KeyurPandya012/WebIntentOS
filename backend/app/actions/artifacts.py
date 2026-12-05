from typing import Literal
from pydantic import Field
from app.schemas.contracts import StrictModel


class ProductMetric(StrictModel):
    id: str
    sku: str
    name: str
    price_minor: int = Field(ge=0)
    currency: Literal['INR']
    available_stock: int = Field(ge=0)


class Comparison(StrictModel):
    rows: list[ProductMetric] = Field(min_length=2,max_length=3)
    versions: dict[str,int]


class StockMetric(StrictModel):
    id: str
    sku: str
    available_stock: int = Field(ge=0)
    reorder_point: int = Field(ge=0)


class LowStock(StrictModel):
    rows: list[StockMetric]
    low_stock: Literal[True]


class PaymentMetric(StrictModel):
    id: str
    code: str
    status: Literal['failed','captured','pending']
    amount_minor: int = Field(gt=0)
    currency: Literal['INR']
    recorded_reason: str | None


class Payments(StrictModel):
    rows: list[PaymentMetric]
    total: int = Field(ge=0)
    limit: Literal[100]
    diagnosis: str


class Receipts(StrictModel):
    start: str
    end: str
    currency: Literal['INR']
    captured_minor: int = Field(ge=0)
    simulated_refunds_minor: int = Field(ge=0)
    net_receipts_minor: int
    definition: str


class Assignment(StrictModel):
    ticket_id: str
    ticket_code: str
    before_assignee_id: str | None
    assignee_id: str
    version: int = Field(ge=1)


class SimulationRefund(StrictModel):
    refund_id: str
    payment_id: str
    amount_minor: int = Field(gt=0)
    currency: Literal['INR']
    remaining_minor: int = Field(ge=0)
    simulation: Literal[True]
    payment_version: int = Field(ge=1)


class TicketMetric(StrictModel):
    id: str
    code: str
    subject: str
    status: Literal['open','in_progress','resolved']
    assignee_id: str | None


class Tickets(StrictModel):
    rows: list[TicketMetric]


class CustomerMetric(StrictModel):
    id: str
    code: str
    name: str
    region: str


class Customers(StrictModel):
    rows: list[CustomerMetric]


SCHEMAS={'products.search':Comparison,'products.compare':Comparison,'inventory.low_stock':LowStock,'payments.search':Payments,'payments.explain':Payments,'reports.aggregate':Receipts,'reports.export':Receipts,'tickets.assign':Assignment,'payments.refund_simulate':SimulationRefund,'tickets.search':Tickets,'customers.search':Customers}
