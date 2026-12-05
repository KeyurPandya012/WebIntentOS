import secrets
import time
from datetime import timedelta
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import select, text
from pydantic import ValidationError

from app.actions import handlers
from app.actions.registry import ActionOutput, REGISTRY, TARGETS, eligible
from app.auth.dependencies import Actor
from app.auth.policy import allowed
from app.db.models import ApprovalRequest, AuditLog, IdempotencyRecord, IntentRequest, Payment, ReportArtifact, Role, Session, StepAttempt, SupportTicket, User, WorkflowExecution, WorkflowStep, utcnow
from app.intent.contracts import Context, Effect, Intent, Parameters
from app.intent.interpreter import OfflineInterpreter, business_dates
from app.intent.resolver import resolve, versions
from app.planner.state import plan

TERMINAL={'succeeded','failed','partially_completed','cancelled','denied'}


def audit(db,actor,execution,action,outcome,correlation,step=None,evidence=None):
    db.add(AuditLog(actor_id=actor.user.id,execution_id=execution.id if execution else None,step_id=step.id if step else None,
                    action=action,outcome=outcome,correlation_id=correlation,detail='',evidence=evidence))
    db.flush()  # Failure here must roll back a protected domain write.


def reload_actor(db,actor):
    user=db.get(User,actor.user.id,populate_existing=True);session=db.get(Session,actor.session.id,populate_existing=True)
    if not user or not user.active or not session or session.revoked_at or session.expires_at<=utcnow(): raise HTTPException(401,'Session no longer authorized')
    role=db.get(Role,user.role_id,populate_existing=True)
    return Actor(user,role,session,actor.csrf)


def own(db,actor,execution_id):
    row=db.get(WorkflowExecution,execution_id)
    if not row or row.actor_id!=actor.user.id: raise HTTPException(404,'Workflow unavailable')
    return row


def has_committed_write(db,execution_id):
    return bool(db.scalar(select(IdempotencyRecord.id).join(WorkflowStep,IdempotencyRecord.step_id==WorkflowStep.id).where(WorkflowStep.execution_id==execution_id).limit(1)))


def install_plan(db,actor,execution,intent,context):
    result=plan(db,actor,intent,context)
    execution.intent=intent.model_dump();execution.snapshot=result['snapshot'];execution.plan=result
    execution.metrics={**execution.metrics,'planner_ms':result['duration_ms'],'expanded_states':result['expanded_states'],'path_length':len(result['steps']),'modeled_cost':result.get('cost',0)}
    if result['status']!='ready':
        execution.status='failed';execution.error=result['status'];return
    for ordinal,action_id in enumerate(result['steps']):
        action=REGISTRY[action_id]
        db.add(WorkflowStep(execution_id=execution.id,plan_revision=execution.plan_revision,ordinal=ordinal,action_id=action_id,cost=action.cost,
                            args={'parameters':intent.parameters.model_dump(),'route':result['target_route']}))
    execution.status='planned';execution.error=None


def create_intent(db,actor,body,correlation,structured=None):
    start=time.perf_counter()
    try: intent=Intent.model_validate((structured or OfflineInterpreter().interpret(redact(body.text))).model_dump())
    except ValidationError: raise HTTPException(422,'Invalid structured intent parameters')
    parse_ms=(time.perf_counter()-start)*1000
    request=IntentRequest(actor_id=actor.user.id,objective=redact(body.text),resolved=intent.model_dump(),source=intent.source,status='planned',clarification={})
    db.add(request);db.flush()
    execution=WorkflowExecution(actor_id=actor.user.id,intent_id=request.id,intent=intent.model_dump(),context=body.context.model_dump(),status='planned',correlation_id=correlation,metrics={'interpretation_ms':parse_ms})
    db.add(execution);db.flush();resolution_start=time.perf_counter()
    try:
        requested_version=intent.parameters.expected_version
        clarification=resolve(db,actor,intent,body.context)
        if structured and requested_version is not None and requested_version!=intent.parameters.expected_version: raise HTTPException(409,'Resource changed; refresh before preparing the operation')
        execution.metrics={**execution.metrics,'resolution_ms':(time.perf_counter()-resolution_start)*1000}
        if clarification:
            request.clarification=clarification;request.status=execution.status='clarification_required';execution.error=clarification['message']
        else: install_plan(db,actor,execution,intent,body.context)
    except HTTPException as exc:
        execution.status='denied' if exc.status_code==403 else 'failed';execution.error=str(exc.detail);request.status=execution.status
    execution.metrics={**execution.metrics,'resolution_and_planning_ms':(time.perf_counter()-resolution_start)*1000}
    request.resolved=intent.model_dump();execution.intent=intent.model_dump()
    audit(db,actor,execution,'intent.plan',execution.status,correlation,evidence={'source':intent.source})
    db.commit();return execution.id


