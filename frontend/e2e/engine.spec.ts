import { test, expect, type Page } from '@playwright/test';
import path from 'node:path';
const picture=(name:string)=>path.resolve('../docs/screenshots/task02-'+name+'.png');
async function login(page:Page,account='ops.a'){
 await page.goto('/');await page.getByLabel('Work email').fill(account+'@webintent.example');await page.getByLabel('Password',{exact:true}).fill('Browser-fixture-only-2026!');await page.getByRole('button',{name:'Sign in',exact:true}).click();await expect(page.getByRole('heading',{name:'Operations overview'})).toBeVisible();
}
async function plan(page:Page,text:string){await page.getByLabel('Business objective').fill(text);await page.getByRole('button',{name:'Plan objective',exact:true}).click();}
async function execute(page:Page){await page.getByRole('button',{name:'Execute workflow',exact:true}).click();}
async function success(page:Page){await expect(page.getByRole('region',{name:'Intent execution'}).getByRole('status')).toHaveText('succeeded');await expect(page.getByText('Presentation: acknowledged')).toBeVisible();}

test('real command, dynamic comparison plans, applied view and persistent history',async({page})=>{
 await login(page);await plan(page,'Compare SKU-001, SKU-002 and SKU-003');await expect(page.getByRole('button',{name:'Execute workflow'})).toBeVisible();await expect(page.getByText('products / search',{exact:true})).toBeVisible();await page.screenshot({path:picture('generated-plan'),fullPage:true});
 await execute(page);await success(page);await expect(page).toHaveURL(/#\/products$/);await expect(page.getByRole('region',{name:'Workflow result'}).getByRole('cell',{name:'SKU-003',exact:true})).toBeVisible();await page.screenshot({path:picture('comparison-result'),fullPage:true});
 await plan(page,'Compare SKU-001, SKU-002 and SKU-003');await expect(page.getByRole('button',{name:'Execute workflow'})).toBeVisible();await expect(page.getByText('products / search',{exact:true})).toHaveCount(0);await expect(page.getByText(/Skipped product retrieval/)).toBeVisible();await page.screenshot({path:picture('cached-plan'),fullPage:true});await execute(page);await success(page);
 await page.getByRole('link',{name:'Workflow center',exact:true}).click();await expect(page.getByRole('heading',{name:'Workflow history'})).toBeVisible();await expect(page.getByRole('button',{name:'Open execution'}).first()).toBeVisible();await page.screenshot({path:picture('history'),fullPage:true});await page.reload();await expect(page.getByRole('button',{name:'Open execution'}).first()).toBeVisible();
 await page.getByRole('button',{name:'Open execution'}).first().click();await expect(page.getByRole('region',{name:'Intent execution'})).toBeVisible();
});

test('clarification, low-stock filter and verified ticket mutation',async({page})=>{
 await login(page);await plan(page,"Show Asha Demo's tickets");await expect(page.getByRole('dialog',{name:'Clarify your objective'})).toBeVisible();await page.screenshot({path:picture('clarification'),fullPage:true});await page.getByLabel('customer code',{exact:true}).selectOption('CUS-007');await page.getByRole('button',{name:'Resolve and replan'}).click();await execute(page);await success(page);await expect(page).toHaveURL(/#\/tickets$/);await expect(page.getByLabel('Search support tickets')).toHaveValue('CUS-007');
 await plan(page,'Show products below their reorder point');await execute(page);await success(page);await expect(page.getByRole('button',{name:'Low stock',exact:true})).toHaveAttribute('aria-pressed','true');await expect(page.getByRole('cell',{name:'SKU-004',exact:true}).last()).toBeVisible();
 await plan(page,'Assign TKT-002 to support agent B');await execute(page);await success(page);const rows=await page.request.get('http://localhost:8000/api/v1/tickets?q=TKT-002');expect((await rows.json()).items[0].assignee).toBe('Support Agent B');await page.screenshot({path:picture('verified-assignment'),fullPage:true});
});

test('exact simulation confirmation, reject and unauthorized refund denial',async({page})=>{
 await login(page);await plan(page,'Simulate a refund of INR 500 for PAY-0102 because of a damaged item');await execute(page);await expect(page.getByRole('dialog',{name:'Confirm simulated refund'})).toBeVisible();await page.screenshot({path:picture('confirmation'),fullPage:true});await page.getByRole('button',{name:'Reject simulation',exact:true}).click();await expect(page.getByRole('region',{name:'Intent execution'}).getByRole('status')).toHaveText('cancelled');
 await plan(page,'Simulate a refund of INR 500 for PAY-0102 because of a damaged item');await execute(page);await page.getByRole('button',{name:'Confirm simulation',exact:true}).click();await success(page);await expect(page.getByText('simulation',{exact:true})).toBeVisible();await page.screenshot({path:picture('verified-refund'),fullPage:true});
 await page.getByRole('button',{name:'Sign out',exact:true}).click();await login(page,'analyst.a');await plan(page,'Refund INR 500 for PAY-0102 because of damage');await expect(page.getByRole('region',{name:'Intent execution'}).getByRole('status')).toHaveText('denied');await expect(page.getByRole('button',{name:'Execute workflow'})).toHaveCount(0);await page.screenshot({path:picture('denied'),fullPage:true});
});
