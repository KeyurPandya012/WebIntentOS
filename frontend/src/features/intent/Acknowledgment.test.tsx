import {act,fireEvent,render,screen,waitFor} from '@testing-library/react';
import {expect,it,vi} from 'vitest';
import Engine from './Engine';
it('waits for the real target route and filters before acknowledging a rendered result',async()=>{
 const user={id:'u',name:'User',email:'u@fixture.example',role:'operations_manager',role_label:'Operations Manager',permissions:['inventory.read'],csrf_token:'fixture'};
 const artifact={id:'artifact',kind:'inventory.low_stock',data:{rows:[]},checksum:'checked',download:false};
 const w={id:'w',intent_id:'i',objective:'low stock',intent:{goal:'low_stock'},status:'running',business_status:'verified',ui_status:'pending',plan_revision:1,metrics:{},plan:{},approvals:[],artifacts:[artifact],steps:[{id:'step',action_id:'ui.present',cost:1,status:'verified',revision:1,duration_ms:1,evidence:{},output:{effects:[{type:'display_result',route:'inventory',filters:{low_stock:true},entity_ids:[],artifact_id:'artifact'}]},attempts:[]}]};
 const fetch=vi.fn((url:string)=>Promise.resolve(new Response(JSON.stringify(url.endsWith('/ui-ack')?{...w,status:'succeeded',ui_status:'acknowledged'}:w))));vi.stubGlobal('fetch',fetch);
 render(<Engine user={user} route="inventory" onApply={vi.fn()} onChange={vi.fn()}/>);fireEvent.change(screen.getByLabelText('Business objective'),{target:{value:'Show low stock'}});fireEvent.click(screen.getByRole('button',{name:'Plan objective'}));await screen.findByText('Verified result · inventory / low stock');
 expect(fetch.mock.calls.some(c=>c[0].endsWith('/ui-ack'))).toBe(false);
 const target=document.createElement('section');target.dataset.viewArtifact='artifact';target.dataset.viewRoute='inventory';target.dataset.viewFilters=JSON.stringify({low_stock:false});document.body.append(target);
 await act(async()=>{window.dispatchEvent(new Event('workspace-view-ready'));await new Promise(resolve=>setTimeout(resolve,30));});expect(fetch.mock.calls.some(c=>c[0].endsWith('/ui-ack'))).toBe(false);
 target.dataset.viewFilters=JSON.stringify({low_stock:true});await act(async()=>{window.dispatchEvent(new Event('workspace-view-ready'));});await waitFor(()=>expect(fetch.mock.calls.some(c=>c[0].endsWith('/ui-ack'))).toBe(true));expect(screen.getByRole('status')).toHaveTextContent('succeeded');target.remove();
});
