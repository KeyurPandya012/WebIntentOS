from typing import Generic, TypeVar
from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)


class LoginInput(StrictModel):
    email: str = Field(min_length=3, max_length=150)
    password: str = Field(min_length=1, max_length=256)


class UserOutput(StrictModel):
    id: str
    name: str
    email: str
    role: str
    role_label: str
    permissions: list[str]
    csrf_token: str


T = TypeVar('T')


class PageOutput(StrictModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    page_size: int


class HealthOutput(StrictModel):
    status: str


class ProductRow(StrictModel):
    id: str
    sku: str
    name: str
    category: str
    price_minor: int
    currency: str
    status: str
    available_stock: int | None = None


class InventoryRow(StrictModel):
    id: str
    sku: str
    name: str
    on_hand: int
    reserved: int
    available: int
    reorder_point: int
    status: str


class CustomerRow(StrictModel):
    id: str
    code: str
    name: str
    region: str
    email: str | None = None


class OrderRow(StrictModel):
    id: str
    code: str
    customer: str
    customer_code: str
    status: str
    total_minor: int
    currency: str
    placed_at: str


class PaymentRow(StrictModel):
    id: str
    code: str
    order_code: str
    status: str
    amount_minor: int
    currency: str
    failure_code: str | None
    attempted_at: str


class TicketRow(StrictModel):
    id: str
    code: str
    subject: str
    customer: str
    customer_code: str
    assignee: str
    status: str
    priority: str


class MonthValue(StrictModel):
    month: str
    amount_minor: int


class RecentActivity(StrictModel):
    code: str
    label: str
    status: str
    date: str


class DashboardOutput(StrictModel):
    scope: str
    total_orders: int | None
    captured_minor: int | None
    failed_payments: int | None
    open_tickets: int | None
    low_stock: int
    monthly: list[MonthValue]
    recent: list[RecentActivity]
