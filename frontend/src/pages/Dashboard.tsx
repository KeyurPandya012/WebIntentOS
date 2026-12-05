import { useEffect, useState } from 'react';
import { ArrowUpRight, ShoppingBag, CreditCard, CircleAlert, Headphones, PackageOpen, ArrowRight } from 'lucide-react';
import { api, money, type Summary } from '../api/client';
import Status from '../components/Status';
import Analytics from '../features/business/Analytics';

export default function Dashboard() {
  const [data, setData] = useState<Summary>(); const [error, setError] = useState(''); const [attempt, setAttempt] = useState(0);
  useEffect(()=>{const controller=new AbortController(); setError(''); api<Summary>('/dashboard/summary',{signal:controller.signal}).then(setData).catch(e=>{if(e.name!=='AbortError')setError(e.message);}); return ()=>controller.abort();},[attempt]);
  if(error) return <div className="error" role="alert">{error} <button onClick={()=>setAttempt(a=>a+1)}>Try again</button></div>;
  if(!data) return <div className="loading" role="status">Loading your business overview…</div>;
  const stats=[{label:'Total orders',value:data.total_orders,icon:ShoppingBag,note:'Across the demo dataset'}, {label:'Captured payments',value:data.captured_minor===null?null:money(data.captured_minor),icon:CreditCard,note:'Gross captured value · INR'}, {label:'Failed payments',value:data.failed_payments,icon:CircleAlert,note:'Recorded payment attempts'}, {label:'Open support tickets',value:data.open_tickets,icon:Headphones,note:'Open and in progress'}].filter(s=>s.value!==null);
  const max=Math.max(...data.monthly.map(m=>m.amount_minor),1);
  return <><div className="page-heading"><div><div className="eyebrow">YOUR BUSINESS AT A GLANCE</div><h1>Operations overview</h1><p className="muted">A connected view of what’s happening across your workspace.</p></div><span className="date-pill">Demo clock · 05 Dec 2026</span></div>
    <div className="scope-line"><span className="dot"/>{data.scope}<span>Database-connected</span></div>
    <div className="stats-grid">{stats.map(({label,value,icon:Icon,note})=><article className="stat-card" key={label}><div className="stat-top"><span>{label}</span><Icon size={19}/></div><strong>{typeof value==='number'?value.toLocaleString('en-IN'):value}</strong><small>{note}</small></article>)}</div>
    <Analytics/>
    <div className="dashboard-grid"><section className="panel revenue"><div className="panel-heading"><div><h2>Payment activity</h2><p>Captured value by business month</p></div><span className="subtle-tag">INR · Gross</span></div>
      {data.monthly.length ? <><div className="chart" role="img" aria-label="Captured payment value by month. Exact amounts are available in the table below."><div className="chart-grid"/>{data.monthly.map(m=><div className="bar-column" key={m.month}><span className="bar" style={{height:`${Math.max(m.amount_minor/max*100,2)}%`}} title={`${m.month}: ${money(m.amount_minor)}`}/><small>{new Date(`${m.month}-01T00:00:00`).toLocaleString('en',{month:'short'})}</small></div>)}</div><details className="chart-data"><summary>View exact monthly values</summary><table><thead><tr><th>Month</th><th>Captured value</th></tr></thead><tbody>{data.monthly.map(m=><tr key={m.month}><td>{m.month}</td><td>{money(m.amount_minor)}</td></tr>)}</tbody></table></details></> : <div className="empty">Payment analytics are outside your role’s assigned-ticket scope.</div>}
    </section><section className="panel attention"><div className="panel-heading"><div><h2>Needs attention</h2><p>Signals from your operations</p></div><CircleAlert size={19}/></div><div className="attention-icon"><PackageOpen size={28}/></div><strong>{data.low_stock} products</strong><p>Available inventory is below the configured reorder point.</p><a className="text-link" href="#/inventory">Review inventory <ArrowRight size={16}/></a><div className="notice">Stock levels are synthetic.<br/>No automatic purchasing is enabled.</div></section></div>
    <section className="panel"><div className="panel-heading"><div><h2>Recent business activity</h2><p>Latest records in your authorized view</p></div><ArrowUpRight size={19}/></div><div className="activity-list">{data.recent.map(r=><div className="activity-row" key={r.code}><span className="activity-icon"><ShoppingBag size={18}/></span><div><strong>{r.code}</strong><small>{r.label}</small></div><Status value={r.status}/><time>{new Date(r.date).toLocaleDateString('en-IN',{day:'2-digit',month:'short',timeZone:'Asia/Kolkata'})}</time></div>)}</div></section>
  </>;
}
