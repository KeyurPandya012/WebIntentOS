import {render,screen,within} from '@testing-library/react';
import {expect,it} from 'vitest';
import TrustPanel from './TrustPanel';
import type {Workflow} from './Engine';
it('does not infer verified security checks from a planned workflow',()=>{
 const workflow={plan_revision:1,status:'planned',business_status:'pending',ui_status:'pending',intent:{goal:'simulate_refund'},steps:[],approvals:[],metrics:{}} as unknown as Workflow;
 render(<TrustPanel workflow={workflow}/>);const panel=screen.getByRole('region',{name:'Trust and Reliability'});expect(within(panel).queryByText('Verified')).toBeNull();expect(panel).toHaveTextContent('Evidence unavailable');expect(panel).toHaveTextContent('Pending');
});
it('uses persisted evidence and separates business verification from missing presentation',()=>{
 const workflow={plan_revision:1,status:'running',business_status:'verified',ui_status:'pending',intent:{goal:'assign_ticket'},steps:[{revision:1,evidence:{authenticated_actor:'actor',permission_decision:'allowed',input_validated:true,transaction:'committed',idempotency_key_persisted:true,reconciled:true},sensitivity:'write'}],approvals:[],metrics:{retry_count:1}} as unknown as Workflow;
 render(<TrustPanel workflow={workflow}/>);const panel=screen.getByRole('region',{name:'Trust and Reliability'});expect(panel).toHaveTextContent('1 retries');expect(panel).toHaveTextContent('Pending');expect(within(panel).getAllByText('Verified').length).toBeGreaterThan(5);
});
