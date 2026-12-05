import { useEffect,useState,type FormEvent } from 'react';
import { api,money } from '../../api/client';
import Dialog from '../../components/Dialog';
import Status from '../../components/Status';

export function manual(goal:string,parameters:Record<string,unknown>,execute=true){window.dispatchEvent(new CustomEvent('manual-workflow',{detail:{goal,parameters,execute}}));}
type DetailData=Record<string,unknown>;
function label(key:string){return key.replace(/_minor$/,'').replaceAll('_',' ');}
export function Values({data}:{data:Record<string,unknown>}){return <dl className="result-details">{Object.entries(data).filter(([k,v])=>!['id','can_assign','can_refund'].includes(k)&&!k.endsWith('_id')&&v!==null&&typeof v!=='object').map(([k,v])=><div key={k}><dt>{label(k)}</dt><dd>{k.endsWith('_minor')?money(Number(v)):String(v)}</dd></div>)}</dl>;}
function SmallTable({rows}:{rows:Record<string,unknown>[]}){if(!rows.length)return <p className="empty compact-empty">No related records in your authorized scope.</p>;const columns=Object.keys(rows[0]).filter(k=>k!=='id'&&!k.endsWith('_id'));return <div className="table-scroll"><table><thead><tr>{columns.map(k=><th key={k}>{label(k)}</th>)}</tr></thead><tbody>{rows.map((row,i)=><tr key={i}>{columns.map(k=><td key={k}>{k==='status'?<Status value={String(row[k])}/>:k.endsWith('_minor')?money(Number(row[k])):String(row[k]??'—')}</td>)}</tr>)}</tbody></table></div>;}

export default function Detail({kind,id,onClose}:{kind:string;id:string;onClose:()=>void}){
 const [data,setData]=useState<DetailData>();const [error,setError]=useState('');const [form,setForm]=useState<'refund'|'assign'>();const [amount,setAmount]=useState('');const [reason,setReason]=useState('');const [assignee,setAssignee]=useState('');const [agents,setAgents]=useState<{name:string;email:string}[]>([]);
 useEffect(()=>{api<DetailData>(`/${kind}/${id}`).then(setData).catch(e=>setError(e.message));},[kind,id]);
 useEffect(()=>{if(form==='assign')api<{items:{name:string;email:string}[]}>('/eligible-agents').then(r=>setAgents(r.items)).catch(e=>setError(e.message));},[form]);
 function submit(e:FormEvent){e.preventDefault();if(!data)return;
  if(form==='refund'){
   if(!/^\d+(?:\.\d{1,2})?$/.test(amount)||Number(amount)<=0){setError('Enter a positive INR amount with at most two decimal places.');return;}
   const minor=Math.round(Number(amount)*100);if(minor>Number(data.remaining_minor)){setError('Amount exceeds the remaining refundable balance.');return;}
   manual('simulate_refund',{payment_code:data.code,amount_minor:minor,currency:'INR',reason,expected_version:data.version});
  }else manual('assign_ticket',{ticket_code:data.code,staff_name:assignee,expected_version:data.version});onClose();
 }
 return <Dialog title={data?`${kind==='tickets'?'Ticket':kind.slice(0,-1)} ${data.code||data.sku||''}`:'Record details'} onClose={onClose}>{error&&<p role="alert" className="error">{error}</p>}{!data&&!error&&<p role="status">Loading authorized details…</p>}{data&&<><Values data={data}/>{data.failure_code&&<div className="record-notice"><strong>Recorded failure reason</strong><p>{String(data.failure_code).replaceAll('_',' ')}. This is the recorded processor code; no bank diagnosis is inferred.</p></div>}
 {Object.entries(data).filter(([,v])=>v&&typeof v==='object').map(([key,value])=><section className="detail-group" key={key}><h3>{label(key)}</h3>{Array.isArray(value)?<SmallTable rows={value as Record<string,unknown>[]}/>:<Values data={value as Record<string,unknown>}/>}</section>)}
 {!form&&<div className="engine-actions">{kind==='payments'&&data.status==='failed'&&<button className="primary" data-collect="manual-investigate" onClick={()=>{manual('investigate_payment',{payment_code:data.code});onClose();}}>Investigate payment</button>}{data.can_refund===true&&<button className="primary" data-collect="open-refund" onClick={()=>setForm('refund')}>Simulate refund</button>}{data.can_assign===true&&<button className="primary" data-collect="open-assignment" onClick={()=>setForm('assign')}>Assign ticket</button>}</div>}
 {form&&<form onSubmit={submit} data-collect={form==='refund'?'manual-refund-form':'manual-assignment-form'} className="business-form"><h3>{form==='refund'?'Simulation refund request':'Ticket assignment'}</h3>{form==='refund'?<><p>No real money moves. Exact self-confirmation follows before a ledger write.</p><label htmlFor="refund-amount">Refund amount (INR)</label><input id="refund-amount" inputMode="decimal" required value={amount} onChange={e=>setAmount(e.target.value)} data-collect="refund-amount"/><label htmlFor="refund-reason">Reason</label><textarea id="refund-reason" required maxLength={250} value={reason} onChange={e=>setReason(e.target.value)} data-collect="refund-reason"/></>:<><label htmlFor="assignee">Eligible support agent</label><select id="assignee" required value={assignee} onChange={e=>setAssignee(e.target.value)} data-collect="assignee"><option value="">Choose an agent</option>{agents.map(a=><option key={a.email} value={a.email}>{a.name}</option>)}</select></>}<div className="engine-actions"><button className="primary" data-collect={form==='refund'?'request-simulation':'submit-assignment'}>{form==='refund'?'Review simulation refund':'Assign selected agent'}</button><button type="button" onClick={()=>setForm(undefined)}>Back to details</button></div></form>}</>}</Dialog>;
}
