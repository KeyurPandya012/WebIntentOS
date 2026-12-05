import {fireEvent,render,screen,waitFor} from '@testing-library/react';
import {expect,it,vi} from 'vitest';
import Detail from './Detail';
it('prepares a version-bound manual refund request instead of directly mutating payments',async()=>{
 const fetch=vi.fn(()=>Promise.resolve(new Response(JSON.stringify({id:'p',code:'PAY-0102',status:'captured',amount_minor:500000,remaining_minor:450000,can_refund:true,version:2,refunds:[]}))));vi.stubGlobal('fetch',fetch);
 const listener=vi.fn();window.addEventListener('manual-workflow',listener);const close=vi.fn();render(<Detail kind="payments" id="p" onClose={close}/>);
 fireEvent.click(await screen.findByRole('button',{name:'Simulate refund'}));fireEvent.change(screen.getByLabelText('Refund amount (INR)'),{target:{value:'500.25'}});fireEvent.change(screen.getByLabelText('Reason'),{target:{value:'Synthetic return'}});fireEvent.click(screen.getByRole('button',{name:'Review simulation refund'}));
 await waitFor(()=>expect(listener).toHaveBeenCalledTimes(1));const detail=(listener.mock.calls[0][0] as CustomEvent).detail;expect(detail.goal).toBe('simulate_refund');expect(detail.parameters).toMatchObject({amount_minor:50025,payment_code:'PAY-0102',expected_version:2});expect(fetch).toHaveBeenCalledTimes(1);expect(close).toHaveBeenCalled();window.removeEventListener('manual-workflow',listener);
});
