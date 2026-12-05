import { useCallback,useEffect,useState } from 'react';
import { Activity,Boxes,Command,CreditCard,FileChartColumn,GitBranch,Headphones,History,LayoutDashboard,LogOut,Menu,Package,Settings,ShieldCheck,Sparkles,ShoppingBag,Users,X } from 'lucide-react';
import { api,ApiError,type Row,type User } from '../api/client';
import Login from '../pages/Login';
import Dashboard from '../pages/Dashboard';
import BusinessPage from '../pages/BusinessPage';
import Reports from '../pages/Reports';
import Engine,{WorkflowHistory,type ApplyView,type PageContext} from '../features/intent/Engine';
import {StudioEmpty} from '../features/intent/Studio';
import Evaluation from '../features/evaluation/Evaluation';
import {installCollector,clearTrial} from '../features/evaluation/collector';

const nav=[
 {route:'dashboard',label:'Overview',icon:LayoutDashboard,permission:'dashboard.read',group:'OPERATIONS'},
 {route:'orders',label:'Orders',icon:ShoppingBag,permission:'orders.read'},
 {route:'payments',label:'Payments',icon:CreditCard,permission:'payments.read'},
 {route:'products',label:'Products',icon:Package,permission:'products.read'},
 {route:'inventory',label:'Inventory',icon:Boxes,permission:'inventory.read'},
 {route:'customers',label:'Customers',icon:Users,permission:'customers.read'},
 {route:'tickets',label:'Support tickets',icon:Headphones,permission:'tickets.read'},
 {route:'reports',label:'Reports',icon:FileChartColumn,permission:'reports.read'},
 {route:'studio',label:'Workflow Intelligence Studio',icon:GitBranch,permission:'',group:'INTELLIGENCE'},
 {route:'workflows',label:'Execution history',accessible:'Workflow center',icon:Activity,permission:''},
 {route:'audit',label:'Audit center',icon:History,permission:'audit.read'},
 {route:'evaluation',label:'Interaction comparison',icon:Command,permission:''},
];
function useRoute(){const read=()=>location.hash.replace(/^#\/?/,'')||'dashboard';const [route,setRoute]=useState(read);useEffect(()=>{const change=()=>setRoute(read());addEventListener('hashchange',change);return()=>removeEventListener('hashchange',change);},[]);return route;}

export default function App(){
 const [user,setUser]=useState<User>();const [loading,setLoading]=useState(true);const [bootError,setBootError]=useState('');const [logoutError,setLogoutError]=useState('');const [mobile,setMobile]=useState(false);const [view,setView]=useState<ApplyView|null>(null);const [revision,setRevision]=useState(0);const [context,setContext]=useState<PageContext>({selected_ids:[],filters:{}});const [selection,setSelection]=useState<Row[]>([]);const [active,setActive]=useState(false);const [health,setHealth]=useState('Checking API');const route=useRoute();
 useEffect(()=>{api<User>('/auth/me').then(setUser).catch(e=>{if(!(e instanceof ApiError&&e.status===401))setBootError('The backend is unavailable. Start the API, then retry.');}).finally(()=>setLoading(false));},[]);
 useEffect(()=>{const base=(import.meta.env.VITE_API_BASE_URL||'http://localhost:8000/api/v1').replace(/\/api\/v1\/?$/,'');let mounted=true;const check=()=>fetch(base+'/ready').then(r=>{if(mounted)setHealth(r.ok?'API ready':'API unavailable');}).catch(()=>{if(mounted)setHealth('API unavailable');});check();const timer=setInterval(check,30000);return()=>{mounted=false;clearInterval(timer);};},[]);
 useEffect(()=>{setMobile(false);if(!['orders','payments','products','inventory','customers','tickets'].includes(route))setContext(c=>({...c,filters:{}}));document.getElementById('page-title-focus')?.focus();},[route]);
 useEffect(()=>{if(!user)return;const cleanup=installCollector();const timer=setInterval(()=>api<User>('/auth/me').then(setUser).catch(e=>{if(e instanceof ApiError&&e.status===401)setUser(undefined);}),60000);return()=>{clearInterval(timer);cleanup();};},[user?.id]);
 useEffect(()=>{if(!mobile)return;const previous=document.activeElement as HTMLElement|null;const handler=(e:KeyboardEvent)=>{if(e.key==='Escape')setMobile(false);};document.addEventListener('keydown',handler);document.querySelector<HTMLElement>('.close-nav')?.focus();return()=>{document.removeEventListener('keydown',handler);if(previous?.isConnected)previous.focus();};},[mobile]);
 const filtersChanged=useCallback((filters:Record<string,string|boolean>)=>setContext(c=>JSON.stringify(c.filters)===JSON.stringify(filters)?c:{...c,filters}),[]);
 const selectedChanged=useCallback((rows:Row[])=>{setSelection(rows);setContext(c=>({...c,selected_ids:rows.map(r=>String(r.id))}));},[]);
 function applyView(next:ApplyView){setView(next);if(next.selected_products)setSelection(next.selected_products);setContext(c=>({...c,filters:next.filters,selected_ids:next.route==='products'?next.selected_ids:c.selected_ids}));location.hash='#/'+next.route;}
 async function logout(){if(!user)return;setLogoutError('');try{await api('/auth/logout',{method:'POST',headers:{'X-CSRF-Token':user.csrf_token}});clearTrial();setUser(undefined);setSelection([]);setContext({selected_ids:[],filters:{}});}catch(e){setLogoutError(e instanceof Error?e.message:'Sign out failed');}}
 if(loading)return <div className="boot" role="status">Connecting to WebIntentOS…</div>;
 if(bootError)return <div className="boot"><div className="error" role="alert">{bootError}</div><button onClick={()=>location.reload()}>Retry connection</button></div>;
 if(!user)return <Login onLogin={setUser}/>;
 const visible=nav.filter(n=>!n.permission||user.permissions.includes(n.permission));const selected=nav.find(n=>n.route===route);const permitted=route==='account'||visible.some(n=>n.route===route);
 return <div className="workspace"><a className="skip-link" href="#main-content" onClick={e=>{e.preventDefault();document.getElementById('main-content')?.focus();}}>Skip to main content</a>{mobile&&<button className="sidebar-backdrop" aria-label="Close navigation" onClick={()=>setMobile(false)}/>}
 <aside className={`sidebar ${mobile?'mobile-open':''}`}><a className="brand" href="#/dashboard"><span className="brand-mark"><Command size={20}/></span>WebIntent<span>OS</span></a><button className="close-nav" aria-label="Close navigation" onClick={()=>setMobile(false)}><X size={19}/></button><div className="workspace-select"><div className="org-avatar">W</div><div><strong>Acme Operations</strong><small>Synthetic enterprise</small></div><span className="org-dot" title="Synthetic organization"/></div>
 <nav aria-label="Main navigation">{visible.map(({route:r,label,accessible,icon:Icon,group})=><div key={r}>{group&&<div className="nav-caption">{group}</div>}<a href={`#/${r}`} onClick={()=>setMobile(false)} aria-label={accessible} className={route===r?'selected':''} aria-current={route===r?'page':undefined} data-collect="navigation"><Icon size={18}/><span>{label}</span>{route===r&&<span className="nav-active-dot"/>}</a></div>)}</nav>
 <div className="sidebar-bottom"><div className="foundation-badge"><Sparkles size={16}/><div><strong>Intent. Action. Evidence.</strong><small>Offline / Verified workflows</small></div></div><a href="#/account" className={route==='account'?'account-link selected':'account-link'}><Settings size={18}/>Account & settings</a><div className="sidebar-user"><span className="user-avatar">{user.name.split(' ').map(n=>n[0]).slice(0,2).join('')}</span><div><strong>{user.name}</strong><small>{user.role_label}</small></div><button onClick={logout} aria-label="Sign out" title="Sign out"><LogOut size={17}/></button></div></div></aside>
 <div className="workspace-body"><header className="topbar"><div><button className="menu-button" aria-label="Open navigation" aria-expanded={mobile} onClick={()=>setMobile(!mobile)}><Menu size={21}/></button><span className="breadcrumb">Workspace <span>/</span><strong>{selected?.label||'Account & settings'}</strong></span></div><div className="topbar-right"><span className={`connectivity ${health==='API ready'?'ready':''}`}>{health}</span><button className="header-command" aria-label="Focus global command" onClick={()=>document.getElementById('intent')?.focus()}>⌘ K</button><a href="#/account" className="top-user"><span className="user-avatar small">{user.name[0]}</span><span>{user.name}<small>{user.role_label}</small></span></a></div></header>
 <Engine user={user} route={route} context={context} onApply={applyView} onChange={()=>setRevision(n=>n+1)} onActive={setActive}/>
 <main id="main-content" tabIndex={-1} className="main-content"><span id="page-title-focus" tabIndex={-1} className="sr-only">{selected?.label||'Account'}</span>{logoutError&&<p role="alert" className="error">{logoutError}</p>}
 {!permitted?<section className="panel placeholder"><ShieldCheck size={32}/><h1>Access restricted</h1><p>Your role does not have access to this page.</p><a href="#/dashboard">Return to overview</a></section>:route==='dashboard'?<Dashboard/>:['orders','payments','products','inventory','customers','tickets'].includes(route)?<BusinessPage key={route+(view?.route===route?view.artifact_id||'':'')} kind={route} initialFilters={view?.route===route?view.filters:{}} selectedIds={view?.route===route?view.selected_ids:[]} effectArtifactId={view?.route===route?view.artifact_id:null} selectedProducts={selection} onContext={filtersChanged} onSelection={selectedChanged} onRecord={(kind,row)=>{if(['orders','payments','tickets'].includes(kind))setContext(c=>({...c,selected_entity_type:kind,selected_entity_code:String(row.code)}));}}/>:route==='reports'?<Reports revision={revision} artifactId={view?.route==='reports'?view.artifact_id:null}/>:route==='studio'?<>{!active&&<StudioEmpty/>}<p className="data-note">Workflow Studio uses actual persisted steps and evidence. Submit an objective, or open an execution from history.</p></>:route==='workflows'||route==='audit'?<WorkflowHistory key={route} revision={revision} audit={route==='audit'}/>:route==='evaluation'?<Evaluation/>:<><div className="page-heading"><div><div className="eyebrow">YOUR WORKSPACE IDENTITY</div><h1>Account & settings</h1><p className="muted">Your role is managed and enforced by the server.</p></div></div><section className="panel account-panel"><ShieldCheck size={28}/><h2>{user.name}</h2><p>{user.email}</p><span className="subtle-tag">{user.role_label}</span><p className="muted">Opaque revocable cookie session · CSRF-protected writes</p><button className="primary" onClick={logout}>Sign out <LogOut size={16}/></button></section></>}
 <footer className="workspace-footer"><span>WebIntentOS <span>/</span> From User Intent to Verified Action</span><span><ShieldCheck size={12}/>Synthetic data only</span></footer></main></div></div>;
}
