import {fireEvent,render,screen,within} from '@testing-library/react';
import {expect,it} from 'vitest';
import Studio from './Studio';
import type {Workflow} from './Engine';
it('inspects real step metadata and exposes a sequential accessible graph',()=>{
 const w={plan_revision:1,plan:{status:'ready',optimal:true,starting_state:{route:'dashboard',facts:[]},goal_predicates:['ticket_assigned','presented']},metrics:{planner_ms:.3,expanded_states:6},artifacts:[],steps:[
  {id:'1',revision:1,action_id:'tickets.search',action_version:1,cost:2,status:'verified',duration_ms:2,evidence:{fresh_read_verified:true},permissions:['tickets.read'],args:{ticket_code:'TKT-002'},preconditions:[],modeled_effect:'tickets_loaded',output:{},attempts:[]},
  {id:'2',revision:1,action_id:'tickets.assign',action_version:1,cost:3,status:'verified',duration_ms:3,evidence:{fresh_read_verified:true},permissions:['tickets.assign'],args:{assignee:'Support B'},preconditions:['tickets_loaded'],modeled_effect:'ticket_assigned',output:{},attempts:[]}
 ]} as unknown as Workflow;
 render(<Studio workflow={w}/>);const graph=screen.getByRole('group',{name:'Sequential workflow graph'});fireEvent.click(within(graph).getByRole('button',{name:/tickets \/ assign/i}));const inspector=screen.getByRole('complementary',{name:'Selected step inspector'});expect(within(inspector).getByRole('heading',{name:'tickets.assign'})).toBeVisible();expect(inspector).toHaveTextContent('tickets.assign');expect(inspector).toHaveTextContent('Support B');expect(screen.getByText('No parallel branches or alternate routes are invented.',{exact:false})).toBeVisible();
});
