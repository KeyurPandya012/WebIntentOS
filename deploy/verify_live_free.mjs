// Independent HTTPS browser verification of the owner's actual synthetic demo.
// Credentials are read only from the ignored local private file; no traces/cookie dumps.
import {chromium} from '../frontend/node_modules/playwright-core/index.mjs';
import {expect} from '../frontend/node_modules/@playwright/test/index.mjs';
import fs from 'node:fs/promises';
import path from 'node:path';
const origin='https://webintentos-klb6.onrender.com';
const credentials=JSON.parse(await fs.readFile('.tmp/task07b-private/judge-access.json','utf8'));
if(credentials.url!==origin)throw new Error('Private credential destination mismatch');
const folder=path.resolve('deploy/evidence/task07b/live');await fs.mkdir(folder,{recursive:true});
const results={timestamp_utc:new Date().toISOString(),url:origin,scope:'Independent installed Edge, new contexts, real public HTTPS, no certificate bypass or mocked responses',checks:[],screenshots:[],source_commit:'c1066b1'};
let browser,page,context,phase='browser startup',signedIn=false;
const check=(name,condition,detail={})=>{if(!condition)throw new Error(name);results.checks.push({case:name,passed:true,...detail});};
async function capture(name){await page.evaluate(()=>window.scrollTo(0,0));await page.screenshot({path:path.join(folder,name+'.png'),fullPage:true});results.screenshots.push('deploy/evidence/task07b/live/'+name+'.png');}
async function login(email){
 context=await browser.newContext({viewport:{width:1440,height:1050},ignoreHTTPSErrors:false});page=await context.newPage();signedIn=false;
 const response=await page.goto(origin,{waitUntil:'domcontentloaded',timeout:90000});check('https_homepage_200',response.status()===200);
 await page.getByLabel('Work email').fill(email);await page.getByLabel('Password',{exact:true}).fill(credentials.accounts[email].password);
 await page.getByRole('button',{name:'Sign in',exact:true}).click();await expect(page.getByRole('heading',{name:'Operations overview'})).toBeVisible({timeout:60000});signedIn=true;
 check('login_'+email,true);const cookie=(await context.cookies(origin)).find(c=>c.name==='webintent_session');check('secure_httponly_session',cookie?.secure&&cookie?.httpOnly);
}
async function plan(text){
 await page.getByLabel('Business objective').fill(text);
 const response=page.waitForResponse(r=>r.url()===origin+'/api/v1/intents'&&r.request().method()==='POST');
 await page.getByRole('button',{name:'Plan objective',exact:true}).click();const r=await response;check('plan_request_200',r.status()===200);return r.json();
}
async function execute(w){
 const ack=page.waitForResponse(r=>r.url()===origin+'/api/v1/workflows/'+w.id+'/ui-ack'&&r.request().method()==='POST',{timeout:60000});
 const response=page.waitForResponse(r=>r.url()===origin+'/api/v1/workflows/'+w.id+'/execute'&&r.request().method()==='POST');
 await page.getByRole('button',{name:'Execute workflow',exact:true}).click();const r=await response;const result=await r.json();check('business_verified',r.status()===200&&result.business_status==='verified');
 check('real_presentation_acknowledged',(await ack).status()===200);await expect(page.getByText('Presentation: acknowledged')).toBeVisible({timeout:60000});return result;
}
try{
 browser=await chromium.launch({channel:'msedge',headless:true});
 phase='public health';const probe=await browser.newContext({ignoreHTTPSErrors:false});
 for(const route of ['/health','/ready'])check(route+'_200',(await probe.request.get(origin+route,{timeout:60000})).status()===200);
 for(const route of ['/.env','/backend/app/main.py','/docs','/openapi.json'])check(route+'_not_exposed',(await probe.request.get(origin+route)).status()===404);
 check('authentication_required',(await probe.request.get(origin+'/api/v1/dashboard/summary')).status()===401);await probe.close();
 phase='operations login';await login('ops.a@webintent.example');await expect(page.getByText('600',{exact:true})).toBeVisible();check('database_dashboard_600_orders',true);await capture('01-dashboard');
 for(const route of ['orders','payments','products','inventory','tickets'])check('business_'+route,(await page.request.get(origin+'/api/v1/'+route)).status()===200);
 phase='payment investigation';let w=await plan('Find why the payment for ORD-0101 failed');w=await execute(w);check('stored_failure_reason',w.artifacts.some(a=>a.kind==='payments.explain'&&a.data.rows.some(r=>r.recorded_reason==='insufficient_funds')));await capture('02-payment-investigation');
 phase='context comparison';await page.getByRole('link',{name:'Overview',exact:true}).click();w=await plan('Compare SKU-001, SKU-002 and SKU-003');check('dashboard_modeled_cost_5',w.plan.cost===5);await execute(w);w=await plan('Compare SKU-001, SKU-002 and SKU-003');check('validated_context_cost_2',w.plan.cost===2);await capture('03-context-plan');await execute(w);
 phase='clarification';w=await plan("Show Asha Demo's tickets");await expect(page.getByRole('dialog',{name:'Clarify your objective'})).toBeVisible();check('clarification_required',w.status==='clarification_required');await capture('04-clarification');await page.getByLabel('customer code',{exact:true}).selectOption('CUS-007');await page.getByRole('button',{name:'Resolve and replan'}).click();await page.getByRole('button',{name:'Execute workflow',exact:true}).click();await expect(page.getByText('Presentation: acknowledged')).toBeVisible({timeout:60000});
 phase='safe assignment';w=await plan('Assign TKT-002 to support agent B');w=await execute(w);const ticketRows=await(await page.request.get(origin+'/api/v1/tickets?q=TKT-002')).json();const ticket=await(await page.request.get(origin+'/api/v1/tickets/'+ticketRows.items[0].id)).json();check('assignment_persisted',ticket.assignee==='Support Agent B'&&ticket.version===2);results.assignment={code:'TKT-002',assignee:ticket.assignee,version:ticket.version};await capture('05-verified-assignment');
 phase='studio trust';await page.getByRole('link',{name:'Inspect in Studio'}).click();await expect(page.getByRole('region',{name:'Trust and Reliability'})).toBeVisible();check('workflow_studio_trust',await page.getByRole('region',{name:'Trust and Reliability'}).getByText('Verified',{exact:true}).count()>0);await capture('06-studio-trust');
 phase='refund approval';const payments=await(await page.request.get(origin+'/api/v1/payments?q=PAY-0102')).json();const paymentId=payments.items[0].id;const before=await(await page.request.get(origin+'/api/v1/payments/'+paymentId)).json();w=await plan('Simulate a refund of INR 500 for PAY-0102 because of a damaged item');await page.getByRole('button',{name:'Execute workflow',exact:true}).click();await expect(page.getByRole('dialog',{name:'Confirm simulated refund'})).toBeVisible();await capture('07-exact-approval');
 const ack=page.waitForResponse(r=>r.url()===origin+'/api/v1/workflows/'+w.id+'/ui-ack',{timeout:60000});await page.getByRole('button',{name:'Confirm simulation',exact:true}).click();check('approved_refund_ack',(await ack).status()===200);await expect(page.getByText('Presentation: acknowledged')).toBeVisible({timeout:60000});const after=await(await page.request.get(origin+'/api/v1/payments/'+paymentId)).json();check('simulation_one_effect',before.remaining_minor-after.remaining_minor===50000&&after.refunds.length-before.refunds.length===1);results.simulated_refund={payment:'PAY-0102',amount_minor:50000,remaining_minor:after.remaining_minor,simulation_only:true};await capture('08-verified-simulation');
 phase='report';w=await plan('Export November 2026 net receipts report as CSV');w=await execute(w);const report=w.artifacts.find(a=>a.kind==='reports.export');const csv=await page.request.get(origin+'/api/v1/reports/'+report.id+'/download');check('real_csv_report',csv.status()===200&&(await csv.body()).length>0);await capture('09-report');
 phase='history';await page.getByRole('link',{name:'Workflow center',exact:true}).click();await expect(page.getByRole('heading',{name:'Workflow history'})).toBeVisible();await expect(page.getByRole('button',{name:'Open execution'}).first()).toBeVisible({timeout:60000});check('persisted_history',(await page.getByRole('button',{name:'Open execution'}).count())>=5);await capture('10-history');await context.close();
 phase='analyst denial';await login('analyst.a@webintent.example');check('analyst_customer_denial',(await page.request.get(origin+'/api/v1/customers')).status()===403);w=await plan('Refund INR 500 for PAY-0102 because of damage');check('unauthorized_refund_denied',w.status==='denied');await expect(page.getByRole('region',{name:'Intent execution'}).getByRole('status')).toHaveText('denied');await capture('11-role-denial');
 phase='responsive layout';await page.setViewportSize({width:390,height:844});await expect(page.getByRole('button',{name:'Open navigation'})).toBeVisible();await page.getByRole('button',{name:'Open navigation'}).click();await page.getByRole('link',{name:'Inventory',exact:true}).click();await expect(page.getByRole('cell',{name:'SKU-004',exact:true})).toBeVisible({timeout:60000});check('mobile_no_horizontal_overflow',await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth));await capture('12-mobile');await context.close();
 phase='support scope';await login('support.a@webintent.example');const scoped=await(await page.request.get(origin+'/api/v1/tickets')).json();check('support_scope',scoped.total===50);await context.close();
 results.status='passed';
}catch(error){results.status='failed';results.failure_phase=phase;results.failure_type=error.name;if(page&&signedIn)try{await capture('failure-'+phase.replaceAll(' ','-'));}catch{}process.exitCode=1;}
finally{if(browser)await browser.close();results.passed=results.checks.length;await fs.writeFile('deploy/evidence/task07b/live-verification.json',JSON.stringify(results,null,2)+'\n');console.log(JSON.stringify({status:results.status,checks:results.passed,phase:results.failure_phase??'complete',url:origin}));}
