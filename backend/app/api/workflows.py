from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from sqlalchemy import func, select, text
from app.auth.dependencies import current_actor, database, require, require_csrf
from app.actions import handlers
from app.db.models import ApprovalRequest, AuditLog, IntentRequest, Payment, ReportArtifact, WorkflowExecution, WorkflowStep, utcnow
from app.execution import service
from app.intent.contracts import AckInput, ClarifyInput, DecisionInput, ExecuteInput, IntentInput
from app.intent.resolver import GOAL_PERMISSION
from app.intent.contracts import Intent
from app.auth.policy import allowed
from app.schemas.contracts import StrictModel
from pydantic import Field

router=APIRouter(tags=['Intent and workflow engine'])


@router.post('/intents')
def submit(body:IntentInput,request:Request,actor=Depends(require_csrf),db=Depends(database)):
    execution_id=service.create_intent(db,actor,body,request.state.correlation_id)
    return service.view(db,actor,execution_id)


@router.post('/intents/{intent_id}/clarify')
def clarify(intent_id:str,body:ClarifyInput,request:Request,actor=Depends(require_csrf),db=Depends(database)):
    try: execution_id=service.clarify(db,actor,intent_id,body,request.state.correlation_id)
    except (ValueError,TypeError): raise HTTPException(422,'Invalid clarification value')
    return service.view(db,actor,execution_id)


@router.post('/workflows/{execution_id}/execute')
def execute(execution_id:str,body:ExecuteInput,request:Request,actor=Depends(require_csrf)):
    service.execute(request.app,actor,execution_id,body.plan_revision)
    with request.app.state.sessions() as db: return service.view(db,actor,execution_id)


@router.get('/workflows/{execution_id}')
def details(execution_id:str,actor=Depends(current_actor),db=Depends(database)):
    return service.view(db,actor,execution_id)


@router.get('/workflows')
def history(page:int=Query(1,ge=1),page_size:int=Query(20,ge=1,le=100),status:str=Query('',max_length=30),start:str=Query('',max_length=10),end:str=Query('',max_length=10),actor=Depends(current_actor),db=Depends(database)):
    query=select(WorkflowExecution).where(WorkflowExecution.actor_id==actor.user.id)
    if status:
        if status not in service.TERMINAL|{'planned','running','awaiting_confirmation','clarification_required'}:raise HTTPException(422,'Unsupported workflow status')
        query=query.where(WorkflowExecution.status==status)
    if start or end:
        from app.intent.interpreter import business_dates
        from datetime import datetime
        if not start or not end:raise HTTPException(422,'Both history dates required')
        a,b=business_dates(start+' to '+end)
        if not a or not b:raise HTTPException(422,'Use ISO history date boundaries')
        query=query.where(WorkflowExecution.created_at>=datetime.fromisoformat(a),WorkflowExecution.created_at<datetime.fromisoformat(b))
    count=db.scalar(select(func.count()).select_from(query.subquery()))
    items=[]
    for r in db.scalars(query.order_by(WorkflowExecution.created_at.desc()).offset((page-1)*page_size).limit(page_size)):
        original=db.get(IntentRequest,r.intent_id) if r.intent_id else None
        visible=current_history_scope(db,actor,r)
        items.append({'id':r.id,'goal':r.intent['goal'],'objective':original.objective if original and visible else 'Restricted objective', 'actor':actor.user.name,'mode':original.source if original and original.source=='manual' else 'intent','status':r.status,'business_status':r.business_status,'ui_status':r.ui_status,'created_at':r.created_at.isoformat(),'metrics':r.metrics,'step_count':len(r.plan.get('steps',[]))})
    return {'items':items,'total':count,'page':page,'page_size':page_size}


@router.post('/workflows/{execution_id}/cancel')
def cancel(execution_id:str,request:Request,actor=Depends(require_csrf),db=Depends(database)):
    db.execute(text('BEGIN IMMEDIATE'));row=service.own(db,actor,execution_id)
    if row.status in service.TERMINAL: raise HTTPException(409,'Workflow already terminal')
    row.status='cancelled';row.error='Cancelled by actor; committed effects are retained'
    for approval in db.scalars(select(ApprovalRequest).where(ApprovalRequest.execution_id==row.id,ApprovalRequest.status.in_(['pending','approved']))): approval.status='invalidated'
    service.audit(db,actor,row,'workflow.cancel','cancelled',request.state.correlation_id);db.commit()
    return service.view(db,actor,execution_id)


@router.post('/approvals/{approval_id}/decision')
def decide(approval_id:str,body:DecisionInput,request:Request,actor=Depends(require_csrf),db=Depends(database)):
    db.execute(text('BEGIN IMMEDIATE'));actor=service.reload_actor(db,actor);approval=db.get(ApprovalRequest,approval_id)
    if not approval or approval.actor_id!=actor.user.id: raise HTTPException(404,'Approval unavailable')
    execution=service.own(db,actor,approval.execution_id);step=db.get(WorkflowStep,approval.step_id)
    if approval.status!='pending': raise HTTPException(409,'Approval already decided or consumed')
    if not allowed(actor.role.code,'payments.refund'): raise HTTPException(403,'Permission revoked')
    payment=db.get(Payment,step.args.get('parameters',{}).get('payment_id')) if step else None
    if approval.expires_at<=utcnow():
        approval.status='expired';execution.status='cancelled';service.audit(db,actor,execution,'approval.expired','expired',request.state.correlation_id,step);db.commit();raise HTTPException(409,'Approval expired')
    if not service.approval_matches(approval,actor,execution,step,payment):
        approval.status='invalidated';db.commit();raise HTTPException(409,'Approval parameters, revision or resource changed')
    approval.status='approved' if body.decision=='approve' else 'rejected';approval.decided_at=utcnow()
    execution.metrics={**execution.metrics,'human_confirmation_wait_ms':(approval.decided_at-approval.created_at).total_seconds()*1000}
    execution.status='planned' if body.decision=='approve' else 'cancelled'
    service.audit(db,actor,execution,'approval.'+body.decision,approval.status,request.state.correlation_id,step)
    db.commit();return service.view(db,actor,execution.id)


