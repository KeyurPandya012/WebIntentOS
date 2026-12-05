from dataclasses import dataclass, replace
from typing import Callable
from pydantic import Field
from app.schemas.contracts import StrictModel
from app.intent.contracts import Parameters, Route
from app.auth.policy import allowed


class ActionInput(StrictModel):
    parameters: Parameters
    route: Route


class ActionOutput(StrictModel):
    artifact_id: str | None = None
    evidence: dict = Field(default_factory=dict)
    effects: list[dict] = Field(default_factory=list)


@dataclass(frozen=True)
class State:
    route: str
    facts: frozenset[str] = frozenset()


@dataclass(frozen=True)
class Action:
    id: str
    permissions: tuple[str,...]
    cost: int
    requires: frozenset[str]
    provides: str
    goals: frozenset[str]
    handler: str
    write: bool = False
    approval: bool = False
    version: int = 1
    input_schema: type = ActionInput
    output_schema: type = ActionOutput
    timeout_seconds: int = 5
    retry_class: str = 'safe_read'
    reversibility: str = 'read_only'

    @property
    def sensitivity(self): return 'sensitive' if self.approval else ('write' if self.write else 'read')

    @property
    def idempotency(self): return 'persistent' if self.write else 'step_artifact'

    @property
    def artifact_schema(self):
        from app.actions.artifacts import SCHEMAS
        return SCHEMAS.get(self.id)

    def precondition(self,state): return self.requires<=state.facts

    def transition(self,state): return replace(state,facts=state.facts|{self.provides})

    def postcondition(self,observed,expected): return observed==expected


REGISTRY={}


def register(action):
    if type(action.cost) is not int or action.cost<0 or action.id in REGISTRY: raise ValueError('Duplicate action or invalid cost')
    REGISTRY[action.id]=action


def add(id,permissions,cost,requires,provides,goals,**kwargs):
    register(Action(id,tuple(permissions),cost,frozenset(requires),provides,frozenset(goals),id,**kwargs))


add('payments.search',['payments.read'],2,[],'payments_loaded',['search_payments','investigate_payment','simulate_refund'])
add('payments.explain',['payments.read'],1,['payments_loaded'],'payment_explained',['investigate_payment'])
add('products.search',['products.read','inventory.read'],2,[],'products_loaded',['compare_products'])
add('products.compare',['products.read','inventory.read'],1,['products_loaded'],'products_compared',['compare_products'])
add('inventory.low_stock',['inventory.read','products.read'],2,[],'stock_loaded',['low_stock'])
add('reports.aggregate',['reports.read'],3,[],'report_loaded',['monthly_report','export_report'])
add('reports.export',['reports.read','reports.export'],2,['report_loaded'],'report_exported',['export_report'])
add('customers.search',['customers.read'],2,[],'customers_loaded',['search_customers'])
add('tickets.search',['tickets.read'],2,[],'tickets_loaded',['search_tickets','assign_ticket'])
add('tickets.assign',['tickets.assign'],3,['tickets_loaded'],'ticket_assigned',['assign_ticket'],write=True,retry_class='reconcile_write',reversibility='compensatable')
add('payments.refund_simulate',['payments.refund'],5,['payments_loaded'],'refund_simulated',['simulate_refund'],write=True,approval=True,retry_class='reconcile_write',reversibility='irreversible')
add('ui.navigate',[],1,[],'route_changed',[])
add('ui.present',[],1,[],'presented',[])

TARGETS={'investigate_payment':('payment_explained','payments'),'search_payments':('payments_loaded','payments'),'compare_products':('products_compared','products'),'low_stock':('stock_loaded','inventory'),'monthly_report':('report_loaded','reports'),'export_report':('report_exported','reports'),'search_customers':('customers_loaded','customers'),'search_tickets':('tickets_loaded','tickets'),'assign_ticket':('ticket_assigned','tickets'),'simulate_refund':('refund_simulated','payments')}


def eligible(action,intent,actor):
    return all(allowed(actor.role.code,p) for p in action.permissions) and (not action.goals or intent.goal in action.goals)
