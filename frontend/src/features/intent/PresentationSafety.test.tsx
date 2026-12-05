import {act,fireEvent,render,screen,waitFor} from '@testing-library/react';
import {afterEach,expect,it,vi} from 'vitest';
import Engine,{Result} from './Engine';
const user={id:'actor',name:'User',email:'user@fixture.example',role:'operations_manager',role_label:'Operations Manager',permissions:['tickets.read'],csrf_token:'fixture'};
const artifact={id:'artifact-hardening',kind:'tickets.search',data:{rows:[]},checksum:'checked',download:false};
const workflow={id:'hardened',intent_id:'intent',objective:'tickets',intent:{goal:'search_tickets'},status:'running',business_status:'verified',ui_status:'pending',plan_revision:1,metrics:{},plan:{},approvals:[],artifacts:[artifact],steps:[{id:'present',action_id:'ui.present',cost:1,status:'verified',revision:1,duration_ms:1,evidence:{},output:{effects:[{type:'display_result',route:'tickets',filters:{q:'TKT-001'},entity_ids:['ticket-one'],artifact_id:artifact.id}]},attempts:[]}]};
const response=(body:unknown,status=200)=>new Response(JSON.stringify(body),{status});
function target(selected=false){const el=document.createElement('section');el.dataset.viewArtifact=artifact.id;el.dataset.viewRoute='tickets';el.dataset.viewFilters=JSON.stringify({q:'TKT-001'});el.dataset.testTarget='yes';if(selected){const row=document.createElement('div');row.dataset.selectedEntity='ticket-one';el.append(row);}document.body.append(el);return el;}
async function plan(){fireEvent.change(screen.getByLabelText('Business objective'),{target:{value:'Show tickets'}});fireEvent.click(screen.getByRole('button',{name:'Plan objective'}));await screen.findByRole('region',{name:'Workflow result'});}
afterEach(()=>{document.querySelectorAll('[data-test-target]').forEach(el=>el.remove());});
it('waits for the intended entity selection after delayed destination rendering',async()=>{
 const fetch=vi.fn((url:string)=>Promise.resolve(response(url.endsWith('/ui-ack')?{...workflow,status:'succeeded',ui_status:'acknowledged'}:workflow)));vi.stubGlobal('fetch',fetch);
 render(<Engine user={user} route="tickets" onApply={vi.fn()} onChange={vi.fn()}/>);await plan();const el=target();
 await act(async()=>{window.dispatchEvent(new Event('workspace-view-ready'));await new Promise(r=>setTimeout(r,40));});expect(fetch.mock.calls.filter(c=>c[0].endsWith('/ui-ack'))).toHaveLength(0);
 const row=document.createElement('div');row.dataset.selectedEntity='ticket-one';el.append(row);await act(async()=>{window.dispatchEvent(new Event('workspace-view-ready'));});await waitFor(()=>expect(fetch.mock.calls.filter(c=>c[0].endsWith('/ui-ack'))).toHaveLength(1));
});
it('retains verified business state and pending presentation when acknowledgment fails',async()=>{
 vi.stubGlobal('fetch',vi.fn((url:string)=>Promise.resolve(url.endsWith('/ui-ack')?response({message:'View service unavailable'},503):response(workflow))));target(true);
 render(<Engine user={user} route="tickets" onApply={vi.fn()} onChange={vi.fn()}/>);await plan();expect(await screen.findByRole('alert')).toHaveTextContent('view acknowledgment pending');expect(screen.getByText('Business: verified')).toBeVisible();expect(screen.getByText('Presentation: pending')).toBeVisible();expect(screen.getByRole('status')).not.toHaveTextContent('succeeded');
});
it('ignores an acknowledgment response after the component unmounts',async()=>{
 let complete!:(r:Response)=>void;const deferred=new Promise<Response>(r=>{complete=r;});const onChange=vi.fn();const fetch=vi.fn((url:string)=>url.endsWith('/ui-ack')?deferred:Promise.resolve(response(workflow)));vi.stubGlobal('fetch',fetch);target(true);
 const view=render(<Engine user={user} route="tickets" onApply={vi.fn()} onChange={onChange}/>);await plan();await waitFor(()=>expect(fetch.mock.calls.some(c=>c[0].endsWith('/ui-ack'))).toBe(true));const before=onChange.mock.calls.length;view.unmount();await act(async()=>{complete(response({...workflow,status:'succeeded'}));await deferred;});expect(onChange).toHaveBeenCalledTimes(before);
});
it('labels unverified persisted output without claiming business success and escapes stored markup',()=>{
 render(<Result verified={false} artifact={{...artifact,data:{rows:[{subject:'<script>window.injected=true</script>'}]}}}/>);expect(screen.getByText(/Recorded output; business verification pending or failed/)).toBeVisible();expect(document.querySelector('script')).toBeNull();expect(screen.getByText('<script>window.injected=true</script>')).toBeVisible();
});