def redact(text):
    import re
    text=re.sub(r'(?i)(?:password|token|secret|api[_ -]?key)\s*[:=]\s*\S+','[redacted]',text)
    return re.sub(r'[\w.+-]+@(?!(?:webintent|business)\.example\b)[\w.-]+','[redacted-email]',text)


def clarify(db,actor,intent_id,body,correlation):
    request=db.get(IntentRequest,intent_id)
    if not request or request.actor_id!=actor.user.id: raise HTTPException(404,'Intent unavailable')
    execution=db.scalar(select(WorkflowExecution).where(WorkflowExecution.intent_id==intent_id))
    if execution.status!='clarification_required' or body.field!=request.clarification.get('field'): raise HTTPException(409,'Clarification is no longer current')
    candidates=request.clarification.get('candidates',[])
    if candidates and body.value not in {c['value'] for c in candidates}: raise HTTPException(403,'Candidate unavailable')
    intent=Intent.model_validate(request.resolved);p=intent.parameters
    if body.field=='period':
        p.start,p.end=business_dates(body.value.lower())
        if not p.start: raise HTTPException(422,'Provide a supported month or explicit date interval')
    elif body.field=='product_codes': p.product_codes=[s.strip().upper() for s in body.value.split(',')]
    elif body.field=='amount_minor': p.amount_minor=int(body.value)
    elif body.field in {'reason','payment_code','customer_code','staff_name','ticket_code'}: setattr(p,body.field,body.value.upper() if body.field.endswith('_code') else body.value)
    else: raise HTTPException(422,'Submit a new supported objective')
    intent.parameters=Parameters.model_validate(p.model_dump());intent.missing=[m for m in intent.missing if m!=body.field]
    question=resolve(db,actor,intent)
    request.resolved=intent.model_dump();execution.intent=intent.model_dump()
    if question: request.clarification=question;execution.error=question['message']
    else:
        execution.plan_revision+=1;request.clarification={};request.status='planned';install_plan(db,actor,execution,intent,Context.model_validate(execution.context))
    audit(db,actor,execution,'intent.clarify',execution.status,correlation,evidence={'field':body.field})
    db.commit();return execution.id