@router.post('/workflows/{execution_id}/ui-ack')
def acknowledge(execution_id:str,body:AckInput,request:Request,actor=Depends(require_csrf),db=Depends(database)):
    db.execute(text('BEGIN IMMEDIATE'));row=service.own(db,actor,execution_id);step=db.get(WorkflowStep,body.step_id)
    if not step or step.execution_id!=row.id or step.action_id!='ui.present' or step.status!='verified' or step.plan_revision!=row.plan_revision: raise HTTPException(409,'No verified presentation step')
    effect=step.output['effects'][0]
    if effect['route']!=body.route or effect['artifact_id']!=body.artifact_id or row.business_status!='verified': raise HTTPException(409,'Acknowledgment does not match the issued view')
    if row.status in {'cancelled','failed','partially_completed','denied'}: raise HTTPException(409,'Workflow cannot be acknowledged')
    if service.view(db,actor,execution_id)['status']=='denied': raise HTTPException(403,'Presentation permission revoked')
    if row.ui_status=='acknowledged': return service.view(db,actor,execution_id)
    row.ui_status='acknowledged';row.status='succeeded';service.audit(db,actor,row,'ui.ack','succeeded',request.state.correlation_id,step,{'presentation_only':True});db.commit()
    return service.view(db,actor,execution_id)


@router.get('/audit')
def audit_history(page:int=Query(1,ge=1),page_size:int=Query(20,ge=1,le=100),execution_id:str|None=None,actor=Depends(require('audit.read')),db=Depends(database)):
    query=select(AuditLog).where(AuditLog.actor_id==actor.user.id)
    if execution_id:
        service.view(db,actor,execution_id);query=query.where(AuditLog.execution_id==execution_id)
    total=db.scalar(select(func.count()).select_from(query.subquery()))
    items=[]
    for r in db.scalars(query.order_by(AuditLog.created_at.desc()).offset((page-1)*page_size).limit(page_size)):
        visible=not r.execution_id or current_history_scope(db,actor,db.get(WorkflowExecution,r.execution_id))
        items.append({'id':r.id,'actor':actor.user.name,'execution_id':r.execution_id,'step_id':r.step_id,'action':r.action,'outcome':r.outcome,'correlation_id':r.correlation_id,'created_at':r.created_at.isoformat(),'evidence':r.evidence if visible else None,'reason':r.detail if visible else 'Current scope does not permit event details'})
    return {'items':items,'total':total}


def current_history_scope(db,actor,execution):
    if not execution or execution.actor_id!=actor.user.id:return False
    intent=Intent.model_validate(execution.intent)
    if intent.goal not in GOAL_PERMISSION:return True
    if not allowed(actor.role.code,GOAL_PERMISSION[intent.goal]):return False
    try:handlers.resource_scope(db,actor,intent.parameters)
    except HTTPException:return False
    return True


def artifact_access(db,actor,artifact_id):
    row=db.get(ReportArtifact,artifact_id)
    if not row or row.owner_id!=actor.user.id: raise HTTPException(404,'Artifact unavailable')
    execution=service.own(db,actor,row.execution_id);intent=Intent.model_validate(execution.intent)
    if not allowed(actor.role.code,GOAL_PERMISSION[intent.goal]): raise HTTPException(403,'Artifact permission revoked')
    handlers.resource_scope(db,actor,intent.parameters)
    handlers.authorize_artifact(db,actor,row)
    if row.checksum!=handlers.checksum(row.data): raise HTTPException(409,'Artifact checksum disagreement')
    return row


@router.get('/reports/{artifact_id}')
def report(artifact_id:str,actor=Depends(current_actor),db=Depends(database)):
    row=artifact_access(db,actor,artifact_id)
    return {'id':row.id,'kind':row.kind,'data':row.data,'checksum':row.checksum}


@router.get('/reports/{artifact_id}/download')
def download(artifact_id:str,actor=Depends(current_actor),db=Depends(database)):
    row=artifact_access(db,actor,artifact_id)
    if not row.csv_content or not allowed(actor.role.code,'reports.export'): raise HTTPException(403,'Export not available')
    if row.csv_content!=handlers.safe_csv(row.data): raise HTTPException(409,'CSV content verification failed')
    return Response(row.csv_content,media_type='text/csv',headers={'Content-Disposition':f'attachment; filename="webintentos-{row.id}.csv"'})


class DispatchInput(StrictModel):
    workflow_id: str
    step_id: str
    idempotency_key: str = Field(min_length=8,max_length=120)


@router.post('/actions/{action_id}')
def manual_dispatch(action_id:str,body:DispatchInput,request:Request,actor=Depends(require_csrf),db=Depends(database)):
    from app.actions.registry import REGISTRY
    if action_id not in REGISTRY: raise HTTPException(422,'Unregistered action')
    row=service.own(db,actor,body.workflow_id);step=db.get(WorkflowStep,body.step_id)
    if not step or step.execution_id!=row.id or step.action_id!=action_id: raise HTTPException(409,'Action does not match authorized plan')
    db.rollback()
    return service.dispatch(request.app,actor,body.workflow_id,body.step_id,body.idempotency_key)
