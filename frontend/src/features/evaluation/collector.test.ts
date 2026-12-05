import {afterEach,expect,it} from 'vitest';
import {clearTrial,endTrial,installCollector,snapshot,startTrial} from './collector';
afterEach(()=>{clearTrial();document.body.innerHTML='';});
it('counts completed interactions once and stores no field values or credentials',()=>{
 document.body.innerHTML='<form data-collect="form"><input data-collect="field" value="private-value"><button data-collect="submit">Save</button></form><input type="password" value="secret"><select data-collect="filter"><option>one</option></select>';
 const cleanup=installCollector();startTrial('manual');
 document.querySelector('button')!.addEventListener('click',event=>event.preventDefault());
 document.querySelector('input')!.dispatchEvent(new Event('change',{bubbles:true}));document.querySelector('button')!.dispatchEvent(new MouseEvent('click',{bubbles:true,cancelable:true}));
 document.querySelector('form')!.dispatchEvent(new Event('submit',{bubbles:true,cancelable:true}));document.querySelector('input[type=password]')!.dispatchEvent(new Event('change',{bubbles:true}));document.querySelector('select')!.dispatchEvent(new Event('change',{bubbles:true}));
 endTrial('completed');const data=snapshot();document.querySelector('select')!.dispatchEvent(new Event('change',{bubbles:true}));endTrial('failed');expect(snapshot()).toEqual(data);expect(data?.interactions).toBe(3);expect(data?.events.map(e=>e.event)).toEqual(['task_start','text_entry','submit','filter_selection','task_end']);expect(JSON.stringify(data)).not.toContain('private-value');expect(JSON.stringify(data)).not.toContain('secret');cleanup();
});

it('excludes password entries inside instrumented forms and preserves failed trial outcomes',()=>{
 document.body.innerHTML='<form data-collect="practice"><input type="password"><input data-collect="objective"></form>';
 const cleanup=installCollector();startTrial('intent');document.querySelector('input[type=password]')!.dispatchEvent(new Event('change',{bubbles:true}));document.querySelector('[data-collect=objective]')!.dispatchEvent(new Event('change',{bubbles:true}));endTrial('denied');
 expect(snapshot()?.interactions).toBe(1);expect(snapshot()?.outcome).toBe('denied');cleanup();
});