def view(db,actor,execution_id):
    execution=own(db,actor,execution_id)
    request=db.get(IntentRequest,execution.intent_id) if execution.intent_id else None
    steps=list(db.scalars(select(WorkflowStep).where(WorkflowStep.execution_id==execution.id).order_by(WorkflowStep.plan_revision,WorkflowStep.ordinal)))
    approvals=list(db.scalars(select(ApprovalRequest).where(ApprovalRequest.execution_id==execution.id)))
    artifacts=list(db.scalars(select(ReportArtifact).where(ReportArtifact.execution_id==execution.id).order_by(ReportArtifact.created_at)))
    # Ownership alone does not retain data access after a role/scope change.
    intent=Intent.model_validate(execution.intent)
    if intent.goal in TARGETS:
        from app.intent.resolver import GOAL_PERMISSION
        if not allowed(actor.role.code,GOAL_PERMISSION[intent.goal]):
            return {'id':execution.id,'status':'denied','error':'Current permission no longer permits this history','steps':[],'artifacts':[],'approvals':[],'metrics':{},'intent_id':execution.intent_id,'plan_revision':execution.plan_revision,'intent':{'goal':intent.goal},'plan':{},'business_status':execution.business_status,'ui_status':execution.ui_status}
        handlers.resource_scope(db,actor,intent.parameters)
        for artifact in artifacts:
            handlers.authorize_artifact(db,actor,artifact)
            if artifact.checksum!=handlers.checksum(artifact.data): raise HTTPException(409,'Artifact checksum disagreement')
    return {'id':execution.id,'intent_id':execution.intent_id,'objective':request.objective if request else '', 'actor':actor.user.name,'interaction_mode':'manual' if request and request.source=='manual' else 'intent', 'intent':execution.intent,'status':execution.status,'business_status':execution.business_status,'ui_status':execution.ui_status,
            'plan_revision':execution.plan_revision,'plan':execution.plan,'metrics':execution.metrics,'error':execution.error,'clarification':request.clarification if request else {},
            'steps':[{'id':s.id,'action_id':s.action_id,'action_version':s.action_version,'revision':s.plan_revision,'cost':s.cost,'status':s.status,'duration_ms':s.duration_ms,'evidence':s.evidence,'output':s.output,'args':s.args,'permissions':list(REGISTRY[s.action_id].permissions),'preconditions':sorted(REGISTRY[s.action_id].requires),'modeled_effect':REGISTRY[s.action_id].provides,'sensitivity':REGISTRY[s.action_id].sensitivity,
                      'attempts':[{'number':a.number,'outcome':a.outcome,'error':a.error_code} for a in db.scalars(select(StepAttempt).where(StepAttempt.step_id==s.id).order_by(StepAttempt.number))]} for s in steps],
            'approvals':[{'id':a.id,'status':a.status,'parameters':a.parameters,'expires_at':a.expires_at.isoformat(),'resource_version':a.resource_version,'self_confirmation':True} for a in approvals],
            'artifacts':[{'id':a.id,'kind':a.kind,'data':a.data,'checksum':a.checksum,'download':a.csv_content is not None} for a in artifacts]}


def latest_artifact(db,execution):
    return db.scalar(select(ReportArtifact).where(ReportArtifact.execution_id==execution.id).order_by(ReportArtifact.created_at.desc()))


def approval_digest(execution,step):
    return handlers.checksum({'actor':execution.actor_id,'execution':execution.id,'revision':execution.plan_revision,'action':step.action_id,'action_version':step.action_version,'parameters':step.args})


def approval_matches(approval,actor,execution,step,resource):
    """The persisted display and the dispatched operation must describe one effect."""
    return bool(step and resource and step.execution_id==execution.id and
        approval.actor_id==actor.user.id==execution.actor_id and
        approval.execution_id==execution.id and approval.step_id==step.id and
        approval.plan_revision==execution.plan_revision==step.plan_revision and
        approval.action_id==step.action_id and approval.action_version==step.action_version==REGISTRY[step.action_id].version and
        approval.digest==approval_digest(execution,step) and
        approval.parameters==step.args.get('parameters')==execution.intent.get('parameters') and
        approval.resource_id==resource.id and approval.resource_version==resource.version and
        bool(approval.nonce))


