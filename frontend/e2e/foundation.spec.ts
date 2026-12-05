import { test, expect, type Page } from '@playwright/test';
import path from 'node:path';
const evidence=(name:string)=>path.resolve('../docs/screenshots',name);
async function login(page:Page,account:string){await page.goto('/');await page.getByLabel('Work email').fill(`${account}@webintent.example`);await page.getByLabel('Password',{exact:true}).fill('Browser-fixture-only-2026!');await page.getByRole('button',{name:'Sign in',exact:true}).click();await expect(page.getByRole('heading',{name:'Operations overview'})).toBeVisible();}

test('login, real data, navigation, keyboard and responsive workspace',async({page})=>{
  const errors:string[]=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('/');await expect(page.getByRole('heading',{name:'Sign in to your workspace'})).toBeVisible();await page.screenshot({path:evidence('login.png'),fullPage:true});
  await page.keyboard.press('Tab');await expect(page.locator(':focus')).toBeVisible();
  await login(page,'ops.a');await expect(page.getByText('600',{exact:true})).toBeVisible();await page.screenshot({path:evidence('dashboard.png'),fullPage:true});
  await page.getByRole('link',{name:'Orders',exact:true}).click();await expect(page.getByRole('cell',{name:/ORD-/}).first()).toBeVisible();await expect(page.getByText('600 records in your scope')).toBeVisible();await page.screenshot({path:evidence('orders.png'),fullPage:true});
  await page.getByRole('button',{name:'Next page'}).click();await expect(page.getByText('Page 2',{exact:true})).toBeVisible();
  await page.getByRole('link',{name:'Payments',exact:true}).click();await page.getByLabel('Search payments').fill('PAY-0101');await expect(page.getByRole('cell',{name:'PAY-0101',exact:true})).toBeVisible();await expect(page.getByRole('cell',{name:'insufficient funds',exact:true})).toBeVisible();
  await page.getByRole('link',{name:'Inventory',exact:true}).click();await page.getByRole('button',{name:'Low stock',exact:true}).click();await expect(page.getByRole('cell',{name:'SKU-004',exact:true})).toBeVisible();await page.screenshot({path:evidence('inventory.png'),fullPage:true});
  await page.setViewportSize({width:390,height:844});await expect(page.getByRole('button',{name:'Open navigation'})).toBeVisible();await page.getByRole('button',{name:'Open navigation'}).click();await page.getByRole('link',{name:'Support tickets',exact:true}).click();await expect(page.getByRole('heading',{name:'Support tickets',exact:true})).toBeVisible();
  await expect(page.getByRole('cell',{name:'TKT-001',exact:true})).toBeVisible();expect(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth)).toBe(true);await page.screenshot({path:evidence('mobile-support.png'),fullPage:true});expect(errors).toEqual([]);
  await page.getByRole('button',{name:'Open navigation'}).click();await page.getByRole('button',{name:'Sign out',exact:true}).click();await expect(page.getByRole('heading',{name:'Sign in to your workspace'})).toBeVisible();
});

test('analyst route restriction and support resource scope',async({page})=>{
  await login(page,'analyst.a');await expect(page.getByRole('link',{name:'Customers',exact:true})).toHaveCount(0);await expect(page.getByRole('link',{name:'Support tickets',exact:true})).toHaveCount(0);
  await page.goto('/#/customers');await expect(page.getByRole('heading',{name:'Access restricted'})).toBeVisible();await page.screenshot({path:evidence('role-restricted.png'),fullPage:true});
  const denial=await page.request.get('http://localhost:8000/api/v1/customers');expect(denial.status()).toBe(403);
  await page.getByRole('button',{name:'Sign out',exact:true}).click();await login(page,'support.a');await page.getByRole('link',{name:'Support tickets',exact:true}).click();await expect(page.getByRole('cell',{name:'TKT-001',exact:true})).toBeVisible();await expect(page.getByRole('cell',{name:'TKT-002',exact:true})).toHaveCount(0);await expect(page.getByText('50 records in your scope')).toBeVisible();
});
