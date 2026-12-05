export type Interaction={event:string;control:string;elapsed_ms:number};
let active:{mode:'manual'|'intent';started:number;events:Interaction[];outcome:string|null}|null=null;
const subscribers=new Set<()=>void>();
const allowed=new Set(['click','text_entry','filter_selection','submit','clarification','confirmation','task_start','task_end']);
export function record(event:string,control:string){if(!active||!allowed.has(event)||(active.outcome&&event!=='task_end'))return;active.events.push({event,control:control.slice(0,60),elapsed_ms:Math.round(performance.now()-active.started)});subscribers.forEach(fn=>fn());}
export function startTrial(mode:'manual'|'intent'){active={mode,started:performance.now(),events:[],outcome:null};record('task_start','trial');}
export function endTrial(outcome:string){if(active&&!active.outcome){active.outcome=outcome;record('task_end','trial');}}
export function clearTrial(){active=null;subscribers.forEach(fn=>fn());}
export function snapshot(){return active?{mode:active.mode,outcome:active.outcome,events:[...active.events],interactions:active.events.filter(e=>!['task_start','task_end'].includes(e.event)).length}:null;}
export function subscribe(fn:()=>void){subscribers.add(fn);return()=>{subscribers.delete(fn);};}
// Delegated collection is deliberately restricted to labeled workspace controls.
// Values, command text, password inputs, raw key events and actor identity are never recorded.
export function installCollector(){
 const handler=(event:Event)=>{const target=event.target as HTMLElement;if(target.matches('input[type="password"],input[autocomplete="current-password"],input[autocomplete="new-password"]'))return;const element=target.closest<HTMLElement>('[data-collect]');if(!element||element.closest('[data-private]'))return;
  if(event.type==='click'&&element.tagName==='BUTTON'&&element.closest('form')&&element.getAttribute('type')!=='button')return;
  const kind=event.type==='change'?(element.tagName==='SELECT'||element.matches('input[type="checkbox"]')?'filter_selection':'text_entry'):event.type==='submit'?'submit':event.type==='click'?'click':'';
  if(kind&&!(event.type==='click'&&element.matches('input,select,textarea,form')))record(kind,element.dataset.collect||'control');};
 ['click','change','submit'].forEach(event=>document.addEventListener(event,handler));return()=>['click','change','submit'].forEach(event=>document.removeEventListener(event,handler));
}