def dispatch(app,actor,execution_id,step_id,key=None):
    """The only handler entry point. BEGIN IMMEDIATE serializes SQLite write decisions."""
    start=time.perf_counter()
    with app.state.sessions() as db:
        db.execute(text('BEGIN IMMEDIATE'))
        actor=reload_actor(db,actor);execution=own(db,actor,execution_id);step=db.get(WorkflowStep,step_id)
        if not step or step.execution_id!=execution.id or step.plan_revision!=execution.plan_revision: raise HTTPException(409,'Step is not in the current plan')
        action=REGISTRY.get(step.action_id)
        if not action: raise HTTPException(422,'Unknown action')
        args=action.input_schema.model_validate(step.args);intent=Intent.model_validate(execution.intent)
        from app.intent.resolver import GOAL_PERMISSION
        if intent.goal not in GOAL_PERMISSION or not allowed(actor.role.code,GOAL_PERMISSION[intent.goal]): raise HTTPException(403,'Workflow permission revoked at execution')
        if args.parameters.model_dump()!=intent.parameters.model_dump(): raise HTTPException(409,'Plan arguments changed')
        if not eligible(action,intent,actor): raise HTTPException(403,'Permission denied at execution')
        handlers.resource_scope(db,actor,intent.parameters)
        request_digest=handlers.checksum({'action':action.id,'args':step.args})
        key=key or f'{execution.id}:{step.id}'
        existing=db.scalar(select(IdempotencyRecord).where(IdempotencyRecord.actor_id==actor.user.id,IdempotencyRecord.key==key))
        if existing:
            if existing.step_id!=step.id or existing.action_id!=action.id or existing.digest!=request_digest: raise HTTPException(409,'Idempotency payload conflict')
        if existing or step.status=='verified':
            output=existing.result if existing else step.output
            if action.id not in ('ui.navigate','ui.present') and not step.evidence.get('fresh_read_verified'):
                artifact=db.get(ReportArtifact,output['artifact_id'])
                if not artifact or artifact.checksum!=handlers.checksum(artifact.data) or not handlers.verify_business(action,db,actor,intent,artifact.data): raise HTTPException(422,'verification_disagreement_during_reconciliation')
                step.evidence={**step.evidence,'fresh_read_verified':True,'reconciled':True}
            if action.write and not existing:
                db.add(IdempotencyRecord(actor_id=actor.user.id,key=key,action_id=action.id,digest=request_digest,step_id=step.id,result=output))
            db.commit();return output
        if execution.status in TERMINAL: raise HTTPException(409,'Execution is terminal')
        earlier=list(db.scalars(select(WorkflowStep).where(WorkflowStep.execution_id==execution.id,WorkflowStep.plan_revision==execution.plan_revision,WorkflowStep.ordinal<step.ordinal)))
        if any(s.status!='verified' for s in earlier): raise HTTPException(409,'Earlier steps have not been verified')
        facts=set(execution.plan.get('starting_state',{}).get('facts',[]))
        for previous in earlier: facts.add(REGISTRY[previous.action_id].provides)
        if not action.requires<=facts: raise HTTPException(409,'Action preconditions are not satisfied')
        if action.id=='ui.present' and TARGETS[intent.goal][0] not in facts: raise HTTPException(409,'Objective predicates are not yet verified')
        if step.action_version!=action.version: raise HTTPException(409,'Action version changed')
        if action.write:
            resource=db.get(Payment,intent.parameters.payment_id) if action.id=='payments.refund_simulate' else db.get(SupportTicket,intent.parameters.ticket_id)
            if resource.version!=intent.parameters.expected_version: raise HTTPException(409,'stale_resource')
        elif action.id in ('products.search','products.compare') and versions(db,intent)!=execution.snapshot: raise HTTPException(409,'stale_resource')
        if action.approval:
            approval=db.scalar(select(ApprovalRequest).where(ApprovalRequest.step_id==step.id))
            if not approval:
                approval=ApprovalRequest(actor_id=actor.user.id,execution_id=execution.id,step_id=step.id,plan_revision=execution.plan_revision,
                    action_id=action.id,action_version=action.version,digest=approval_digest(execution,step),resource_id=resource.id,resource_version=resource.version,
                    parameters=args.parameters.model_dump(),expires_at=utcnow()+timedelta(seconds=app.state.settings.approval_ttl_seconds),status='pending',nonce=secrets.token_hex(24))
                db.add(approval)
            if approval.expires_at<=utcnow():
                approval.status='expired';execution.status='cancelled';execution.error='Approval expired';audit(db,actor,execution,action.id,'approval_expired',execution.correlation_id,step);db.commit();return {'awaiting_confirmation':False}
            if approval.status!='approved':
                if approval.status!='pending': raise HTTPException(409,'Approval is not usable')
                execution.status='awaiting_confirmation';step.status='awaiting_confirmation';audit(db,actor,execution,action.id,'awaiting_confirmation',execution.correlation_id,step);db.commit();return {'awaiting_confirmation':True}
            if not approval_matches(approval,actor,execution,step,resource): raise HTTPException(409,'Approval binding changed')
            approval.status='consumed'
        step.status='running';execution.status='running'
        attempt_number=1+len(list(db.scalars(select(StepAttempt).where(StepAttempt.step_id==step.id))))
        # Fault hooks are callable only from test code; no request can select them.
        fault=getattr(app.state,'workflow_fault',None)
        if app.state.settings.app_env=='test' and fault: fault(action.id,attempt_number)
        if action.id in ('ui.navigate','ui.present'):
            route=TARGETS[intent.goal][1];artifact=latest_artifact(db,execution)
            from app.planner.state import ROUTE_PERMISSION
            if route in ROUTE_PERMISSION and not allowed(actor.role.code,ROUTE_PERMISSION[route]): raise HTTPException(403,'Destination route is unauthorized')
            if action.id=='ui.present' and not artifact: raise HTTPException(409,'Verified result artifact required')
            filters={}
            p=intent.parameters
            if intent.goal=='low_stock': filters={'low_stock':True}
            if intent.goal in ('search_payments','investigate_payment'): filters={'q':p.payment_code or p.order_code or '',**({'status':p.status} if p.status in ('failed','captured','pending') else {})}
            if intent.goal=='search_tickets': filters={'q':p.customer_code or p.ticket_code or ''}
            if intent.goal=='assign_ticket':filters={'q':p.ticket_code or ''}
            if intent.goal=='simulate_refund':filters={'q':p.payment_code or ''}
            selected=p.product_ids or ([p.ticket_id] if p.ticket_id else [p.payment_id] if p.payment_id else [])
            effects=[Effect(type='navigate' if action.id=='ui.navigate' else 'display_result',route=route,filters=filters,entity_ids=selected,artifact_id=artifact.id if artifact else None).model_dump()]
            output={'artifact_id':artifact.id if artifact else None,'evidence':{'projection_issued':True},'effects':effects}
        else:
            data=handlers.execute_business(action,db,actor,intent,execution,step);db.flush()
            data=action.artifact_schema.model_validate(data).model_dump()
            if not handlers.verify_business(action,db,actor,intent,data): raise HTTPException(422,'verification_disagreement')
            artifact=ReportArtifact(owner_id=actor.user.id,execution_id=execution.id,step_id=step.id,kind=action.id,filters=intent.parameters.model_dump(),data=data,checksum=handlers.checksum(data),csv_content=handlers.safe_csv(data) if action.id=='reports.export' else None)
            db.add(artifact);db.flush();execution.result_id=artifact.id
            output={'artifact_id':artifact.id,'evidence':{'persisted_postcondition':True,'checksum':artifact.checksum},'effects':[]}
        output=ActionOutput.model_validate(output).model_dump()
        if time.perf_counter()-start>action.timeout_seconds: raise HTTPException(504,'Action exceeded cooperative deadline')
        step.output=output;step.evidence={**output['evidence'],'authenticated_actor':actor.user.id,'permission_decision':'allowed','input_validated':True,'transaction':'committed','idempotency_key_persisted':action.write,'confirmation':'consumed' if action.approval else 'not_applicable'};step.status='verified';step.duration_ms=(time.perf_counter()-start)*1000
        db.add(StepAttempt(step_id=step.id,number=attempt_number,outcome='verified',duration_ms=step.duration_ms))
        if action.write: db.add(IdempotencyRecord(actor_id=actor.user.id,key=key,action_id=action.id,digest=request_digest,step_id=step.id,result=output))
        audit(db,actor,execution,action.id,'committed',execution.correlation_id,step,{**step.evidence,'resource_id':intent.parameters.payment_id or intent.parameters.ticket_id,'state_change':data if action.write else None})
        db.commit()
    after_commit=getattr(app.state,'after_commit_fault',None)
    if app.state.settings.app_env=='test' and after_commit: after_commit(action.id)
    # Fresh connection/session verification is additional to transactional invariant checks.
    if action.id not in ('ui.navigate','ui.present'):
        with app.state.sessions() as check:
            check.execute(text('BEGIN IMMEDIATE'))
            fresh_actor=reload_actor(check,actor);artifact=check.get(ReportArtifact,output['artifact_id']);verify_start=time.perf_counter()
            valid=bool(artifact and artifact.checksum==handlers.checksum(artifact.data) and handlers.verify_business(action,check,fresh_actor,intent,artifact.data))
            checked=check.get(WorkflowStep,step_id);checked.evidence={**checked.evidence,'fresh_read_verified':valid,'verification_ms':(time.perf_counter()-verify_start)*1000}
            if not valid:
                checked.status='failed';row=check.get(WorkflowExecution,execution_id);row.status='partially_completed';row.error='verification_disagreement'
            check.commit()
            if not valid: raise HTTPException(422,'verification_disagreement_after_commit')
    return output


