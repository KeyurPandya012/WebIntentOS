import { useEffect, useState } from 'react';
import { ChevronLeft, ChevronRight, Search, Database, SlidersHorizontal } from 'lucide-react';
import { api, money, type PageData, type Row } from '../api/client';
import Status from '../components/Status';

export const definitions: Record<string, {title: string; description: string; columns: [string,string][]; statuses?: string[]}> = {
  orders: {title:'Orders',description:'Track orders across the business, from placement to fulfillment.',columns:[['code','Order'],['customer','Customer'],['status','Status'],['total_minor','Order value'],['placed_at','Placed on']],statuses:['pending','processing','fulfilled','cancelled']},
  payments: {title:'Payments',description:'Understand payment outcomes. Every transaction here is synthetic.',columns:[['code','Payment'],['order_code','Order'],['status','Status'],['amount_minor','Amount'],['failure_code','Recorded reason'],['attempted_at','Attempted on']],statuses:['captured','failed','pending']},
  products: {title:'Products',description:'Explore the product catalog and its current pricing.',columns:[['sku','SKU'],['name','Product'],['category','Category'],['price_minor','Unit price'],['status','Status']]},
  inventory: {title:'Inventory',description:'Stay on top of availability, reservations and low-stock signals.',columns:[['sku','SKU'],['name','Product'],['on_hand','On hand'],['reserved','Reserved'],['available','Available'],['reorder_point','Reorder at'],['status','Stock status']]},
  customers: {title:'Customers',description:'Customer context within your authorized business scope.',columns:[['code','Customer ID'],['name','Name'],['region','Region'],['email','Email']]},
  tickets: {title:'Support tickets',description:'Bring customer questions into focus and track their status.',columns:[['code','Ticket'],['subject','Subject'],['customer','Customer'],['assignee','Assigned to'],['priority','Priority'],['status','Status']],statuses:['open','in_progress','resolved']},
};
function cell(row: Row, key: string) {
  const v=row[key];
  if(v===undefined || v===null) return <span className="muted">—</span>;
  if(key==='status' || key==='priority') return <Status value={String(v)}/>;
  if(key.endsWith('_minor')) return money(Number(v));
  if(key.endsWith('_at')) return new Date(String(v)).toLocaleDateString('en-IN',{day:'2-digit',month:'short',year:'numeric',timeZone:'Asia/Kolkata'});
  return String(v).replaceAll('_',' ');
}
export default function BusinessPage({kind,initialFilters={},selectedIds=[]}: {kind: string;initialFilters?:Record<string,string|boolean>;selectedIds?:string[]}) {
  const def=definitions[kind]; const [data,setData]=useState<PageData>(); const [page,setPage]=useState(1); const [q,setQ]=useState(String(initialFilters.q||''));
  const [status,setStatus]=useState(String(initialFilters.status||'')); const [low,setLow]=useState(Boolean(initialFilters.low_stock)); const [busy,setBusy]=useState(true); const [error,setError]=useState(''); const [retry,setRetry]=useState(0);
  useEffect(()=>{const controller=new AbortController();setBusy(true);setError('');const params=new URLSearchParams({page:String(page),page_size:'15',q,...(status?{status}:{}),...(low?{low_stock:'true'}:{})});
    const timer=setTimeout(()=>api<PageData>(`/${kind}?${params}`,{signal:controller.signal}).then(setData).catch(e=>{if(e.name!=='AbortError')setError(e.message);}).finally(()=>{if(!controller.signal.aborted)setBusy(false);}),180);
    return ()=>{clearTimeout(timer);controller.abort();};},[kind,page,q,status,low,retry]);
  return <><div className="page-heading"><div><div className="eyebrow">BUSINESS OPERATIONS</div><h1>{def.title}</h1><p className="muted">{def.description}</p></div><span className="date-pill"><Database size={14}/>Live database</span></div>
    <section className="panel table-panel"><div className="table-toolbar"><div><h2>All {def.title.toLowerCase()}</h2><span className="muted">{data ? `${data.total.toLocaleString()} records in your scope` : 'Loading records'}</span></div><div className="table-filters"><label className="search-field"><Search size={16}/><span className="sr-only">Search {def.title.toLowerCase()}</span><input value={q} onChange={e=>{setQ(e.target.value);setPage(1);}} placeholder={`Search ${def.title.toLowerCase()}…`}/></label>
    {def.statuses && <label><span className="sr-only">Filter by status</span><select value={status} onChange={e=>{setStatus(e.target.value);setPage(1);}}><option value="">All statuses</option>{def.statuses.map(s=><option key={s} value={s}>{s.replaceAll('_',' ')}</option>)}</select></label>}
    {kind==='inventory' && <button className={low?'filter active-filter':'filter'} aria-pressed={low} onClick={()=>{setLow(!low);setPage(1);}}><SlidersHorizontal size={15}/>Low stock</button>}</div></div>
    {busy ? <div className="loading" role="status">Loading {def.title.toLowerCase()}…</div> : error ? <div className="error table-error" role="alert">{error}<button onClick={()=>setRetry(r=>r+1)}>Try again</button></div> : !data?.items.length ? <div className="empty">No records match your filters.</div> : <div className="table-scroll" tabIndex={0} role="region" aria-label={`${def.title} data table`}><table><thead><tr>{def.columns.map(([k,label])=><th key={k} scope="col">{label}</th>)}</tr></thead><tbody>{data.items.map(row=><tr key={row.id} className={selectedIds.includes(String(row.id))?'selected-row':undefined} aria-selected={selectedIds.includes(String(row.id))}>{def.columns.map(([k])=><td key={k} className={k==='code'||k==='sku'?'record-code':''}>{cell(row,k)}</td>)}</tr>)}</tbody></table></div>}
    <div className="pagination"><span>{data?.total ? `${(page-1)*15+1}–${Math.min(page*15,data.total)} of ${data.total} records` : '0 records'}</span><div><button aria-label="Previous page" disabled={page===1||busy} onClick={()=>setPage(p=>p-1)}><ChevronLeft size={16}/></button><span>Page {page}</span><button aria-label="Next page" disabled={!data||page*15>=data.total||busy} onClick={()=>setPage(p=>p+1)}><ChevronRight size={16}/></button></div></div></section>
    <p className="data-note"><Database size={13}/>Synthetic business data / Actions are permission-checked and audited.</p>
  </>;
}
