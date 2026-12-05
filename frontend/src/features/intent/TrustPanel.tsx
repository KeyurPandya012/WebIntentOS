import type { Workflow } from './Engine';

type Check={name:string;status:string;detail:string};
export default function TrustPanel({workflow}:{workflow:Workflow}){
 const approvals=workflow.approvals||[];const goal=workflow.intent?.goal;
 const steps=workflow.steps.filter(s=>s.revision===workflow.plan_revision);
 const persisted=steps.filter(s=>s.evidence.transaction==='committed');
 const writes=persisted.filter(s=>s.sensitivity==='write'||s.sensitivity==='sensitive');
 const denied=workflow.status==='denied';
 const observed=(key:string,value:unknown)=>persisted.some(s=>s.evidence[key]===value);
 const checks:Check[]=[
  {name:'Authentication',status:persisted.some(s=>typeof s.evidence.authenticated_actor==='string')?'Verified':'Evidence unavailable',detail:'Recorded actor authentication at committed action dispatch.'},
  {name:'Permissions',status:denied?'Denied':observed('permission_decision','allowed')?'Verified':'Pending',detail:denied?'The operation was denied for the current actor.':'Per-action policy decisions are recorded at dispatch.'},
  {name:'Input validation',status:observed('input_validated',true)?'Verified':'Evidence unavailable',detail:'Registered action schema and immutable plan arguments.'},
  {name:'Confirmation',status:goal!=='simulate_refund'?'Not applicable':approvals.some(a=>a.status==='consumed')?'Verified':approvals.some(a=>['rejected','expired','invalidated'].includes(a.status))?'Denied':'Pending',detail:'Exact self-confirmation; no independent manager approval.'},
  {name:'Idempotency',status:writes.length?writes.every(s=>s.evidence.idempotency_key_persisted===true)?'Verified':'Evidence unavailable':['simulate_refund','assign_ticket'].includes(goal)?'Pending':'Not applicable',detail:'Persisted key evidence for committed protected writes.'},
  {name:'Transaction',status:persisted.length?'Verified':'Evidence unavailable',detail:`${persisted.length} action commits recorded; subsequent failures do not undo durable effects.`},
  {name:'Business verification',status:workflow.business_status==='verified'?'Verified':steps.some(s=>s.evidence.fresh_read_verified===false)||workflow.error?.includes('verification_disagreement')?'Failed':'Pending',detail:'Database verification is separate from browser acknowledgment.'},
  {name:'UI presentation',status:workflow.ui_status==='acknowledged'?'Verified':workflow.ui_status==='failed'?'Failed':'Pending',detail:'Client observation of the issued route, filters, selection and artifact.'},
  {name:'Retry / recovery',status:steps.some(s=>s.evidence.reconciled===true)?'Verified':workflow.metrics.retry_count?workflow.business_status==='verified'?'Verified':'Failed':'Not applicable',detail:`${workflow.metrics.retry_count||0} retries; ${workflow.metrics.replans||0} replans. Failed attempts remain inspectable.`},
  {name:'Audit history',status:observed('transaction','committed')?'Verified':'Evidence unavailable',detail:'Action and committed audit share one transaction. Owner-only database history.'},
 ];
 return <section className="trust-panel" aria-label="Trust and Reliability"><h3>Trust and Reliability</h3><p>Evidence for this execution. No security score or certification.</p><dl>{checks.map(check=><div key={check.name}><dt>{check.name}</dt><dd><span className={`status status-${check.status.toLowerCase().replaceAll(' ','-')}`}>{check.status}</span><small>{check.detail}</small></dd></div>)}</dl>{workflow.error&&<p className="error">{workflow.error}</p>}</section>;
}