def execute(app,actor,execution_id,revision):
    start=time.perf_counter()
    with app.state.sessions() as db:
        row=own(db,actor,execution_id)
        if row.plan_revision!=revision: raise HTTPException(409,'Plan revision changed')
        if row.status in TERMINAL or row.status=='clarification_required': return
        ids=list(db.scalars(select(WorkflowStep.id).where(WorkflowStep.execution_id==execution_id,WorkflowStep.plan_revision==revision).order_by(WorkflowStep.ordinal)))
    for step_id in ids:
        for retry in range(3):
            attempt_start=time.perf_counter()
            try:
                result=dispatch(app,actor,execution_id,step_id)
                if 'awaiting_confirmation' in result: return
                break
            except (HTTPException,OSError,ValidationError) as exc:
                code=str(exc.detail) if isinstance(exc,HTTPException) else ('invalid_action_output' if isinstance(exc,ValidationError) else 'transient_read')
                with app.state.sessions.begin() as db:
                    db.execute(text('BEGIN IMMEDIATE'))
                    row=own(db,actor,execution_id);step=db.get(WorkflowStep,step_id)
                    attempt=1+len(list(db.scalars(select(StepAttempt).where(StepAttempt.step_id==step.id))))
                    db.add(StepAttempt(step_id=step.id,number=attempt,outcome='failed',error_code=code[:60],duration_ms=(time.perf_counter()-attempt_start)*1000))
                    audit(db,actor,row,step.action_id,'failed',row.correlation_id,step,{'error':code})
                    action=REGISTRY[step.action_id]
                    if code=='stale_resource' and row.metrics.get('replans',0)<2:
                        intent=Intent.model_validate(row.intent);resolve(db,actor,intent)
                        for approval in db.scalars(select(ApprovalRequest).where(ApprovalRequest.execution_id==row.id,ApprovalRequest.status.in_(['pending','approved']))): approval.status='invalidated'
                        row.plan_revision+=1;row.metrics={**row.metrics,'replans':row.metrics.get('replans',0)+1};install_plan(db,actor,row,intent,Context.model_validate(row.context));return
                    committed=step.status=='verified' and db.scalar(select(IdempotencyRecord.id).where(IdempotencyRecord.step_id==step.id))
                    if isinstance(exc,OSError) and (action.retry_class=='safe_read' or committed) and retry<2:
                        row.metrics={**row.metrics,'retry_count':row.metrics.get('retry_count',0)+1}
                    else:
                        step.status='failed';row.status=('partially_completed' if has_committed_write(db,execution_id) else 'denied') if isinstance(exc,HTTPException) and exc.status_code in (401,403) else ('partially_completed' if row.result_id else 'failed');row.error=code
                        return
                time.sleep([.1,.3][retry])
    with app.state.sessions.begin() as db:
        db.execute(text('BEGIN IMMEDIATE'))
        row=own(db,actor,execution_id)
        if row.status not in TERMINAL:
            row.business_status='verified';row.ui_status='pending';row.status='running';row.metrics={**row.metrics,'execution_ms':(time.perf_counter()-start)*1000}
