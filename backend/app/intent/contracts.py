from typing import Literal, Protocol
from pydantic import Field, model_validator
from app.schemas.contracts import StrictModel

Goal = Literal['investigate_payment','search_payments','compare_products','low_stock','monthly_report','export_report','search_customers','search_tickets','assign_ticket','simulate_refund','unsupported']
Route = Literal['dashboard','orders','payments','products','inventory','customers','tickets','reports','workflows','audit','account']


class Parameters(StrictModel):
    product_codes: list[str] = Field(default_factory=list, max_length=3)
    product_ids: list[str] = Field(default_factory=list, max_length=3)
    query: str = Field(default='',max_length=150)
    payment_code: str | None = None
    order_code: str | None = None
    ticket_code: str | None = None
    customer_code: str | None = None
    customer_name: str | None = None
    staff_name: str | None = None
    payment_id: str | None = None
    order_id: str | None = None
    ticket_id: str | None = None
    customer_id: str | None = None
    assignee_id: str | None = None
    expected_version: int | None = None
    amount_minor: int | None = Field(default=None,ge=1,le=100000000)
    currency: Literal['INR'] = 'INR'
    reason: str = Field(default='',max_length=250)
    status: Literal['','failed','captured','pending','open','in_progress','resolved','unresolved'] = ''
    start: str | None = None
    end: str | None = None
    metrics: list[Literal['price','available_stock']] = Field(default_factory=lambda:['price','available_stock'])


class Intent(StrictModel):
    schema_version: Literal[1] = 1
    goal: Goal
    parameters: Parameters = Field(default_factory=Parameters)
    source: Literal['offline','manual'] = 'offline'
    missing: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)


class Context(StrictModel):
    route: Route = 'dashboard'
    selected_ids: list[str] = Field(default_factory=list,max_length=3)
    cache_artifact_id: str | None = None
    filters: dict[str,str | bool] = Field(default_factory=dict,max_length=5)
    selected_entity_type: Literal['','orders','payments','tickets'] = ''
    selected_entity_code: str | None = Field(default=None,max_length=20)

    @model_validator(mode='after')
    def supported_filters(self):
        if self.selected_entity_type:
            import re
            prefix={'orders':'ORD','payments':'PAY','tickets':'TKT'}[self.selected_entity_type]
            if not self.selected_entity_code or not re.fullmatch(prefix+r'-\d{3,4}',self.selected_entity_code):raise ValueError('Invalid selected entity code')
        if set(self.filters)-{'q','status','low_stock'}: raise ValueError('Unknown context filter')
        if 'q' in self.filters and (not isinstance(self.filters['q'],str) or len(self.filters['q'])>100): raise ValueError('Invalid search context')
        if 'low_stock' in self.filters and type(self.filters['low_stock']) is not bool: raise ValueError('Invalid stock context')
        if 'status' in self.filters and self.filters['status'] not in {'','failed','captured','pending','open','in_progress','resolved','unresolved','fulfilled','processing','cancelled'}: raise ValueError('Unknown status context')
        return self


class IntentInput(StrictModel):
    text: str = Field(min_length=1,max_length=2000)
    context: Context = Field(default_factory=Context)


class ClarifyInput(StrictModel):
    field: str = Field(max_length=40)
    value: str = Field(max_length=250)


class DecisionInput(StrictModel):
    decision: Literal['approve','reject']


class ExecuteInput(StrictModel):
    plan_revision: int = Field(ge=1)


class Effect(StrictModel):
    type: Literal['navigate','apply_filters','select','display_result','refresh']
    route: Route
    filters: dict[str,str | bool] = Field(default_factory=dict)
    entity_ids: list[str] = Field(default_factory=list)
    artifact_id: str | None = None


class AckInput(StrictModel):
    step_id: str
    route: Route
    artifact_id: str


class InterpreterProvider(Protocol):
    def interpret(self, text: str) -> Intent: ...
