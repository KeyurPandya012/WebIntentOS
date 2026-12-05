import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import App from './App';
import BusinessPage from '../pages/BusinessPage';
import Login from '../pages/Login';

const user={id:'a',name:'Demo Analyst',email:'analyst@fixture.example',role:'analyst',role_label:'Analyst',permissions:['dashboard.read','orders.read','payments.read','inventory.read','products.read','reports.read'],csrf_token:'fixture'};
const summary={scope:'Synthetic test',total_orders:600,captured_minor:500000,failed_payments:5,open_tickets:null,low_stock:3,monthly:[{month:'2026-11',amount_minor:500000}],recent:[]};
const respond=(body:unknown,status=200)=>Promise.resolve(new Response(JSON.stringify(body),{status}));
beforeEach(()=>{location.hash='#/dashboard';vi.restoreAllMocks();});

describe('workspace foundation',()=>{
  it('protects the workspace when not authenticated',async()=>{
    vi.stubGlobal('fetch',vi.fn(()=>respond({message:'Authentication required'},401)));
    render(<App/>);
    expect(await screen.findByRole('heading',{name:'Sign in to your workspace'})).toBeVisible();
    expect(screen.queryByRole('navigation')).not.toBeInTheDocument();
  });
  it('shows role-aware navigation and database dashboard values',async()=>{
    const fetch=vi.fn((url:string)=>respond(url.endsWith('/auth/me')?user:url.endsWith('/intents')?{id:'w',intent_id:'i',objective:'Compare products',intent:{goal:'compare_products'},status:'clarification_required',business_status:'pending',ui_status:'pending',plan_revision:1,plan:{},metrics:{},steps:[],approvals:[],artifacts:[],clarification:{field:'product_codes',message:'Choose two or three products',candidates:[]}}:summary));vi.stubGlobal('fetch',fetch);
    render(<App/>);
    expect(await screen.findByRole('heading',{name:'Operations overview'})).toBeVisible();
    expect(await screen.findByText('600')).toBeVisible();
    expect(screen.queryByRole('link',{name:'Support tickets'})).not.toBeInTheDocument();
    expect(screen.queryByRole('link',{name:'Customers'})).not.toBeInTheDocument();
    fireEvent.change(screen.getByLabelText('Business objective'),{target:{value:'Compare products'}});
    fireEvent.click(screen.getByRole('button',{name:'Plan objective'}));
    expect(await screen.findByRole('dialog',{name:'Clarify your objective'})).toBeVisible();
    expect(fetch.mock.calls.some(call=>call[0].endsWith('/intents'))).toBe(true);
  });
  it('blocks a manually entered forbidden route',async()=>{
    location.hash='#/customers';vi.stubGlobal('fetch',vi.fn(()=>respond(user)));
    render(<App/>);
    expect(await screen.findByRole('heading',{name:'Access restricted'})).toBeVisible();
  });
  it('submits login and presents server failure without inventing success',async()=>{
    const fetch=vi.fn(()=>respond({message:'Invalid email or password'},401));vi.stubGlobal('fetch',fetch);const onLogin=vi.fn();
    render(<Login onLogin={onLogin}/>);
    fireEvent.change(screen.getByLabelText('Work email'),{target:{value:'bad@fixture.example'}});
    fireEvent.change(screen.getByLabelText('Password'),{target:{value:'test-only'}});
    fireEvent.click(screen.getByRole('button',{name:'Sign in'}));
    expect(await screen.findByRole('alert')).toHaveTextContent('Invalid email or password');expect(onLogin).not.toHaveBeenCalled();
  });
  it('handles list loading, failure, retry and empty results',async()=>{
    const fetch=vi.fn().mockImplementationOnce(()=>respond({message:'Service unavailable'},503)).mockImplementation(()=>respond({items:[],total:0,page:1,page_size:15}));vi.stubGlobal('fetch',fetch);
    render(<BusinessPage kind="orders"/>);
    expect(screen.getByRole('status')).toHaveTextContent('Loading orders');
    expect(await screen.findByRole('alert')).toHaveTextContent('Service unavailable');
    fireEvent.click(screen.getByRole('button',{name:'Try again'}));
    expect(await screen.findByText('No records match your filters.')).toBeVisible();
  });
  it('retrieves rows and requests the next page',async()=>{
    const fetch=vi.fn((_url: RequestInfo | URL)=>respond({items:[{id:'1',code:'ORD-0101',customer:'Synthetic',status:'pending',total_minor:500000,placed_at:'2026-11-15T08:00:00Z'}],total:600,page:1,page_size:15}));vi.stubGlobal('fetch',fetch);
    render(<BusinessPage kind="orders"/>);expect(await screen.findByText('ORD-0101')).toBeVisible();
    fireEvent.click(screen.getByRole('button',{name:'Next page'}));
    await waitFor(()=>expect(fetch.mock.calls.some(call=>String(call[0]).includes('page=2'))).toBe(true));
  });
});
