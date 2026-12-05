import { fireEvent, render, screen } from '@testing-library/react';
import { beforeEach, expect, it, vi } from 'vitest';
import Engine, { type Workflow } from './Engine';
const user={id:'test-user',name:'Operations',email:'ops@fixture.example',role:'operations_manager',role_label:'Operations Manager',permissions:['payments.read','payments.refund'],csrf_token:'fixture-csrf'};
const workflow:Workflow={id:'w',intent_id:'i',objective:'Refund INR 500',status:'planned',business_status:'pending',ui_status:'pending',plan_revision:1,intent:{goal:'simulate_refund'},plan:{cost:9,steps:['payments.refund_simulate']},metrics:{expanded_states:6},steps:[{id:'s',action_id:'payments.refund_simulate',cost:5,status:'pending',revision:1,duration_ms:null,evidence:{},output:{},attempts:[]}],approvals:[],artifacts:[]};
const response=(body:unknown,status=200)=>Promise.resolve(new Response(JSON.stringify(body),{status}));
beforeEach(()=>vi.restoreAllMocks());
it('shows an API error without inventing a plan or successful execution',async()=>{
 vi.stubGlobal('fetch',vi.fn(()=>response({message:'Backend unavailable'},503)));
 render(<Engine user={user} route="dashboard" onApply={vi.fn()} onChange={vi.fn()}/>);
 fireEvent.change(screen.getByLabelText('Business objective'),{target:{value:'Refund INR 500'}});fireEvent.click(screen.getByRole('button',{name:'Plan objective'}));
 expect(await screen.findByRole('alert')).toHaveTextContent('Backend unavailable');expect(screen.queryByRole('button',{name:'Execute workflow'})).not.toBeInTheDocument();
});
it('executes the server plan and requires the exact persistent confirmation',async()=>{
 const waiting={...workflow,status:'awaiting_confirmation',approvals:[{id:'approval',status:'pending',expires_at:'2026-12-05T12:00:00Z',parameters:{payment_code:'PAY-0102',amount_minor:50000,reason:'damage',expected_version:1}}]};
 const fetch=vi.fn().mockImplementationOnce(()=>response(workflow)).mockImplementationOnce(()=>response(waiting)).mockImplementationOnce(()=>response({...waiting,status:'cancelled',approvals:[{...waiting.approvals[0],status:'rejected'}]}));vi.stubGlobal('fetch',fetch);
 render(<Engine user={user} route="dashboard" onApply={vi.fn()} onChange={vi.fn()}/>);
 fireEvent.change(screen.getByLabelText('Business objective'),{target:{value:'Refund INR 500'}});fireEvent.click(screen.getByRole('button',{name:'Plan objective'}));fireEvent.click(await screen.findByRole('button',{name:'Execute workflow'}));
 expect(await screen.findByRole('dialog',{name:'Confirm simulated refund'})).toHaveTextContent('₹500 INR');expect(screen.getByRole('dialog')).toHaveTextContent('No real money will move');
 fireEvent.click(screen.getByRole('button',{name:'Reject simulation'}));expect(await screen.findByRole('status')).toHaveTextContent('cancelled');expect(fetch.mock.calls[2][0]).toContain('/approvals/approval/decision');
});
it('shows server denial and never provides an execute action',async()=>{
 vi.stubGlobal('fetch',vi.fn(()=>response({...workflow,status:'denied',steps:[],error:'Permission denied'})));
 render(<Engine user={user} route="dashboard" onApply={vi.fn()} onChange={vi.fn()}/>);
 fireEvent.change(screen.getByLabelText('Business objective'),{target:{value:'Refund INR 500'}});fireEvent.click(screen.getByRole('button',{name:'Plan objective'}));
 expect(await screen.findByRole('alert')).toHaveTextContent('Permission denied');expect(screen.queryByRole('button',{name:'Execute workflow'})).not.toBeInTheDocument();
});
