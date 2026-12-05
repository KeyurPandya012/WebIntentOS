import {fireEvent,render,screen} from '@testing-library/react';
import {expect,it,vi} from 'vitest';
import Dialog from './Dialog';
import {money} from '../api/client';
it('traps focus, supports Escape and restores the triggering control',()=>{
 const trigger=document.createElement('button');trigger.textContent='Trigger';document.body.append(trigger);trigger.focus();const close=vi.fn();
 const {unmount}=render(<Dialog title="Decision" onClose={close}><input aria-label="Choice"/><button>Confirm</button></Dialog>);
 const closeButton=screen.getByRole('button',{name:'Close Decision'});expect(closeButton).toHaveFocus();
 screen.getByRole('button',{name:'Confirm'}).focus();fireEvent.keyDown(document,{key:'Tab'});expect(closeButton).toHaveFocus();
 fireEvent.keyDown(document,{key:'Tab',shiftKey:true});expect(screen.getByRole('button',{name:'Confirm'})).toHaveFocus();
 fireEvent.keyDown(document,{key:'Escape'});expect(close).toHaveBeenCalledTimes(1);unmount();expect(trigger).toHaveFocus();trigger.remove();
});
it('preserves exact paise in displayed confirmation amounts',()=>{expect(money(50025)).toBe('₹500.25');expect(money(50000)).toBe('₹500');});
