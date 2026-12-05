from sqlalchemy import select
from app.actions.registry import REGISTRY, TARGETS, State, eligible
from app.db.models import Product, ReportArtifact
from app.intent.resolver import versions
from app.planner.search import shortest_path
from app.auth.policy import allowed

ROUTE_PERMISSION={'dashboard':'dashboard.read','orders':'orders.read','payments':'payments.read','products':'products.read','inventory':'inventory.read','customers':'customers.read','tickets':'tickets.read','reports':'reports.read','audit':'audit.read'}


def initial_state(db,actor,intent,context):
    route=context.route
    if route in ROUTE_PERMISSION and not allowed(actor.role.code,ROUTE_PERMISSION[route]): route='dashboard'
    facts=set();snapshot=versions(db,intent)
    if context.cache_artifact_id:
        artifact=db.get(ReportArtifact,context.cache_artifact_id)
        if (artifact and artifact.owner_id==actor.user.id and artifact.kind in ('products.search','products.compare')
            and set(context.selected_ids)==set(intent.parameters.product_ids)
            and set(artifact.filters.get('product_ids',[]))==set(intent.parameters.product_ids)
            and artifact.data.get('versions')==snapshot):
            from app.actions import handlers
            if artifact.checksum==handlers.checksum(artifact.data):
                handlers.authorize_artifact(db,actor,artifact)
                facts.add('products_loaded')
    if intent.goal=='compare_products' and not all(db.get(Product,i).active for i in intent.parameters.product_ids): facts.add('inactive_products')
    return State(route,frozenset(facts)),snapshot


def plan(db,actor,intent,context,**limits):
    state,snapshot=initial_state(db,actor,intent,context)
    target,route=TARGETS[intent.goal]
    def successors(s):
        for action in REGISTRY.values():
            if not eligible(action,intent,actor): continue
            if action.id=='ui.navigate':
                if s.route!=route: yield action.id,action.cost,State(route,s.facts)
            elif action.id=='ui.present':
                if target in s.facts and s.route==route: yield action.id,action.cost,State(s.route,s.facts|{'presented'})
            elif action.precondition(s) and not (action.id=='products.compare' and 'inactive_products' in s.facts):
                yield action.id,action.cost,action.transition(s)
    result=shortest_path(state,lambda s:'presented' in s.facts,successors,**limits)
    result['snapshot']=snapshot;result['starting_state']={'route':state.route,'facts':sorted(state.facts)}
    result['target_route']=route
    result['goal_predicates']=[target,'presented']
    result['explanation']=['Minimum non-negative modeled cost within grounded state/depth bounds; not measured clicks or latency.']
    if 'products_loaded' in state.facts: result['explanation'].append('Skipped product retrieval: actor-owned cache and product/inventory versions validated.')
    return result
